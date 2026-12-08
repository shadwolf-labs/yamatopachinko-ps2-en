"""Machine archives (LBLMPIMG/LBLCDIMG/DYLMPIMG/DYLCDIMG/P?LMPIMG): pictures are stored as a run of images
followed by a run of the same number of palettes (image k of a run <-> palette k of the next run).
  python -X utf8 tools/machpng.py ARC.BIN      -> work/png2/ARC/ARC_NNN.png (+ which palette)
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cpx  # noqa: E402
import imgarc  # noqa: E402
import swz  # noqa: E402
from game import ROOT, local_path  # noqa: E402


def runs(table):
    out, cur = [], None
    for i, (sec, cnt, size, w, h) in enumerate(table):
        k = "P" if w == 0 else "I"
        if not cur or cur[0] != k:
            cur = [k, []]
            out.append(cur)
        cur[1].append(i)
    return out


def pairs(table):
    """image index -> palette index (None if no palette run of the same length follows)."""
    r = runs(table)
    out = {}
    for j, (k, idx) in enumerate(r):
        if k == "I":
            pal = r[j + 1][1] if j + 1 < len(r) and r[j + 1][0] == "P" else []
            for n, i in enumerate(idx):
                out[i] = pal[n] if n < len(pal) and table[pal[n]][2] == 1024 else None
    return out


def load(data, table, i, p):
    sec, cnt, size, w, h = table[i]
    raw = cpx.unpack(data, sec * 2048)[0] if data[sec * 2048:sec * 2048 + 4] == cpx.MAGIC[:4] else \
        data[sec * 2048:sec * 2048 + size]
    if p is None:
        return None
    ps = table[p][0] * 2048
    praw = cpx.unpack(data, ps)[0] if data[ps:ps + 4] == cpx.MAGIC[:4] else data[ps:ps + 1024]
    pal = imgarc.palette(praw)
    bpp = 8 if len(raw) >= w * h else 4
    if bpp == 4:
        b = np.frombuffer(raw[:w * h // 2], np.uint8)
        px = np.empty(w * h, np.uint8); px[0::2] = b & 15; px[1::2] = b >> 4
        raw = px.tobytes()
    else:
        u = swz.unswizzle8(raw, w, h)
        if swz.noise(u, w, h, pal) < 0.7 * swz.noise(raw, w, h, pal):
            raw = u
    p8 = np.array([(r, g, b, min(255, a * 2)) for r, g, b, a in pal], np.uint8)
    return Image.fromarray(p8[np.frombuffer(raw[:w * h], np.uint8).reshape(h, w)], "RGBA")


def main(arc):
    tabs = imgarc.tables()
    table = tabs[arc][1]
    data = open(local_path(arc), "rb").read()
    od = os.path.join(ROOT, "work", "png2", os.path.splitext(arc)[0])
    os.makedirs(od, exist_ok=True)
    n = 0
    for i, p in sorted(pairs(table).items()):
        im = load(data, table, i, p)
        if im is not None:
            im.save(os.path.join(od, "%s_%03d.png" % (os.path.splitext(arc)[0], i)))
            n += 1
    print(arc, n, "pictures;", "runs:", [(k, idx[0], len(idx)) for k, idx in runs(table)])


if __name__ == "__main__":
    for a in sys.argv[1:]:
        main(a)
