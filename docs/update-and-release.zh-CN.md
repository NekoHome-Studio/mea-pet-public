# 产物发布与安全更新机制（P0-3）

> 本文档记录版本来源、发布门禁与用户数据保护约定。
> 2026-11-22 维护者确认：历史最高对外发布版本为 **v1.6.3**，**目前没有推荐下载的发行包**。
> 当前源码使用 **1.7.0.dev1**，处于恢复维护与稳定化阶段；这不是正式版或质量验收结论。

---

## 1. Release 流程（tag → 待验收草稿）

### 1.1 自动流水线

`.github/workflows/release.yml` 在推送 `v*` tag 时触发，使用 Windows + Python 3.13：

1. 检出完整历史并水化 LFS。
2. 在安装构建依赖之前，运行 `scripts/check_release_version.py`。它仅用标准库静态读取
   `meapet/__init__.py`，要求 tag 去掉 `v` 后与 `__version__` 完全一致。
   只接受三段数字版本及可选的 `aN` / `bN` / `rcN` 后缀；开发版、畸形标签和版本不一致均停止。
3. 安装 `.[win32,opengl,webengine,voice]`、PyInstaller、`numpy>=2.0` 和 `live2d-py>=1.0.0`。
   voice 扩展与打包验证所需的 sherpa-onnx / pyaudio 保持一致；core 不内置 torch/scipy 重栈。
4. 以 `MEAPET_PROFILE=core` 调用 `scripts/build_windows.ps1`，完成暂存构建与后置验证。
5. 生成 `MeaPet-win64-core-v版本.zip`、`SHA256SUMS.txt` 和提交摘要。
6. 创建 GitHub Release **草稿**；按源码版本自动标记是否预发布，且不自动设为 Latest。
   构建成功不等于产品通过验收，维护者验收后再发布。

`meapet.__version__` 是唯一人工维护的版本号。Python 包元数据已通过
`pyproject.toml` 的动态版本配置读取它；更新检查、诊断输出和协议中的应用版本也复用它。
标签接受校验器检查，产物名称读取校验结果，不能只更换压缩包名称冒充新版本。

### 1.2 发版操作（维护者）

日常源码保持 `1.7.0.devN`。达到候选版条件后，修改唯一版本来源并提交，确认 CI 通过。
以下命令是候选版示例，仅在源码版本已经改为 `1.7.0rc1` 并提交后执行：

```bash
python scripts/check_release_version.py v1.7.0rc1
git tag -a v1.7.0rc1 -m "MeaPet 1.7.0rc1"
git push origin v1.7.0rc1
```

等待工作流生成草稿，核对 zip、校验和与发布说明。候选版通过对应测试后以预发布身份公开，
保留预发布标记，不设为 Latest。正式发布另行将源码改为 `1.7.0`、提交并打 `v1.7.0`，
验证正式产物后再发布并设为 Latest。发布失败后修复代码需使用新的候选/修订版本，
不移动已有公开标签，不覆盖同名已公开产物。

后续版本约定：`1.7.1` 用于兼容修复，`1.8.0` 用于兼容功能增加；
需要用户承担不兼容迁移时才考虑新的主版本。版本阶段顺序为：

```text
1.7.0.dev1 < 1.7.0a1 < 1.7.0b1 < 1.7.0rc1 < 1.7.0rc2 < 1.7.0
```

### 1.3 推荐下载的验收条件

目前以下条件尚未由本轮真实发行演练证明，因此仍无推荐包：

- 干净 Windows 环境能解压、启动、运行向导，core 解包大小不超过 360 MiB。
- 冻结程序诊断显示的版本与标签、发行文件名称一致。
- PNG / Live2D 可用路径、模型直连及 Agent 连接完成相应冒烟测试，失败能给出可见提示。
- ONNX 模型的随包或下载路径明确，实际完成语音合成和播放；当前打包 doctor 使用
  `--skip-tts`，通过该检查不能替代真实发声验收。
- 按 §4 演练覆盖更新，用户配置与记忆数据库保持完好，启动后仍可正常使用。

本地版本校验及回归测试不能替代真实 GitHub Actions 构建、下载与升级演练。

### 1.4 历史版本的处理

- 历史最高发布版 `v1.6.3` 来源于维护者在 2026-11-22 的确认。当前本地 Git 标签中
  能查到的是 `v1.4.1`、`v1.6.0`；未核实 v1.6.3 的发布渠道、源码提交及产物哈希，
  不据此补造标签，也不把“标签中缺失”写成“从未发布”。
- 历史包保留原有版本与来源。多个包若自报同一个版本，以已知日期、来源和 SHA256
  辅助区分；不猜测缺失的对应关系。
- “曾经发布”“发布页 Latest”“维护者推荐”分别记录。旧包标为历史归档并说明已知问题；
  当前没有推荐包。远程 Release 标题、说明与 Latest 状态需要单独整理，本次本地改动未修改它们。
- 开发构建排查问题时，应同时提供 `git rev-parse HEAD` 输出；同一个 dev 版本不能唯一定位提交。

---

## 2. 应用内检查更新（只提示，绝不静默升级）

实现：`meapet/update_check.py`；入口：右键菜单“设置与数据 → 检查更新…”。

### 2.1 行为契约

| 项 | 约定 |
|---|---|
| 通道 | 仅查询 GitHub latest 正式发行版；草稿、预发布标志或 dev/a/b/rc 版本不会被推荐 |
| 版本比较 | 使用 `packaging.version.Version`，保留开发/预发布阶段；无效值报告“判不了” |
| 开发版提示 | 当前运行 dev/预览版且无更新的正式版时，明确阶段及非推荐状态，不把较旧正式版当升级，也不把开发版说成已通过验收 |
| 触发与网络 | 仅手动触发；QThread 后台请求，10 秒超时，OS 证书库，失败降级并记日志 |
| 元数据 | 展示发布说明、下载页、资产名和 SHA256；校验和先读 digest，再读 SHA256SUMS.txt |
| 升级动作 | 不下载安装包、不覆盖文件、不执行升级；网络只读取发行元数据和校验和文本 |

latest 接口只代表平台返回的正式发行记录，并不证明历史包已通过当前验收。
远程历史元数据整理完成前，仍以 §1.3 的推荐状态为准。

### 2.2 用户侧更新姿势

目前没有推荐发行包。未来正式版通过验收后，用户可下载 zip、核对 SHA256，并按 §4
覆盖更新（跳过受保护路径）。未来自动更新器必须继续消费 §3 的数据保护契约。

---

## 3. 数据保护白名单契约（`meapet/update_policy.py`）

便携契约（`tests/test_frozen_paths.py` 锁定，**不改**）：冻结态数据根是
`sys._MEIPASS`（`dist/MeaPet/_internal`），用户数据随发行文件夹走。
因此任何「覆盖式更新」必须先过白名单闸门。

### 3.1 受保护路径（唯一真值表 `UPDATE_PROTECTED`）

| 条目 | 含义 |
|---|---|
| `config.json` | 用户配置（数据根下，精确匹配） |
| `mea_memory.db*` | 记忆库主文件与 `-wal`/`-shm`/`-journal` 等边车（前缀匹配） |
| `logs/` | 全部日志 |
| `voice_cache/` | 语音缓存 |
| `voice_asr/` | ASR 模型缓存 |
| `addons/` | 扩展包 |
| `audio_cache/` | TTS 音频缓存 |

判定口径：相对数据根的路径；反斜杠归一为正斜杠；大小写不敏感（Windows）；
容忍 `_internal/` 前缀（更新器从 `dist/MeaPet` 根枚举时剥掉再判）。
**只认数据根这一层**：程序资产里的同名文件（如 `meapet/assets/config.json`、
`config.example.json`）不受保护，更新可正常覆盖。

### 3.2 API

- `is_protected_relpath(rel) -> bool`：单条判定。
- `assert_update_safe(relpaths) -> None`：未来更新器**落盘前必须整表调用**的
  闸门。任何受保护路径、绝对路径、`..` 逃逸、空路径出现即抛
  `UpdateProtectedError`（fail-closed：口径不明同样拒绝），一次列全违规项。

测试钉子：`tests/test_update_policy.py`（含验收判据②：覆盖清单含
`config.json` / `mea_memory.db` 时必被拒）。改白名单必须先有意识地改
测试与本文档。

### 3.3 迁移预留（长远）

路线图要求后续把 `userdata/` 与 `addons/` 抽离 `_internal`、放到
`MeaPet.exe` 同级目录。届时契约语义不变，只需把判定根扩成两处（数据根 +
exe 同级目录），并参照 `meapet/paths.py:migrate_legacy_home_data()` 的先例
做「只补缺、不覆盖」的一次性迁移。在那之前，白名单就是更新器的硬边界。

---

## 4. 验收演练：覆盖更新后用户数据必须完好

> 验收判据②：覆盖更新演练后现有 `config.json` 与 `mea_memory.db` 100% 完好。
> 以下是人工演练清单（需要真实两版包；本文档落地时未执行，判不了实测结果）。

1. **准备旧包**：解压一份 `MeaPet-win64-core-vOLD.zip` 到 `演练/MeaPet`，
   启动一次并改几项设置、聊几轮天，让它生成 `_internal/config.json` 与
   `_internal/mea_memory.db`（含 `-wal`/`-shm`），正常退出。
2. **录指纹**：
   ```powershell
   Get-FileHash 演练\MeaPet\_internal\config.json, 演练\MeaPet\_internal\mea_memory.db -Algorithm SHA256
   ```
3. **干跑覆盖清单**：把「新包相对旧包要覆盖的文件清单」整表过闸门：
   ```python
   from meapet.update_policy import assert_update_safe
   assert_update_safe(覆盖清单)  # 含 config.json / mea_memory.db* 必抛 UpdateProtectedError
   ```
   故意把 `config.json` 塞进清单，确认**必被拒**（这个负例必须红得出来）。
4. **执行覆盖**：解压新 zip 到临时目录，只把**不在白名单内**的文件复制进
   旧包（未来更新器自动做这一步；当前手动用 robocopy 排除或脚本过滤）。
5. **复核指纹**：重跑第 2 步，两个哈希必须与覆盖前**逐字节一致**；
   `mea_memory.db-wal`/`-shm` 若存在同样不得被触碰。
6. **完整性与功能**：
   ```powershell
   python -c "import sqlite3; c=sqlite3.connect(r'演练\MeaPet\_internal\mea_memory.db'); print(c.execute('PRAGMA integrity_check').fetchone())"
   ```
   期望 `('ok',)`；再启动新包，确认设置与记忆都在。
7. **留档**：把前后哈希、integrity_check 输出与结论记入发版记录。

---

## 5. 本机制不能证明什么（诚实清单）

- release.yml 未真跑 CI（静态审查级）；首个真实 tag 前，判不了「自动产
  Release」是否成立。
- 检查更新的 HTTP 全在 mock 下测过；真实 GitHub API 的可达性、限流
  （未认证 60 次/小时/IP）与真实资产形状未实测。
- 覆盖演练（§4）是人工清单，本文档落地时未执行；白名单测试只证契约层
  「必被拒」，不证真实更新器行为（更新器尚未实现）。
- 冻结态（PyInstaller）下 QThread/httpx/OS 证书库的行为未实测，属构建机
  冒烟范围（P0-1 的 `--doctor` 闸门）。
