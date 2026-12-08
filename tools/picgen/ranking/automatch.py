import numpy as np
from PIL import Image, ImageFilter
import os
ROOT = os.path.join(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")), "")
_cache = {}
def load(n):
    if n not in _cache:
        _cache[n] = Image.open(ROOT + "work/png/IMAGE/IMAGE_%03d.png" % n).convert("RGB")
    return _cache[n]
def mask(n, box, thr=28, k=15):
    im = load(n).crop(tuple(box))
    med = np.array(im.filter(ImageFilter.MedianFilter(k))).astype(int)
    a = np.array(im).astype(int)
    return a, (np.abs(a - med).max(2) > thr)
def colours(n, box, thr=28, k=15):
    a, m = mask(n, box, thr, k)
    return sorted({tuple(int(v) for v in c) for c in a[m]})
def bbox(n, box, thr=28, k=15):
    a, m = mask(n, box, thr, k)
    ys, xs = np.nonzero(m)
    return [box[0] + xs.min(), box[1] + ys.min(), box[0] + xs.max() + 1, box[1] + ys.max() + 1], int(m.sum())
if __name__ == "__main__":
    import sys
    n = int(sys.argv[1]); b = list(map(int, sys.argv[2:6])); thr = int(sys.argv[6]) if len(sys.argv) > 6 else 28
    print(bbox(n, b, thr), len(colours(n, b, thr)))

def bgfill(n, box, thr=12, k=31, grow=2):
    """Fill ops replacing text pixels (differing from a large median) by the median colour, merged in runs."""
    import sys as _s
    _s.path.insert(0, ROOT + "tools")
    import picedit
    pic = picedit.Picture("IMAGE.BIN", n)
    x0, y0, x1, y1 = box
    pad = k
    big = load(n).crop((max(0, x0 - pad), max(0, y0 - 4), min(pic.w, x1 + pad), min(pic.h, y1 + 4)))
    ox, oy = max(0, x0 - pad), max(0, y0 - 4)
    # median over a wide, short window (horizontal) so the text (thin vertically?) is ignored
    med = np.array(big.filter(ImageFilter.MedianFilter(k))).astype(int)
    a = np.array(big).astype(int)
    m = np.abs(a - med).max(2) > thr
    for _ in range(grow):
        g = m.copy(); g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]; m = g
    ops = []
    for y in range(y0, y1):
        run = None
        for x in range(x0, x1 + 1):
            idx = None
            if x < x1 and m[y - oy, x - ox]:
                idx = pic.nearest(med[y - oy, x - ox])
            if run and (idx is None or idx != run[1]):
                ops.append({"fill": [run[0], y, x, y + 1], "index": run[1]}); run = None
            if idx is not None and run is None:
                run = [x, idx]
    return ops
