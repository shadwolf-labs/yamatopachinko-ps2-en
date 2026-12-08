import os
from PIL import ImageFont
FONT = os.path.join('tools', 'from_ps1', 'fonts', 'DejaVuSans-Bold.ttf')
WARN = []
STYLES = {
    # fg, outline, shadow
    'blue': ((125, 202, 248), (4, 11, 19), (10, 33, 60)),
    'white': ((251, 251, 250), (1, 0, 0), (66, 66, 67)),
    'blue2': ((85, 203, 254), None, (4, 12, 20)),
    'blueA': ((125, 202, 248), None, (4, 11, 19)),
    'teal': ((247, 243, 243), (3, 69, 67), None),
    'nail': ((251, 250, 249), (0, 95, 73), None),
}

def fit(text, bw, bh, ow=1, maxs=22, mins=10, minsq=0.62):
    res = []
    for s in range(maxs, mins - 1, -1):
        f = ImageFont.truetype(FONT, s)
        l, t, r, b = f.getbbox(text)
        tw, th = r - l + 2 * ow, b - t + 2 * ow
        if th > bh:
            continue
        res.append((s, min(1.0, bw / tw)))
    if not res:
        return mins, 0.5
    smax = res[0][0]
    floor = max(11, int(round(0.72 * smax)))
    for s, sq in res:
        if sq >= 0.75 or (s <= floor and sq >= minsq):
            return s, sq
    return res[-1]

def word(pic, text, box, style='white', clear=True, size=None, align='center', bg=0, maxs=22, ow=1):
    """Text on a plain background (default: transparent green index 0). style = (fg, outline|None, shadow|None)."""
    x0, y0, x1, y1 = box
    fg, ol, sh = STYLES[style] if isinstance(style, str) else style
    ops = []
    if clear:
        ops.append({"fill": [x0, y0, x1, y1], "index": bg})
    if not text:
        return ops
    d = 1 if sh else 0
    o2 = ow if ol else 0
    bw, bh = x1 - x0 - d, y1 - y0 - d
    if size is None:
        s, sq = fit(text, bw, bh, o2, maxs)
    else:
        s = size
        while True:
            f = ImageFont.truetype(FONT, s); l, t, r, b = f.getbbox(text)
            sq = min(1.0, bw / (r - l + 2 * o2)); th = b - t + 2 * o2
            if (sq >= 0.6 and th <= bh) or s <= 11:
                break
            s -= 1
    if sq < 0.6:
        WARN.append('%d %r squeeze %.2f size %d' % (pic, text, sq, s))
    mb = [x0, y0, x1 - d, y1 - d]
    if sh:
        op = {"text": text, "box": [x0 + 1, y0 + 1, x1, y1], "size": s, "color": list(sh), "align": align, "smooth": False}
        if ol:
            op.update(outline=list(sh), ow=ow)
        else:   # keep the same layout width as the main text
            pass
        ops.append(op)
    if ol:
        ops.append({"text": text, "box": mb, "size": s, "color": list(fg), "outline": list(ol), "ow": ow, "align": align, "smooth": False})
        ops.append({"text": text, "box": [mb[0] + ow, mb[1] + ow, mb[2] - ow, mb[3] - ow], "size": s, "color": list(fg),
                    "align": align, "smooth": True})
    else:
        ops.append({"text": text, "box": mb, "size": s, "color": list(fg), "align": align, "smooth": False})
    return ops

PLATE = (91, 62, 102); GREY = (178, 186, 191)

def bar(text, box, size=19, align='left', plate=PLATE, color=GREY):
    x0, y0, x1, y1 = box
    ops = [{"fill": [x0, y0, x1, y1], "color": list(plate)}]
    if text:
        s = size
        while True:
            f = ImageFont.truetype(FONT, s); l, t, r, b = f.getbbox(text)
            sq = min(1.0, (x1 - x0) / (r - l))
            if sq >= 0.62 or s <= 12:
                break
            s -= 1
        if sq < 0.6:
            WARN.append('bar %r squeeze %.2f' % (text, sq))
        ops.append({"text": text, "box": [x0, y0, x1, y1], "size": s, "color": list(color), "align": align})
    return ops
