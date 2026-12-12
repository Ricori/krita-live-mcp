"""Install the vendored bridge and register only Krita Live in Codex."""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "upstream" / "krita-codex-mcp" / "src"
if not (SRC / "krita_codex_mcp/installer/cli.py").is_file():
    sys.exit("缺少上游源码，请下载并解压完整仓库。")
sys.path.insert(0, str(SRC))
from krita_codex_mcp.installer.cli import run  # noqa: E402
from krita_codex_mcp.installer.paths import InstallPaths  # noqa: E402
from krita_codex_protocol import BridgeConfig  # noqa: E402


def enable_plugin(rc):
    """Change one KConfig key, preserving unrelated bytes and a backup."""
    original = rc.read_bytes() if rc.exists() else b""
    lines = original.decode("utf-8-sig").splitlines(keepends=True)
    nl = "\r\n" if b"\r\n" in original else "\n"
    section = None
    key = "enable_kritacodexbridge"
    for i, line in enumerate(lines):
        if line.strip().startswith("["):
            section = line.strip()
        elif section == "[python]" and re.match(r"^\s*" + key + r"\s*=", line):
            if line.strip() == key + "=true":
                return
            lines[i] = key + "=true" + nl
            break
    else:
        if lines and not lines[-1].endswith("\n"):
            lines[-1] += nl
        pos = next(
            (i + 1 for i, line in enumerate(lines) if line.strip() == "[python]"), None
        )
        if pos is None:
            lines.append("[python]" + nl)
            pos = len(lines)
        lines.insert(pos, key + "=true" + nl)
    rc.parent.mkdir(parents=True, exist_ok=True)
    if original:
        backup = rc.with_name("kritarc.krita-live-" + str(time.time_ns()) + ".bak")
        shutil.copy2(rc, backup)
        print("设置备份", backup)
    with tempfile.NamedTemporaryFile(dir=rc.parent, delete=False) as tmp:
        tmp.write(
            "".join(lines).encode(
                "utf-8-sig" if original.startswith(b"\xef\xbb\xbf") else "utf-8"
            )
        )
    try:
        os.replace(tmp.name, rc)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def codex_command():
    exe = shutil.which("codex.exe")
    if exe:
        return [exe]
    shim = shutil.which("codex.cmd")
    node = shutil.which("node.exe")
    if shim and node:
        js = Path(shim).parent / "node_modules/@openai/codex/bin/codex.js"
        if js.is_file():
            return [node, str(js)]
    raise RuntimeError(
        "找不到 Codex CLI。请先确保终端可以运行 codex.exe 或全局安装的 Codex CLI。"
    )


def verify_server(config):
    messages = [
        dict(
            id=1,
            method="initialize",
            params=dict(
                protocolVersion="2025-03-26",
                capabilities={},
                clientInfo=dict(name="installer", version="1"),
            ),
        ),
        dict(method="notifications/initialized"),
        dict(id=2, method="tools/list", params={}),
    ]
    result = subprocess.run(
        [sys.executable, "-B", str(ROOT / "server.py")],
        input="".join(json.dumps(dict(jsonrpc="2.0", **m)) + "\n" for m in messages),
        text=True,
        capture_output=True,
        check=True,
        timeout=15,
        env={**os.environ, "KRITA_LIVE_CONFIG": str(config)},
    )
    replies = [json.loads(line) for line in result.stdout.splitlines()]
    names = {t["name"] for t in replies[-1]["result"]["tools"]}
    if names != {
        "live_new",
        "live_layer",
        "live_pen",
        "live_ink",
        "live_view",
        "live_save",
    }:
        raise RuntimeError("MCP 工具列表不完整。")


def install():
    paths = InstallPaths.from_environment()
    config = paths.config_file
    for key in ("KRITA_CODEX_CONFIG", "KRITA_LIVE_CONFIG"):
        if (
            os.getenv(key)
            and Path(os.environ[key]).expanduser().resolve() != config.resolve()
        ):
            raise RuntimeError(
                f"{key} 指向自定义配置。请按 README 手动安装，避免覆盖现有设置。"
            )
    cli = codex_command()
    subprocess.run(
        [*cli, "mcp", "list", "--json"],
        check=True,
        stdout=subprocess.DEVNULL,
        timeout=30,
    )
    args = ["install"]
    if not config.exists():
        legacy = Path.home() / ".krita-codex-mcp/config.json"
        if legacy.is_file():
            # Reuse the same permissions, but leave the old secret file untouched.
            for directory in BridgeConfig.load(legacy).allowed_roots:
                args.extend(["--allowed-root", str(directory)])
            print("沿用旧配置的作品目录，在新版配置中生成独立令牌。")
        else:
            work = Path.home() / "Krita Work"
            work.mkdir(exist_ok=True)
            args.extend(["--allowed-root", str(work)])
    print("正在从仓库安装 Krita Codex Bridge...")
    if run(args) or run(["check", "--offline"]):
        raise RuntimeError("上游安装或离线检查失败，尚未注册 MCP。")
    enable_plugin(Path(os.environ["LOCALAPPDATA"]) / "kritarc")
    verify_server(config)
    subprocess.run(
        [
            *cli,
            "mcp",
            "add",
            "krita_live",
            "--env",
            f"KRITA_LIVE_CONFIG={config}",
            "--",
            sys.executable,
            "-B",
            str(ROOT / "server.py"),
        ],
        check=True,
        timeout=30,
    )
    result = subprocess.run(
        [*cli, "mcp", "get", "krita_live", "--json"],
        check=True,
        capture_output=True,
        timeout=30,
    )
    entry = json.loads(result.stdout)
    transport = entry["transport"]
    if (
        not entry["enabled"]
        or transport["command"] != sys.executable
        or transport["args"] != ["-B", str(ROOT / "server.py")]
        or transport["env"].get("KRITA_LIVE_CONFIG") != str(config)
    ):
        raise RuntimeError("Codex 配置与预期不符。")
    print("安装完成，已验证插件文件、6 个 MCP 工具和 Codex 配置。")
    print(
        "请打开 Krita，重启 Codex。运行 python -B install.py --check 可验证实时连接。"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Run upstream live checks in an open Krita.",
    )
    args = parser.parse_args()
    if sys.platform != "win32":
        sys.exit("此安装器适用于 Windows。")
    if args.check:
        return run(["check"])
    tasks = subprocess.check_output(
        ["tasklist.exe", "/FI", "IMAGENAME eq krita.exe", "/FO", "CSV", "/NH"]
    )
    if b'"krita.exe"' in tasks.lower():
        raise RuntimeError("请保存作品并退出所有 Krita 实例，再重新运行安装脚本。")
    install()
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (
        OSError,
        RuntimeError,
        ValueError,
        subprocess.SubprocessError,
        KeyError,
    ) as exc:
        sys.exit(f"安装未完成。{exc}")
