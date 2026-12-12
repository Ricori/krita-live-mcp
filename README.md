# Krita Live MCP

Draw directly in a visible Krita window from an MCP client. Watch the strokes appear, inspect the layers, then keep editing the KRA file by hand.

用 MCP 在桌面版 Krita 中逐笔绘画。自带四个可重画示例，从眼睛练习、红稿勾线到分层上色。每个示例都会新建文档，运行时无需图像生成服务。

<p align="center">
  <a href="artwork/Blue-Star-demo.mp4">
    <img src="artwork/Blue-Star-demo.gif" width="58%" alt="GPT-6.3 live painting Blue Star in Krita (click for HD MP4)">
  </a>
  <img src="artwork/Blue-Star.png" width="33%" alt="Blue Star — painted by GPT-6.3">
</p>
<p align="center">
  <sub><strong>Blue Star · 蓝星</strong> — Painted live in Krita by <strong>GPT-6.3</strong> via Krita Live MCP（由 <strong>GPT-6.3</strong> 实时分层绘制） · <a href="artwork/Blue-Star-demo.mp4">观看高清原视频 (MP4)</a></sub>
</p>

## Quick start · 快速开始

### Windows 一键安装

**[下载完整 ZIP](https://github.com/Ricori/krita-live-mcp/archive/refs/heads/main.zip)**，解压到打算长期使用的目录。请保留整个目录，Codex 会通过绝对路径调用这里的服务。

1. 确认已安装桌面版 Krita、Python 3.11+ 和 Codex CLI。终端应能运行 `python --version` 和 `codex --version`。
2. 保存作品，退出所有 Krita 实例，双击根目录的 **[Install.cmd](Install.cmd)**。也可在该目录执行 `python -B install.py`。
3. 提示安装成功后，打开 Krita 并重启 Codex。可以直接双击 [ReplaySummer.cmd](ReplaySummer.cmd) 重画彩色头像，或在 Codex 中输入「用 krita_live 新建画布，分层画一只动漫眼睛」。

**Windows:** Extract the entire repository, close Krita and double-click **Install.cmd**. Requires desktop Krita, Python 3.11+ and the Codex CLI on PATH. Reopen Krita and restart Codex. No separate plugin download, pip or uv is needed.

[安装脚本](install.py) 直接调用仓库内置的桥接安装器。它把插件装入当前用户的 `%APPDATA%\krita\pykrita`，在 `%LOCALAPPDATA%\kritarc` 中启用插件，修改已有设置前会生成带时间戳的备份。随后脚本执行离线检查，验证 6 个工具，并在当前用户的 Codex 中新增或更新同名服务 `krita_live`。其他 MCP 服务保留。

首次安装将作品目录设为 `%USERPROFILE%\Krita Work`。重装保留新版配置中的令牌和允许目录。如果只有旧版 `.krita-codex-mcp/config.json`，脚本会沿用允许目录并为新版生成独立令牌，旧文件保持不变。Codex 配置只记录配置文件路径，不写入令牌。

**验证与维护**。在仓库目录中按需执行以下命令。

~~~powershell
# 查看注册信息
codex mcp get krita_live
# 打开 Krita 后验证实时连接。会使用临时文档测试绘画和导出。
python -B install.py --check
~~~

移动仓库后请退出 Krita 并重新运行安装脚本。若需移除 Codex 注册，运行 `codex mcp remove krita_live`。桥接插件可能由其他客户端共用，卸载方法见[维护说明](docs/windows-installation.md#update-migration-and-uninstall)。

下文提供手动安装和示例用法。已完成一键安装的用户可以跳到[重画示例](#replay)。

Tested on Windows with Krita 5.3.3 and Python 3.12. This repository integrates and self-maintains the Krita desktop bridge plugin, shared protocol, installer, and MCP server (originally forked from [cyyprezz/krita-codex-mcp](https://github.com/cyyprezz/krita-codex-mcp) under the [MIT License](LICENSE)). Install and enable the bridge in Krita before running the examples. The Live scripts use only the Python standard library.

### 仓库结构 · Repository layout

本仓库直接包含完整的 Krita 桌面桥接插件、共享协议、MCP 服务、安装器与测试，独立维护，无需初始化子模块或额外下载外部插件源码。桥接基础代码源自 [cyyprezz/krita-codex-mcp](https://github.com/cyyprezz/krita-codex-mcp)，遵循 [MIT 许可](LICENSE)。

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
2. 保存作品并退出 Krita，创建专用输出目录，安装插件。

~~~powershell
$work = Join-Path $HOME 'Krita Work'
New-Item -ItemType Directory -Path $work -Force | Out-Null
uv run --project . --locked --no-dev krita-codex-install install --allowed-root "$work"
~~~

3. 在 Krita 的 **设置 → 配置 Krita → Python 插件管理器** 中勾选 **Krita Codex Bridge**，完全退出并重新打开 Krita。
4. 保持 Krita 运行，执行连接检查。检查会创建临时文档并验证绘画和导出能力。

~~~powershell
uv run --project . --locked --no-dev krita-codex-install check
~~~

### 配置路径与重画

[bridge.py](bridge.py) 按顺序检查 `KRITA_LIVE_CONFIG`、`KRITA_CODEX_CONFIG`、`%LOCALAPPDATA%\krita-codex-mcp\config.json` 和旧版 `$HOME\.krita-codex-mcp\config.json`。如果环境变量指向自定义路径，一键安装会停止，请使用手动配置。下面的命令可以显式选择新版默认文件。请勿分享令牌或提交个人配置。

~~~powershell
$cfg = Join-Path $env:LOCALAPPDATA 'krita-codex-mcp\config.json'
if (Test-Path -LiteralPath $cfg) { $env:KRITA_LIVE_CONFIG = $cfg }
~~~

当前窗口设置的变量只传给它启动的子进程。如需从资源管理器双击脚本，可在 Windows 用户环境变量中将 `KRITA_LIVE_CONFIG` 设为同一文件的完整路径，然后重新打开程序。

<a id="replay"></a>

### 重画示例

打开 Krita，确认存在画笔预设 **b) Basic-5 Size**。在仓库根目录选择下方命令，或双击对应的 Windows 脚本。示例会启动独立的 MCP 子进程，不需要 Codex。

| Artwork | Windows | Python |
| --- | --- | --- |
| Amber · 琥珀色眼睛 | [Replay.cmd](Replay.cmd) | python -B eye.py |
| Hoshi · 星形发卡少女 | [ReplayPortrait.cmd](ReplayPortrait.cmd) | python -B portrait.py |
| Summer Signal · 夏日星讯 | [ReplaySummer.cmd](ReplaySummer.cmd) | python -B summer.py |
| Blue Star · 蓝星（GPT-6.3 绘制） | — | python -B blue_star.py |

Run one demo at a time. Keep its canvas active while it paints. The scripts create new documents and save timestamped KRA and PNG files. The showcase video and artwork above were painted live in Krita by **GPT-6.3** and can be replayed with `blue_star.py`.

绘制期间请保持新画布处于活动状态。按 Ctrl+C 可中断，未完成的作品请手动另存。眼睛示例支持用 **python -B eye.py --delay 1.5** 放慢节奏。彩色头像完成后，隐藏 03 至 17 层，保留 00 纸张并显示 01 红稿或 02 铅笔稿，可以查看起稿过程。

## Connect to Codex · 手动接入 Codex（可选）

在仓库根目录运行以下 PowerShell 命令，然后重启 Codex。其他支持 stdio 的客户端可用 Python 启动 [server.py](server.py)，参数为 -B 和脚本绝对路径。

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

| MCP tool | Purpose |
| --- | --- |
| live_new | Create a visible RGBA canvas and return its document ID. |
| live_layer | Create a paint layer and return its layer ID. |
| live_pen | Draw a polyline with 2–160 samples of [x, y, pressure], pressure 0–1 and delay 0–250 ms. |
| live_ink | Fill a closed outline of 3–512 points with a hex color. |
| live_view | Return a PNG preview up to 800 px on each side. |
| live_save | Save a KRA and PNG pair using a fresh filename stem. |

## How it works · 实现与保存

Use the IDs returned by live_new and live_layer for subsequent strokes. The portrait scripts build tapered outlines from cubic Bézier curves and send them in segments via live_ink. The eye demo also uses pressure-controlled lines via live_pen. One stroke can take multiple undo steps.

Krita 先将原件写入桥接配置的第一个允许目录，服务再将 KRA 和 PNG 复制到仓库下的 artwork 目录。继续在 Krita 中编辑只更新原件。示例预览随仓库提供，重画生成的文件默认由 Git 忽略。

本项目的 [MCP 服务](server.py) 通过本机 HTTP 接口调用仓库内置的 Krita 桥接插件（[krita-plugin](krita-plugin/)）。遇到连接问题时，先检查 Krita、插件版本、配置路径和允许保存的目录。

## Troubleshooting · 排错

| 现象 | 检查方法 |
| --- | --- |
| 找不到 config.json | 确认已安装桥接插件，检查启动脚本的终端或 Codex 服务是否使用正确的配置路径。 |
| 连接被拒绝或返回 401 | 重启 Krita，检查插件是否启用、客户端和插件是否使用同一份配置，再运行 `python -B install.py --check`。 |
| 检查返回 limited | 查看报告中受影响的工具，尤其是原生绘画、图层、预览与保存。 |
| 保存失败 | 检查第一个允许目录是否存在且可写，文件名是否重复。 |

升级、迁移配置或卸载插件前，请阅读[维护说明](docs/windows-installation.md#update-migration-and-uninstall)。
