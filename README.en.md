# MeaPet PC - Desktop Companion

[简体中文](README.md) | **English**

MeaPet PC renders a transparent, borderless window on the desktop that shows a Live2D model or a set of PNG diff sprites; double-clicking the window opens the chat input, replies appear as bubbles one segment at a time, audio plays in sync with the bubble when TTS is enabled, and affection along with conversation memory is stored in a local SQLite database.

This program is MeaPet PC, written in PyQt5, for Windows and Linux.

MeaPet PC does not generate intelligence of its own, and replies come from one of two sources with only one active at a time and no automatic fallback: a direct model API, which supports Ollama Chat, OpenAI Chat/Responses, and Anthropic Messages over HTTP streaming, or a plain frontend attached to an Agent that produces the reply.

For character display and basic conversation, running `启动桌宠.bat` as described in Quick Start is enough, while the Agent, Companion MCP, and QQ Channel sections address deployments that use this frontend as a shell around an existing backend.

Responsibilities stay separated: character presentation, chat bubbles, TTS, screenshot authorization, and local state belong to MeaPet PC, while an attached Agent owns the model, long-term memory, and internal tools, and MeaPet PC does not reach into them.

## Development and release status

As of November 22, 2026, the maintainer confirms **v1.6.3** as the highest historical release.
**No release package is currently recommended for download.** The source tree is in the
**1.7.0 development cycle**; `meapet.__version__` is the version authority. Stabilization and
release acceptance are still in progress. See the [release policy](docs/update-and-release.zh-CN.md) (Chinese).

> **Rust rewrite update (2026-12-26)**: The Rust architecture rewrite of MeaPet PC is underway in a separate repository at [suan-11/mea-pet-rs](https://github.com/suan-11/mea-pet-rs), and the PyQt5 implementation in this repository has entered low-frequency maintenance and feature freeze. The rewrite is still in early development; users who want to try or run existing features should continue using this repository for now. Formal migration instructions will be added here once a usable release of the Rust rewrite is available.

## Naming

**MeaPet** (written `mea-pet` as a repository name) is the product name shared by two platform implementations, and neither one owns it exclusively:

| Name | What it is | Where the code lives |
|------|-----------|----------------------|
| **MeaPet PC** | The PyQt5 desktop companion for Windows / Linux, **what this document describes** | this repository |
| **MeaPet PC (Rust rewrite)** | Rust architecture rewrite in early development | [mea-pet-rs](https://github.com/suan-11/mea-pet-rs) |
| **MeaPet Android** | The mobile client for Android | [mea-pet-mobile](https://github.com/llz121517/mea-pet-mobile) |
| **MeaPet Android Next** | A separate branch maintained independently on Android | [MeaPet-Mobile-Next](https://github.com/MURDERDRONESN-520/MeaPet-Mobile-Next) |

Wherever this document refers to the desktop program, it says **MeaPet PC** and does not use `MeaPet` or `MeaPet Android`.

The following names are historical artifacts and are not meant to be read back as product boundaries: the code package `meapet`, the PyPI distribution name `mea-pet`, the executables `MeaPet.exe` and `MeaPet.spec`, the environment variable prefixes `MEAPET_` / `MEA_PET_`, the log file `meapet_boot.log`, and the MCP tool `meapet_say`. Each belongs to the single MeaPet PC implementation, and renaming any of them would break installation, builds, or protocol contracts, so they stay as they are.

**Official QQ Group**: 1128485088 (in the join request, state your purpose and the OS you use)

## Current Capabilities

| Capability | Description |
|------------|-------------|
| Reply backends | Direct model API or Agent, one active at a time, no automatic fallback |
| Direct protocol | Ollama Chat, OpenAI Chat/Responses, Anthropic Messages over HTTP streaming |
| Agent | Hermes TUI Gateway, OpenClaw Gateway v4, or custom Agent Link v1 over WebSocket |
| Display | Streaming text bubble without TTS; waits for audio, then shows the bubble and plays in sync with TTS |
| Multi-segment replies | Each segment carries its own bubble text, mood, voice text, language, and TTS style |
| Speech | MiMo cloud TTS, local GPT-SoVITS, local VITS; GPT-SoVITS supports per-language reference audio. Content guarantee (see [Multi-language Speech](#multi-language-speech)): **only VITS × zh is confirmed intelligible by human listening, and every other combination only guarantees that audio comes out** |
| Vision | Disabled, inherit the main model, or relay through an independent vision model |
| Reverse control | Shared frontend tools over Companion MCP or the same Agent Link connection |
| QQ channel | OneBot v11 in both directions: initiator (forward WebSocket / HTTP API) or receiver (reverse WebSocket / event POST), working with NapCat and SnowLuma, plus a hub endpoint for downstream consumers such as the bundled `dsh-onebot-relay` plugin |
| Local data | SQLite memory, affection, and a conversation timeline isolated per backend and per session |
| Rendering | Live2D dynamic model and PNG diff sprites, switchable at runtime |

## Quick Start

The companion requires Python 3.10 or later and the project defaults to 3.12; local VITS is recommended on Python 3.10-3.12 because of dependency compatibility.

On Windows, `启动桌宠.bat` selects a **3.11+** interpreter when it creates a new environment. That requirement comes from Live2D, whose upstream package has required 3.11+ since 0.8, and an environment built with 3.10 only ever gets PNG rendering.

### Windows

Double-click `启动桌宠.bat`. The script reuses an existing `.venv`, creates one and installs the core dependencies when it is absent, and opens the configuration wizard on first run.

Or run it manually:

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

`live2d-py` is optional and falls back to PNG when unavailable. The product only supports the **1.0.0-and-later** API surface:

```bash
pip install "live2d-py>=1.0.0"
```

That package requires **Python 3.11+**, since upstream has shipped only `cp311-abi3` and later artifacts from 0.8 onward. Linux manylinux wheels reached PyPI at v0.8.0.9 (2026-09-24), while the 0.7.x line carried Windows and macOS artifacts only, so a 0.7-era Linux wheel falls back to PNG silently; that is expected behavior, not a defect. Upstream repository and prebuilt packages:
[EasyLive2D/live2d-py](https://github.com/EasyLive2D/live2d-py).

#### Arch-based systems: PyQt5's Qt5 is redirected to the system Qt5

The PyQt5 wheel installed by pip ships its own Qt5 family, and the Linux bundle and test environment this project is developed against (Arch-based) repoints it at the **system Qt5**:

```text
site-packages/PyQt5/Qt5/lib     -> /usr/lib
site-packages/PyQt5/Qt5/plugins -> /usr/lib/qt/plugins
```

The wheel's original files are kept in place, and the whole family remains under the sibling `lib.bak/` and `plugins.bak/` directories.

The stated motive is conflict resolution, and the mechanism has not been independently verified here. No script in this repository performs the redirect, so a clean `pip install -r linux_requirements.txt` environment contains neither link, and the diagnostic below does not apply to it.

The cost falls on the system side: every Qt5 module family the application actually imports has to be installed, and a missing family breaks that path. Speech playback is the only path affected today, because without `qt5-multimedia` the import `from PyQt5.QtMultimedia import QMediaPlayer` always raises `ImportError: libQt5Multimedia.so.5: cannot open shared object file` and playback falls back to `aplay`; that fallback accepts no volume argument, so the two volume sliders in Settings stay empty (**audio still plays, only the volume setting has no effect**).

No guessing is needed, since the diagnostic view reports the state directly:

```bash
python -m meapet --doctor --skip-tts | grep audio_playback
```

`绑定=在场 底层=可加载` (binding present, backend loads) means the Qt path works and the volume setting applies, while `底层=加载失败：<reason>` (backend fails to load) names the reason to install for, and on Arch that package is `qt5-multimedia`. Keeping the wheel's own Qt5 family without the redirect also works, since both paths produce audio, and the only difference is who owns the volume setting and whether that library family upgrades with pip or with the system.

**Mixing two Qt5 families in one process aborts (measured 2026-10-16).** Applying only half of the two links above, or pointing `QT_PLUGIN_PATH` at the system `/usr/lib/qt/plugins` while `libQt5Core` still loads from the wheel family, makes Qt look for platform plugins in the system family.

Those plugins require `Qt_5_PRIVATE_API` symbols that only `/usr/lib/libQt5Gui.so.5` exports, and the bundled family exports none of them, so the plugin `dlopen` fails and Qt calls `qFatal + abort()`.

The terminal prints `qt.qpa.plugin: Could not load the Qt platform plugin "xcb"/"wayland" ... even though it was found.` followed by `已中止（核心已转储）` (aborted, core dumped), and Python's `try/except` cannot catch it.

A guard (`meapet/desktop/qpa_guard.py`) explains the situation **before** `QApplication` is constructed and repoints **this process's** `QT_QPA_PLATFORM_PLUGIN_PATH` at the `platforms` directory belonging to the family that actually loaded, while leaving `QT_PLUGIN_PATH` untouched because the fcitx5/ibus input-method plugins live there and removing it would prevent typing Chinese in any text field. Setting `MEA_PET_QPA_NO_REPAIR=1` keeps the explanation without the repair, and the abort then happens exactly as before.

Two permanent exits exist, and either one is sufficient: start with the project's own `.venv/bin/python`, which is the full redirect above and therefore the same family as the system, or run `env -u QT_PLUGIN_PATH python pet.py`.

The configuration wizard can be reopened at any time from the pet's right-click menu ("Open Settings..."). After saving, the new backend takes effect immediately and in-flight generations from the old backend are cancelled.

Chinese troubleshooting steps: [`docs/troubleshooting.zh-CN.md`](docs/troubleshooting.zh-CN.md).

### Windows binary (PyInstaller onedir)

Build from a virtual environment that has the application dependencies and PyInstaller; a bundle that ships local VITS also needs `numpy<2` and `setuptools==69.5.1`:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build_windows.ps1
```

Output: `dist/MeaPet/MeaPet.exe` and `dist/MeaPet/_internal/`.

### Linux binary (same spec)

Wayland click-through depends on `liblayer_shell_shim.so` in the repository root. The file is a bare `.so` read directly through ctypes, so PyInstaller's dependency analysis cannot see it, and it has to be built before packaging:

```bash
bash build_layer_shell.sh
pyinstaller MeaPet.spec
```

Without that artifact the Linux build stops and points at the first command above. Skipping it is not advisable, because a bundle built without it has no click-through mode, and that damage only becomes visible on real hardware.

The MeaPet PC wheel (PyPI distribution name `mea-pet`) is a Python package component used for development and dependency distribution; it contains neither the complete desktop asset tree nor a standalone launcher. Running the full companion requires the source checkout or the PyInstaller onedir bundle.

The portable layout keeps user-writable data under `_internal` next to the bundle:

| Path under `_internal` | Role |
|------------------------|------|
| `config.json` / `config.example.json` | User config (the example file is the template) |
| `mea_memory.db` | SQLite memory and affection |
| `audio_cache/`, `logs/` | Runtime cache and logs |
| `sprites/`, `live2d/`, `vits_models/`, `vits_core/`, `dic/` | Bundled assets |

The packaged build supports the following speech engines:

- **VITS**: runs in-process, with torch and `vits_core` inside the application, so no external Python is needed while the models are present
- **MiMo**: cloud TTS, requires an API key
- **GPT-SoVITS**: still requires an interpreter from a separate GPT-SoVITS runtime (Windows `python.exe`, Linux `bin/python`), and it must not point at the bundle's own executable

A release must not contain a developer `config.json` with API keys, and `config.example.json` is the only template to package; `dist/` and `build/` should not be committed.

## Reply Backends

### Direct Model API

In direct mode, MeaPet PC manages the character prompt, recent context, SQLite memory, and output constraints, and this is the only mode that connects to an LLM HTTP API directly.

The wizard asks for three items: the API base URL, the model name (auto-discoverable through "Fetch Models"), and the API key. The saved `provider` is always `custom`, the transport follows `protocol` and `api_base` (Ollama local URLs select `ollama_chat` automatically while other addresses default to the OpenAI-compatible chat protocol), and the URL decides only which environment variable is probed for the key and how TTS and vision link to MiMo or Ollama.

| API Base URL Example | Saved provider | Auto protocol | Environment Variable |
|----------------------|----------------|---------------|---------------------|
| `https://api.deepseek.com/v1` | `custom` | `openai_chat` | `DEEPSEEK_API_KEY` (also `MEAPET_API_KEY`) |
| `https://api.xiaomimimo.com/v1` | `custom` | `openai_chat` | `MIMO_API_KEY` |
| `http://localhost:11434` | `custom` | `ollama_chat` | (none, key optional) |
| Other OpenAI-compatible endpoint | `custom` | `openai_chat` | `MEAPET_API_KEY` / `OPENAI_API_KEY` |

### Agent

In Agent mode, MeaPet PC acts as a pure desktop frontend:

- MeaPet PC calls the Agent for replies and passes mood, action, TTS language, and character state as context
- The Agent uses its own model, memory, and internal tools, and MeaPet PC does not require it to implement a separate "memory query" capability
- Internal tool names and raw parameters never appear in character bubbles; safe status such as start, complete, and failure enters the timeline, while diagnostic detail goes to logs only
- Agent mode uses WebSocket only: Hermes connects to the native TUI Gateway exposed by `hermes serve`, OpenClaw connects to Gateway v4, and a custom backend implements Agent Link v1, while HTTP/SSE model endpoints belong to direct mode
- Connections are reused across turns and support bidirectional streaming, cancellation, ping/pong, and each protocol's own reconnect recovery; OpenClaw retries with the same idempotency key, and Hermes resumes the stored session and reconciles history instead of blindly resubmitting a turn that may already have executed tool calls
- Agent Link uses one outbound connection for both chat and frontend tool calls; after the handshake MeaPet PC publishes typed tool schemas that a third-party connector can register in its own Agent loop and use to call `meapet_say` proactively
- Agent replies must follow the MeaPet PC segmented output format, malformed output raises an explicit format-repair state, and no Agent path falls back to an HTTP model endpoint silently

The local `session_id` identifies the MeaPet PC timeline scope; OpenClaw additionally persists its Gateway `session_key`, and Hermes persists the server-returned `remote_session_id` and uses `session.resume` after a restart or reconnect. "Clear memory" in Agent mode starts a new upstream Agent session explicitly, and old timelines remain readable.

The complete custom backend contract is in [`docs/agent-link-v1.md`](docs/agent-link-v1.md). A generic WebSocket endpoint is not sufficient, because the backend has to implement the envelope, handshake, tool snapshot, request correlation, idempotency, cancellation, offline, and reconnect semantics defined there.

## Reply, Bubble, and TTS Timing

Each reply segment from the model or the Agent contains:

- `display_text`: text shown in the bubble
- `voice_text`: text sent to TTS
- `voice_language`: TTS language
- `mood`: character emotion, with unsupported values normalized to `neutral`
- `tts_style`: tone description passed to TTS engines that support the field

Rendering rules:

1. With TTS disabled, the bubble appears on the first text delta, grows with subsequent deltas, and is finalized when the segment completes
2. With TTS enabled, the full segment is collected and audio is generated first, and the bubble plus playback start together once the audio is ready
3. Bubble duration is `max(configured minimum duration, audio duration + 500ms)`
4. When TTS cannot start, the language is unsupported, or audio generation fails, the reply falls back to a text-only bubble immediately without blocking
5. Segments are not merged and play in sequence; clicking a bubble or opening "Conversation Timeline..." shows the full turn

Direct and Agent modes share one presentation layer, so switching backends does not change bubble or TTS timing.

## Multi-language Speech

### What is actually intelligible

A human listening pass over every engine × language combination on 2026-10-13 fixed the guarantee below, in which **only VITS × zh is correct and every other combination is guaranteed only to make sound**. Any row below the first promises only that a clip is produced and played, not that its content is correct, complete, or intelligible.

| Engine × language | Guarantee |
|------|------|
| VITS × zh | **Correct** (confirmed by human listening) |
| VITS × ja / en | Sound only; ja is unconfirmed ("sounds like Japanese" is not evidence of intelligibility) and en measurably breaks down |
| GPT-SoVITS × zh / ja | Sound only; zh is unreadable in practice (half sentences, repetition) and ja has no judge at all, since the person listening does not read Japanese and verification stops at "it made sound" |
| GPT-SoVITS × en | Not even sound, because no audio is produced at present, with NLTK `averaged_perceptron_tagger_eng` missing |
| MiMo cloud TTS | No content verification was performed this round, so no guarantee is claimed here |

The guarantee does not change how any configuration key works and does not conflict with the health checks, because `python -m meapet --doctor` and the green light on the speech page report whether the **preconditions are met** (interpreter, dependencies, weights, reference audio) rather than whether the **words came out right**. For content and duration, the machine proxies (this repository ships zh/en ASR) can detect "collapsed" or "repeating" but cannot judge "it read this sentence", so the final verdict belongs to a listener, and only the first row above has received one.

GPT-SoVITS can be configured with fixed reference audio per language in `tts.reference_audios`. Each entry must specify the language, paths can be project-relative or absolute, and the reference text can be left empty:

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

Legacy `gsv_ref_wav` and `gsv_ref_lang` fields are read-only and migrate to a single reference audio entry, and a `.txt` file sharing the WAV's name is used as reference text.

The GPT-SoVITS project root normally needs no configuration, because the application walks up from the directory holding `tts.python_exe` looking for the `GPT_SoVITS/TTS_infer_pack/` marker. Only one case has to state it explicitly: an interpreter installed **outside** the source tree (typically a conda env such as `/home/you/miniconda3/envs/GPTSoVits/bin/python`), where the upward walk never reaches the marker. Point `tts.gsv_root` at the absolute path of the directory containing `GPT_SoVITS/`:

```json
{
  "tts": {
    "engine": "gpt_sovits",
    "python_exe": "/home/you/miniconda3/envs/GPTSoVits/bin/python",
    "gsv_root": "/home/you/GPT-SoVITS-v2pro"
  }
}
```

This key has no wizard entry and can only be set in `config.json`; a directory that lacks `GPT_SoVITS/TTS_infer_pack/` is ignored and the automatic upward walk applies instead. Paths are not `~`-expanded, so write a full absolute path.

Speech translation uses MeaPet PC's built-in non-LLM machine translation service pool, rotating services on single-segment failure with at most 3 attempts in total. When "prefer model voice translation" is enabled, the model's returned `voice_language` and `voice_text` are checked against the configured target language and translated when they differ, while the separate "translate when unsupported" toggle controls the fallback for unsupported output languages. When translation ultimately fails, the voice segment is skipped and the text bubble is preserved.

## Configuring Local Speech on Linux

Linux has no official GPT-SoVITS bundle (the upstream Linux path is conda plus `requirements.txt` and never creates a `runtime/` directory), so the wizard offers no "create the environment for me" button there. Both local engines work, but the environment and the weights are manual.

The application resolves the GPT-SoVITS interpreter in three steps: **the configured value, then the `MEA_PET_GSV_PYTHON` environment variable, then automatic detection from a candidate table**. The candidate table covers `CONDA_PREFIX`/`VIRTUAL_ENV`, `GPT-SoVITS*` directories in the home directory (including an extra dated directory left by an extracted archive), and `envs/GPTSoVits` plus `envs/gpt-sovits` under `~/miniconda3` and `~/anaconda3`, while a source run finally falls back to the interpreter running the companion. Only when all three steps miss is the setup reported as unconfigured.

### GPT-SoVITS

The example below uses a v2Pro source tree with a self-built CPU environment (`runtime/` is only a directory name, since the application identifies the root by marker and the name has no effect):

```bash
# 1) Source tree: the directory left by extracting the bundle, or git clone https://github.com/RVC-Boss/GPT-SoVITS
#    This assumes it landed in ~/GPT-SoVITS-v2pro/GPT-SoVITS-v2pro-20250604
# 2) Create the environment and install dependencies (CPU torch is enough; conda users can swap the venv for a conda env)
python3.10 -m venv ~/GPT-SoVITS-v2pro/GPT-SoVITS-v2pro-20250604/runtime
PY=~/GPT-SoVITS-v2pro/GPT-SoVITS-v2pro-20250604/runtime/bin/python
$PY -m pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu
$PY -m pip install -r ~/GPT-SoVITS-v2pro/GPT-SoVITS-v2pro-20250604/requirements.txt
$PY -m pip install matplotlib   # missing from upstream requirements.txt (top-level import in AR/modules/lr_schedulers.py)
```

`onnxruntime-gpu` pulls several GB of nvidia-* wheels, so a CPU-only machine can change that line to `onnxruntime` first; funasr, gradio, tensorboard, and modelscope are unused at inference time and skipping them speeds up the install. The other upstream file, `extra-req.txt`, contains only `faster-whisper`, which serves ASR (extracting a reference from audio) and is not needed for reading aloud.

Point the application at the environment in either form:

```json
{
  "tts": {
    "engine": "gpt_sovits",
    "enabled": true,
    "python_exe": "/home/you/GPT-SoVITS-v2pro/GPT-SoVITS-v2pro-20250604/runtime/bin/python"
  }
}
```

- The wizard field accepts either a **folder** or an **interpreter**: giving `.../GPT-SoVITS-v2pro-20250604` makes the application look for `runtime/bin/python` inside it, and an interpreter path is accepted as well
- When the environment sits **outside** the source tree (a conda env, typically), the interpreter alone cannot reveal the root and `tts.gsv_root` has to be written as well; see Multi-language Speech above
- Weights are stored as Git LFS pointers in the repository and are not fetched automatically, so `models/GPT_weights/*.ckpt` and `models/SoVITS_weights/*.pth` need `git lfs pull`, a manually placed real file, or a `tts.gpt_weights_dir` / `tts.sovits_weights_dir` override
- The reference audio directory is `tts.ref_dir`; the `GPT-Sovits/` directory in the repository holds wav and txt samples and is **not** a GPT-SoVITS source tree, despite the similar name

### VITS

VITS needs only an interpreter with PyTorch, and the CPU build suffices (measured end to end here on Python 3.10 with `torch 2.5.1+cpu`).

```bash
python3.10 -m venv ~/vits_env
~/vits_env/bin/pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu
~/vits_env/bin/pip install -r vits_requirements.txt   # already includes torch, reinstalling does not swap the wheel
```

Weights are not downloaded automatically either, so `vits_models/G_latest.pth` needs `git lfs pull` or a manually placed real file, while `vits_models/finetune_speaker.json` is an ordinary file shipped with the package.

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

- With `vits_python` empty, a source run starts the subprocess with the interpreter running the companion, which requires torch inside the companion's own environment; specifying `vits_python` is the recommended path
- Empty `vits_model` / `vits_config` fall back to `vits_models/`, while a configured value is used as written, with no `~` expansion and no rewriting relative to the project root, so write an absolute path; the bundled entry is an LFS pointer and is not a model until `git lfs pull` runs
- `vits_speaker` must appear in the speaker table of `vits_config` and defaults to `Mea`

### Verifying the setup

- Headless evidence comes from `python -m meapet --doctor`, whose `tts.gpt_sovits` and `tts.vits` lines report "preconditions complete or incomplete" and name the missing piece among interpreter, dependency, and a weight that is still a pointer; adding `--speech-latency` also measures real synthesis latency, starting an inference subprocess and writing a wav without playing it
- In the GUI, the right-click menu path Settings and Data ▸ Developer Options ▸ "Speech test (GPT-SoVITS)" / "Speech test (VITS)" provides one entry per engine, and a failure writes out the criterion
- The speech page reports the state as soon as it opens, the line after the green light names the **source** of that path (the selected folder, the entered interpreter, the environment variable, or automatic detection), and a configured path that was discarded is reported as well

## Screen Vision

The vision link has three modes, configured in the wizard:

| Mode | Behavior |
|------|----------|
| `disabled` | Screenshots and vision turned off |
| `inherit` | When the main reply model supports images, the screenshot is included in the same multimodal request |
| `relay` | An independent vision model generates a caption first, which is then passed to the reply backend |

`inherit` suits direct models or Agents that support images natively, and in direct mode `relay` can select Ollama or MiMo as the vision model. Agent mode should use the Agent's own vision capability or turn vision off, and it should not route through another vision model on the MeaPet PC side. TTS machine translation does not participate in the vision pipeline.

Privacy rules are enforced: screen observation is off by default, every screenshot requires local confirmation, and an authorization covers that one shot only. The confirmation scope defaults to the full screen and can be limited to a region or a specific application, and the link passes screenshots through memory without writing them to disk. Cloud vision additionally requires the explicit `watcher.allow_cloud` consent.

## Companion MCP: Agent Control over MeaPet PC

For Hermes and OpenClaw, Agent mode can expose a standard MCP Streamable HTTP endpoint:

```text
http(s)://<listen_host>:<port>/mcp
```

Only four tools are exposed:

| Tool | Capability |
|------|-----------|
| `meapet_say` | Queue one or more complete reply segments, without preempting a pending user reply |
| `meapet_express` | Request a mood or action the frontend supports explicitly, with no implicit mapping |
| `meapet_get_state` | Read rendering, TTS capability, character state, and an affection summary, without returning paths, secrets, memory, or full chat history |
| `meapet_capture_screen` | Request a screenshot of the full screen, a region, or an application, with local confirmation for each shot and no result written to disk |

Security constraints:

- Listens on `127.0.0.1` by default and allows a single Agent IP
- Every request must carry a Bearer Token, which the wizard or the right-click menu can display, copy, and rotate, and a rotation invalidates the old token immediately
- LAN listening requires HTTPS by default, plain HTTP can be allowed explicitly on a trusted network while the UI keeps showing a risk warning, and a configured client CA makes a client certificate signed by that CA mandatory (mTLS)
- Windows Firewall is not modified, so remote access requires opening the port manually
- The service also validates source IP, Host, Origin, request size, and rate

Custom Agent Link does not start a second listener, projecting the same capability registry over the existing WebSocket so that chat, proactive messages, and tool calls stay on one connection.

## QQ Channel (OneBot v11)

MeaPet PC can also run as a QQ bot, implementing OneBot v11 in both directions so that NapCat and SnowLuma connect either way round:

- **Initiator**: `forward_ws` (connect out to the peer's WebSocket server) and `http_api` (call the peer's HTTP API to send)
- **Receiver**: `reverse_ws` (listen locally and wait for the peer to connect) and `http_post` (accept event POSTs)
- **Hub**: downstream consumers attach as OneBot clients and can both receive QQ events and send replies, which is how the bundled `dsh-onebot-relay` dsh plugin drives dsh agent sessions from QQ

`onebot.reply_mode` decides who answers: `pet` (the companion's own backend), `hub` (downstream consumers only, for example dsh), or `both`. Group chats require an `@` by default and support per-user and per-group allowlists.

Inbound QQ text is never echoed into the pet bubble, because bubbles carry character speech and show only the companion's own reply; turns are serialized with a timeout on both sides, so a lost reply does not wedge the queue.

Full contract, configuration reference, endpoint table, NapCat/SnowLuma wiring, security notes, and the dsh plugin installation steps: [`docs/onebot.md`](docs/onebot.md). Architecture with the component map, threading model, routing, failure modes, extension points, and the deployment and rollback runbook: [`docs/onebot-architecture.md`](docs/onebot-architecture.md).

## Configuration

The only user configuration file is `config.json` in the project root, and the only template is `config.example.json`. Real secrets should be neither edited into it nor committed, and `config.json` is gitignored.

Minimal example:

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

The full schema plus Agent, MCP, and custom Agent Link examples are in `config.example.json`, `docs/backend-and-control.md`, and `docs/agent-link-v1.md`.

### Secrets and Environment Variables

Secrets resolve in this order: environment variable first, `config.json` plaintext second. Config values also accept `$ENV_VAR` and `${ENV_VAR}` placeholders.

| Environment Variable | Purpose |
|---------------------|---------|
| `DEEPSEEK_API_KEY` | DeepSeek direct connection |
| `MIMO_API_KEY` / `XIAOMIMIMO_API_KEY` | MiMo conversation, vision, or TTS |
| `MEAPET_API_KEY` | Custom direct connection fallback |
| `HERMES_DASHBOARD_SESSION_TOKEN` | Hermes `hermes serve` WebSocket token |
| `OPENCLAW_GATEWAY_TOKEN` / `MEAPET_AGENT_TOKEN` | OpenClaw Gateway token |
| `AGENT_LINK_TOKEN` / `MEAPET_AGENT_TOKEN` | Custom Agent Link token |
| `MEAPET_CONTROL_TOKEN` | Companion MCP Bearer Token |
| `MEA_PET_GSV_PYTHON` | GPT-SoVITS environment interpreter (Windows `python.exe` / Linux `bin/python`) |
| `MEAPET_PIP_INDEX_URL` / `PIP_INDEX_URL` | Python package index override, defaulting to Tsinghua TUNA |
| `MEAPET_TORCH_INDEX_URL` / `TORCH_INDEX_URL` | Optional PyTorch wheel index override |
| `MEAPET_HF_ENDPOINT` / `HF_ENDPOINT` | Optional Hugging Face endpoint override |
| `MEAPET_TRANSLATORS_REGION` | `translators` import region (`CN` or `EN`), defaulting to `CN` |
| `MEAPET_FORCE_PNG` | Force PNG rendering when set to a non-empty value |
| `MEAPET_DEBUG=1` | Additional protocol-level diagnostic output, off by default |

A real key that has reached a repository or a public log should be rotated at the provider immediately, since deleting the local text alone does not remove the exposure.

## Local Cache and Privacy

- The timeline keeps the last 5 turns by default and can be configured from 0 to 100 in the wizard
- Timelines are isolated by direct provider / Agent type and by Agent session, so switching backends does not mix streams
- SQLite memory (direct mode) and Agent-owned memory are separate boundaries, and MeaPet PC does not replicate the Agent's long-term memory
- Applying new configuration, switching sessions, and rotating the token all invalidate old async results, so a late reply, TTS clip, or screenshot does not enter the new session
- Runtime data lives in `mea_memory.db`, `logs/`, `audio_cache/`, `voice_cache/`, and `voice_asr/`, none of which should be distributed; interaction clips shipped with the package live under `meapet/assets/interaction_voices/`
- Normal logs record metadata such as lengths and statuses, rotate daily, and are retained for 7 days, and payload text is limited to explicit TRACK/debug diagnostics. API keys, auth headers, reasoning, internal tool parameters and results, and screenshot content are never written to normal logs

## Controls

| Action | Effect |
|--------|--------|
| Left-click drag | Move the pet |
| Double-click | Open chat input |
| Drag on head area | Trigger headpat reaction |
| Right-click | Open settings, timeline, status, rendering, idle, and exit menu |
| Click a reply bubble | Open that turn's full reply while it is still in the recent cache |
| `Esc` | Close input or panel |

Closing the main window only hides the companion, and exiting goes through the tray menu.

## Project Structure

```text
mea-pet/
├── pet.py / meapet/__main__.py       Entry points
├── meapet/
│   ├── agent/                         Hermes / OpenClaw / Agent Link and presentation state machine
│   ├── direct/                        Direct protocol client with unified stream events
│   ├── conversation/                  Segmented output protocol, session isolation, timeline
│   ├── control/                       Companion MCP and security middleware
│   ├── chat/                          Direct-mode character prompts, history, and memory coordination
│   ├── desktop/                       PyQt5 main window, bubbles, input, rendering, and bridges
│   ├── memory/                        SQLite memory, affection, timeline persistence
│   ├── tts/                           MiMo / GPT-SoVITS / VITS
│   ├── vision/                        Vision routing and screen watcher coordination
│   ├── watcher/                       Screenshot thread and privacy latch
│   └── config/                        Config normalization and secret resolution
├── wizard/                            Configuration wizard
├── config.example.json                Single config template
├── design-system/                     UI design constraints
└── tests/                             pytest / unittest regression tests
```

## Development and Validation

```bash
python -m pytest -q
python -m ruff check meapet wizard scripts tests
python -m compileall -q meapet wizard
```

Before editing the pet UI, read `design-system/MASTER.md`, `design-system/pages/desktop.md`, and `meapet/ui_theme.py`. Repository hygiene, testing, and distribution rules are in [`CONTRIBUTING.md`](CONTRIBUTING.md), and the backend, threading, and privacy contracts are in [`docs/backend-and-control.md`](docs/backend-and-control.md).

## Custom Character and Sprites

- Character prompt: `SYSTEM_PROMPT` in `meapet/chat/engine.py` and the persona references it uses
- Expression mapping: `EXPRESSION_MAP` and `MOOD_TO_EXPRESSION` in `meapet/desktop/renderer.py`
- PNG resource naming: `sprites/mea{outfit_id}{direction}_{expression}.png`
- Live2D model directory: `live2d.model_dir` in `config.json`
- Live2D visual viewport: the legacy `live2d.window_mask` ellipse parameters define the rectangular outer bound used to crop transparent canvas margins, and setting `enabled` to `false` exposes the complete model canvas. The configuration center edits that bound by dragging a rectangle or entering the four edge percentages, and a separate `live2d.placement_anchor` can be placed between the model's feet so that the same full-canvas point stays fixed on screen while the viewport or model scale changes. Saving applies both settings immediately while leaving the complete model canvas and the interaction zones unchanged

## FAQ

<details>
<summary>Replies still come from the old backend after saving</summary>

Saving cancels the old backend and creates the new one immediately. Content from the old backend still showing up means the timeline tab deserves a look, since old session timelines stay readable but late events do not enter the new session, and the logs carry the "New config applied" entry plus the backend initialization status.
</details>

<details>
<summary>Text bubbles appear but there is no voice</summary>

Check whether TTS is enabled, whether the engine health check passes, whether the reply's `voice_language` is supported, and whether that language has valid reference audio for GPT-SoVITS. An unsupported language without configured translation skips the voice and keeps the text bubble by design. Audio that plays but says the wrong thing points at the [content guarantee](#what-is-actually-intelligible), where only VITS × zh promises content and every other combination promises sound only.
</details>

<details>
<summary>Hermes, OpenClaw, Agent Link, or remote MCP cannot connect</summary>

For Hermes, start `hermes serve --host 127.0.0.1 --port 9119` with a fixed `HERMES_DASHBOARD_SESSION_TOKEN` and configure `ws://127.0.0.1:9119/api/ws`; port 8642 belongs to the separate HTTP API Server and is not the Agent WebSocket endpoint. Current Hermes public binds use short-lived login tickets rather than a static loopback token, so a remote Hermes is reached through an SSH tunnel to its loopback port.

Remote OpenClaw and Agent Link should use WSS, with plain remote WS requiring explicit opt-in. An Agent Link server must return a matching `control.ready` and support the dynamic tool calls described in [`docs/agent-link-v1.md`](docs/agent-link-v1.md), the Companion MCP listen IP must be a concrete local interface IP, and the allowed IP must match the Agent host. LAN HTTP also requires explicit opt-in, and the port has to be open in Windows Firewall.
</details>

<details>
<summary>Live2D does not render, or switching to PNG gives a wrong size</summary>

Verify that `live2d.model_dir` contains a `.model3.json` file and check `meapet_boot.log` / `meapet_fault.log`, then set `MEAPET_FORCE_PNG=1` to test the PNG path alone. Runtime switching resyncs window geometry, and an issue that survives that needs the logs plus display scale information.
</details>

## License

Project code is MIT licensed. Live2D Cubism Core is a proprietary component of Live2D Inc. and requires compliance with its own software license agreement, character, model, and voice resource copyrights belong to their respective authors, and dependencies such as GPT-SoVITS, VITS, and Ollama follow their respective licenses.
