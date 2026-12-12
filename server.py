"""Krita Live MCP, stdio. All painting runs in the installed Krita bridge."""

import json
import re
import shutil
import sys
import time
from pathlib import Path

from bridge import call, config

ROOT = Path(__file__).resolve().parent / "artwork"


def schema(t):
    return {"type": t}


s, i, n = map(schema, ("string", "integer", "number"))
xy = {"type": "array", "items": n, "minItems": 2, "maxItems": 2}
points = {"type": "array", "items": xy, "minItems": 3, "maxItems": 512}
tools = []
handlers = {}


def expose(description, **props):
    def wrap(fn):
        handlers[fn.__name__] = fn
        tools.append(
            dict(
                name=fn.__name__,
                description=description,
                inputSchema=dict(
                    type="object", properties=props, required=list(props), additionalProperties=False
                ),
            )
        )
        return fn

    return wrap


@expose("Open a new visible RGBA document.", name=s, width=i, height=i)
def live_new(name, width, height):
    r = call(
        "document",
        action="create",
        name=name,
        width=width,
        height=height,
        color_model="RGBA",
        color_depth="U8",
        resolution=144,
    )
    return r["affected_document_id"]


@expose("Create and select a new paint layer.", document_id=s, name=s)
def live_layer(document_id, name):
    return call("layers", document_id=document_id, action="create", name=name, kind="paintlayer")[
        "affected_layer_id"
    ]


@expose(
    "Paint one filled outline with Krita paintPath. Coordinates in pixels, color #RRGGBB.",
    document_id=s,
    layer_id=s,
    color=s,
    outline=points,
)
def live_ink(document_id, layer_id, color, outline):
    call(
        "draw",
        document_id=document_id,
        layer_id=layer_id,
        shape="path",
        closed=True,
        points=[dict(x=x, y=y) for x, y in outline],
        foreground=color,
        preset_name="b) Basic-5 Size",
        stroke_style="None",
        fill_style="ForegroundColor",
    )
    return "ok"


@expose(
    "Draw a pressure-sensitive polyline progressively. Samples are [x,y,pressure 0..1].",
    document_id=s,
    layer_id=s,
    color=s,
    size=n,
    delay_ms=i,
    samples={"type": "array", "minItems": 2, "maxItems": 160, "items": dict(xy, minItems=3, maxItems=3)},
)
def live_pen(document_id, layer_id, color, size, delay_ms, samples):
    if not 2 <= len(samples) <= 160 or not 0 <= delay_ms <= 250:
        raise ValueError("Stroke limits")
    for a, b in zip(samples, samples[1:]):
        call(
            "draw",
            shape="line",
            document_id=document_id,
            layer_id=layer_id,
            foreground=color,
            preset_name="b) Basic-5 Size",
            brush_size=size,
            points=[dict(x=x, y=y, pressure=p) for x, y, p in (a, b)],
        )
        time.sleep(delay_ms / 1000)
    return len(samples) - 1


@expose("Read the visible artwork as PNG.", document_id=s)
def live_view(document_id):
    return call("preview", document_id=document_id, max_width=800, max_height=800)["png_base64"]


@expose(
    "Save a fresh KRA and PNG in the bridge workspace and copy both into this project.",
    document_id=s,
    name=s,
)
def live_save(document_id, name):
    if not re.fullmatch("[a-zA-Z0-9_-]{1,80}", name):
        raise ValueError("Simple filename required")
    ROOT.mkdir(exist_ok=True)
    paths = [Path(config["allowed_roots"][0]) / (name + ext) for ext in (".kra", ".png")]
    if any((ROOT / p.name).exists() for p in paths):
        raise FileExistsError(name)
    call(
        "save_export",
        document_id=document_id,
        kra_path=str(paths[0]),
        png_path=str(paths[1]),
        overwrite=False,
    )
    for p in paths:
        with p.open("rb") as src, (ROOT / p.name).open("xb") as out:
            shutil.copyfileobj(src, out)
    return [str(ROOT / p.name) for p in paths]


def handle(req):
    m = req["method"]
    if m == "initialize":
        return dict(
            protocolVersion=req["params"]["protocolVersion"],
            capabilities={"tools": {}},
            serverInfo=dict(name="krita-live", version="1.0.0"),
        )
    if m == "ping":
        return {}
    if m == "tools/list":
        return dict(tools=tools)
    if m != "tools/call":
        raise ValueError("Unknown method")
    a = req["params"]
    try:
        name = a["name"]
        if name not in handlers:
            raise ValueError("Unknown tool")
        out = handlers[name](**a["arguments"])
        content = (
            dict(type="image", mimeType="image/png", data=out)
            if name == "live_view"
            else dict(type="text", text=json.dumps(out))
        )
        return dict(content=[content])
    except Exception as e:
        return dict(isError=True, content=[dict(type="text", text=str(e))])


if __name__ == "__main__":
    for line in sys.stdin:
        req = {}
        try:
            req = json.loads(line)
            if "id" not in req:
                continue
            reply = dict(result=handle(req))
        except Exception as e:
            reply = dict(error=dict(code=-32603, message=str(e)))
        print(json.dumps(dict(jsonrpc="2.0", id=req.get("id"), **reply)), flush=True)
