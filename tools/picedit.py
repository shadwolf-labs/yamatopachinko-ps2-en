"""Picture words: English drawn into the game's pictures (script/pictures/*.json), repacked into the archives.

A spec file is a JSON list of edits, one per picture:
  {"arc": "IMAGE.BIN", "pic": 2, "note": "...", "ops": [OP, ...]}
OPs (coordinates in the picture, x0,y0,x1,y1 with x1/y1 exclusive):
  {"fill": [x0,y0,x1,y1], "color": [r,g,b] | "index": N | "from": [sx,sy]}   paint over (from = copy the block
        whose top-left is sx,sy; color = nearest palette colour; default: the picture's colour at x0-1,y0)
  {"erase": [x0,y0,x1,y1], "match": [[r,g,b], ...], "tol": 60, "grow": 1}   remove old letters by
        refilling them (and grow px around them) from the colours around (for gradients and pictures)
  {"text": "English", "box": [x0,y0,x1,y1], "size": 16, "color": [r,g,b], "outline": [r,g,b], "ow": 1,
   "align": "center"|"left"|"right", "font": "bold"|"mono", "squeeze": true, "angle": degrees}
        squeeze: narrow the text to the box width when it is wider (never wider than drawn)
        angle: text turned counter-clockwise by that many degrees, centred in the box (no squeeze)
  "darker": N on erase: also every pixel whose mean of r, g, b is below N; "neutral": N keeps only greys among them
  "rbox": [cx, cy, length, width, angle] on erase / text: only pixels inside that turned rectangle change
        smooth (default true): soft edges blended into what is behind (nearest palette colours); false = hard
        Nothing is ever drawn outside the box.
Colours are matched to the picture's own 256-colour palette (nearest colour; alpha from that entry).

  python -X utf8 tools/picedit.py preview SPEC.json OUTDIR     before/after PNGs to look at
Used by tools/build.py (apply_all).
"""
import glob
import json
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cpx  # noqa: E402
import imgarc  # noqa: E402
import swz  # noqa: E402
from game import ROOT, local_path  # noqa: E402

FONTS = {"bold": os.path.join(HERE, "from_ps1", "fonts", "DejaVuSans-Bold.ttf"),
         "mono": os.path.join(HERE, "from_ps1", "fonts", "DejaVuSansMono-Bold.ttf")}
SPEC_DIR = os.path.join(ROOT, "script", "pictures")


class Picture:
    def __init__(self, arc, idx, data=None, table=None):
        self.arc, self.idx = arc, idx
        self.table = table or imgarc.tables()[arc][1]
        data = data if data is not None else open(local_path(arc), "rb").read()
        sec, cnt, size, w, h = self.table[idx]
        raw = cpx.unpack(data, sec * 2048)[0]
        import machpng
        pidx = idx + 1 if idx + 1 < len(self.table) and self.table[idx + 1][3] == 0 and             self.table[idx + 1][2] == 1024 else machpng.pairs(self.table).get(idx)
        if pidx is None:              # no palette (machine screen frames): brightness values, grey ramp
            self.pal = [(i, i, i, 128) for i in range(256)]
        else:
            pe = self.table[pidx]
            po = pe[0] * 2048
            praw = cpx.unpack(data, po)[0] if data[po:po + 8] == cpx.MAGIC else data[po:po + pe[2]]
            self.pal = imgarc.palette(praw)
        self.w, self.h = w, h
        u = swz.unswizzle8(raw, w, h)
        self.swizzled = swz.noise(u, w, h, self.pal) < 0.7 * swz.noise(raw, w, h, self.pal)
        self.px = np.frombuffer(u if self.swizzled else raw[:w * h], np.uint8).reshape(h, w).copy()
        self.palrgb = np.array([c[:3] for c in self.pal], np.int32)

    def nearest(self, rgb):
        return int(((self.palrgb - np.array(rgb[:3])) ** 2).sum(1).argmin())

    def rgba(self):
        p = np.array([(r, g, b, min(255, a * 2)) for r, g, b, a in self.pal], np.uint8)
        return Image.fromarray(p[self.px], "RGBA")

    def raw(self):
        """the pixels as stored (before compression)."""
        raw = self.px.tobytes()
        return swz.swizzle8(raw, self.w, self.h) if self.swizzled else raw

    def packed(self):
        return cpx.pack(self.raw())

    # ------------------------------------------------------------ edits
    def fill(self, op):
        x0, y0, x1, y1 = op["fill"]
        if "from" in op:
            sx, sy = op["from"]
            self.px[y0:y1, x0:x1] = self.px[sy:sy + y1 - y0, sx:sx + x1 - x0].copy()
        else:
            if "index" in op:
                i = op["index"]
            elif "color" in op:
                i = self.nearest(op["color"])
            else:
                i = int(self.px[y0, max(0, x0 - 1)])
            self.px[y0:y1, x0:x1] = i

    def rmask(self, op, x0, y0, x1, y1):
        """True where (x, y) of the box lies in op["rbox"] = [cx, cy, length, width, angle] (a turned rectangle;
        angle in degrees counter-clockwise), or everywhere without rbox."""
        ys, xs = np.mgrid[y0:y1, x0:x1]
        if "rbox" not in op:
            return np.ones(xs.shape, bool)
        cx, cy, ln, wd, ang = op["rbox"]
        a = np.radians(ang)
        u = (xs + 0.5 - cx) * np.cos(a) - (ys + 0.5 - cy) * np.sin(a)
        v = (xs + 0.5 - cx) * np.sin(a) + (ys + 0.5 - cy) * np.cos(a)
        return (np.abs(u) <= ln / 2) & (np.abs(v) <= wd / 2)

    def erase(self, op):
        """Remove old letters: pixels within tol of `match` (and `grow` px around them) in the box are
        refilled from the surrounding colours (repeated averaging), then matched to the palette."""
        x0, y0, x1, y1 = op["erase"]
        rgb = self.palrgb[self.px[y0:y1, x0:x1]].astype(float)
        m = np.zeros(rgb.shape[:2], bool)
        for c in op.get("match", [[0, 0, 0]]):
            m |= np.abs(rgb - np.array(c)).max(2) <= op.get("tol", 60)
        if "darker" in op:           # also every pixel darker (mean of r, g, b) than this
            m |= rgb.mean(2) < op["darker"]
        if "neutral" in op:          # only greys: max - min of r, g, b at most this
            m &= (rgb.max(2) - rgb.min(2)) <= op["neutral"]
        m &= self.rmask(op, x0, y0, x1, y1)
        for _ in range(op.get("grow", 1)):
            g = m.copy()
            g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]
            m = g & self.rmask(op, x0, y0, x1, y1)
        known = ~m
        for _ in range(200):
            if known.all():
                break
            acc = np.zeros_like(rgb); n = np.zeros(m.shape)
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                sk = np.roll(known, (dy, dx), (0, 1)); sr = np.roll(rgb, (dy, dx), (0, 1))
                acc += sr * sk[..., None]; n += sk
            new = (~known) & (n > 0)
            rgb[new] = acc[new] / n[new][:, None]
            known |= new
        ys, xs = np.nonzero(m)
        for y, x in zip(ys, xs):
            self.px[y0 + y, x0 + x] = self.nearest(rgb[y, x])

    def text(self, op):
        x0, y0, x1, y1 = op["box"]
        bw, bh = x1 - x0, y1 - y0
        font = ImageFont.truetype(FONTS[op.get("font", "bold")], op.get("size", 16))
        ow = op.get("ow", 1 if "outline" in op else 0)
        l, t, r, b = font.getbbox(op["text"])
        if "vref" in op:           # height from a reference string: letters drawn one by one share a baseline
            _l, t2, _r, b2 = font.getbbox(op["vref"])
            t, b = min(t, t2), max(b, b2)
        tw, th = r - l + 2 * ow, b - t + 2 * ow
        scale = 4
        big = Image.new("L", (tw * scale, th * scale), 0)
        bigo = Image.new("L", (tw * scale, th * scale), 0)
        fbig = ImageFont.truetype(FONTS[op.get("font", "bold")], op.get("size", 16) * scale)
        ImageDraw.Draw(big).text(((ow - l) * scale, (ow - t) * scale), op["text"], font=fbig, fill=255)
        if ow:
            ImageDraw.Draw(bigo).text(((ow - l) * scale, (ow - t) * scale), op["text"], font=fbig, fill=255,
                                      stroke_width=ow * scale, stroke_fill=255)
        w = tw if not (op.get("squeeze", True) and tw > bw and "angle" not in op) else bw
        cov = np.array(big.resize((w, th), Image.LANCZOS)).astype(float) / 255
        ocov = np.array(bigo.resize((w, th), Image.LANCZOS)).astype(float) / 255 if ow else None
        if "angle" in op:          # turned (degrees, counter-clockwise) and centred in the box
            def turn(c):
                im = Image.fromarray(np.round(c * 255).astype(np.uint8), "L")
                return np.array(im.rotate(op["angle"], resample=Image.BICUBIC, expand=True)).astype(float) / 255
            cov = turn(cov)
            ocov = turn(ocov) if ow else None
            th, w = cov.shape
            op = dict(op, align="center")
        al = op.get("align", "center")
        ox = x0 if al == "left" else x1 - w if al == "right" else x0 + (bw - w) // 2
        oy = y0 + (bh - th) // 2
        fg = np.array(op.get("color", (255, 255, 255)), float)
        smooth = op.get("smooth", True)
        layers = [(ocov, np.array(op["outline"], float))] if ow else []
        layers.append((cov, fg))
        cache = {}
        inside = self.rmask(op, x0, y0, x1, y1)
        for c, col in layers:
            ys, xs = np.nonzero(c > (0.2 if smooth else 0.43))
            for y, x in zip(ys, xs):
                X, Y = x + ox, y + oy
                if not (x0 <= X < x1 and y0 <= Y < y1 and 0 <= X < self.w and 0 <= Y < self.h) or not inside[Y - y0, X - x0]:
                    continue          # never outside the box (nor its rbox)
                a = 1.0 if (not smooth or c[y, x] > 0.8) else c[y, x]
                rgb = a * col + (1 - a) * self.palrgb[self.px[Y, X]]
                key = tuple(np.round(rgb).astype(int))
                if key not in cache:
                    cache[key] = self.nearest(key)
                self.px[Y, X] = cache[key]

    def apply(self, ops):
        for op in ops:
            if "fill" in op:
                self.fill(op)
            elif "erase" in op:
                self.erase(op)
            elif "text" in op:
                self.text(op)


def specs():
    out = []
    for p in sorted(glob.glob(os.path.join(SPEC_DIR, "*.json"))):
        out += json.load(open(p, encoding="utf-8"))
    return out


def apply_all(elf, log=print):
    """-> (new program bytes with updated tables, {archive name: new bytes})."""
    elf = bytearray(elf)
    tabs = imgarc.tables(bytes(elf))
    by_arc = {}
    for s in specs():                 # several spec files may edit one picture: their ops run in file order
        pics = by_arc.setdefault(s["arc"], {})
        if s["pic"] in pics:
            pics[s["pic"]] = dict(pics[s["pic"]], ops=pics[s["pic"]]["ops"] + s["ops"])
        else:
            pics[s["pic"]] = s
    by_arc = {arc: list(pics.values()) for arc, pics in by_arc.items()}
    out = {}
    for arc, items in by_arc.items():
        addr, table = tabs[arc]
        data = bytearray(open(local_path(arc), "rb").read())
        orig = bytes(data)
        # machine board "blobs" (no size in the table, ~1 MB, uncompressed): a machine's board pictures copied
        # end to end, loaded in one go instead of the pictures (DYLMPIMG #241-245, LBLMPIMG #317-325; NOTES.md)
        blobs = [n for n, e in enumerate(table) if e[3] == 0 and e[2] > 65536 and
                 orig[e[0] * 2048:e[0] * 2048 + 4] != cpx.MAGIC[:4]]
        for s in items:
            pic = Picture(arc, s["pic"], orig, table)
            old = pic.raw()
            pic.apply(s["ops"])
            new, copies = pic.raw(), 0
            for n in blobs:
                b0 = table[n][0] * 2048
                b1 = b0 + table[n][2]
                i = orig.find(old, b0, b1)
                while i >= 0:
                    data[i:i + len(new)] = new
                    copies += 1
                    i = orig.find(old, i + 1, b1)
            if copies:
                log("%s #%d: also in %d board blob(s)" % (arc, s["pic"], copies))
            blob = pic.packed()
            sec, cnt, size, w, h = table[s["pic"]]
            need = (len(blob) + 2047) // 2048
            if need <= cnt:
                data[sec * 2048:(sec + cnt) * 2048] = blob + bytes(cnt * 2048 - len(blob))
                newsec = sec
            else:                     # grown: goes at the end of the archive
                newsec = (len(data) + 2047) // 2048
                data += bytes(newsec * 2048 - len(data)) + blob + bytes(need * 2048 - len(blob))
                cnt = need
                log("%s #%d grew: moved to sector %d" % (arc, s["pic"], newsec))
            o = imgarc.va2off(addr) + 20 * s["pic"]
            elf[o:o + 12] = struct.pack("<3I", newsec, cnt, len(blob))
        out[arc] = bytes(data)
        log("pictures: %s, %d edited" % (arc, len(items)))
    return bytes(elf), out


def main(argv):
    if len(argv) < 3 or argv[0] != "preview":
        print(__doc__)
        return 2
    os.makedirs(argv[2], exist_ok=True)
    for s in json.load(open(argv[1], encoding="utf-8")):
        pic = Picture(s["arc"], s["pic"])
        before = pic.rgba()
        pic.apply(s["ops"])
        after = pic.rgba()
        both = Image.new("RGBA", (pic.w, pic.h * 2 + 4), (0, 255, 0, 255))
        both.paste(before, (0, 0))
        both.paste(after, (0, pic.h + 4))
        both.save(os.path.join(argv[2], "%s_%03d.png" % (os.path.splitext(s["arc"])[0], s["pic"])))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
