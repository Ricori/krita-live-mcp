# Krita Live MCP

<p align="center">
  <strong>English</strong> | <a href="README.zh-CN.md">简体中文</a>
</p>

Draw directly in a visible desktop Krita window from an MCP client. Watch strokes appear live on the canvas, inspect every layer in Krita, and keep editing the resulting `.kra` file by hand. Ships with four replayable examples—from an eye study to red-sketch linework and layered coloring—with no image-generation API required.

<p align="center">
  <a href="artwork/Blue-Star-demo.mp4">
    <img src="artwork/Blue-Star-demo.gif" width="58%" alt="GPT-6.3 live painting Blue Star in Krita (click for HD MP4)">
  </a>
  <img src="artwork/Blue-Star.png" width="33%" alt="Blue Star — painted by GPT-6.3">
</p>
<p align="center">
  <sub><strong>Blue Star</strong> — Painted live in Krita by <strong>GPT-6.3</strong> via Krita Live MCP · <a href="artwork/Blue-Star-demo.mp4">Watch full HD video (MP4)</a></sub>
</p>

## Quick Start

### One-Click Windows Installation

**[Download the repository ZIP](https://github.com/Ricori/krita-live-mcp/archive/refs/heads/main.zip)** and extract it to a permanent folder. Keep the entire directory intact, as Codex invokes the MCP server using its absolute path.

1. Make sure desktop **Krita**, **Python 3.11+**, and the **Codex CLI** are installed and available on `PATH` (`python --version` and `codex --version` should work).
2. Save your work, close all running Krita instances, and double-click **[Install.cmd](Install.cmd)** in the repository root (or run `python -B install.py`). No separate plugin download, `pip`, or `uv` is required.
3. Once installation completes, reopen Krita and restart Codex. You can immediately double-click [ReplaySummer.cmd](ReplaySummer.cmd) to watch a portrait painted live, or ask Codex: *"Use `krita_live` to create a new canvas and paint an anime eye in layers."*

[install.py](install.py) invokes the bundled bridge installer directly. It installs the plugin into `%APPDATA%\krita\pykrita`, enables it in `%LOCALAPPDATA%\kritarc` (creating a timestamped backup before modifying existing settings), runs an offline verification check, validates the 6 MCP tools, and registers or updates the `krita_live` server in Codex while keeping all other MCP servers untouched.

On a first-time install, the workspace output directory defaults to `%USERPROFILE%\Krita Work`. Reinstalling preserves the existing token and allowed directories. If only a legacy `~/.krita-codex-mcp/config.json` exists, the installer reuses its allowed directories and generates a new token in the current config without modifying the legacy file. The Codex configuration stores only the config file path, never the bearer token.

**Verification & Maintenance** — run from the repository root:

~~~powershell
# Inspect Codex MCP registration
codex mcp get krita_live

# Verify the live Krita connection (uses a temporary document to test drawing & export)
python -B install.py --check
~~~

If you move the repository, close Krita and re-run the installer. To remove the Codex registration, run `codex mcp remove krita_live`. Because the bridge plugin may be shared with other clients, see the [maintenance guide](docs/windows-installation.md#update-migration-and-uninstall) for uninstall steps.

Already finished one-click setup? Jump straight to [Replayable Examples](#replay).

Tested on Windows with Krita 5.3.3 and Python 3.12. The live replay scripts use only the Python standard library.

### Repository Layout

This repository bundles and self-maintains the Krita desktop bridge plugin, shared protocol, installer, MCP server, and test suite in one place—no submodules or external plugin downloads needed. The bridge foundation is derived from [cyyprezz/krita-codex-mcp](https://github.com/cyyprezz/krita-codex-mcp) under the [MIT License](LICENSE).

| Component | Location |
| --- | --- |
| Krita desktop plugin | [krita-plugin](krita-plugin/) |
| Lightweight Live MCP server | [server.py](server.py) · [bridge.py](bridge.py) · [install.py](install.py) |
| Full MCP server & installer CLI | [src/krita_codex_mcp](src/krita_codex_mcp/) · [installer](src/krita_codex_mcp/installer/) |
| Shared protocol & tests | [src/krita_codex_protocol](src/krita_codex_protocol/) · [tests](tests/) |
| Documentation | [Windows Install](docs/windows-installation.md) · [Linux Install](docs/linux-installation.md) · [Tool Reference](docs/tool-reference.md) |

### Manual Windows Installation (Optional)

If you prefer calling the bundled installer CLI directly (for example, to configure multiple allowed roots or debug independently), run these commands from the repository root:

1. Install Python 3.12. If you do not have `uv`, run `winget install --id=astral-sh.uv -e` and reopen your terminal.
2. Save your work, close Krita, create an output directory, and install the plugin:

~~~powershell
$work = Join-Path $HOME 'Krita Work'
New-Item -ItemType Directory -Path $work -Force | Out-Null
uv run --project . --locked --no-dev krita-codex-install install --allowed-root "$work"
~~~

3. In Krita, go to **Settings → Configure Krita → Python Plugin Manager**, check **Krita Codex Bridge**, then fully quit and reopen Krita.
4. Keep Krita open and run the connection check (creates a temporary document to verify drawing and export):

~~~powershell
uv run --project . --locked --no-dev krita-codex-install check
~~~

### Configuration Path Resolution

[bridge.py](bridge.py) searches for bridge configuration in this order: `KRITA_LIVE_CONFIG`, `KRITA_CODEX_CONFIG`, `%LOCALAPPDATA%\krita-codex-mcp\config.json`, and legacy `$HOME\.krita-codex-mcp\config.json`. If either environment variable points to a custom path, the one-click installer stops to avoid overwriting your setup—use manual configuration instead. To explicitly select the default config file in PowerShell (never share tokens or commit personal configs):

~~~powershell
$cfg = Join-Path $env:LOCALAPPDATA 'krita-codex-mcp\config.json'
if (Test-Path -LiteralPath $cfg) { $env:KRITA_LIVE_CONFIG = $cfg }
~~~

Variables set in the current terminal apply only to its child processes. To apply the setting when double-clicking `.cmd` scripts from File Explorer, set `KRITA_LIVE_CONFIG` in your Windows User Environment Variables and reopen the program.

<a id="replay"></a>

### Replayable Examples

Open Krita and confirm the brush preset **b) Basic-5 Size** is available. Run a command below from the repository root or double-click the corresponding `.cmd` script. Each example launches its own MCP subprocess and does not require Codex.

| Artwork | Windows | Python |
| --- | --- | --- |
| Amber (eye study) | [Replay.cmd](Replay.cmd) | `python -B eye.py` |
| Hoshi (ink portrait) | [ReplayPortrait.cmd](ReplayPortrait.cmd) | `python -B portrait.py` |
| Summer Signal (color portrait) | [ReplaySummer.cmd](ReplaySummer.cmd) | `python -B summer.py` |
| Blue Star (painted by GPT-6.3) | — | `python -B blue_star.py` |

Run one demo at a time and keep its canvas active while it paints. The scripts create new documents and save timestamped `.kra` and `.png` files. Press `Ctrl+C` to interrupt (save incomplete work manually if desired). The eye study supports slowing down strokes with `python -B eye.py --delay 1.5`. After a color portrait finishes, hide layers `03` and above while showing `01` (red gesture) or `02` (pencil) to inspect the underdrawing.

The showcase video and artwork above were painted live in Krita by **GPT-6.3** and can be replayed with `blue_star.py`.

## Connect to Codex Manually (Optional)

Run the following PowerShell commands from the repository root, then restart Codex. Other stdio-compatible MCP clients can launch [server.py](server.py) with Python using `-B` and the absolute path to the script.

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

| MCP Tool | Purpose |
| --- | --- |
| `live_new` | Create a visible RGBA canvas and return its document ID. |
| `live_layer` | Create a paint layer and return its layer ID. |
| `live_pen` | Draw a polyline with 2–160 samples of `[x, y, pressure]` (pressure `0–1`, delay `0–250 ms`). |
| `live_ink` | Fill a closed outline of 3–512 points with a hex color. |
| `live_view` | Return a PNG preview up to 800 px on each side. |
| `live_save` | Save a `.kra` and `.png` pair using a fresh filename stem. |

## How It Works

Subsequent drawing calls pass the IDs returned by `live_new` and `live_layer`. Portrait scripts construct tapered shapes from cubic Bézier curves and send filled segments via `live_ink`, while the eye demo also uses pressure-sensitive strokes via `live_pen`. A single stroke may create multiple undo steps.

Krita saves the original `.kra` and `.png` files into the first allowed directory in your bridge configuration, and the server copies both into the repository's `artwork/` folder. Further edits inside Krita update the original file. Generated replay outputs in `artwork/` are ignored by Git by default.

[server.py](server.py) communicates over localhost HTTP with the bundled Krita bridge plugin ([krita-plugin](krita-plugin/)). If connection issues occur, check Krita, plugin version, config path, and allowed output directories.

## Troubleshooting

| Symptom | What to Check |
| --- | --- |
| `config.json` not found | Ensure the bridge plugin is installed and both your terminal and Codex use the same config path. |
| Connection refused or `401` | Restart Krita, verify the plugin is enabled, confirm client and plugin share the same config, and run `python -B install.py --check`. |
| Check reports `limited` | Inspect the reported capabilities—especially native drawing, layers, preview, and save/export. |
| Save failed | Verify the first allowed root exists, is writable, and does not already contain a file with the same name. |

Before upgrading, migrating configurations, or uninstalling the plugin, see the [maintenance guide](docs/windows-installation.md#update-migration-and-uninstall).
