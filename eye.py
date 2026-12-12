"""Run with Python 3 to draw a new eye in the open desktop Krita."""

import argparse
import json
import subprocess
import sys
import time
from math import cos, hypot, pi, sin
from pathlib import Path

root = Path(__file__).resolve().parent


def curve(q, N=60):
    def at(t):
        a, b, d, e = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t**3
        return tuple(a * q[j] + b * q[j + 2] + d * q[j + 4] + e * q[j + 6] for j in range(2))

    return [at(i / N) for i in range(N + 1)]


def ribbon(fill, c, w, q, steps=3):
    v = curve(q)
    edges = [[], []]
    for i, (x, y) in enumerate(v):
        a, b = v[max(0, i - 1)]
        u, z = v[min(i + 1, 60)]
        t = i / 60
        r = w * 0.5 * sin(pi * t) ** 0.78 / max(0.001, hypot(u - a, z - b))
        for side, k in zip(edges, (-r, r)):
            side.append((x + k * (b - z), y + k * (u - a)))
    for j in range(steps):
        lo = max(0, j * 60 // steps - 1)
        h = (j + 1) * 60 // steps + 1
        fill(c, edges[0][lo:h] + edges[1][lo:h][::-1], 0.105 if j < steps - 1 else 0.25)


def oval(fill, c, x, y, w, h):
    fill(c, [(x + w * cos(i * pi / 60), y + h * sin(i * pi / 60)) for i in range(120)])


def draw(p, speed):
    idx = 0
    lid = None

    def rpc(method, **params):
        nonlocal idx
        idx += 1
        p.stdin.write(json.dumps(dict(jsonrpc="2.0", method=method, id=idx, params=params)) + "\n")
        p.stdin.flush()
        r = json.loads(p.stdout.readline())
        if "error" in r:
            raise RuntimeError(r)
        return r["result"]

    rpc(
        "initialize",
        protocolVersion="2025-03-26",
        capabilities={},
        clientInfo={"name": "Amber", "version": "1"},
    )
    p.stdin.write('{"jsonrpc":"2.0","method":"notifications/initialized"}\n')
    print(len(rpc("tools/list")["tools"]), "tools", flush=True)

    def tool(op, **args):
        r = rpc("tools/call", name="live_" + op, arguments=args)
        c = r["content"][0]
        if r.get("isError"):
            if op == "ink" and "DRAW_NO_CHANGE" in c["text"]:
                return
            raise RuntimeError(c["text"])
        return c["data"] if "data" in c else json.loads(c["text"])

    doc = tool("new", name="Amber", width=1440, height=1000)

    def layer(name):
        nonlocal lid
        lid = tool("layer", document_id=doc, name=name)
        print(name, flush=True)

    def fill(c, pts, wait=0.26):
        tool(
            "ink",
            document_id=doc,
            layer_id=lid,
            color="#" + c,
            outline=[[1.5 * x, 1.5 * y] for x, y in pts],
        )
        time.sleep(wait * speed)

    layer("Ivory")
    fill("fff7ee", [(0, 0), (959, 0), (959, 666), (0, 666)])
    upper = [140, 388, 307, 173, 557, 126, 786, 305]
    lower = [786, 305, 687, 515, 378, 601, 140, 388]
    ink = "311e34"
    layer("01  Rose underdrawing")
    for q in [
        upper,
        lower,
        [184, 277, 312, 135, 531, 111, 696, 196],
        [140, 172, 336, 49, 581, 49, 785, 125],
    ]:
        samples = [
            [x * 1.5, y * 1.5, 0.14 + 0.8 * sin(pi * i / 22)] for i, (x, y) in enumerate(curve(q, 22))
        ]
        tool(
            "pen",
            document_id=doc,
            layer_id=lid,
            color="#d89483",
            size=4,
            delay_ms=int(45 * speed),
            samples=samples,
        )
    layer("02  Porcelain")
    fill("ffffff", curve(upper) + curve(lower))
    fill("e5d6e0", curve(upper) + curve([786, 305, 525, 209, 330, 266, 140, 388]))
    ribbon(fill, "b57b83", 5, lower, 8)
    layer("03  Amber")

    def clipped(x, y, w, h):
        top = curve(upper, 400)

        def edge(u):
            return next(b for a, b in top if a >= u)

        return [
            (u, max(v, edge(u)))
            for u, v in [(x + w * cos(i * pi / 100), y + h * sin(i * pi / 100)) for i in range(200)]
        ]

    for c, x, y, w, h in [
        ("351d35", 458, 329, 154, 180),
        ("753148", 458, 333, 144, 165),
        ("b7463f", 458, 353, 136, 139),
        ("e45f3b", 458, 371, 129, 116),
        ("ff8c39", 458, 393, 119, 90),
        ("ffc653", 458, 419, 104, 61),
        ("ffed92", 458, 442, 79, 35),
        ("c4523b", 458, 317, 110, 107),
        ("883146", 458, 300, 128, 102),
        ("56203b", 458, 277, 144, 89),
        ("371f36", 458, 252, 138, 74),
        ("351b31", 458, 308, 67, 104),
        ("25172e", 458, 298, 53, 88),
    ]:
        fill(c, clipped(x, y, w, h), 0.42)
    layer("04  Sunbeams")
    for i in range(25):
        t = 0.06 + i * 0.126 + 0.037 * sin(86 * i)
        x = 458 + 131 * cos(t)
        y = 332 + 150 * sin(t)
        dx = (24 + 11 * sin(i * 43)) * cos(t)
        dy = (33 + 14 * sin(i * 43)) * sin(t)
        ribbon(
            fill,
            ["ffe992", "b83a38", "ffb43e", "fff8bb", "f16b3d"][i % 5],
            5 + 2 * sin(i * 31),
            [x, y, x - dx * 0.3, y - dy * 0.2, x - dx * 0.7, y - dy * 0.6, x - dx, y - dy],
            1,
        )
    ribbon(fill, "ff9b40", 5, [380, 331, 387, 438, 507, 457, 538, 334], 6)
    ribbon(fill, "fff4af", 9, [371, 438, 407, 476, 483, 494, 540, 441], 6)
    layer("05  Rose pencil")
    samples = [
        [x * 1.5, y * 1.5, 0.18 + 0.8 * sin(pi * i / 32)]
        for i, (x, y) in enumerate(curve([189, 283, 315, 132, 530, 114, 691, 195], 32))
    ]
    tool(
        "pen",
        document_id=doc,
        layer_id=lid,
        color="#a45b60",
        size=6,
        delay_ms=int(53 * speed),
        samples=samples,
    )
    layer("05b  Brow")
    ribbon(fill, "8b4251", 22, [134, 177, 330, 51, 579, 53, 794, 134], 12)
    ribbon(fill, "a35559", 4, [126, 172, 192, 123, 305, 92, 408, 82], 6)
    ribbon(fill, "b46965", 3, [335, 151, 450, 115, 624, 148, 731, 206], 7)
    layer("06  Wine ink")
    ribbon(fill, ink, 31, upper, 12)
    layer("06b  Lashes")
    for w, q in [
        (36, [409, 203, 596, 163, 731, 258, 811, 331]),
        (23, [572, 200, 739, 229, 764, 320, 868, 201]),
        (22, [658, 246, 736, 284, 800, 333, 849, 284]),
        (15, [622, 213, 705, 240, 746, 235, 784, 157]),
        (10, [580, 202, 640, 204, 673, 179, 692, 141]),
        (8, [510, 195, 562, 191, 583, 165, 594, 132]),
        (6, [430, 196, 464, 187, 484, 166, 486, 149]),
        (5, [253, 268, 321, 203, 400, 183, 463, 183]),
        (4, [272, 252, 294, 231, 313, 214, 320, 188]),
        (16, [717, 251, 773, 281, 801, 302, 766, 356]),
        (9, [676, 428, 740, 389, 762, 344, 785, 296]),
        (13, [723, 388, 754, 355, 779, 347, 819, 364]),
        (8, [701, 408, 732, 386, 762, 388, 780, 404]),
        (6, [664, 437, 697, 416, 721, 420, 735, 441]),
        (5, [633, 455, 656, 441, 676, 442, 690, 463]),
        (5, [589, 477, 604, 469, 623, 475, 631, 491]),
        (6, [522, 506, 617, 480, 677, 439, 734, 375]),
        (4, [148, 395, 164, 391, 176, 390, 194, 395]),
    ]:
        ribbon(fill, ink, w, q, 5 if w > 10 else 3)
    layer("07  Apricot")
    ribbon(fill, "d27970", 4, [304, 513, 367, 546, 514, 536, 571, 511], 6)
    ribbon(fill, "d27573", 7, [156, 371, 182, 339, 201, 307, 243, 293], 4)
    ribbon(fill, "c46a71", 6, [293, 256, 339, 225, 414, 203, 456, 200], 4)
    ribbon(fill, "994563", 8, [544, 195, 626, 204, 684, 239, 729, 246], 4)
    for i in range(7):
        x = 640 + 17 * i
        y = 498 - 6 * i
        ribbon(fill, "f4a697", 4, [x, y, x - 4, y + 7, x - 14, y + 17, x - 19, y + 28], 1)
    layer("08  Reflected sky")
    ribbon(fill, "613654", 34, [334, 287, 379, 236, 485, 206, 565, 253], 6)
    ribbon(fill, "b16874", 11, [349, 271, 374, 248, 407, 245, 435, 244], 3)
    ribbon(fill, "ffb477", 12, [532, 415, 553, 405, 571, 376, 578, 343], 3)
    for x, y, w, h, c in [
        (376, 281, 36, 32, "ffffff"),
        (422, 309, 11, 10, "ffffff"),
        (340, 326, 6, 6, "fff9ee"),
        (549, 384, 16, 11, "fffcce"),
        (566, 364, 5, 5, "ffffff"),
        (520, 259, 8, 6, "ffa380"),
        (392, 407, 5, 4, "fffacd"),
        (485, 447, 5, 6, "ffffff"),
    ]:
        oval(fill, c, x, y, w, h)
    for x, y, r in [(516, 322, 31), (370, 394, 17), (411, 240, 10), (533, 344, 8), (456, 466, 11)]:

        def f(a):
            return (1 if a > 0 else -1) * abs(a) ** 3

        fill(
            "fffde3",
            [(x + 0.8 * r * f(cos(t * pi / 60)), y + r * f(sin(t * pi / 60))) for t in range(120)],
        )
    print(tool("save", document_id=doc, name=time.strftime("Amber-%Y%m%d-%H%M%S")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--delay", type=float, default=1, help="Pause multiplier from 0 to 4")
    args = parser.parse_args()
    if not 0 <= args.delay <= 4:
        parser.error("delay must be between 0 and 4")
    with subprocess.Popen(
        [sys.executable, "-B", str(root / "server.py")],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    ) as process:
        draw(process, args.delay)
