import http.client
import json
import os
import uuid
from pathlib import Path

local = (
    Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData/Local"))
    / "krita-codex-mcp/config.json"
)
legacy = Path.home() / ".krita-codex-mcp/config.json"
config_path = Path(
    os.getenv("KRITA_LIVE_CONFIG")
    or os.getenv("KRITA_CODEX_CONFIG")
    or (local if local.is_file() else legacy)
)
config = json.loads(config_path.expanduser().read_text(encoding="utf-8-sig"))
if config["host"] not in ("localhost", "127.0.0.1", "::1"):
    raise ValueError("Local bridge required")


def call(op, **args):
    request = dict(
        operation=op, arguments=args, request_id=str(uuid.uuid4()), protocol_version="1"
    )
    c = http.client.HTTPConnection(config["host"], config["port"], timeout=35)
    try:
        c.request(
            "POST",
            "/v1/execute",
            json.dumps(request),
            {
                "Authorization": "Bearer " + config["token"],
                "Content-Type": "application/json",
            },
        )
        r = json.load(c.getresponse())
    finally:
        c.close()
    if r.get("error"):
        raise RuntimeError(str(r["error"])[:500])
    return r["result"]
