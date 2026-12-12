"""Windows integration test. Writes only to an isolated user profile."""

import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import install
from krita_codex_mcp.installer import configuration, manager


@unittest.skipUnless(sys.platform == "win32", "Windows only")
class InstallerTests(unittest.TestCase):
    def test_open_krita(self):
        with (
            patch.object(sys, "argv", ["install.py"]),
            patch.object(subprocess, "check_output", return_value=b'"krita.exe","123"'),
            patch.object(install, "install") as run,
        ):
            with self.assertRaises(RuntimeError):
                install.main()
            run.assert_not_called()

    def test_fresh_and_repeat(self):
        with (
            tempfile.TemporaryDirectory(prefix="Krita Live ") as folder,
            patch.dict(os.environ),
        ):
            root = Path(folder)
            for key in ("USERPROFILE", "APPDATA", "LOCALAPPDATA", "CODEX_HOME"):
                target = root / key
                target.mkdir()
                os.environ[key] = str(target)
            for key in ("KRITA_CODEX_CONFIG", "KRITA_LIVE_CONFIG"):
                os.environ.pop(key, None)
            self.assertEqual(Path.home(), root / "USERPROFILE")
            rc = root / "LOCALAPPDATA/kritarc"
            rc.write_bytes(
                b"[other]\r\nkeep=yes\r\n[python]\r\nenable_kritacodexbridge=false\r\n"
            )
            codex = root / "CODEX_HOME/config.toml"
            codex.write_text(
                '[mcp_servers.example]\ncommand = "existing"\n', encoding="utf8"
            )
            with socket.socket() as sock:
                sock.bind(("127.0.0.1", 0))
                port = sock.getsockname()[1]
            with (
                patch.object(configuration, "DEFAULT_BRIDGE_PORT", port),
                patch.object(manager, "DEFAULT_BRIDGE_PORT", port),
                patch.dict(configuration.CONFIG_DEFAULTS, port=port),
            ):
                install.install()
                cfg = root / "LOCALAPPDATA/krita-codex-mcp/config.json"
                before = json.loads(cfg.read_bytes())
                self.assertEqual(
                    before["allowed_roots"], [str(Path.home() / "Krita Work")]
                )
                self.assertTrue(
                    (
                        root / "APPDATA/krita/pykrita/kritacodexbridge/__init__.py"
                    ).is_file()
                )
                install.install()
                self.assertEqual(before, json.loads(cfg.read_bytes()))
            self.assertEqual(
                rc.read_bytes(),
                b"[other]\r\nkeep=yes\r\n[python]\r\nenable_kritacodexbridge=true\r\n",
            )
            self.assertEqual(len(list(rc.parent.glob("kritarc.*.bak"))), 1)
            text = codex.read_text(encoding="utf8")
            self.assertIn("mcp_servers.example", text)
            self.assertEqual(text.count("[mcp_servers.krita_live]"), 1)
            self.assertNotIn(before["token"], text)


if __name__ == "__main__":
    unittest.main()
