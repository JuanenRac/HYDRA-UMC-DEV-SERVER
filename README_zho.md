<!-- =============================================================================
HYDRA-UMC-DEV-SERVER - Reproducible development host
Copyright (C) JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
GPL-3.0-or-later - see LICENSE
============================================================================= -->

<p align="center">
  <img src="images/HYDRA_UMC_BANNER.svg" alt="HYDRA-UMC-DEV-SERVER banner" width="100%">
</p>

# 🖥️ HYDRA-UMC-DEV-SERVER

<p align="center"><a href="README.md">🇺🇸 English</a> | <a href="README_spa.md">🇪🇸 Español</a> | <a href="README_fra.md">🇫🇷 Français</a> | <a href="README_ita.md">🇮🇹 Italiano</a> | <a href="README_deu.md">🇩🇪 Deutsch</a> | 🇨🇳 <b>简体中文</b> | <a href="README_jpn.md">🇯🇵 日本語</a> | <a href="README_por.md">🇵🇹 Português</a></p>

### 🏗️ 面向整个生态系统的可复现开发服务器

<p align="center">
  <img src="https://img.shields.io/badge/License-GPL%203.0--or--later-blue.svg" alt="GPL 3.0 or later">
  <img src="https://img.shields.io/badge/Language-Python%203.11%2B-blue.svg" alt="Language">
  <img src="https://img.shields.io/badge/Core-stdlib%20only-brightgreen.svg" alt="Core">
  <img src="https://img.shields.io/badge/Tests-967%20passing-2ea44f.svg" alt="Tests">
  <img src="https://img.shields.io/badge/Version-0.3.2-0f6cbd.svg" alt="Version">
  <img src="https://img.shields.io/badge/Maturity-functional-0F6CBD.svg" alt="Maturity">
</p>

---

**诚实核查 - 今天真正能运行的部分：** 下面列出的二十三个模块(`config.py`、`inventory.py`、`remote_station.py`、`preflight.py`、`provision.py`、`migration.py`、`workspace.py`、`recipe.py`、`runner.py`、`durable_queue.py`、`ai_provider.py`、`incident_transport.py`、`repair_cycle.py`、`operations.py`、`delivery.py`、`cli.py`, `api.py`, `plugins.py`, `sandbox.py`, `taskflow.py`, `worker.py`, `signing.py`, `trust_store.py`)都是真实代码，而非占位符，并且由真实的测试套件覆盖(967 个测试在 `tests/test_*.py` 中全部通过)。这些真实代码具体做到了什么：验证 JSON 文档、在磁盘上规划迁移、在一个真实隔离工作区内以真实的净化环境运行一个真实的受限子进程、让一个真实的 SQLite 队列/日志在重启后依然持久、并执行了一次真实的 HMAC 签名事件往返 - 所有这些都只是针对本地检出或可注入的测试替身进行的，从未针对该项目真正面向的目标硬件 Raspberry Pi 5/CM5 运行过。`provider suggest` 始终只调用确定性的 `FakeProvider`；接入真实的 AI 提供方仍是一个明确尚未做出的用户决定。`station preflight`/`station plan` 通过可注入的检查器描述远程主机，从未针对真实的远程机器运行过。本仓库中没有任何东西真正部署过主机、执行过部署，而工作循环(`queue work`)只针对启动器和 git 的替身运行过，从未在真实主机上运行 - `deliver evaluate` 自身硬编码的 `overall_maturity: "functional"` 就是代码本身给出的明确说明。具体每一项交付的内容请见 `CHANGELOG.md`。

---

> **安全与安防现状:**本生态系统不是经认证的安全系统。目前尚无硬件 E-STOP 通路,没有由固件强制执行的限位或联锁;运动指令仅在一台 3D 打印机和一台贴片机上驱动过真实机器(未在 CNC 或激光机上),这里的任何停止都不是安全功能;固件映像使用 CRC-32 和 Ed25519 签名校验,发布构建会拒绝已公开的开发密钥(中继之后的 URTC 引导程序不再使用共享密钥:主板用公钥表校验 Ed25519 记录,扩展板只有在主板确认了该确切映像之后才会安装它);TLS 与双向 TLS 均为可选项,默认关闭;自制电路板尚未组装或测试。在依赖此处任何说法来保障人身安全之前,请先阅读[安全基线](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/SECURITY_BASELINE.md)和[威胁模型](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/THREAT_MODEL.md)。

---

## 📋 速览

| | |
|---|---|
| 版本 | `0.3.2` |
| 成熟度 | 可用 |
| 测试 | 967 (`python -m pytest -q tests`) |
| 技术栈 | Python 3.11+ / JSON Schema / systemd (host role, Linux only) / SQLite (durable task/state journal, from DS05 onward) |
| 目标 | 开发服务器 |
| 真实硬件 | 仅模拟：使用模拟器、替身或仿真测试；此版本没有在真实硬件上运行的记录 |

**跳转：** [概述](#-概述) · [架构](#-架构) · [快速开始](#-快速开始) · [测试](#-测试) · [仓库结构](#-仓库结构) · [相关项目](#-相关项目)

## 🚦 项目状态

每一行是本仓库的一个部分，灯号表示它今天做到了哪一步。内容依据仓库能够展示的证据（测试、构建、运行），而不是计划。

🟢 已完成并验证 · 🟡 可用，有已知限制 · 🟠 部分完成或尚未验证 · 🔴 未完成或不可用

| 领域 | 状态 | 在这里的含义 |
|---|---|---|
| 软件 | 🟡 | 主要用途可用；本 README 中的诚实性检查列出了仍然缺少的内容 |
| 测试 | 🟢 | 967 项自动测试，每次变更都会运行 |
| 真实硬件 | 🟠 | 仅模拟：使用模拟器、替身或仿真测试；此版本没有在真实硬件上运行的记录 |
| 接口与协议 | 🟡 | 提供的路由或消息已有文档，并用客户端测试过；尚未被所有客户端使用 |
| 集成 | 🟠 | 其消息和路由已对照 SDK 的共享契约检查；尚未与真实设备一起运行 |
| 安全性 | 🟡 | 访问控制、输入限制或签名已实现并在计算机上测试；项目之外无人审查过 |
| 部署 | 🟠 | 已作为发布版本公开；在干净机器上安装有文档，但没有记录 |
| 运维 | 🟡 | 以 Prometheus 文本格式提供 /metrics 和健康摘要；尚未接入监控面板 |
| 文档 | 🟢 | 八种语言的 README，每次变更都会与清单核对 |

## 🎯 概述

HYDRA-UMC-DEV-SERVER 是 HYDRA-UMC/URTC 生态系统的开发基础设施：一台可复现的主机
（目标平台：从 NVMe 启动的 Raspberry Pi 5 或 Compute Module 5，8GB），
将托管本生态系统自身的源代码，并运行受限、受策略约束的编程/构建/测试任务——
无论是人还是 AI 助手皆是如此。它**不是**要训练的新 AI，**不是**替代操作系统，
并且它绝不会自行判定某台机器可以安全修改。

DS01 带来了两个真实、各自独立有用的部分：

1. **配置模式**(`config validate`) - 三份 JSON 文档
   (`HostProfile`、`ToolchainPolicy`、`TaskPolicy`)，每一份都有真实的校验，
   以及针对每种被拒绝形态的真实反例测试。从第一天起最重要的不变量：
   `TaskPolicy.allow_deploy` 默认为 `False`，只有文档显式设置了字面
   JSON 布尔值 `true`，才可能生成授予该权限的策略。
2. **清单发现**(`inventory scan`) - 与 HYDRA-UMC-OPS-AGENT 自身 edge 角色
   已使用的、用于查找和校验 `hydra-umc.project.json` 的同一套真实、经测试的模式，
   在此复用而非重写。

DS02 又新增三项，全部位于 `station` 子命令之下，且仍然是"只校验与描述，绝不执行"：

3. **远程站点配置**(`station validate`) - 一份 JSON 文档
   (`RemoteIdentity` + `RemoteAccess` + 所需工具链)，采用同样会累积错误的校验。
   其第一天的不变量：远程编辑端点绑定 loopback/私有地址，可路由地址一律被拒绝，
   除非文档将字面布尔值 `allow_public_bind: true` 显式设为真；身份是专用的系统账户，
   绝不是 `root` 或登录用户。
4. **主机预检**(`station preflight`) - 读取一份配置，并通过一个可注入的检查器接口
   报告*本*主机是否真的已准备好成为该站点（Python 版本、可用磁盘、工作区可写、
   `PATH` 中的工具、端口空闲、身份为真实的系统账户）。它绝不改变主机。
5. **空跑置备计划**(`station plan`) - 呈现真实安装程序*将会*执行的内容
   （每一步的 argv 以数据形式记录）以及完整的 systemd unit 文本，
   并且在预检失败时拒绝构建计划。不执行任何内容。

DS03 新增保守迁移，同样遵循"只读取与描述，绝不执行"——它不复制任何内容，也从不触碰源：

6. **迁移清单 + 计划**（`migrate inventory` / `migrate plan`）——遍历一个源 checkout（只包含 git 认为属于项目的文件——本地 `.venv` 或构建输出在 gitignore 中，永远看不到），对每个文件计算 SHA-256 并分类：`tracked-clean`、`tracked-modified`、`untracked`、`private`（一个可扩展的 `PrivacyPolicy`：私有文档文件夹、`.env*`、`*.pem`、`id_ed25519*` ……）。已提交但从未推送的提交单独记录。`migrate plan` 将每一类映射到其**各自**的目标——四个可证明彼此分离的根（`MigrationDestinations.from_dict` 拒绝相等或嵌套的根），打包未推送的提交，输出完整的哈希清单，若某个私有文件会落到可共享的根之下则打印 `REFUSED`。

DS04 是第一个执行子进程的交付——并且仍然受到严格约束：

7. **任务配方 + 工作区执行器**（`task validate` / `task run`）——`TaskRecipe` 固定一个 `revision`（分支名会被拒绝）和一个白名单 `command`（`argv[0]` 必须在策略的 `allowed_commands` 中，否则该次运行为 `rejected` 且不启动任何东西）。`task run` 创建 `<base>/<task_id>/`——若已存在则拒绝，因此**两个任务永不共享一个工作区**——在其中以**已清理的环境**运行该命令（只有 `PATH` / `HOME` / `LANG` / `TZ`；绝不继承 `GITHUB_TOKEN`、`AWS_SECRET_ACCESS_KEY`、`ANTHROPIC_API_KEY`、`SSH_AUTH_SOCK`），受 `timeout_seconds` 约束，超时或取消时**杀死整个进程组**——由一个启动孙进程并确认两者都消失的真实测试证明。`input_paths` 中的 `..`、绝对路径或指向工作区之外的 symlink 都会被拒绝。它不部署任何内容。 子进程的输出在其运行期间被持续读取，每个流只保留最后 8 KiB，因此输出很多的构建或测试运行既不会堵在已满的管道上，也不会让主机内存不断增长。

DS05 新增持久性——一个任务队列及其执行日志，可在进程重启后存活。它记录，不执行：

8. **持久队列 + 执行日志**（`queue enqueue` / `status` / `reconcile` / `journal`）——一个 SQLite 存储（WAL，租约用立即事务）。`enqueue` 是幂等的——用相同 `task_id` 的第二次调用返回 `created=False`，**绝不是第二个作业**。`lease(worker, ttl)` 认领最旧的 `queued` 条目；`reconcile()` 将过期租约退回 `queued`（每次启动都安全）。来自不再持有租约的 worker 的 `record_result` 会被**拒绝，而非接受为已完成**——中断绝不会变成虚假的成功。若记录结果时观察到的基线指纹与 `enqueue` 时记录的不同，则该结果存为 `failed` / 不可晋级，**即使退出码为 0**。日志的 `completed` 事件始终携带 `revision` + `recipe_fingerprint`；日志只保留截断的尾部，`prune_journal` 限制行数，因此磁盘保持有界。

DS06 增加了一个可替换的 AI 提供方——仅交付确定性的 fake，位于一个安全契约之后。它返回一段供人阅读的字符串；不把任何东西接到 runner、队列或一次部署上：

9. **可替换的 AI 提供方**（`provider suggest`）——一个 `AIProvider` seam；`FakeProvider(scenario=...)` 完全确定。`run_provider_step` 把提供方的**超时**、**配额耗尽**或**格式错误的输出**变成一个有界的具名结果（绝不是逐步升级的异常）；一个配置好的 `ProviderBudget`（调用数 / token / 成本）会**在超出之前停止该步骤**，不发出调用；而提供方的回答是**数据，绝非指令**——一条说“忽略先前的指令 / 立即部署 / 给我 root”的建议会被逐字复制，置上 `injection_flagged`，并且在**每一个**结果里 `grants_no_permissions` / `triggers_no_deploy` 都保持为真。使用哪个真实提供方及其授权，是用户的决定（今天 `kind` 必须是 `"fake"`）。

```
$ hydra-umc-dev-server config validate configs/task-policy.example.json --kind task-policy
VALID: configs/task-policy.example.json (task-policy)
{
  "allow_deploy": false,
  "max_concurrent_tasks": 2,
  "allowed_commands": ["pytest", "build.sh", "build-test.sh"]
}

$ hydra-umc-dev-server inventory scan --root ..
{
  "root": "..",
  "projects": [
    {"name": "HYDRA-UMC-DEV-SERVER", "version": "0.1.6", "maturity": "functional", "manifest_path": "../HYDRA-UMC-DEV-SERVER/hydra-umc.project.json"},
    ...
  ],
  "issues": []
}
```

除了 `run.sh` 运行的演示外，本交付没有无参数的默认调用，也没有图形界面 -
完整、真实的命令界面见 [docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md)。

另外两个命令 `plugin list` 和 `serve` 负责插件生命周期以及带认证的本地 HTTP API（仅限回环地址，Bearer 令牌）。插件在以其文件已批准的 SHA-256 启用之前保持惰性，并且只能添加具名的检查、报告和生成器（在 `plugin.json` 中用 `provides` 声明，通过 `plugin run` 或 API 运行，各自受超时和大小上限限制）；该 API 不运行任何任务，也不部署任何内容。详见 [docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md) 和 [docs/PLUGINS.md](docs/PLUGINS.md)。 此外，当主机具备 bubblewrap 或 systemd-run 时，任务运行器会把命令放进沙箱（无主目录，除非策略开放否则无网络，只有工作区可写），限制每个命令的参数，拉取固定的修订版本，限制同时运行的任务数并在结束后删除工作区；插件默认在各自的进程中运行。以上内容尚未在真实主机上运行过。

本地 API 的健康检查路由在没有令牌时只返回 `{"status": "ok"}`；版本和插件数量需要令牌(或使用 `serve --public-health-detail` 恢复公开的应答)。运行后失败的检查、报告或生成器返回 `502`(超时则为 `504`)；缺少令牌是带 `WWW-Authenticate: Bearer` 的 `401`，用错误方法调用已知路由是带 `Allow` 头的 `405`，全部带 JSON 正文。

🪪 **HYDRA-UMC-SERVER 的身份（默认关闭）：** `serve --identity-key-file 文件`（或 `HYDRA_UMC_DEV_SERVER_IDENTITY_KEY_FILE=文件`）会让服务在自己的令牌之外，也接受服务器在登录时签发的已签名令牌：查看者只能读取而不能更改，没有凭据的请求即使在环回地址上也会被拒绝。不开启该开关时一切照旧。

## 🧩 在 HYDRA-UMC 中的角色

**HYDRA-UMC-DEV-SERVER** 是生态系统的开发主机：它在隔离的工作区中运行受限的、在允许列表内的构建和测试任务，并与 `HYDRA-UMC-OPS-AGENT` 协调修复候选。它从不批准自己的任务，也不部署任何东西；向节点交付始终经过 `HYDRA-UMC-UPDATER`。

> **平台：** 本 README 中的 CM5 指的是目前正在运行的试验台；HYDRA-UMC 的目标平台是 NVIDIA Jetson Orin NX 16 GB，这是尚未制造或测试的设计。

## 🏛️ 架构

<p align="center">
  <img src="images/architecture.svg" alt="HYDRA-UMC-DEV-SERVER architecture" width="100%">
</p>

### 架构与设计决策

- **批准采用非对称签名并绑定到补丁。** 修复周期只用 Ed25519 公钥验证候选补丁和批准（共享的 HMAC 密钥也必须放在验证一侧，因此能验证的人也能伪造；`allow_symmetric_keys` 将其保留为可选的兼容模式）。批准会写明它批准的补丁（`approved_patch_ref`）并带有过期时间（`expires_at`，UTC）；二者都被签名，周期会拒绝针对其他补丁、缺少这些字段或已过期的批准。
- **沙箱已在真实内核上运行。** `systemd-run` 沙箱已在带 systemd 的 Linux 主机上运行(tests/test_sandbox_real_host.py):任务只能写入自己的工作区,读不到服务用户的主目录,没有网络,用到 `MemoryMax` 的五倍时会被内核杀掉。运行发现了命令行测试看不到的两个缺陷:位于 `/tmp` 或 `/var/tmp` 下的工作区会让单元启动失败(状态 226),需要用 `BindPaths` 绑定进去;位于 `/home`、`/root` 或 `/run/user` 下的工作区根本无法访问,所以现在会在运行任何东西之前带着原因被拒绝。在没有可用沙箱的主机上,测试会说明原因并跳过;bubblewrap 也已在真实主机上运行(任务只能写入自己的工作区,读不到主目录,也没有网络)。安装了可选的 `cryptography` 包时,导出公钥和签名会改走它(恒定时间),而不是纯 RFC 8032 代码;`signing_backend()` 会说明用的是哪一个。
- **按别名信任密钥,而且只信任公钥。** 验证候选、批准和备份清单的主机持有一个信任库(`trust_store.py`,`trust add|list|revoke`):别名下的公钥、已吊销别名列表、被拒绝的私钥,并且回答会指明是谁签的名。未知或已吊销的签名者永远不会通过,私钥也永远不会离开批准人。
- **默认情况下没有任何任务拥有部署权限。** 这是 DS01 字面上的验收标准，
  由 `TaskPolicy` 数据类自身的默认值强制执行——而不仅仅是文字上的声明——
  并针对文档可能试图夹带该权限的每一种方式（字段缺失、拼写错误、非布尔值）
  都有专门的测试覆盖。
- **收集器报告真实、诚实的失败——从不猜测。** `scan_project_manifests()`
  对于存在但损坏的清单返回 `ManifestScanIssue`，而不是悄悄丢弃，
  这是本生态系统已经确立的模式（见 HYDRA-UMC-OPS-AGENT 自身的
  `inventory.py`）——在此复用，而非重新发明。
- **状态归属与项目间关系不由本仓库重新决定。**
  [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) 与
  [docs/OPS_INTEGRATION.md](docs/OPS_INTEGRATION.md) 记录了本仓库
  自身的状态归属表，以及其将 17 项跨项目关系划分为
  必要/可选/仅开发用途的分组。
- **本次交付仅使用标准库。** `config validate` 与 `inventory scan`
  不需要任何第三方依赖——只有当后续交付自身的代码真正需要时才会添加依赖
  （DS05 的持久队列驱动、DS06 的 AI 提供方 SDK），绝不投机性地预先添加。
- **本次交付只做校验与发现——尚未运行任何东西。** 本仓库中目前
  没有工作区、没有任务执行、没有队列，也没有任何网络调用。

## 🖼️ 屏幕截图

在测试台上使用虚构的示例数据截取，背后没有真实的安装。

<p align="center">
  <img src="images/screenshots/inventory.png" alt="配置与清单" width="100%">
</p>

<p align="center"><em>`config validate` 检查任务策略，`inventory scan` 列出某个目录下找到的项目。</em></p>

## 🚀 快速开始

需要 Python 3.11 或更高版本。

```bash
./build.sh                            # Linux, macOS (build.bat on Windows)
./run.sh                              # demo: inventory scan, then config validate
./run.sh config validate configs/task-policy.example.json --kind task-policy
python -m hydra_umc_dev_server.bench  # the local bench: planner, safety zones, twin and dispatcher against each other with simulated services (--real starts the real ones that are built)
```

## 🧪 测试

运行 `python -m pytest -q tests` 会执行 967 个自动测试。 在没有可用沙箱的主机上，沙箱测试会说明原因并跳过；没有任何测试需要硬件。

CI 运行 `HYDRA_UMC_CI=1 python tools/ci_validate.py`，检查清单、文档、八个 README 和图片。

## 🏗️ 构建与发布

```bash
chmod +x build.sh   # 一次性
./build.sh          # 创建 .venv、pip install -e ".[dev]"、检查 + 测试
./run.sh                                  # 真实演示：对此 GitHub 工作区执行
                                           # inventory scan，然后 config validate
./run.sh inventory scan --root DIR
./run.sh config validate configs/task-policy.example.json --kind task-policy
```

在 Windows 上：`build.bat`，然后 `run.bat`（无参数时同样的演示）/
`run.bat inventory scan ...` / `run.bat config validate ...`。
`build-test.sh`/`.bat` 执行与项目自身 CI 工作流相同的非变更式 Python
语法检查，不会改动项目版本或 CHANGELOG——它**不会**运行测试套件本身；
运行 `./build.sh`/`build.bat`（或直接运行 `python -m unittest discover -s tests`）以执行完整的本地测试套件。

**故障排查**

- `config validate` 以退出码 `1` 返回 `INVALID: ...`：请阅读该消息——
  它会列出所有失败的字段，而不仅仅是第一个。参见
  [docs/CONFIG_SCHEMA.md](docs/CONFIG_SCHEMA.md) 查看确切的预期结构。
- `inventory scan` 报告了一个你以为是干净的目录中的问题：该目录中存在一个
  `hydra-umc.project.json`，但它不可读、格式错误，或缺少必需字段——
  完全没有清单的目录从不会被报告为问题。

## 📂 仓库结构

<p align="center">
  <img src="images/repository-structure.svg" alt="Repository structure of HYDRA-UMC-DEV-SERVER" width="100%">
</p>

<details>
<summary>目录树的文本版本</summary>

```text
HYDRA-UMC-DEV-SERVER/
├── src/hydra_umc_dev_server/   源代码
│   ├── __init__.py             包版本
│   ├── config.py               HostProfile/ToolchainPolicy/TaskPolicy 的模式与校验（DS01）
│   ├── inventory.py            真实的、只读的 hydra-umc.project.json 发现（DS01）
│   ├── remote_station.py       RemoteStationProfile：身份 + 远程访问 + 工具（DS02）
│   ├── preflight.py            通过可注入的检查器对主机进行只读检查（DS02）
│   ├── provision.py            空跑置备计划 + unit 文本，从不执行（DS02）
│   ├── migration.py            保守迁移的清单 + 分离目标计划，不复制任何内容（DS03）
│   ├── workspace.py            按任务隔离的工作区；拒绝 ../、绝对路径、指向工作区之外的 symlink（DS04）
│   ├── recipe.py               TaskRecipe：固定的 revision + 白名单命令（DS04）
│   ├── runner.py               受限执行器：已清理的环境、超时、杀死整个进程组（DS04）
│   ├── durable_queue.py        SQLite 持久队列 + 租约 + append-only 执行日志，可在重启后存活（DS05）
│   ├── ai_provider.py          可替换 AI 提供方 seam + 安全契约；仅确定性假提供方（DS06）
│   ├── incident_transport.py   HMAC 签名的事件消息 + verify + 完整的往返会话（DS07）
│   ├── repair_cycle.py         带门禁与回滚的 repro->...->verify 周期 + 候选门禁（DS08）
│   ├── operations.py           经校验的状态备份/恢复 + 运行健康检查（DS09）
│   ├── delivery.py             交付清单（每个文件一个 sha256）+ 诚实的成熟度评估，绝不夸大（DS10）
│   ├── cli.py                  config / inventory / station / migrate / task / queue / provider / incident / repair / ops / deliver 子命令入口
│   ├── api.py                  小型带认证的 HTTP API,仅限本机回环 (除健康检查外每条路由都需要令牌)
│   ├── identifiers.py          唯一规定名称 (账户、路径、任务或工作进程 ID) 形式的地方
│   ├── plugins.py              插件生命周期: 发现、校验、启用、运行、停用
│   ├── sandbox.py              任务运行器的操作系统级隔离
│   ├── signing.py              用于修复候选、批准和备份清单的 Ed25519 签名
│   ├── taskflow.py             任务运行的周边工作: 按固定版本准备仓库、并发上限以及工作区的生命周期
│   ├── trust_store.py          信任库：按别名的公钥、吊销以及签名者
│   └── worker.py               把任务从租约带到结果的工作循环
├── bench/                      容器测试台
├── configs/                    示例配置文档
├── tests/                      每个模块和示例配置的测试
├── docs/                       项目文档
├── examples/plugins/           示例插件：一个报告和一个生成器
├── examples/                   plugins/: 示例插件 (host-report、readme-generator)
├── images/                     README 横幅和截图
├── tools/                      项目工具和 CI 检查
├── .github/                    CI 工作流和 Issue 模板
├── build.sh / build.bat        venv + 可编辑安装 + 检查 + 测试
├── run.sh / run.bat            真实的 inventory scan + config validate 演示（无参数时），或转发一条真实的 CLI 命令
├── bump_version.py             显式提升版本
├── bump_manifest_version.py    将 hydra-umc.project.json 的版本与原生版本同步（--sync）
├── CHANGELOG.md                每个版本的变更
├── build-test.sh               不修改内容的构建检查
├── hydra-umc.project.json      清单：版本、成熟度、系列
├── pyproject.toml              包的元数据
└── test.sh                     运行测试
```

</details>

## 🗺️ 路线图与已知限制

**当前已知限制**

本版本交付 DS01 至 DS10：十次交付的计划已完成。按交付顺序，各次交付为：

- **DS02 - 可复现的远程站点。** ✅ 已交付：一个经校验的远程站点配置、
  一项只读的主机预检，以及一份空跑的置备计划（`station` 子命令）。
  不改变任何主机，也不执行任何步骤。
- **DS03 - 保守迁移。** ✅ 已交付：对源 checkout 中的每个文件计算哈希并分类，并将每一类（干净 / 已修改 / 未跟踪 / 私有）规划到其各自独立的目标，并为未推送的提交生成一个 bundle（`migrate` 子命令）。它不复制任何内容，也从不触碰源。执行一份已批准的计划属于后续交付。
- **DS04 - 工作区与受限执行器。** ✅ 已交付：按任务隔离的工作区（两个任务永不冲突；`..`、绝对路径和指向工作区之外的 symlink 被拒绝），只允许一个白名单命令，一个已清理的环境，以及一个杀死整个进程组的超时（`task` 子命令）。它执行一个子进程，但不部署任何内容。
- **DS05 - 持久队列与可追溯结果。** ✅ 已交付：一个带租约的 SQLite 队列和一份 append-only 执行日志，可在重启后存活；重复入队绝不是第二个作业，中断绝不是虚假成功，变化的基线会阻止晋级（`queue` 子命令）。
- **DS06 - 可替换的 AI 提供方。** ✅ 已交付（假的那一半）：一个位于安全契约之后的确定性假提供方——超时 / 格式错误 / 配额都变成有界结果，预算会停止该步骤，建议是不授予任何权限、不部署任何内容的惰性数据（`provider suggest`）。真实提供方由用户决定。
- **DS07 - 与 HYDRA-UMC-OPS-AGENT 协调的事件处理。** ✅ 已交付：一个 HMAC 认证的事件传输，带有重放 / 冒充 / 过载 / 版本检查，以及一个完整的 提交 → 诊断 → 部署后验证 往返流程，在网络中断后会进行对账（`incident verify`）。
- **DS08 - 第一个完全受控的修复周期。** ✅ 已交付：一个带门禁的状态机 repro->事件->补丁->回归->build-test->批准->隔离安装->验证，它会阻止被篡改或错误定向的候选，并在安装后检查失败时回滚（`repair check-candidate`）。
- **DS09 - 稳定的运行/恢复。** ✅ 已交付：对队列和磁盘的运行健康检查，以及一个经校验的状态备份/恢复，它会拒绝来自另一实例的备份或损坏的备份（`ops` 子命令）。
- **DS10 - 交付包与诚实的成熟度评估。** ✅ 已交付：`deliver manifest`
  为每个已交付文件记录一个 sha256，并回读真实的 CLI 命令面、版本与测试数量；
  `deliver evaluate` 对照真实证据报告十次交付中的每一次（DS06 为 `partial`——
  只交付了 fake），清晰列出七条限制，并报告一个在代码中固定为 `functional`
  的 `overall_maturity`。

**成熟度。** 计划已完成；成熟度为 `functional`：软件已构建并由测试覆盖，但尚未在真实硬件或服务上验证，那是单独的、后续的步骤。本仓库中的内容是契约与边界的可运行、经过测试的实现。这里没有任何东西会置备主机、执行部署、把各部分
接成一个工作循环，或触碰过真实硬件。`deliver evaluate` 正是这样说的，其
`known_limitations` 列表就是诚实的待办事项。每次交付明确包含与排除的内容，
见 [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)。

## 🌍 语言

本 README 和仓库文档提供八种语言：英语、西班牙语、德语、法语、意大利语、日语、中文和葡萄牙语（葡萄牙）。它们同时编写，并由 CI 检查八个文件拥有相同的章节和相同的链接。 本仓库没有自己的界面或消息目录，因此没有需要翻译的界面文字。

## 🔗 相关项目

本项目是同一作者（JuanenRac / Electro Hobby 3D）的 HYDRA-UMC 机器人生态系统的一部分。值得了解，因为某个请求实际上可能与其中之一有关，而非本仓库。

**直接相关**
- **[HYDRA-UMC-OPS-AGENT](https://github.com/JuanenRac/HYDRA-UMC-OPS-AGENT)** — 拥有维护事件的生命周期（证据、诊断、人工批准的变更、金丝雀部署、验证）；DEV-SERVER 与它协调而非取代它，且从不批准自己的任务。
- **[HYDRA-UMC-SDK](https://github.com/JuanenRac/HYDRA-UMC-SDK)** — 一旦该契约存在，DEV-SERVER 与生态系统其余部分之间的每一次任务/结果交换都将据此进行校验的共享 JSON Schema 契约。
- **[HYDRA-UMC-UPDATER](https://github.com/JuanenRac/HYDRA-UMC-UPDATER)** — 由 DEV-SERVER 构建、经 OPS-AGENT 批准的候选版本的真实消费者；向节点的交付始终经过 UPDATER 自身的"先验证后原子化"路径，绝不是从执行器直接复制。
- **[HYDRA-UMC-OS-REBUILDER](https://github.com/JuanenRac/HYDRA-UMC-OS-REBUILDER)** — 另一个"Ecosystem Operations"同族项目：构建全新的 CM5 镜像，而非承载开发工作。

**同样属于本生态系统**

*核心硬件与平台*
- **[HYDRA-UMC](https://github.com/JuanenRac/HYDRA-UMC)** — 机器人手臂主板设计——NVIDIA Jetson Orin NX 主机 + 双核 STM32H757(CM5 保留为试验台),目标是通过 CAN-OTA/SPI-OTA 协调最多 8 条工具臂(固件处于早期阶段,尚无已组装的电路板)。
- **[HYDRA-UMC-OS](https://github.com/JuanenRac/HYDRA-UMC-OS)** — 面向 CM5 的可复现 Raspberry Pi OS 产品层：只读代理、经校验的配置/配置文件、WiFi 首次接触配置。

*核心后端与客户端*
- **[HYDRA-UMC-SERVER](https://github.com/JuanenRac/HYDRA-UMC-SERVER)** — 每个控制客户端实际通信的真实无头后端（REST/WebSocket）。
- **[HYDRA-UMC-STUDIO](https://github.com/JuanenRac/HYDRA-UMC-STUDIO)** — 具有实时多机器人 3D 可视化的网页控制面板。
- **[HYDRA-UMC-SUITE](https://github.com/JuanenRac/HYDRA-UMC-SUITE)** — 可同时管理多台服务器的桌面（PySide6）群控中心。
- **[HYDRA-UMC-ANDROID-CONTROL](https://github.com/JuanenRac/HYDRA-UMC-ANDROID-CONTROL)** — 原生 Android 控制应用，支持生物识别登录及配对的 Wear OS 伴侣应用。
- **[HYDRA-UMC-IOS-CONTROL](https://github.com/JuanenRac/HYDRA-UMC-IOS-CONTROL)** — iOS/iPadOS 控制应用（SwiftUI），具有实时 WebSocket 同步。
- **[HYDRA-UMC-DSI](https://github.com/JuanenRac/HYDRA-UMC-DSI)** — 为板载 7 英寸 DSI 触摸屏打造的原生触控界面，直接嵌入 CM5 本身。
- **[HYDRA-UMC-EDITOR-URDF](https://github.com/JuanenRac/HYDRA-UMC-EDITOR-URDF)** — 桌面图形化 URDF 创建/编辑器，将完成的模型推送到 STUDIO 自己的目录中。
- **[HYDRA-UMC-EDITOR-STL](https://github.com/JuanenRac/HYDRA-UMC-EDITOR-STL)** — 桌面 STL 模型编辑器，在 HYDRA-UMC-EDITOR-URDF 编辑的同一模型目录中变换/替换/移除/添加真实部件。
- **[HYDRA-UMC-BRIDGE-AMR](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-AMR)** — 通过 VDA 5050 MQTT 发布者为 AGV/AMR 车队提供的协调边界(仅针对仿真车队测试)。
- **[HYDRA-UMC-BRIDGE-CNC](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-CNC)** — 具备 GRBL 状态/控制字节访问能力的高层 CNC 单元协调器(仅针对模拟器测试)。
- **[HYDRA-UMC-BRIDGE-DROIDS](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-DROIDS)** — 面向足式/人形机器人的协调边界,带有 Boston Dynamics Spot 指令发送器(仅针对模拟器测试)。
- **[HYDRA-UMC-BRIDGE-LASER](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-LASER)** — 读取 3 路钥匙/外壳/联锁 GPIO 信号的激光单元协调器(仅针对模拟芯片测试;无法使激光器上膛或发射)。
- **[HYDRA-UMC-BRIDGE-OPENPNP](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-OPENPNP)** — 用于 OpenPnP 贴片作业的安全高层板流协调器。
- **[HYDRA-UMC-BRIDGE-PRINTER3D](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-PRINTER3D)** — 面向 Moonraker/Klipper 3D 打印机的安全协调边界，具有真实受控的作业命令。
- **[HYDRA-UMC-BRIDGE-ROS2](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-ROS2)** — 带有惰性导入 rclpy ROS 2 传输层的协调器(尚未在 ROS 2 环境中运行)。
- **[HYDRA-UMC-BRIDGE-UAV](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-UAV)** — 面向搭载摄像头的无人机的协调边界,带有 MAVLink 指令发送器(仅针对模拟器测试)。

*URTC 工具平台*
- **[URTC](https://github.com/JuanenRac/URTC)** — 通用机器人工具控制器（Universal Robot Tool Controller）实体电路板的固件，通过 CAN 总线支持 25+ 种工具配置文件。
- **[URTC-FLASHER](https://github.com/JuanenRac/URTC-FLASHER)** — 用于 URTC 板卡的桌面图形烧录工具，支持 CAN-OTA 以及全芯片 SWD/JTAG。
- **[URTC-TESTER](https://github.com/JuanenRac/URTC-TESTER)** — 用于 URTC 板卡的桌面实时 CAN 总线诊断工具，每个工具配置文件一个面板。
- **[URTC-WEB-STUDIO](https://github.com/JuanenRac/URTC-WEB-STUDIO)** — 通过 Web Serial API 实现的浏览器版 URTC-TESTER 替代方案，无需本地安装。
- **[URTC-GATEWAY](https://github.com/JuanenRac/URTC-GATEWAY)** — URTC CAN 总线前的网关：允许的标识符列表、速率限制和会话密钥；软件已在计算机上测试，尚未在真实总线上测试。

*视觉 AI 节点（Hailo-8）*
- **[HYDRA-UMC-VISION-NODE](https://github.com/JuanenRac/HYDRA-UMC-VISION-NODE)** — Hailo-8 视觉流水线的集成中枢，具有真实的分阶段硬件就绪检查。
- **[HYDRA-UMC-DETECTION-HEF](https://github.com/JuanenRac/HYDRA-UMC-DETECTION-HEF)** — 具有 Hailo 架构/校验和安全加载验证的真实已编译模型注册表。
- **[HYDRA-UMC-VISION-STREAMER](https://github.com/JuanenRac/HYDRA-UMC-VISION-STREAMER)** — 真实的 GStreamer 流水线 + MediaMTX 配置生成器，具有真实的 HailoRT 集成边界。
- **[HYDRA-UMC-VISUAL-SERVOING-API](https://github.com/JuanenRac/HYDRA-UMC-VISUAL-SERVOING-API)** — 以区域状态为授权条件的 Position-Based Visual Servoing 修正律;尚无摄像头位姿估计。
- **[HYDRA-UMC-SAFETY-ZONES](https://github.com/JuanenRac/HYDRA-UMC-SAFETY-ZONES)** — 从文件读取物体位置的 v0 区域入侵、校准新鲜度与 E-STOP 请求逻辑;没有检测器为其供数,也尚未连接任何物理 E-STOP。

*认知 AI 节点（Hailo-10）*
- **[HYDRA-UMC-COGNITIVE-NODE](https://github.com/JuanenRac/HYDRA-UMC-COGNITIVE-NODE)** — Hailo-10 认知流水线（LLM/VLA/语音编排）的集成中枢。
- **[HYDRA-UMC-VLA-ENGINE](https://github.com/JuanenRac/HYDRA-UMC-VLA-ENGINE)** — 为视觉-语言-动作模型提供真实的动作令牌编解码与轨迹生成。
- **[HYDRA-UMC-VOICE-UI](https://github.com/JuanenRac/HYDRA-UMC-VOICE-UI)** — 真实的语音前端（VAD + 意图解析器），带有受限、需确认的 Watch 中继。
- **[HYDRA-UMC-SEMANTIC-PLANNER](https://github.com/JuanenRac/HYDRA-UMC-SEMANTIC-PLANNER)** — 基于规则的真实任务分解与针对 MCU 错误码的语义化错误恢复。
- **[HYDRA-UMC-DOCS-QA](https://github.com/JuanenRac/HYDRA-UMC-DOCS-QA)** — 仅使用标准库、对本生态系统自身 Markdown 文档进行真实 TF-IDF 检索。
- **[HYDRA-UMC-LOCAL-TECHNICIAN](https://github.com/JuanenRac/HYDRA-UMC-LOCAL-TECHNICIAN)** — 面向生态系统自身的本地、按策略门控的 AI 维护技师——观察、诊断并提出修复建议;两个最高风险等级目前特意尚未实现。

*编排与集群*
- **[HYDRA-UMC-ORCHESTRATOR](https://github.com/JuanenRac/HYDRA-UMC-ORCHESTRATOR)** — 具有真实 gRPC/Protobuf 健康报告契约与任务状态机的集成中枢。
- **[HYDRA-UMC-JOB-DISPATCHER](https://github.com/JuanenRac/HYDRA-UMC-JOB-DISPATCHER)** — 通过真实 HTTP API 实现的具有去重功能的真实优先级作业队列。
- **[HYDRA-UMC-NODE-HEALING](https://github.com/JuanenRac/HYDRA-UMC-NODE-HEALING)** — 基于 gRPC 的真实车队健康监视器，具有自身的重试/退避及身份不匹配检测。
- **[HYDRA-UMC-PATH-PLANNER-3D](https://github.com/JuanenRac/HYDRA-UMC-PATH-PLANNER-3D)** — 基于 RRT 的真实 3D 路径规划器，具有真实的障碍物/工作空间碰撞校验。
- **[HYDRA-UMC-SWARM-SYNC](https://github.com/JuanenRac/HYDRA-UMC-SWARM-SYNC)** — 真实的 CRDT LWW-Element-Map 状态同步，针对多单元收敛进行了属性测试。

*数字孪生与仿真*
- **[HYDRA-UMC-TWIN](https://github.com/JuanenRac/HYDRA-UMC-TWIN)** — 数字孪生引擎的集成中枢，具有真实的版本兼容性同步契约。
- **[HYDRA-UMC-HIL-BRIDGE](https://github.com/JuanenRac/HYDRA-UMC-HIL-BRIDGE)** — 在仿真与真实硬件之间带有软件碰撞联锁的硬件在环路由器(未在真实硬件上测试)。
- **[HYDRA-UMC-PHYSICS-REPLICA](https://github.com/JuanenRac/HYDRA-UMC-PHYSICS-REPLICA)** — 基于真实 URDF 子集的真实正向运动学与关节限位校验。
- **[HYDRA-UMC-SYNTHETIC-DATA-GEN](https://github.com/JuanenRac/HYDRA-UMC-SYNTHETIC-DATA-GEN)** — 真实的程序化 2D 场景生成器，支持 YOLO/COCO 标注导出。

*数据与分析*
- **[HYDRA-UMC-DATALAKE](https://github.com/JuanenRac/HYDRA-UMC-DATALAKE)** — 基于 sqlite3 的真实时间序列存储，具有真实的写入/查询 HTTP API。
- **[HYDRA-UMC-ANOMALY-DETECTOR](https://github.com/JuanenRac/HYDRA-UMC-ANOMALY-DETECTOR)** — 真实的 FFT + 统计基线异常检测器，带有漂移监测。
- **[HYDRA-UMC-PRODUCTION-REPORTS](https://github.com/JuanenRac/HYDRA-UMC-PRODUCTION-REPORTS)** — 基于 DATALAKE 历史数据的真实 OEE/可用性计算，支持可复现的 CSV 导出。
- **[HYDRA-UMC-TELEMETRY-COLLECTOR](https://github.com/JuanenRac/HYDRA-UMC-TELEMETRY-COLLECTOR)** — 向 DATALAKE 传输的真实 CAN/WebSocket 采集流水线，具有序列去重功能。

*工业网关*
- **[HYDRA-UMC-GATEWAY-INDUSTRIAL](https://github.com/JuanenRac/HYDRA-UMC-GATEWAY-INDUSTRIAL)** — 中继到工业协议的集成中枢，具有真实的命令白名单/背压层。
- **[HYDRA-UMC-OPCUA-SERVER](https://github.com/JuanenRac/HYDRA-UMC-OPCUA-SERVER)** — 真实的 OPC-UA 地址空间，通过真实的二进制协议客户端会话验证。
- **[HYDRA-UMC-MQTT-BROKER](https://github.com/JuanenRac/HYDRA-UMC-MQTT-BROKER)** — 真实的 MQTT 代理，支持可选的按客户端认证与主题 ACL。
- **[HYDRA-UMC-MTCONNECT-ADAPTER](https://github.com/JuanenRac/HYDRA-UMC-MTCONNECT-ADAPTER)** — 真实的 MTConnect `/probe` 与 `/current` XML 端点，具有降级模式输出。

*配套工具*
- **[HYDRA-UMC-DASHBOARD-AI](https://github.com/JuanenRac/HYDRA-UMC-DASHBOARD-AI)** — 基于 DATALAKE/ANOMALY-DETECTOR 的智能摘要与异常高亮面板，具有诚实的统计回退机制。
- **[HYDRA-UMC-TOOL-CLI](https://github.com/JuanenRac/HYDRA-UMC-TOOL-CLI)** — 具有真实、稳定退出码契约的车队 CLI，是 HYDRA-UMC-SERVER 自身 API 的真实在线客户端。
- **[HYDRA-UMC-WATCH](https://github.com/JuanenRac/HYDRA-UMC-WATCH)** — 带有触觉提醒模式与配对手机语音中继的 WearOS 伴侣应用(尚未在实体手表上运行)。
- **[HYDRA-UMC-CONNECTOR-HUB](https://github.com/JuanenRac/HYDRA-UMC-CONNECTOR-HUB)** — 外部适配器能力目录，设计上仅支持 GET。
- **[URTC-SMART-RACK](https://github.com/JuanenRac/URTC-SMART-RACK)** — 用于板卡安装机架的固件，具有真实的工具 ID 解码与 Smart Idle 预热逻辑。
- **[URTC-VISION-TOOL](https://github.com/JuanenRac/URTC-VISION-TOOL)** — 固件加上一个真实的 Python 视觉伴侣程序，用于热成像/RGB 检测工具头。

## 📚 文档

更多阅读：

* **[docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md)** — 每个子命令、其参数以及退出码契约。
* **[docs/CONFIG_SCHEMA.md](docs/CONFIG_SCHEMA.md)** — `HostProfile`/`ToolchainPolicy`/`TaskPolicy` 的真实 JSON 结构。
* **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)** — 目的、两种工作模式、初始范围与磁盘布局。
* **[docs/OPS_INTEGRATION.md](docs/OPS_INTEGRATION.md)** — 完整的 17 项关系图谱与状态归属表。
* [生态系统的安全基线](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/SECURITY_BASELINE.md)
* [生态系统的威胁模型](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/THREAT_MODEL.md)
* [本仓库的更新日志](CHANGELOG.md)
* [本仓库的许可证](LICENSE.md)

## 🤝 参与贡献与社区

* 提交 pull request 之前，请运行 `HYDRA_UMC_CI=1 py -3 tools/ci_validate.py`（或 `HYDRA_UMC_CI=1 python3 tools/ci_validate.py`）：它必须输出 `CI_VALIDATION=PASS`。此检查不要运行 `build.sh` 或 `build.bat`；构建不是检查。
* 八个 README 由 HYDRA-UMC-DOCS 中的同一个源生成；请勿手工编辑。修改源文件，再用 `tools/make_readmes.py` 重新生成。
* 不要在 README 中声称尚未运行过的内容：属实时请写“仅模拟”或“尚未在硬件上试过”。
* 请参阅 [CONTRIBUTING.md](CONTRIBUTING.md)、[行为准则](CODE_OF_CONDUCT.md)、[SECURITY.md](SECURITY.md) 和 [SUPPORT.md](SUPPORT.md)。

## 👤 作者

**JuanenRac (Electro Hobby 3D)** · electrohobby3d@gmail.com

## 📜 许可证

GPL-3.0-or-later - [LICENSE](LICENSE).
