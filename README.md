# Krita Live MCP

Draw directly in a visible Krita window from an MCP client. Watch the strokes appear, inspect the layers, then keep editing the KRA file by hand.

用 MCP 在桌面版 Krita 中逐笔绘画。自带三个可重画示例，从眼睛练习、红稿勾线到分层上色。每个示例都会新建文档，运行时无需图像生成服务。

<p align="center">
  <img src="artwork/Hoshi-First-Light.png" width="44%" alt="Hoshi — ink portrait">
  <img src="artwork/Summer-Signal.png" width="44%" alt="Summer Signal — color portrait">
</p>

## Quick start · 快速开始

Tested on Windows with Krita 5.3.3, Python 3.12 and the [krita-codex-mcp](https://github.com/cyyprezz/krita-codex-mcp) bridge plugin 0.2.0. The plugin is a separate dependency. The Python scripts use only the standard library.

### 上游桥接插件 · Upstream bridge

本仓库收录了 [上游 README](docs/upstream/README.md)、[Windows 安装指南](docs/upstream/windows-installation.md) 和 [MIT 许可](docs/upstream/LICENSE)。原文来自 [cyyprezz/krita-codex-mcp 的固定提交 f2ca27a](https://github.com/cyyprezz/krita-codex-mcp/tree/f2ca27a6872bdc7fe2267c485d5fa62fbb68c2a7)，版权归 Nicklas Desens 所有。许可文件适用于该目录中的上游材料。

Krita Live 使用上游的 **Krita Codex Bridge** 插件。上游指南第 1 至 3 步负责安装、启用和验证插件。第 4 步用于接入上游自己的 MCP 服务，运行本项目时可以跳过。已有可用插件的用户可直接检查配置路径。

### Windows 首次安装

以下 PowerShell 命令沿用上游文档的 **0.2.2** 版本。本项目示例实测使用 **0.2.0**，尚未在 0.2.2 上完整重画。已有安装请使用与插件匹配的版本运行检查。

1. 安装 Python 3.12。若没有 `uvx`，运行 `winget install --id=astral-sh.uv -e` 并重新打开终端。
2. 保存作品并退出 Krita，创建专用输出目录，安装插件。

~~~powershell
$work = Join-Path $HOME 'Krita Work'
New-Item -ItemType Directory -Path $work -Force | Out-Null
uvx --from "krita-codex-mcp==0.2.2" krita-codex-install install --allowed-root "$work"
~~~

3. 在 Krita 的 **设置 → 配置 Krita → Python 插件管理器** 中勾选 **Krita Codex Bridge**，完全退出并重新打开 Krita。
4. 保持 Krita 运行，执行连接检查。检查会创建临时文档并验证绘画和导出能力。

~~~powershell
uvx --from "krita-codex-mcp==0.2.2" krita-codex-install check
~~~

### 配置路径与重画

[bridge.py](bridge.py) 默认读取 `$HOME\.krita-codex-mcp\config.json`。若插件使用上游 Windows 安装器的 LocalAppData 路径，在同一 PowerShell 窗口运行以下命令。请使用插件实际读取的配置，不要复制令牌或把配置提交到 Git。

~~~powershell
$cfg = Join-Path $env:LOCALAPPDATA 'krita-codex-mcp\config.json'
if (Test-Path -LiteralPath $cfg) { $env:KRITA_LIVE_CONFIG = $cfg }
~~~

当前窗口设置的变量只传给它启动的子进程。如需从资源管理器双击脚本，可在 Windows 用户环境变量中将 `KRITA_LIVE_CONFIG` 设为同一文件的完整路径，然后重新打开程序。

打开 Krita，确认存在画笔预设 **b) Basic-5 Size**。在仓库根目录选择下方命令，或双击对应的 Windows 脚本。示例会启动独立的 MCP 子进程，不需要 Codex。

| Artwork | Windows | Python |
| --- | --- | --- |
| [Amber · 琥珀色眼睛](artwork/Amber-20261212-204631.png) | [Replay.cmd](Replay.cmd) | python -B eye.py |
| Hoshi · 星形发卡少女 | [ReplayPortrait.cmd](ReplayPortrait.cmd) | python -B portrait.py |
| Summer Signal · 夏日星讯 | [ReplaySummer.cmd](ReplaySummer.cmd) | python -B summer.py |

Run one demo at a time. Keep its canvas active while it paints. The scripts create new documents and save timestamped KRA and PNG files. The previews above show two different drawings.

绘制期间请保持新画布处于活动状态。按 Ctrl+C 可中断，未完成的作品请手动另存。眼睛示例支持用 **python -B eye.py --delay 1.5** 放慢节奏。彩色头像完成后，隐藏 03 至 17 层，保留 00 纸张并显示 01 红稿或 02 铅笔稿，可以查看起稿过程。

## Connect to Codex · 接入 Codex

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

本项目的 [MCP 服务](server.py) 通过本机 HTTP 接口调用独立安装的 [cyyprezz/krita-codex-mcp](https://github.com/cyyprezz/krita-codex-mcp) 插件。遇到连接问题时，先检查 Krita、插件版本、配置路径和允许保存的目录。

## Troubleshooting · 排错

| 现象 | 检查方法 |
| --- | --- |
| 找不到 config.json | 确认已安装上游桥接插件，检查启动脚本的终端或 Codex 服务是否使用正确的配置路径。 |
| 连接被拒绝或返回 401 | 重启 Krita，检查插件是否启用、客户端和插件是否使用同一份配置，再运行对应版本的 check。 |
| 检查返回 limited | 查看报告中受影响的工具，尤其是原生绘画、图层、预览与保存。 |
| 保存失败 | 检查第一个允许目录是否存在且可写，文件名是否重复。 |

升级、迁移配置或卸载插件前，请阅读[上游维护说明](docs/upstream/windows-installation.md#update-migration-and-uninstall)。
