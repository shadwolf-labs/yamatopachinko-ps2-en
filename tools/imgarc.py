"""The program's file tables (FileList_*, FileListName/FileListList at $1A1280/$1A12C0) and the pictures in
the *IMG.BIN / IMAGE.BIN archives.

Each table entry is 5 words: first sector in the archive, sector count, stored size in bytes, width, height
(width 0 = not a picture: a palette, a sound, raw data). Pictures and palettes are CPXa blocks (tools/cpx.py).

  python -X utf8 -I tools/imgarc.py list [ARCHIVE]        entries (index, sector, count, size, w, h, unpacked)
  python -X utf8 tools/imgarc.py png ARCHIVE OUTDIR        every picture as PNG (needs Pillow)
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cpx  # noqa: E402
from game import ROOT, local_path, LOAD  # noqa: E402

ELF = local_path("SLPS_202.65")
ELF_OFF = 0x180          # file offset of $100000
NAMES, LISTS = 0x1A1280, 0x1A12C0


def elf():
    return open(ELF, "rb").read()


def va2off(va):
    return va - LOAD + ELF_OFF


def symbols():
    """name -> (address, size) from work/symbols.tsv (made from the program's own symbol table)."""
    out = {}
    with open(os.path.join(ROOT, "work", "symbols.tsv"), encoding="latin-1") as f:
        for line in f:
            a, s, _t, _sh, n = line.rstrip("\n").split("\t")
            out[n] = (int(a, 16), int(s, 16))
    return out


def tables(d=None):
    """{archive name: (table address, [entries])}, entries = (sector, count, size, w, h)."""
    d = d or elf()
    sym = symbols()
    by_addr = {a: (n, s) for n, (a, s) in sym.items() if n.startswith("FileList_")}
    out = {}
    for i in range(15):
        np_, lp = struct.unpack_from("<II", d, va2off(NAMES) + 4 * i)[0], \
            struct.unpack_from("<I", d, va2off(LISTS) + 4 * i)[0]
        if not np_:
            break
        o = va2off(np_)
        name = d[o:d.index(b"\0", o)].decode("latin-1").strip("\\").split(";")[0]
        size = by_addr[lp][1]
        ents = [struct.unpack_from("<5I", d, va2off(lp) + k) for k in range(0, size - size % 20, 20)]
        out[name] = (lp, ents)
    return out


def palette(raw):
    """PS2 256-colour CLUT (CSM1: entries 8-15 and 16-23 of each 32 swapped), alpha 0x80 = opaque."""
    cols = [tuple(raw[i * 4:i * 4 + 4]) for i in range(len(raw) // 4)]
    if len(cols) == 256:
        fixed = []
        for b in range(0, 256, 32):
            blk = cols[b:b + 32]
            fixed += blk[0:8] + blk[16:24] + blk[8:16] + blk[24:32]
        cols = fixed
    return cols


def main(argv):
    if not argv or argv[0] not in ("list", "png"):
        print(__doc__)
        return 2
    t = tables()
    if argv[0] == "list":
        for name, (addr, ents) in t.items():
            if len(argv) > 1 and name.upper() != argv[1].upper():
                continue
            print("== %s (table $%X, %d entries)" % (name, addr, len(ents)))
            path = local_path(name)
            data = open(path, "rb").read() if os.path.exists(path) else b""
            for i, (sec, cnt, size, w, h) in enumerate(ents):
                o = sec * 2048
                kind = ""
                if data[o:o + 8] == cpx.MAGIC:
                    kind = "cpx %d" % struct.unpack_from("<I", data, o + 8)[0]
                elif data[o:o + 4] == b"VAGp":
                    kind = "vag " + data[o + 0x20:o + 0x30].split(b"\0")[0].decode("latin-1")
                print("%4d %6d %5d %8d %4d %4d  %s" % (i, sec, cnt, size, w, h, kind))
        return 0
    from PIL import Image
    name, outdir = argv[1], argv[2]
    os.makedirs(outdir, exist_ok=True)
    addr, ents = t[name]
    data = open(local_path(name), "rb").read()
    pal_next = {}
    last_pal = None
    swizzled = []
    for i, (sec, cnt, size, w, h) in enumerate(ents):
        if w == 0 and i > 0:
            pal_next[i - 1] = i
    for i, (sec, cnt, size, w, h) in enumerate(ents):
        if not w or data[sec * 2048:sec * 2048 + 8] != cpx.MAGIC:
            continue
        raw = cpx.unpack(data, sec * 2048)[0]
        bpp = len(raw) * 8 // (w * h)
        pal = None
        bpp = len(raw) * 8 // (w * h)
        if i in pal_next:
            ps = ents[pal_next[i]][0] * 2048
            pe = ents[pal_next[i]]
            pal = palette(cpx.unpack(data, ps)[0] if data[ps:ps + 8] == cpx.MAGIC else data[ps:ps + pe[2]])
            last_pal = pal
        elif bpp == 8 and last_pal:
            pal = last_pal   # no palette of its own: the previous picture's (a guess)
        if bpp == 8 and pal and w % 16 == 0 and h % 4 == 0 and w * h == len(raw):
            import swz
            u = swz.unswizzle8(raw, w, h)
            if swz.noise(u, w, h, pal) < 0.7 * swz.noise(raw, w, h, pal):
                raw = u
                swizzled.append(i)
        if bpp == 8 and pal:
            img = Image.new("RGBA", (w, h))
            img.putdata([(r, g, b, min(255, a * 2)) for r, g, b, a in (pal[x] for x in raw[:w * h])])
        elif bpp == 32:
            img = Image.frombytes("RGBA", (w, h), raw[:w * h * 4])
            img = Image.merge("RGBA", img.split()[:3] + (img.split()[3].point(lambda a: min(255, a * 2)),))
        elif bpp == 8:
            img = Image.frombytes("L", (w, h), raw[:w * h])
        elif bpp == 4:
            img = Image.frombytes("L", (w, h), bytes(((b >> s) & 15) * 17 for b in raw for s in (0, 4))[:w * h])
        else:
            print("%d: %dx%d, %d bytes (%d bpp?) skipped" % (i, w, h, len(raw), bpp))
            continue
        img.save(os.path.join(outdir, "%s_%03d.png" % (os.path.splitext(name)[0], i)))
    print(name, "swizzled:", " ".join(map(str, swizzled)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
