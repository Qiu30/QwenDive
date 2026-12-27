<h1 align="center"><img src="assets/hero.svg" width="100%" alt="QwenDive · 千跃"></h1>

<p align="center">
  <a href="https://huggingface.co/Qwen/Qwen4-35B-A3B-FP8"><img src="assets/model-weights.svg" height="24" alt="Hugging Face · Qwen4-35B-A3B-FP8"></a>
  <a href="https://www.bilibili.com/video/BV19vSJz9ERh"><img src="assets/bilibili.svg" height="24" alt="Bilibili Demo"></a>
  <img src="assets/lang-en-active.svg" height="24" alt="English">
  <a href="README_zh.md"><img src="assets/lang-zh.svg" height="24" alt="简体中文"></a>
</p>

**QwenDive is a Windows copilot you can interrupt.** Press `Alt+D`, circle a button, and ask what it does. QwenDive shows an explanation beside it. While a task runs, you can correct the target, say stop, or queue the next step.

| Advantage | How it works |
| --- | --- |
| Talk while it works | On-device recognition keeps listening in Chinese and English. CAM++ learns your voice from confirmed commands to reduce accidental triggers. |
| Skip the model for everyday actions | Windows handles shortcuts such as opening Calculator, adjusting volume, and scrolling locally. |
| Point to a control | DeepSeek Flash or self-hosted Qwen4 combines a screenshot with the Windows UI Automation tree. |

**Privacy** The client starts asleep in the tray. When awake, it streams the screen to your gateway. Microphone audio stays on your PC. With a loopback gateway the video stream stays on your PC. DeepSeek requests include the current screenshot, transcript, window and control details, speaker confidence category, and recent activity summaries.

[Callout preview](assets/callout_preview.png) · [Architecture and benchmarks (Chinese)](docs/ARCHITECTURE.md) · [MIT license](LICENSE)

## Performance

In project tests, transcription took **80–240 ms** on a Windows laptop CPU. A warm 1080p planning step took **550–1,100 ms** on two 48 GB RTX 4090 GPUs. These are per-stage measurements. Network and task complexity also affect response time.

## Quick start

Use Python 3.10–3.12 and run the commands from the project root. Choose one of the two setups below.

```bash
git clone https://github.com/SSS-Sunshine/QwenDive.git
cd QwenDive
```

### One Windows PC with DeepSeek Flash

Run both the client and CPU gateway locally. This setup only downloads the small speech models.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-client.txt -r requirements-server.txt
winget install Gyan.FFmpeg
.\.venv\Scripts\python.exe scripts/download_models.py
```

Create or update the root `.env` with one entry per setting. Fill in your DeepSeek key and a separate random gateway token. You can generate the token with `python -c "import secrets; print(secrets.token_urlsafe(32))"`.

```dotenv
QWENDIVE_SERVER=ws://127.0.0.1:18151/ws/skydive-native
QWENDIVE_TOKEN=
QWENDIVE_VLLM_URL=https://api.deepseek.com
QWENDIVE_VLLM_MODEL=deepseek-flash
DEEPSEEK_API_KEY=
QWENDIVE_CPU_GATEWAY=1
```

**To route Flash through local Magpie**, keep the client address, shared token and CPU setting. Replace the model settings with these entries.

```dotenv
QWENDIVE_MAGPIE_URL=http://127.0.0.1:3425/v1
QWENDIVE_MAGPIE_MODEL=deepseek/deepseek-flash
MAGPIE_API_KEY=
```

Include `/v1` and use the ID from `magpie models`. Only set a Magpie gateway key if required. A nonempty Magpie URL overrides `QWENDIVE_VLLM_*` and `DEEPSEEK_API_KEY` for planning, explanations and model discovery. Restart the gateway after editing.

Start each command in a separate PowerShell window. The gateway listens on the loopback port from `QWENDIVE_SERVER`. Check `vlm_ok` at `http://127.0.0.1:18151/api/health` for model availability. Enable approval for every step when trying it for the first time.

```powershell
.\.venv\Scripts\python.exe -m server
# In another window
.\.venv\Scripts\python.exe client\qwendive_app.py
```

### Self-hosted Qwen4 · Linux server

Install a Qwen4-compatible vLLM separately. The launcher loads weights from [Hugging Face](https://huggingface.co/Qwen/Qwen4-35B-A3B-FP8) by default. Set `MODEL_PATH` to use a local copy.

```bash
cp .env.example .env
# Set a strong random QWENDIVE_TOKEN in .env
pip install -r requirements-server.txt
./server/scripts/serve_qwen4_vlm.sh 0,1 8145 2 32768
# Start the gateway in a second terminal from the repository root
./server/scripts/start_gateway.sh 8151 0.0.0.0
```

### Self-hosted Qwen4 · Windows 10 / 11 client

```powershell
Copy-Item .env.example .env
# In .env, replace YOUR_SERVER_HOST and set the same QWENDIVE_TOKEN
pip install -r requirements-client.txt
winget install Gyan.FFmpeg
python scripts/download_models.py
.\client\start_qwendive.bat
```

Click the tray icon to wake or sleep. Right-click for listening and approval settings. Press `Esc` to clear annotations or stop an action, or move the pointer to the top-left corner to stop.

## Acknowledgments

Qwen · vLLM · XGrammar · sherpa-onnx · SenseVoice · Silero VAD · 3D-Speaker · OpenAI Skydive · MiniSkydive · OpenSkydive · FlashCUA · Agent S2 · StructAgent
