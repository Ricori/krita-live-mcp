# Krita Live MCP

<p align="center">
  <strong>简体中文</strong> | <a href="README.en.md">English</a>
</p>

通过 MCP 客户端直接在桌面版 Krita 可见窗口中逐笔绘画。你可以实时观看每一笔落在画布上、在图层面板检查分层进度，并在完成后直接手动继续编辑 `.kra` 源文件。内置四个可重画示例，涵盖眼睛练习、红稿勾线与分层上色，运行时无需图像生成服务。

<p align="center">
  <a href="artwork/Blue-Star-demo.mp4">
    <img src="artwork/Blue-Star-demo.gif" width="58%" alt="GPT-6.3 在 Krita 中实时绘制蓝星（点击观看高清 MP4）">
  </a>
  <img src="artwork/Blue-Star.png" width="33%" alt="蓝星 — 由 GPT-6.3 绘制">
</p>
<p align="center">
  <sub><strong>Blue Star · 蓝星</strong> — 由 <strong>GPT-6.3</strong> 通过 Krita Live MCP 在桌面 Krita 中实时分层绘制 · <a href="artwork/Blue-Star-demo.mp4">观看高清原视频 (MP4)</a></sub>
</p>

## 快速开始

### Windows 一键安装

**[下载完整 ZIP](https://github.com/Ricori/krita-live-mcp/archive/refs/heads/main.zip)**，解压到打算长期使用的目录。请保留整个目录，Codex 会通过绝对路径调用这里的服务。

1. 确认已安装桌面版 **Krita**、**Python 3.11+** 和 **Codex CLI**，终端中可以正常运行 `python --version` 和 `codex --version`。
2. 保存作品，退出所有 Krita 实例，双击根目录的 **[Install.cmd](Install.cmd)**（也可在该目录执行 `python -B install.py`）。无需单独下载插件，也不需要 `pip` 或 `uv`。
3. 提示安装成功后，打开 Krita 并重启 Codex。你可以直接双击 [ReplaySummer.cmd](ReplaySummer.cmd) 观看彩色头像重画，或在 Codex 中输入：「用 `krita_live` 新建画布，分层画一只动漫眼睛」。

[install.py](install.py) 直接调用仓库内置的桥接安装器，将插件装入当前用户的 `%APPDATA%\krita\pykrita`，在 `%LOCALAPPDATA%\kritarc` 中启用插件（修改已有设置前会生成带时间戳的备份），随后执行离线检查、验证 6 个 MCP 工具，并在当前用户的 Codex 中新增或更新 `krita_live` 服务（其他 MCP 服务保留不变）。

首次安装会将默认作品目录设为 `%USERPROFILE%\Krita Work`。重复安装会保留已有配置中的令牌和允许目录；如果只有旧版 `~/.krita-codex-mcp/config.json`，脚本会沿用允许目录并在新版配置中生成独立令牌，旧文件保持不变。Codex 配置仅记录配置文件路径，不写入令牌。

**验证与维护**（在仓库根目录执行）：

~~~powershell
# 查看 Codex 中的服务注册信息
codex mcp get krita_live

# 打开 Krita 后验证实时连接（会创建临时文档测试绘画和导出）
python -B install.py --check
~~~

移动仓库目录后请退出 Krita 并重新运行安装脚本。如需移除 Codex 注册，运行 `codex mcp remove krita_live`。桥接插件可能被其他客户端共用，卸载步骤见[维护说明](docs/windows-installation.md#update-migration-and-uninstall)。

已完成一键安装的用户可以直接跳到[重画示例](#replay)。

本项目在 Windows、Krita 5.3.3 与 Python 3.12 环境下实测通过，实时重画脚本仅依赖 Python 标准库。

### 仓库结构

本仓库直接整合了完整的 Krita 桌面桥接插件、共享协议、MCP 服务、安装器与测试套件，独立维护，无需初始化子模块或额外下载外部插件源码。桥接基础代码源自 [cyyprezz/krita-codex-mcp](https://github.com/cyyprezz/krita-codex-mcp)，遵循 [MIT 许可](LICENSE)。

| 组件 | 仓库内入口 |
| --- | --- |
| 桌面 Krita 插件 | [krita-plugin](krita-plugin/) |
| 轻量实时 MCP 服务 | [server.py](server.py) · [bridge.py](bridge.py) · [install.py](install.py) |
| 完整 MCP 服务与安装工具 | [src/krita_codex_mcp](src/krita_codex_mcp/) · [installer](src/krita_codex_mcp/installer/) |
| 共享协议和测试 | [src/krita_codex_protocol](src/krita_codex_protocol/) · [tests](tests/) |
| 文档 | [Windows 安装指南](docs/windows-installation.md) · [Linux 安装指南](docs/linux-installation.md) · [工具参考](docs/tool-reference.md) |

### Windows 手动安装（可选）

如果希望直接使用内置安装器命令行（例如自定义多个允许目录或独立调试），可以在仓库根目录执行以下命令：

1. 安装 Python 3.12。若没有 `uv`，运行 `winget install --id=astral-sh.uv -e` 并重新打开终端。
2. 保存作品并退出 Krita，创建专用输出目录并安装插件：

~~~powershell
$work = Join-Path $HOME 'Krita Work'
New-Item -ItemType Directory -Path $work -Force | Out-Null
uv run --project . --locked --no-dev krita-codex-install install --allowed-root "$work"
~~~

3. 在 Krita 的 **设置 → 配置 Krita → Python 插件管理器** 中勾选 **Krita Codex Bridge**，完全退出并重新打开 Krita。
4. 保持 Krita 运行，执行连接检查（会创建临时文档并验证绘画和导出能力）：

~~~powershell
uv run --project . --locked --no-dev krita-codex-install check
~~~

### 配置路径说明

[bridge.py](bridge.py) 按以下顺序查找配置文件：`KRITA_LIVE_CONFIG`、`KRITA_CODEX_CONFIG`、`%LOCALAPPDATA%\krita-codex-mcp\config.json` 和旧版 `$HOME\.krita-codex-mcp\config.json`。如果环境变量指向自定义路径，一键安装脚本会停止以避免覆盖现有配置，请改用手动方式。以下命令可在当前终端显式选择新版默认配置文件（请勿分享令牌或提交个人配置）：

~~~powershell
$cfg = Join-Path $env:LOCALAPPDATA 'krita-codex-mcp\config.json'
if (Test-Path -LiteralPath $cfg) { $env:KRITA_LIVE_CONFIG = $cfg }
~~~

当前窗口设置的环境变量仅对该窗口启动的子进程生效。如需从资源管理器双击 `.cmd` 脚本，请在 Windows 用户环境变量中将 `KRITA_LIVE_CONFIG` 设为同一文件的完整路径，然后重新打开程序。

<a id="replay"></a>

### 重画示例

打开 Krita，确认存在画笔预设 **b) Basic-5 Size**。在仓库根目录运行下方命令，或双击对应的 Windows 脚本。示例会启动独立的 MCP 子进程，无需打开 Codex。

| 作品 | Windows 快捷脚本 | Python 命令 |
| --- | --- | --- |
| Amber · 琥珀色眼睛 | [Replay.cmd](Replay.cmd) | `python -B eye.py` |
| Hoshi · 星形发卡少女 | [ReplayPortrait.cmd](ReplayPortrait.cmd) | `python -B portrait.py` |
| Summer Signal · 夏日星讯 | [ReplaySummer.cmd](ReplaySummer.cmd) | `python -B summer.py` |
| Blue Star · 蓝星（GPT-6.3 绘制） | — | `python -B blue_star.py` |

每次只运行一个示例，并在绘制期间保持新画布处于活动状态。脚本会自动新建文档并保存带时间戳的 `.kra` 和 `.png` 文件。按 `Ctrl+C` 可中断，未完成的作品请手动另存。眼睛示例支持通过 `python -B eye.py --delay 1.5` 放慢节奏。彩色头像完成后，隐藏 `03` 及以上的上色层，保留底纸并显示 `01` 红稿或 `02` 铅笔稿，即可查看起稿过程。

顶部展示的视频和成稿均由 **GPT-6.3** 在 Krita 中实时绘制，可通过 `blue_star.py` 重放。

## 手动接入 Codex（可选）

在仓库根目录运行以下 PowerShell 命令，然后重启 Codex。其他支持 stdio 的 MCP 客户端可使用 Python 启动 [server.py](server.py)（参数为 `-B` 和脚本绝对路径）。

~~~powershell
$python = (Get-Command python.exe).Source
$server = (Resolve-Path .\server.py).Path
if ($env:KRITA_LIVE_CONFIG) {
    codex mcp add krita_live --env "KRITA_LIVE_CONFIG=$env:KRITA_LIVE_CONFIG" -- "$python" -B "$server"
} else {
    codex mcp add krita_live -- "$python" -B "$server"
}
codex mcp get krita_live
~~~

| MCP 工具 | 说明 |
| --- | --- |
| `live_new` | 新建可见的 RGBA 画布，并返回文档 ID。 |
| `live_layer` | 新建绘画图层，并返回图层 ID。 |
| `live_pen` | 绘制 2–160 个 `[x, y, pressure]` 采样点的压感折线（压力 `0–1`，延迟 `0–250 ms`）。 |
| `live_ink` | 使用十六进制颜色填充 3–512 个点组成的闭合轮廓。 |
| `live_view` | 返回最长边不超过 800 px 的画布 PNG 预览图。 |
| `live_save` | 以不重复的文件名保存一对 `.kra` 与 `.png` 文件。 |

## 实现与保存机制

后续绘制调用均通过 `live_new` 和 `live_layer` 返回的 ID 指定目标。头像脚本利用三次贝塞尔曲线构造渐细轮廓，并分段通过 `live_ink` 填充；眼睛示例同时使用 `live_pen` 绘制压感线条。因此一笔可能对应多个撤销步骤。

Krita 会先将原件保存到桥接配置中的第一个允许目录，服务再将 `.kra` 和 `.png` 各复制一份到仓库下的 `artwork/` 目录。之后在 Krita 窗口中继续编辑只会更新原件。示例展示文件随仓库提供，重画生成的新文件默认由 Git 忽略。

本项目的 [MCP 服务](server.py) 通过本机 HTTP 接口与仓库内置的 Krita 桥接插件（[krita-plugin](krita-plugin/)）通信。遇到连接问题时，请依次检查 Krita 运行状态、插件版本、配置路径和允许保存的目录。

## 排错

| 现象 | 检查方法 |
| --- | --- |
| 找不到 `config.json` | 确认已安装桥接插件，并检查终端与 Codex 服务是否使用同一份配置路径。 |
| 连接被拒绝或返回 `401` | 重启 Krita，检查插件是否已启用、客户端与插件是否共用同一配置，再运行 `python -B install.py --check`。 |
| 检查返回 `limited` | 查看报告中受影响的能力项，尤其是原生绘画、图层、预览与保存导出。 |
| 保存失败 | 检查第一个允许目录是否存在、是否可写，以及文件名是否重复。 |

升级、迁移配置或卸载插件前，请阅读[维护说明](docs/windows-installation.md#update-migration-and-uninstall)。
