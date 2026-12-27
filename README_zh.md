<h1 align="center"><img src="assets/hero.svg" width="100%" alt="QwenDive · 千跃"></h1>

<p align="center">
  <a href="https://huggingface.co/Qwen/Qwen4-35B-A3B-FP8"><img src="assets/model-weights.svg" height="24" alt="Hugging Face · Qwen4-35B-A3B-FP8"></a>
  <a href="https://www.bilibili.com/video/BV19vSJz9ERh"><img src="assets/bilibili.svg" height="24" alt="哔哩哔哩测试视频"></a>
  <a href="README.md"><img src="assets/lang-en.svg" height="24" alt="English"></a>
  <img src="assets/lang-zh-active.svg" height="24" alt="简体中文">
</p>

**千跃是可以随时打断的 Windows 桌面助手。** 按 `Alt+D` 圈出一个按钮，问“这个选项有什么用？”千跃会在旁边显示讲解。执行任务时，你也可以说“停一下，换左边那个”，或追加下一步。

| 优势 | 工作方式 |
| --- | --- |
| 边做边听 | 本地持续识别中英文，支持中途纠正、急停和任务排队。CAM++ 从已确认的指令学习声纹，减少旁人说话造成的误触发。 |
| 常用操作走本地 | 打开计算器、调音量、滚屏等直接调用 Windows，省去模型往返。 |
| 结合画面与控件定位 | DeepSeek Flash 或自托管的 Qwen4 同时参考屏幕截图与 Windows UI 自动化控件树。 |

**数据边界**　默认托盘休眠。唤醒后，麦克风音频留在本机，屏幕画面会传到网关。使用本机网关时，视频流留在本机。调用 DeepSeek 时，网关会发送当前截图、转写文本、窗口和控件信息、声纹分区及近期活动摘要。

[查看讲解卡片](assets/callout_preview.png) · [架构与实测数据](docs/ARCHITECTURE.md) · [MIT 许可](LICENSE)

## 实测表现

项目测试中，Windows 笔记本 CPU 语音识别耗时 **80–240 ms**。双 48 GB RTX 4090 运行 Qwen4 时，预热后的 1080p 单步规划耗时 **550–1,100 ms**。两项均为分阶段耗时，端到端延迟还受网络和任务影响。

## 快速开始

使用 Python 3.10–3.12，在项目根目录操作。任选以下一种部署方式。

```bash
git clone https://github.com/SSS-Sunshine/QwenDive.git
cd QwenDive
```

### Windows 单机 + DeepSeek Flash

客户端和 CPU 网关在同一台电脑运行，无需安装 vLLM 或下载千问权重。语音识别、声纹和语音活动检测仍使用本地小模型。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-client.txt -r requirements-server.txt
winget install Gyan.FFmpeg
.\.venv\Scripts\python.exe scripts/download_models.py
```

在根目录创建 UTF-8 编码的 `.env`，填入两个不同的密钥。已有配置时替换同名项，避免重复。网关令牌可用 `python -c "import secrets; print(secrets.token_urlsafe(32))"` 生成。

```dotenv
QWENDIVE_SERVER=ws://127.0.0.1:18151/ws/skydive-native
QWENDIVE_TOKEN=
QWENDIVE_VLLM_URL=https://api.deepseek.com
QWENDIVE_VLLM_MODEL=deepseek-flash
DEEPSEEK_API_KEY=
QWENDIVE_CPU_GATEWAY=1
```

**通过本机 Magpie 调用 Flash** 时，保留 `QWENDIVE_SERVER`、`QWENDIVE_TOKEN` 和 `QWENDIVE_CPU_GATEWAY`，将模型配置换成以下三项。

```dotenv
QWENDIVE_MAGPIE_URL=http://127.0.0.1:3425/v1
QWENDIVE_MAGPIE_MODEL=deepseek/deepseek-flash
MAGPIE_API_KEY=
```

地址填到 `/v1`，模型 ID 以 `magpie models` 为准。仅在 Magpie 要求鉴权时填写它的网关密钥。只要配置了 `QWENDIVE_MAGPIE_URL`，规划、截图讲解和模型列表查询都会走 Magpie，忽略 `QWENDIVE_VLLM_*` 和 `DEEPSEEK_API_KEY`。修改后重启网关。

在两个 PowerShell 窗口分别运行以下命令。网关仅监听本机，端口取自 `QWENDIVE_SERVER`，按 `Ctrl+C` 停止。调试时可查看 `http://127.0.0.1:18151/api/health`，`vlm_ok` 表示模型列表中有配置的模型。

```powershell
.\.venv\Scripts\python.exe -m server
# 另一个窗口
.\.venv\Scripts\python.exe client\qwendive_app.py
```

首次使用建议右键悬浮球选择「切为每步确认」。Flash 返回的 JSON 在网关校验后才会下发，动作内容仍需自行核对。

### 自托管 Qwen4 · Linux 服务端

单独安装支持 Qwen4 的 vLLM。启动脚本默认从 [Hugging Face](https://huggingface.co/Qwen/Qwen4-35B-A3B-FP8) 加载权重，也可通过 `MODEL_PATH` 指定本地目录。

```bash
cp .env.example .env
# 在 .env 中为 QWENDIVE_TOKEN 设置强随机密钥
pip install -r requirements-server.txt
./server/scripts/serve_qwen4_vlm.sh 0,1 8145 2 32768
# 在另一个终端的项目根目录启动网关
./server/scripts/start_gateway.sh 8151 0.0.0.0
```

### 自托管 Qwen4 · Windows 10 / 11 客户端

```powershell
Copy-Item .env.example .env
# 编辑 .env，替换 YOUR_SERVER_HOST 并填入相同的 QWENDIVE_TOKEN
pip install -r requirements-client.txt
winget install Gyan.FFmpeg
python scripts/download_models.py
.\client\start_qwendive.bat
```

单击托盘图标唤醒或休眠，右键调整监听与审批设置。`Esc` 清除标注或急停，鼠标移至屏幕左上角也可急停。

## 致谢

Qwen · vLLM · XGrammar · sherpa-onnx · SenseVoice · Silero VAD · 3D-Speaker · OpenAI Skydive · MiniSkydive · OpenSkydive · FlashCUA · Agent S2 · StructAgent
