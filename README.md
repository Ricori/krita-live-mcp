# Krita Live MCP

Draw directly in a visible Krita window from an MCP client. Watch the strokes appear, inspect the layers, then keep editing the KRA file by hand.

用 MCP 在桌面版 Krita 中逐笔绘画。自带三个可重画示例，从眼睛练习、红稿勾线到分层上色。每个示例都会新建文档，运行时无需图像生成服务。

<p align="center">
  <img src="artwork/Hoshi-First-Light.png" width="44%" alt="Hoshi — ink portrait">
  <img src="artwork/Summer-Signal.png" width="44%" alt="Summer Signal — color portrait">
</p>

## Quick start · 快速开始

Tested on Windows with Krita 5.3.3, Python 3.12 and the [krita-codex-mcp](https://github.com/cyyprezz/krita-codex-mcp) bridge plugin 0.2.0. The plugin is a separate dependency. The Python scripts use only the standard library.

1. 按 [上游项目的 Windows 安装说明](https://github.com/cyyprezz/krita-codex-mcp#installation) 安装并启用 **kritacodexbridge**，指定允许保存作品的目录。重启 Krita，运行上游的连接检查。仅运行示例时无需注册上游 MCP 服务。
2. [bridge.py](bridge.py) 默认读取用户目录下的 `.krita-codex-mcp/config.json`。若插件使用其他配置位置，将环境变量 KRITA_LIVE_CONFIG 指向同一份配置文件。请勿分享该文件或访问令牌。
3. 打开 Krita，确认存在画笔预设 **b) Basic-5 Size**。在仓库根目录选择下方命令，或双击对应的 Windows 脚本。示例会启动独立的 MCP 子进程，不需要 Codex。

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
codex mcp add krita_live -- (Get-Command python.exe).Source -B (Resolve-Path .\server.py).Path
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
