"""Regression tests for desktop configuration, planning, dispatch and approvals."""
import json
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from client.config import ROOT, resolve_models_dir
from server.approval import contains_sensitive_command, voice_decision
from server.gateway import _model_client, _parse_flash_step


class MagpieTests(unittest.IsolatedAsyncioTestCase):
    @patch("server.gateway.LAPTOP_AGENT_TOKEN", "test-gateway-token")
    async def test_magpie_uses_its_own_route_and_never_inherits_the_provider_key(self):
        settings = {
            "QWENDIVE_MAGPIE_URL": "http://127.0.0.1:23425/v1/",
            "QWENDIVE_MAGPIE_MODEL": "local/flash",
            "QWENDIVE_VLLM_URL": "https://api.deepseek.com",
            "DEEPSEEK_API_KEY": "test-upstream-only",
        }
        for key in ("", "test-local-only"):
            with self.subTest(authenticated=bool(key)), patch.dict(os.environ, settings, MAGPIE_API_KEY=key):
                client, model, _ = _model_client()
                async with client:
                    self.assertEqual(model, "local/flash")
                    for path in ("models", "chat/completions"):
                        request = client.build_request("GET" if path == "models" else "POST", path)
                        self.assertEqual(str(request.url), "http://127.0.0.1:23425/v1/" + path)
                        self.assertEqual(request.headers.get("Authorization"), f"Bearer {key}" if key else None)


class FlashPlanTests(unittest.TestCase):
    def test_rejects_whole_batch_when_one_action_is_invalid(self):
        first = {"act": "focus_window", "app": "notepad"}
        for bad in (
            {"act": "click", "x": 350},
            {"act": "double_click", "x": 1100, "y": 200},
            {"act": "type", "text": "hello", "click_first": True},
            {"act": "bg_subtask", "cmd": " "},
            {"act": "unknown"},
        ):
            with self.subTest(action=bad):
                step = dict(addressed=True, done=True, sensitive=False, speak="", actions=[first, bad])
                self.assertIsNone(_parse_flash_step(json.dumps(step)))

    def test_preserves_approval_flag_and_allows_typing_into_focused_field(self):
        action = {"act": "type", "text": "你好", "click_first": False}
        step = dict(addressed=True, done=True, sensitive=True, speak="", actions=[action])
        self.assertEqual(_parse_flash_step(json.dumps(step)), step)
        for change in ({"sensitive": "false"}, {"addressed": False}):
            with self.subTest(change=change):
                self.assertIsNone(_parse_flash_step(json.dumps(step | change)))


class ApprovalTests(unittest.TestCase):
    def test_only_standalone_replies_grant_approval(self):
        for reply in ("确认执行。", "好！", " YES "):
            self.assertIs(voice_decision(reply), True)
        for reply in ("不要执行", "不可以", "不行", "不同意", "取消"):
            self.assertIs(voice_decision(reply), False)
        for reply in ("执行什么？", "好像有问题", "yesterday", "可以吗？"):
            self.assertIsNone(voice_decision(reply))

    def test_mixed_batch_checks_every_command(self):
        actions = [{"act": "click"}, {"act": "bg_subtask", "cmd": "Get-Date"}]
        self.assertFalse(contains_sensitive_command(actions))
        actions.append({"act": "bg_subtask", "cmd": "Restart-Computer"})
        self.assertTrue(contains_sensitive_command(actions))


class ConfigTests(unittest.TestCase):
    def test_relative_paths_are_checkout_relative(self):
        for value, expected in (("", "client/models"), ("custom", "custom")):
            with patch.dict(os.environ, QWENDIVE_MODELS_DIR=value):
                self.assertEqual(resolve_models_dir(), ROOT / expected)

    def test_absolute_path_is_preserved(self):
        path = Path.home() / "models"
        with patch.dict(os.environ, QWENDIVE_MODELS_DIR=str(path)):
            self.assertEqual(resolve_models_dir(), path)


@unittest.skipUnless(sys.platform == "win32", "Windows shortcut APIs")
class LauncherTests(unittest.TestCase):
    def test_known_apps_and_focus_fallback(self):
        from client.local_shortcuts import launch_known_app

        with patch("subprocess.Popen") as spawn, patch("os.startfile") as start:
            self.assertTrue(launch_known_app("计算器"))
            self.assertEqual(spawn.call_args.args[0], ["calc.exe"])
            self.assertTrue(launch_known_app("settings"))
            start.assert_called_once_with("ms-settings:")
            self.assertFalse(launch_known_app("unknown window"))
            spawn.assert_called_once()
