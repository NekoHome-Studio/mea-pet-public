# MeaPet PC - 桌面宠物

**简体中文** | [English](README.en.md)

MeaPet PC 在桌面上呈现一个透明无边框窗口，窗口内显示 Live2D 动态模型或 PNG 差分立绘；双击窗口可打开聊天输入框，回复以气泡逐段呈现，启用语音时音频与气泡同步播放，角色好感度与对话记忆保存在本地 SQLite 数据库中

该程序是 MeaPet PC，由 PyQt5 编写，适配 Windows 和 Linux

MeaPet PC 自身不生成智能内容，回复来源只有两种：一是直连模型 API，通过 HTTP 流式传输支持 Ollama Chat、OpenAI Chat/Responses 与 Anthropic Messages；二是作为纯前端挂接到 Agent 之后，由 Agent 提供回复；两种后端同时只能启用一种，也不会自动回退

只需要角色显示与基础对话时，按「快速开始」一节运行 `启动桌宠.bat` 即可；Agent、Companion MCP 与 QQ 通道三节面向需要把前端作为外壳接入自有后端的场景

职责边界保持分离，角色呈现、聊天气泡、TTS、截图授权与本地状态由 MeaPet PC 管理；接入 Agent 后，模型、长期记忆与内部工具交由 Agent 管理，MeaPet PC 不介入

## 开发与发布状态

截至 2026-11-22，维护者确认历史最高发布版为 **v1.6.3**，**目前没有推荐下载的发行包**。
当前源码处于 **1.7.0 开发阶段**，实际版本以 `meapet.__version__` 为准；功能仍在稳定化与验收中。
版本规则、候选版与正式版的验收要求见[发布与更新约定](docs/update-and-release.zh-CN.md)。

> **Rust 重写版进展（2026-12-26）**：MeaPet PC 的 Rust 架构重写已在独立仓库 [suan-11/mea-pet-rs](https://github.com/suan-11/mea-pet-rs) 启动，当前仓库的 PyQt5 版本进入低频维护与功能冻结阶段。重写版仍处于早期开发，现阶段需要体验或运行现有功能的用户请继续以本仓库为主；待 Rust 重写版推出可用发行包后，将在此补充正式迁移指引。

## 命名口径

**MeaPet**（仓库名写作 `mea-pet`）是产品名，两个平台实现共用，任一方都不独占该名称：

| 名字 | 是什么 | 代码在哪 |
|------|--------|----------|
| **MeaPet PC** | Windows / Linux 的 PyQt5 桌面宠物，**本文档描述的就是它** | 本仓库 |
| **MeaPet PC（Rust 重写版）** | 早期开发中的 Rust 架构重写版 | [mea-pet-rs](https://github.com/suan-11/mea-pet-rs) |
| **MeaPet Android** | Android 上的移动版客户端 | [mea-pet-mobile](https://github.com/llz121517/mea-pet-mobile) |
| **MeaPet Android Next** | Android端独立维护的分支 | [MeaPet-Mobile-Next](https://github.com/MURDERDRONESN-520/MeaPet-Mobile-Next) |

本文档中凡指称该桌面程序，一律写作 **MeaPet PC**，不使用 `MeaPet` 或 `MeaPet Android`

下列名称属于历史产物，不用于反推产品边界，包括代码包名 `meapet`、PyPI 分发名 `mea-pet`、
可执行文件 `MeaPet.exe`、`MeaPet.spec`、环境变量前缀 `MEAPET_` / `MEA_PET_`、日志名 `meapet_boot.log`
以及 MCP 工具名 `meapet_say`；这些名称对应 MeaPet PC 单一实现的产物，变更会破坏安装、构建与协议契约，
不随上述命名口径调整

**官方Q群**：1128485088（加群备注：**来意 + 使用的系统**）

## 当前功能

| 功能 | 说明 |
|------|------|
| 回复后端 | 直连模型 API 或挂接 Agent，同时只启用一种，不自动回退 |
| 直连协议 | 通过 HTTP 流式传输支持 Ollama Chat、OpenAI Chat/Responses、Anthropic Messages |
| Agent | 通过 WebSocket 支持 Hermes TUI Gateway、OpenClaw Gateway v4 或自定义 Agent Link v1 |
| 显示 | 未启用 TTS 时流式显示文本气泡；启用 TTS 时等待音频生成，再同步显示气泡并播放 |
| 多段回复 | 每段回复分别包含气泡文本、情绪、朗读文本、语言与 TTS 风格 |
| 语音 | 支持 MiMo 云端 TTS、本地 GPT-SoVITS、本地 VITS；GPT-SoVITS 支持按语言配置参考音频，内容保证口径见[多语言语音](#多语言语音)，**仅 VITS × zh 经人耳确认可用，其余组合只保证出声** |
| 视觉 | 可禁用、继承主模型，或通过独立视觉模型中继 |
| 反向控制 | 通过 Companion MCP 或同一 Agent Link 连接共享前端工具 |
| QQ 通道 | OneBot v11 双向实现，发起端（反向 WebSocket / HTTP API）或接收端（正向 WebSocket / 事件 HTTP POST），可对接 NapCat 与 SnowLuma；另有 hub 端点供下游消费者接入，自带的 `dsh-onebot-relay` 插件即通过该端点工作 |
| 本地数据 | SQLite 记忆、好感度，以及按后端和会话隔离的对话时间线 |
| 渲染 | Live2D 动态模型与 PNG 差分立绘，可在运行时切换 |

## 快速开始

桌宠要求 Python 3.10 或更高版本，项目默认使用 3.12；受依赖兼容性限制，使用本地 VITS 时建议使用 Python 3.10-3.12

Windows 下 `启动桌宠.bat` 在新建环境时按 **3.11+** 选取解释器，该要求为 Live2D 准备，上游自 0.8 起要求 3.11+，使用 3.10 只能获得 PNG 渲染

### Windows

双击 `启动桌宠.bat`，脚本复用已有 `.venv`，不存在时创建环境并安装核心依赖，首次运行会打开配置向导

也可手动运行：

```bat
python setup_wizard.py
python pet.py
```

### Linux

```bash
pip install -r linux_requirements.txt
python setup_wizard.py
python pet.py
```

`live2d-py` 为可选依赖，不可用时回退到 PNG 渲染，接口名只认 **1.0.0 及以上**那一代：

```bash
pip install "live2d-py>=1.0.0"
```

该包要求 **Python 3.11+**（0.8 起上游只发布 `cp311-abi3` 及以后的制品）；Linux 的 manylinux 轮子自
v0.8.0.9（2026-09-24）才进入 PyPI，更早的 0.7.x 在索引上只有 Windows/macOS 制品，因此用 0.7 时代的
Linux wheel 运行本产品会静默回退到 PNG，该行为符合预期，不属于缺陷；上游与预编译包见
[EasyLive2D/live2d-py](https://github.com/EasyLive2D/live2d-py)

#### Arch 系：PyQt5 的 Qt5 被重指向系统 Qt5

pip 安装的 PyQt5 wheel 自带一整族 Qt5，本项目的 Linux 整合包与测试环境（Arch 系）将其改为**使用系统 Qt5**：

```text
site-packages/PyQt5/Qt5/lib     -> /usr/lib
site-packages/PyQt5/Qt5/plugins -> /usr/lib/qt/plugins
```

wheel 自带的原件未删除，整族保留在同级 `lib.bak/` 与 `plugins.bak/` 目录

动机是**解决冲突**，口径由维护者给出，机制细节未做独立取证；仓库中也没有脚本执行该操作，它由环境一侧铺设，因此 `pip install -r linux_requirements.txt` 生成的干净环境**不包含这两个链接**，下述诊断对它不适用

代价落在系统侧，程序实际会 import 的那几族 Qt5 模块必须装齐，缺少任意一族则该路径无法启动；目前唯一会触发的是语音播报，未安装 `qt5-multimedia` 时 `from PyQt5.QtMultimedia import QMediaPlayer` 必然报 `ImportError: libQt5Multimedia.so.5: cannot open shared object file`，播放回退到 `aplay`，而 `aplay` 不接受音量参数，于是设置中的两个音量滑条为空（**声音正常输出，仅音量调节不生效**）

无需推测，可直接查询诊断输出：

```bash
python -m meapet --doctor --skip-tts | grep audio_playback
```

`绑定=在场 底层=可加载` 表示 Qt 路径可用且音量档生效；`底层=加载失败：<原因>` 则按该原因补装系统包，Arch 系缺的是 `qt5-multimedia`；不做重指向、保留 wheel 自带那一族同样可以运行，两条路径都能出声，区别只在音量档由谁负责、该族库随 pip 升级还是随系统升级

**同一进程内混用两套 Qt 会触发 abort（2026-10-16 实测）**，若只完成上述两个链接中的一半，或把 `QT_PLUGIN_PATH` 指向系统 `/usr/lib/qt/plugins` 而 `libQt5Core` 仍从 wheel 自带那一族加载，Qt 会加载**系统那套**平台插件；系统插件所需的 `Qt_5_PRIVATE_API` 符号只有 `/usr/lib/libQt5Gui.so.5` 导出，打包那一族中一个都没有，插件 `dlopen` 失败，Qt 直接 `qFatal + abort()`

终端先输出两行 `qt.qpa.plugin: Could not load the Qt platform plugin "xcb"/"wayland" ... even though it was found.`，随后输出 `已中止（核心已转储）`，Python 侧的 `try/except` 无法捕获

程序内置一道闸门（`meapet/desktop/qpa_guard.py`），在 `QApplication` **之前**说明该情况，并把**本进程**的 `QT_QPA_PLATFORM_PLUGIN_PATH` 指回与已加载那一套同路径的 `platforms`；`QT_PLUGIN_PATH` 保持原样，其中挂载 fcitx5/ibus 输入法插件，撤销会导致输入框无法输入中文；如需闸门不改动环境，设置 `MEA_PET_QPA_NO_REPAIR=1`（只报告不修复，abort 照原样发生）

永久出口有两条，任选其一：**使用项目自带的 `.venv/bin/python` 启动**（该环境即上述完整重指向，与系统同路径），或执行 `env -u QT_PLUGIN_PATH python pet.py`

随时可通过桌宠右键菜单的「打开设置...」重新进入配置向导，保存后新后端立即生效，旧后端进行中的生成任务会被取消

中文故障排查步骤见 [`docs/troubleshooting.zh-CN.md`](docs/troubleshooting.zh-CN.md)

### Windows 二进制包（PyInstaller onedir）

构建需在已安装应用依赖与 PyInstaller 的虚拟环境中进行；发布包包含本地 VITS 时还需 `numpy<2` 与 `setuptools==69.5.1`：

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build_windows.ps1
```

输出：`dist/MeaPet/MeaPet.exe` 与 `dist/MeaPet/_internal/`

### Linux 二进制包（同一份 spec）

Wayland 点击穿透依赖仓库根的 `liblayer_shell_shim.so`，该文件是 ctypes 直读的裸 `.so`，PyInstaller 的依赖分析无法发现它，打包前需先行构建：

```bash
bash build_layer_shell.sh
pyinstaller MeaPet.spec
```

缺少该产物时 Linux 打包会直接中止并提示上述第一条命令；不建议跳过，携带缺件的包不具备穿透模式，而该问题只在真机可见

MeaPet PC 的 wheel（PyPI 分发名 `mea-pet`）仅作为开发与依赖分发使用的 Python 包组件，不包含完整桌面资源目录与独立启动器；运行完整桌宠请使用源码检出目录或 PyInstaller onedir 包

便携版的用户可写数据与程序包一同置于 `_internal` 下：

| `_internal` 下的路径 | 用途 |
|----------------------|------|
| `config.json` / `config.example.json` | 用户配置（example 文件是模板） |
| `mea_memory.db` | SQLite 记忆和好感度 |
| `audio_cache/`、`logs/` | 运行时缓存和日志 |
| `sprites/`、`live2d/`、`vits_models/`、`vits_core/`、`dic/` | 随包资源 |

打包版支持以下语音引擎：

- **VITS**：在应用进程内运行，应用内含 torch 与 `vits_core`，模型存在时不需要外部 Python
- **MiMo**：云端 TTS，需要 API Key
- **GPT-SoVITS**：仍需独立 GPT-SoVITS 运行环境中的解释器（Windows 为 `python.exe`，Linux 为 `bin/python`），不可指向打包版自身的可执行文件

发布包不得包含含 API Key 的开发者 `config.json`，打包时仅以 `config.example.json` 作为模板；`dist/` 与 `build/` 不应提交

## 回复后端

### 直连模型 API

直连模式下，角色提示词、近期上下文、SQLite 记忆与输出约束均由 MeaPet PC 管理，该模式也是唯一直接连接 LLM HTTP API 的模式

向导需填写三项：API 基础 URL、模型名称（可通过「获取模型」自动发现）与 API Key；保存后的 `provider` 恒为 `custom`，传输方式由 `protocol` 与 `api_base` 决定，Ollama 本地 URL 自动选择 `ollama_chat`，其他地址默认使用 OpenAI 兼容的 Chat 协议；URL 仅影响从哪个环境变量读取 Key，以及 TTS、视觉与 MiMo/Ollama 的联动

| API 基础 URL 示例 | 保存的 provider | 自动选择的协议 | 环境变量 |
|-------------------|-----------------|----------------|----------|
| `https://api.deepseek.com/v1` | `custom` | `openai_chat` | `DEEPSEEK_API_KEY`（也支持 `MEAPET_API_KEY`） |
| `https://api.xiaomimimo.com/v1` | `custom` | `openai_chat` | `MIMO_API_KEY` |
| `http://localhost:11434` | `custom` | `ollama_chat` | 无（Key 可选） |
| 其他 OpenAI 兼容端点 | `custom` | `openai_chat` | `MEAPET_API_KEY` / `OPENAI_API_KEY` |

### Agent

Agent 模式下 MeaPet PC 作为纯桌面前端：

- MeaPet PC 调用 Agent 生成回复，并提供情绪、动作、TTS 语言与角色状态等上下文
- Agent 使用自身的模型、记忆与内部工具，MeaPet PC 不要求 Agent 额外实现「查询记忆」能力
- 内部工具名称与原始参数不会显示在角色气泡中，开始、完成、失败等安全状态进入时间线，诊断详情只写入日志
- Agent 模式只使用 WebSocket，Hermes 连接 `hermes serve` 暴露的原生 TUI Gateway，OpenClaw 连接 Gateway v4，自定义后端实现 Agent Link v1；HTTP/SSE 模型端点仅属于直连模式
- 连接跨轮次复用，支持双向流式传输、取消、ping/pong 与各协议自身的断线恢复；OpenClaw 使用相同的幂等键重试，Hermes 恢复已保存的会话并核对历史，不盲目重新提交可能已执行过工具调用的轮次
- Agent Link 使用同一个出站连接完成聊天与前端工具调用，握手后 MeaPet PC 发布带类型的工具 schema，第三方连接器可将其注册进自身的 Agent 循环并主动调用 `meapet_say`
- Agent 回复必须遵循 MeaPet PC 的分段输出格式，格式错误会进入明确的格式修复状态，任何 Agent 路径都不会静默回退到 HTTP 模型端点

本地 `session_id` 用于标识 MeaPet PC 的时间线范围；OpenClaw 还会持久化其 Gateway `session_key`，Hermes 持久化服务器返回的 `remote_session_id` 并在重启或重连后使用 `session.resume`；Agent 模式下的「清除记忆」会明确启动一个新的上游 Agent 会话，旧时间线仍可读取

自定义后端的完整契约见 [`docs/agent-link-v1.md`](docs/agent-link-v1.md)；仅提供普通 WebSocket 端点并不足够，后端必须实现其中定义的信封格式、握手、工具快照、请求关联、幂等、取消、离线与重连语义

## 回复、气泡与 TTS 时序

模型或 Agent 返回的每个回复分段均包含：

- `display_text`：气泡中显示的文本
- `voice_text`：发送给 TTS 的文本
- `voice_language`：TTS 语言
- `mood`：角色情绪，不支持的值会归一化为 `neutral`
- `tts_style`：传给支持该字段的 TTS 引擎的语气描述

渲染规则：

1. 未启用 TTS 时，收到第一个文本增量即显示气泡，随后逐步增长，分段完成时定稿
2. 已启用 TTS 时，先收集完整分段并生成音频，音频就绪后同时显示气泡并开始播放
3. 气泡持续时间为 `max(配置的最短时长, 音频时长 + 500ms)`
4. TTS 无法启动、语言不受支持或音频生成失败时，立即回退为纯文本气泡，不会阻塞
5. 多个分段不合并，依次播放；点击气泡或打开「对话时间线...」可查看该轮的完整内容

直连与 Agent 模式共用同一套呈现层，切换后端不会改变气泡或 TTS 时序

## 多语言语音

### 能力口径：哪一格真的听得懂

2026-10-13 进行过一次人耳逐档现听，口径确定如下，**仅 VITS 的 zh 正常，其余组合只保证有声输出**；下表第一行以外的任意「引擎 × 语言」组合，都只保证能够产出并播放一段音频，不保证念出的内容正确、完整或可懂

| 引擎 × 语言 | 口径 |
|------|------|
| VITS × zh | **正常**（人耳确认可用） |
| VITS × ja / en | 只保证出声；ja 未确认（「很像日语」不等于可懂），en 实测有崩坏 |
| GPT-SoVITS × zh / ja | 只保证出声；zh 实测不可读（半句、复读），ja 没有判据——验收的人不懂日语，只到「出声」为止 |
| GPT-SoVITS × en | 连出声都不保证：当前实测无音频，缺 NLTK `averaged_perceptron_tagger_eng` |
| MiMo 云端 TTS | 本轮未做内容验收，此处不作保证 |

该口径不改变上文任何配置项的用法，也不与体检冲突；`python -m meapet --doctor` 与语音页的绿灯判定的是
**前置条件是否齐全**（解释器、依赖、权重、参考音频），不是**念得是否正确**；内容与时长两项，机器判据
（本仓库附带中英文 ASR）只能识别「塌陷」与「复读」，无法判断「念的是否为这句话」；最终裁决权在耳朵，
目前只有第一行那一格获得过人耳给出的正证

GPT-SoVITS 可通过 `tts.reference_audios` 为每种语言配置固定参考音频，每一项都必须指定语言，路径可以是相对项目的，也可以是绝对路径，参考文本可以留空：

```json
{
  "tts": {
    "engine": "gpt_sovits",
    "enabled": true,
    "reference_audios": {
      "ja": {"path": "./voice_cache/mea-ja.wav", "text": ""},
      "zh": {"path": "./voice_cache/mea-zh.wav", "text": ""},
      "en": {"path": "./voice_cache/mea-en.wav", "text": ""}
    }
  }
}
```

旧版 `gsv_ref_wav` 与 `gsv_ref_lang` 字段仅被读取，并迁移为一条参考音频配置；与 WAV 同名的 `.txt` 文件会作为参考文本

项目根一般无需填写，程序从 `tts.python_exe` 所在目录逐级向上查找 `GPT_SoVITS/TTS_infer_pack/` 标记；仅有一种情况需要显式指定，即解释器安装在源码树**之外**（典型为 conda env，例如 `/home/you/miniconda3/envs/GPTSoVits/bin/python`），向上查找永远不会命中该标记，此时将 `tts.gsv_root` 指向含 `GPT_SoVITS/` 的那一层绝对路径：

```json
{
  "tts": {
    "engine": "gpt_sovits",
    "python_exe": "/home/you/miniconda3/envs/GPTSoVits/bin/python",
    "gsv_root": "/home/you/GPT-SoVITS-v2pro"
  }
}
```

该项在向导中没有入口，只能写入 `config.json`；填写后若该目录下不存在 `GPT_SoVITS/TTS_infer_pack/`，该配置会被忽略并回落到自动上溯；路径不做 `~` 展开，请写完整绝对路径

语音翻译使用 MeaPet PC 内置的非 LLM 机器翻译服务池，单个分段失败时轮换服务，总尝试次数最多 3 次；启用「优先使用模型语音翻译」后，模型返回的 `voice_language` 与 `voice_text` 会与配置的目标语言核对，不一致时翻译到目标语言；单独的「不支持时翻译」开关控制输出语言不受支持时的回退策略；翻译最终失败时跳过该语音分段，但保留文本气泡

## Linux 手动配置本地语音

Linux 没有官方 GPT-SoVITS 整合包（上游为 Linux 提供的路径是 conda + `requirements.txt`，全程不创建 `runtime/` 目录），向导在 Linux 上也没有「自动创建环境」按钮；两个本地引擎均可使用，环境与权重需要自行配置

程序查找 GPT-SoVITS 解释器的顺序共三级：**配置项 → 环境变量 `MEA_PET_GSV_PYTHON` → 候选表自动检测**；候选表覆盖 `CONDA_PREFIX`/`VIRTUAL_ENV`、家目录下的 `GPT-SoVITS*`（含解压后多一层日期目录的情况）、`~/miniconda3` 与 `~/anaconda3` 中的 `envs/GPTSoVits`、`envs/gpt-sovits`；源码运行时最后回落到运行桌宠的解释器；三级均未命中才判定为未配置

### GPT-SoVITS

以 v2Pro 源码树加一个自建 CPU 环境为例（`runtime/` 只是目录名，程序按标记识别根目录，目录名不影响识别）：

```bash
# 1) 源码树：整合包解压后的目录，或 git clone https://github.com/RVC-Boss/GPT-SoVITS
#    下面假定落在 ~/GPT-SoVITS-v2pro/GPT-SoVITS-v2pro-20250604
# 2) 建环境并装依赖（CPU 版 torch 就够；用 conda 的人把 venv 换成 conda env 即可）
python3.10 -m venv ~/GPT-SoVITS-v2pro/GPT-SoVITS-v2pro-20250604/runtime
PY=~/GPT-SoVITS-v2pro/GPT-SoVITS-v2pro-20250604/runtime/bin/python
$PY -m pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu
$PY -m pip install -r ~/GPT-SoVITS-v2pro/GPT-SoVITS-v2pro-20250604/requirements.txt
$PY -m pip install matplotlib   # 上游 requirements.txt 缺这一个（AR/modules/lr_schedulers.py 顶层 import）
```

`onnxruntime-gpu` 会连带拉取数 GB 的 nvidia-* 轮子，纯 CPU 机器可先将该行改为 `onnxruntime`；funasr、gradio、tensorboard、modelscope 这几个包推理时用不到，跳过安装可以加快速度；上游另一份 `extra-req.txt` 中只有 `faster-whisper`，该包用于 ASR（从音频自动提取参考），朗读不需要

将环境路径配置给程序，任选一种：

```json
{
  "tts": {
    "engine": "gpt_sovits",
    "enabled": true,
    "python_exe": "/home/you/GPT-SoVITS-v2pro/GPT-SoVITS-v2pro-20250604/runtime/bin/python"
  }
}
```

- 向导中该格填写**文件夹**或**解释器**均可，填写 `.../GPT-SoVITS-v2pro-20250604` 时程序会在其中查找 `runtime/bin/python`，直接填写解释器路径同样接受
- 环境建在源码树**之外**（conda env 情况）时，仅凭解释器无法反推根目录，需要额外写入 `tts.gsv_root`，方法见上文「多语言语音」
- 权重在仓库中以 Git LFS pointer 形式存放，程序不会自动拉取；`models/GPT_weights/*.ckpt` 与 `models/SoVITS_weights/*.pth` 需要执行 `git lfs pull`，或手动放置真身，或通过 `tts.gpt_weights_dir` / `tts.sovits_weights_dir` 指向其他位置
- 参考音频目录为 `tts.ref_dir`；仓库中的 `GPT-Sovits/` 存放的是 wav+txt 样本，**不是** GPT-SoVITS 源码树，仅名称相同

### VITS

VITS 只需要一个装有 PyTorch 的解释器，CPU 版即可（本机实测 Python 3.10 + `torch 2.5.1+cpu` 端到端出声）

```bash
python3.10 -m venv ~/vits_env
~/vits_env/bin/pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu
~/vits_env/bin/pip install -r vits_requirements.txt   # 已含 torch，重复装不会换轮子
```

权重同样不会自动下载；`vits_models/G_latest.pth` 在仓库中是 LFS pointer，需执行 `git lfs pull` 或手动放置真身，`vits_models/finetune_speaker.json` 是普通文件，随包提供

```json
{
  "tts": {
    "engine": "vits",
    "enabled": true,
    "vits_python": "/home/you/vits_env/bin/python",
    "vits_model": "/home/you/vits_weights/G_latest.pth",
    "vits_config": "/home/you/work/met-pet/vits_models/finetune_speaker.json",
    "vits_speaker": "Mea"
  }
}
```

- `vits_python` 留空时，源码运行会用运行桌宠的解释器启动子进程，该路径要求桌宠自身环境也安装了 torch；显式指定 `vits_python` 最为省事
- `vits_model` / `vits_config` 留空时使用随包路径 `vits_models/`；填写后以配置为准，不做 `~` 展开，也不相对项目根重写，需写完整绝对路径；随包那一格在仓库中是 LFS pointer，`git lfs pull` 之前它并非模型
- `vits_speaker` 必须出现在 `vits_config` 的说话人表中，默认 `Mea`

### 配完怎么确认

- 无头取证执行 `python -m meapet --doctor`，查看 `tts.gpt_sovits` 与 `tts.vits` 两行的「前置=齐/不齐」，事实串会指明缺少哪一格（解释器、依赖、权重是否仍为 pointer）；如需一并测量真实合成延迟，可加 `--speech-latency`，该选项会启动推理子进程并落 wav，不播放
- GUI 中通过右键菜单 ▸ 设置与数据 ▸ 开发者选项 ▸「朗读测试（GPT-SoVITS）」/「朗读测试（VITS）」，两个引擎各一条，失败时会写出判据
- 语音页打开即给出读数，绿灯后注明该路径的**来源**（所选文件夹、填写的解释器、环境变量或自动检测），所填路径若被丢弃也会一并说明

## 屏幕视觉

视觉链路在向导中配置，共三种模式：

| 模式 | 行为 |
|------|------|
| `disabled` | 关闭截图和视觉 |
| `inherit` | 主回复模型支持图片时，在同一多模态请求中附带截图 |
| `relay` | 先由独立视觉模型生成描述，再传给回复后端 |

`inherit` 适用于原生支持图片的直连模型或 Agent；直连模式下 `relay` 可选择 Ollama 或 MiMo 作为视觉模型；Agent 模式应使用 Agent 自身的视觉能力，或关闭视觉，不应在 MeaPet PC 侧再挂接视觉模型中继；TTS 机器翻译不参与视觉链路

隐私规则强制执行，屏幕观察默认关闭，每次截图均需本地确认，授权仅对当前一次截图有效；确认范围默认为全屏，也可限定为区域或特定应用；新链路仅在内存中传递截图，不写入磁盘；使用云端视觉还必须显式开启 `watcher.allow_cloud`

## Companion MCP：Agent 控制 MeaPet PC

对 Hermes 与 OpenClaw，Agent 模式可选择暴露标准 MCP Streamable HTTP 端点：

```text
http(s)://<listen_host>:<port>/mcp
```

仅暴露四个工具：

| 工具 | 能力 |
|------|------|
| `meapet_say` | 将一个或多个完整回复分段加入队列，不会抢占等待中的用户回复 |
| `meapet_express` | 请求前端明确支持的情绪或动作，不做隐式映射 |
| `meapet_get_state` | 读取渲染、TTS 能力、角色状态与好感度摘要，不返回路径、密钥、记忆或完整聊天历史 |
| `meapet_capture_screen` | 请求截取全屏、区域或应用，每次都需要本地确认，结果不写入磁盘 |

安全约束：

- 默认仅监听 `127.0.0.1`，并只允许一个 Agent IP
- 每个请求都必须携带 Bearer Token，可在向导或右键菜单中查看、复制与轮换，轮换后旧 Token 立即失效
- LAN 监听默认要求 HTTPS，可信网络可显式允许纯 HTTP，界面会持续显示风险警告；配置客户端 CA 后，Agent 必须提供由该 CA 签发的客户端证书（mTLS）
- 不会修改 Windows 防火墙，远程访问需要手动放行对应端口
- 服务还会校验来源 IP、Host、Origin、请求大小与速率

自定义 Agent Link 不会启动第二个监听器，它在现有 WebSocket 上投影相同的能力注册表，使聊天、主动消息与工具调用保持在同一个连接中

## QQ 通道（OneBot v11）

MeaPet PC 也可以作为 QQ 机器人运行，它双向实现 OneBot v11，因此 NapCat 与 SnowLuma 正反两个方向均可对接：

- **发起端**：`forward_ws`（主动连接对端 WebSocket 服务端）与 `http_api`（调用对端 HTTP API 发送消息）
- **接收端**：`reverse_ws`（本地监听，等待对端连接）与 `http_post`（接收事件上报）
- **下游端点（hub）**：下游消费者以 OneBot 客户端身份接入，既能接收 QQ 事件，也能发送回复；自带的 `dsh-onebot-relay` dsh 插件即通过它把 QQ 会话接入 dsh agent

`onebot.reply_mode` 决定由谁作答：`pet`（桌宠自身的回复后端）、`hub`（仅下游消费者，例如 dsh）或 `both`；群聊默认需要 @ 机器人，并支持按用户、按群的准入白名单

来自 QQ 的文本不会回显到桌宠气泡，气泡是角色台词，只显示桌宠自身的回复；轮次串行处理，两侧均带超时，单次回复丢失不会阻塞队列

完整契约、配置项、端点表、NapCat/SnowLuma 接线、安全说明与 dsh 插件安装步骤见
[`docs/onebot.md`](docs/onebot.md)；架构（组件图、线程模型、路由、失败模式、扩展点、部署与回滚 runbook）见
[`docs/onebot-architecture.md`](docs/onebot-architecture.md)

## 配置

项目根目录中唯一的用户配置文件是 `config.json`，唯一的模板是 `config.example.json`；不应编辑或提交真实密钥，`config.json` 已在 gitignore 中

最小配置示例：

```json
{
  "llm": {
    "mode": "direct",
    "direct": {
      "provider": "openai",
      "protocol": "openai_chat",
      "api_base": "https://api.openai.com/v1",
      "model": "gpt-4o",
      "api_key": "$MEAPET_API_KEY",
      "temperature": 0.7,
      "max_tokens": 4096
    }
  },
  "vision": {
    "mode": "disabled"
  },
  "tts": {
    "enabled": false
  },
  "ui": {
    "timeline_turns": 5
  }
}
```

完整 schema、Agent、MCP 与自定义 Agent Link 示例见 `config.example.json`、`docs/backend-and-control.md` 与 `docs/agent-link-v1.md`

### 密钥与环境变量

密钥优先级为环境变量高于 `config.json` 明文；配置值也支持 `$ENV_VAR` 与 `${ENV_VAR}` 占位符

| 环境变量 | 用途 |
|----------|------|
| `DEEPSEEK_API_KEY` | DeepSeek 直连 |
| `MIMO_API_KEY` / `XIAOMIMIMO_API_KEY` | MiMo 对话、视觉或 TTS |
| `MEAPET_API_KEY` | 自定义直连的备用变量 |
| `HERMES_DASHBOARD_SESSION_TOKEN` | Hermes `hermes serve` WebSocket Token |
| `OPENCLAW_GATEWAY_TOKEN` / `MEAPET_AGENT_TOKEN` | OpenClaw Gateway Token |
| `AGENT_LINK_TOKEN` / `MEAPET_AGENT_TOKEN` | 自定义 Agent Link Token |
| `MEAPET_CONTROL_TOKEN` | Companion MCP Bearer Token |
| `MEA_PET_GSV_PYTHON` | GPT-SoVITS 环境的解释器（Windows `python.exe` / Linux `bin/python`） |
| `MEAPET_PIP_INDEX_URL` / `PIP_INDEX_URL` | Python 包索引覆盖；默认使用清华 TUNA |
| `MEAPET_TORCH_INDEX_URL` / `TORCH_INDEX_URL` | 可选的 PyTorch wheel 索引覆盖 |
| `MEAPET_HF_ENDPOINT` / `HF_ENDPOINT` | 可选的 Hugging Face 端点覆盖 |
| `MEAPET_TRANSLATORS_REGION` | `translators` 导入地区（`CN` 或 `EN`）；默认为 `CN` |
| `MEAPET_FORCE_PNG` | 设置为非空值时强制使用 PNG 渲染 |
| `MEAPET_DEBUG=1` | 输出额外的协议级诊断信息；默认应保持关闭 |

若真实 Key 曾进入代码仓库或公开日志，应立即前往服务提供商处轮换，仅删除本地文本不足以消除风险

## 本地缓存与隐私

- 默认保留最近 5 轮时间线，可在向导中配置为 0-100
- 时间线按直连 provider / Agent 类型与 Agent 会话隔离，切换后端不会串线
- SQLite 记忆（直连模式）与 Agent 自身记忆边界彼此独立，MeaPet PC 不会复制 Agent 的长期记忆
- 应用新配置、切换会话与轮换 Token 均会使旧异步结果失效，迟到的回复、TTS 与截图不会进入新会话
- 运行时数据位于 `mea_memory.db`、`logs/`、`audio_cache/`、`voice_cache/` 与 `voice_asr/`，这些内容均不应发布；随包分发的互动音频位于包资源 `meapet/assets/interaction_voices/`
- 普通日志默认只记录长度、状态等元数据，按天轮换并保留 7 天，正文只会进入明确的 TRACK/debug 诊断；API Key、认证头、推理内容、内部工具参数与结果、截图内容均不写入普通日志

## 操作

| 操作 | 效果 |
|------|------|
| 按住左键拖动 | 移动桌宠 |
| 双击 | 打开聊天输入框 |
| 拖动头部区域 | 触发摸头互动 |
| 右键 | 打开设置、时间线、状态、渲染、待机和退出菜单 |
| 点击回复气泡 | 在内容仍处于近期缓存时打开该轮完整回复 |
| `Esc` | 关闭输入框或面板 |

关闭主窗口仅隐藏桌宠，退出程序请使用托盘菜单

## 项目结构

```text
mea-pet/
├── pet.py / meapet/__main__.py       入口
├── meapet/
│   ├── agent/                         Hermes / OpenClaw / Agent Link 与呈现状态机
│   ├── direct/                        使用统一流事件的直连协议客户端
│   ├── conversation/                  分段输出协议、会话隔离和时间线
│   ├── control/                       Companion MCP 与安全中间件
│   ├── chat/                          直连模式的角色提示词、历史和记忆协调
│   ├── desktop/                       PyQt5 主窗口、气泡、输入、渲染和桥接
│   ├── memory/                        SQLite 记忆、好感度和时间线持久化
│   ├── tts/                           MiMo / GPT-SoVITS / VITS
│   ├── vision/                        视觉路由与屏幕观察协调
│   ├── watcher/                       截图线程和隐私授权锁
│   └── config/                        配置归一化和密钥解析
├── wizard/                            配置向导
├── config.example.json                唯一配置模板
├── design-system/                     UI 设计约束
└── tests/                             pytest / unittest 回归测试
```

## 开发与验证

```bash
python -m pytest -q
python -m ruff check meapet wizard scripts tests
python -m compileall -q meapet wizard
```

编辑桌宠 UI 前，请先阅读 `design-system/MASTER.md`、`design-system/pages/desktop.md` 与 `meapet/ui_theme.py`；仓库卫生、测试与分发规则见 [`CONTRIBUTING.md`](CONTRIBUTING.md)，后端、线程与隐私契约见 [`docs/backend-and-control.md`](docs/backend-and-control.md)

## 自定义角色与立绘

- 角色提示词：`meapet/chat/engine.py` 中的 `SYSTEM_PROMPT` 及其角色设定引用
- 表情映射：`meapet/desktop/renderer.py` 中的 `EXPRESSION_MAP` 与 `MOOD_TO_EXPRESSION`
- PNG 资源命名：`sprites/mea{outfit_id}{direction}_{expression}.png`
- Live2D 模型目录：`config.json` 中的 `live2d.model_dir`
- Live2D 可视视口：旧版 `live2d.window_mask` 椭圆参数定义了用于裁剪透明画布边缘的矩形外边界，将 `enabled` 设为 `false` 可显示完整模型画布；配置中心支持拖动矩形或输入四边百分比来编辑该边界；还可在模型两脚之间放置单独的 `live2d.placement_anchor` 锚点，使视口或模型缩放变化时同一个完整画布坐标仍固定在屏幕上；保存后两项设置立即应用，同时保持完整模型画布与交互区域不变

## 常见问题

<details>
<summary>保存设置后，回复仍来自旧后端</summary>

保存会取消旧后端并立即创建新后端；若仍看到旧内容，请检查时间线标签页，旧会话时间线以只读方式保留，但迟到的事件不会进入新会话；可在日志中搜索「New config applied」与后端初始化状态
</details>

<details>
<summary>有文本气泡，但没有语音</summary>

请检查是否启用了 TTS、引擎健康检查是否通过、回复中的 `voice_language` 是否受支持，以及该语言是否配置了有效参考音频（GPT-SoVITS）；语言不受支持且未配置翻译时，按设计会跳过语音并保留文本气泡；若有声但念得不对，先看[能力口径](#能力口径哪一格真的听得懂)，仅 VITS × zh 保证内容，其余组合只保证出声
</details>

<details>
<summary>Hermes、OpenClaw、Agent Link 或远程 MCP 无法连接</summary>

Hermes 侧请使用固定的 `HERMES_DASHBOARD_SESSION_TOKEN` 运行 `hermes serve --host 127.0.0.1 --port 9119`，再配置 `ws://127.0.0.1:9119/api/ws`；8642 端口属于单独的 HTTP API Server，并非 Agent WebSocket 端点；当前 Hermes 的公开地址绑定使用短期登录票据，而不是静态回环 Token，故远程 Hermes 应通过 SSH 隧道连接其回环端口

远程 OpenClaw 与 Agent Link 应使用 WSS，远程明文 WS 需要显式选择启用；Agent Link 服务器必须返回匹配的 `control.ready`，并支持 [`docs/agent-link-v1.md`](docs/agent-link-v1.md) 所述的动态工具调用；Companion MCP 的监听 IP 必须是具体的本地接口 IP，允许的 IP 必须与 Agent 主机一致；LAN HTTP 也需要显式选择启用，并确认 Windows 防火墙已放行端口
</details>

<details>
<summary>Live2D 不渲染，或切换 PNG 后尺寸错误</summary>

请确认 `live2d.model_dir` 中包含 `.model3.json` 文件，并检查 `meapet_boot.log` / `meapet_fault.log`；可设置 `MEAPET_FORCE_PNG=1` 单独测试 PNG 路径；运行时切换会重新同步窗口几何信息，若问题依旧，请附日志与显示缩放信息
</details>

## 许可证

项目代码采用 MIT 许可证，Live2D Cubism Core 是 Live2D Inc. 的专有组件，使用时必须遵守其软件许可协议；角色、模型与语音资源的版权归各自作者所有；GPT-SoVITS、VITS 与 Ollama 等依赖遵循各自的许可证
