"""Movie captions: English drawn by the game into each decoded movie frame (the movies themselves are untouched).

The movie player (Sony libmpeg sample code, playPss at $134BA0) decodes each frame into an RGB32 buffer of
16x16 macroblocks stored column by column (setLoadImageTagsYX: block (x/16)*(H/16) + y/16, 1024 bytes each),
then uploads it to the screen. Two hooks:
  CAP_OPEN  replaces `jal strFileOpen` in Movie_Play ($1368B0; a0 = the movie's file name): remembers which
            movie plays and sets the frame counter to 0.
  CAP_PIC   replaces `jal sceMpegGetPicture` in playPss ($134E38; a0 = mpeg state: width at +0, height at +4,
            a1 = frame buffer): decodes as before, counts the frame, then paints the letters of every caption
            due at that frame into the buffer (through the uncached address, so the upload sees them).
Our code, font and captions are an extra program block loaded at ORG, inside the free top of the heap area
(_end $1FC0C80 .. stack $1FE8000; the game allocates nothing there itself: only the C library's few small stdio
buffers come from the bottom of that area).

Captions: script/moviecaps.json {"OP2MOV": [[start, end, "line 1\\nline 2", {"y": 150, "box": false}], ...]}
times in seconds (30 frames a second); y = top of the first line in movie pixels (movies are 320 wide, shown
double size); box = black box behind each line; block (with box) = one box behind all the lines (w = its least
width); at = the time
the preview shows.
Machine-screen clips (script/moviecaps_dymov.json, DY00..DY46): the Dai Yamato overlay's IPU player is hooked too
(CAP_IPU, apply_dy -> OL_DY.BIN); their letters are bigger and drawn taller (STYLES["lcd"]).
  python -X utf8 tools/moviecap.py --preview DIR [MOVIE...]   pictures of each caption on its movie frame
  apply(elf) -> elf                                    in tools/build.py
"""
import json
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "ps2"))
import mipsasm  # noqa: E402
import imgarc  # noqa: E402
from game import ROOT  # noqa: E402

SPEC = os.path.join(ROOT, "script", "moviecaps.json")
TTF = os.path.join(HERE, "from_ps1", "fonts", "DejaVuSans-Bold.ttf")
FPS = 30
PX = 11                      # letter size in movie pixels (22 on screen)
LINE = 14                    # line spacing
# letter styles: (size, vertical stretch, line spacing). The machine screen shows its 320x240 clips squashed to
# about 0.65 of their height (300x155 of an 800x600 picture), so its letters are drawn 1.45x taller.
STYLES = {"movie": (PX, 1.0, LINE), "lcd": (14, 1.45, 21)}
ORG = 0x1FD0000              # our block (64 KB above _end, left to stdio buffers); must end below STACK_LOW
STACK_LOW = 0x1FE8000
HEAP_START = 0x1FC0C80
MOVIES = {"FP01_B": 0x263920, "OPMOV": 0x263940, "ENMOV": 0x263960, "OP2MOV": 0x263980}
SIZES = {"FP01_B": (720, 480), "OPMOV": (320, 224), "ENMOV": (320, 224), "OP2MOV": (320, 176)}
HOOK_OPEN = (0x1368B0, "strFileOpen", "CAP_OPEN")
HOOK_PIC = (0x134E38, "sceMpegGetPicture", "CAP_PIC")
# Dai Yamato machine-screen clips (DYMOV.BIN, 47 IPU streams of 320x240, played by IPU_IpuPlay in the DY overlay
# OL_DY.BIN, which is loaded whole - header included - at $1AD1D80). Named DY00..DY46 = the clip number.
DY_BASE = 0x1AD1D80
DY_HOOK = 0x1AD356C          # `jal $100E68` (a0 = a1 = 0) right after the IDEC decode into IPUcscBuff finished
DY_EXT = {"DY_CLIP": 0x274A30,     # DyMoviePrev: the clip playing
          "DY_FRAME": 0x1F58F54,   # IPU_IpuPlay's frame counter (0 at the clip's start)
          "DY_BUF": 0x275300,      # IPUcscBuff: RGB32 16x16 macroblocks, row by row (raster order)
          "DY_AFTER": 0x100E68}
# Dai Yamato machine voice subtitles (script/voices_dy.json): DY_PLAY_SOUND (n = the SOUND_DY clip DY_nn) is
# hooked at its entry in OL_DY.BIN (VSND remembers the line), and the main loop's `jal CfUpdate` (VDRAW queues
# the line with the game's own font, a black copy 2 px lower right first, then lets CfUpdate draw everything).
VOICES = os.path.join(ROOT, "script", "voices_dy.json")
VFPS = 60                    # main-loop frames a second
SND_HOOK = 0x1ADB270         # DY_PLAY_SOUND: addiu sp, sp, -0x30 / sd ra, 0x20(sp)
SND_WORDS = (0x27BDFFD0, 0xFFBF0020)
CFU_HOOK = 0x125EDC          # jal CfUpdate in the main loop
V_EXT = {"SND_BACK": 0x1ADB278, "CfUpdate": 0x178490, "CfSetColor": 0x1780E0, "CfSetSpace": 0x178140,
         "CfDrawString": 0x178290, "CF_RGB": 0x1AD18B0, "CF_SPACE": 0x1AD18D0, "CF_IDX": 0x2751B4,
         "CF_BUF": 0x1ACD850}
DYMOV = os.path.join(ROOT, "work", "dymov")   # NN_f.ipu: the clips as plain .ipu files (previews only)


def key(name):
    """-> (table key, width, height, layout 0 = blocks column by column / 1 = row by row)."""
    if name.startswith("DY"):
        return 0x40000000 | int(name[2:]), 320, 240, 1
    return (MOVIES[name],) + SIZES[name] + (0,)


def style(name):
    return "lcd" if name.startswith("DY") else "movie"


COLORS = [0, 0x80000000, 0x80FFFFFF, 0x80A0A0A0, 0x80505050]   # (none), black, white, light, dark (ABGR)
CHARS = [chr(c) for c in range(0x20, 0x7F)]


def font(st="movie"):
    """-> {char: (advance, glyph array of colour indices)} for printable ASCII."""
    px, ys, _line = STYLES[st]
    f = ImageFont.truetype(TTF, px * 4)
    out = {}
    asc, desc = f.getmetrics()
    h = (asc + desc + 3) // 4 + 2
    for ch in CHARS:
        adv = int(round(f.getlength(ch) / 4))
        w = max(adv, 1) + 2
        big = Image.new("L", (w * 4, h * 4), 0)
        ImageDraw.Draw(big).text((4, 4), ch, font=f, fill=255)
        cov = np.array(big.resize((w, int(round(h * ys))), Image.LANCZOS)).astype(float) / 255
        txt = cov > 0.5
        aa = (cov > 0.2) & ~txt
        ring = np.zeros_like(txt)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                ring |= np.roll(np.roll(cov > 0.2, dy, 0), dx, 1)
        g = np.zeros(cov.shape, np.uint8)
        g[ring] = 1
        g[aa] = 3
        g[txt] = 2
        out[ch] = (adv, g)
    return out


def seconds(t):
    if isinstance(t, str) and ":" in t:
        m, s = t.split(":")
        return int(m) * 60 + float(s)
    return float(t)


def layout(text, opts, fnt, size, LINE=LINE):
    """-> list of items (x, y, kind, data): glyph letters and boxes, centred lines."""
    W, H = size
    lines = text.split("\n")
    y0 = opts.get("y", H - 8 - LINE * len(lines))
    items, boxes = [], []
    gh = next(iter(fnt.values()))[1].shape[0]
    for n, line in enumerate(lines):
        width = sum(fnt[c][0] for c in line)
        x = (W - width) // 2
        y = y0 + n * LINE
        if x < 2 or x + width > W - 2:
            raise SystemExit("caption too wide (%d px of %d): %r" % (width, W - 4, line))
        if opts.get("box"):
            boxes.append((x - 4, y - 1, width + 8, gh))
        for c in line:
            if c != " ":
                items.append((x - 1, y - 1, c))
            x += fnt[c][0]
    if y0 < 0 or y0 + LINE * len(lines) + 2 > H:
        raise SystemExit("caption outside the picture: %r" % text)
    if opts.get("block") and boxes:         # one box behind all the lines, as wide as the widest
        x0 = min(b[0] for b in boxes)
        x1 = max(b[0] + b[2] for b in boxes)
        if x1 - x0 < opts.get("w", 0):     # w: at least this wide (centred), to hide a wide Japanese line
            x0 = (W - opts["w"]) // 2
            x1 = x0 + opts["w"]
        boxes = [(x0, boxes[0][1], x1 - x0, boxes[-1][1] + boxes[-1][3] - boxes[0][1])]
        assert boxes[0][3] < 128, "block too tall"
    return boxes, items


def load():
    """script/moviecaps.json and any script/moviecaps_*.json (one movie per file is fine)."""
    import glob
    out = {}
    for p in sorted(glob.glob(os.path.join(ROOT, "script", "moviecaps*.json"))):
        with open(p, encoding="utf-8") as f:
            for k, v in json.load(f).items():
                if not k.startswith("_"):
                    out.setdefault(k, []).extend(v)
    return out


ASM = r"""
CAP_OPEN:
    la t0, CUR
    sw a0, 0(t0)
    sw zero, 4(t0)
    j strFileOpen
    nop

CAP_PIC:
    addiu sp, sp, -32
    sw ra, 0(sp)
    sw a1, 8(sp)
    jal sceMpegGetPicture
    nop
    sw v0, 16(sp)
    bltz v0, pic_out
    nop
    la t0, CUR
    lw a0, 0(t0)
    lw a1, 4(t0)
    addiu t2, a1, 1
    sw t2, 4(t0)
    jal DRAW
    lw a2, 8(sp)
pic_out:
    lw v0, 16(sp)
    lw ra, 0(sp)
    jr ra
    addiu sp, sp, 32

CAP_IPU:
    addiu sp, sp, -16
    sw ra, 0(sp)
    li t0, DY_CLIP
    lw a0, 0(t0)
    lui t1, 0x4000
    or a0, a0, t1
    li t0, DY_FRAME
    lw a1, 0(t0)
    li t0, DY_BUF
    jal DRAW
    lw a2, 0(t0)
    lw ra, 0(sp)
    addiu sp, sp, 16
    move a0, zero
    j DY_AFTER
    move a1, zero

DRAW:
    addiu sp, sp, -80
    sw ra, 0(sp)
    sw s0, 8(sp)
    sw s1, 16(sp)
    sw s2, 24(sp)
    sw s3, 32(sp)
    sw s4, 40(sp)
    sw s5, 48(sp)
    sw s6, 56(sp)
    sw s7, 64(sp)
    move s6, a1
    li t0, 0x20000000
    or s1, a2, t0
    la t3, TABLE
find:
    lw t4, 0(t3)
    beq t4, zero, done
    nop
    beq t4, a0, found
    nop
    b find
    addiu t3, t3, 16
found:
    lw s2, 4(t3)
    lhu s3, 8(t3)
    lhu s4, 10(t3)
    lw t0, 12(t3)
    bne t0, zero, rows
    nop
    sll s5, s4, 6
    b rec
    addiu s0, zero, 1024
rows:
    li s5, 1024
    sll s0, s3, 6
rec:
    lhu t5, 0(s2)
    li t6, 0xFFFF
    beq t5, t6, done
    nop
    lhu t6, 2(s2)
    lhu t7, 4(s2)
    addiu s2, s2, 8
    sltu t8, s6, t5
    bne t8, zero, skip
    nop
    sltu t8, s6, t6
    bne t8, zero, items
    nop
skip:
    sll t8, t7, 3
    b rec
    addu s2, s2, t8
items:
    beq t7, zero, rec
    nop
    lhu a0, 0(s2)
    lhu a1, 2(s2)
    lhu a2, 4(s2)
    lhu a3, 6(s2)
    addiu s2, s2, 8
    addiu t7, t7, -1
    li t6, 0xFFFF
    bne a2, t6, glyph
    nop
    # box: a3 = width | height << 9, black
    andi t0, a3, 0x1FF
    srl t1, a3, 9
    move t2, zero
    li t9, 0x80000000
    b bpix
    nop
glyph:
    la t9, GLYPHS
    sll a2, a2, 3
    addu t9, t9, a2
    lbu t0, 0(t9)
    lbu t1, 1(t9)
    lw t2, 4(t9)
    move t9, zero
bpix:
    # t0 = width, t1 = height, t2 = pixel data (0 = solid colour t9), (a0, a1) = top left
    move t3, zero
brow:
    beq t3, t1, items
    nop
    move t4, zero
bcol:
    beq t4, t0, bnext
    nop
    beq t2, zero, solid
    move v1, t9
    lbu v1, 0(t2)
    addiu t2, t2, 1
    beq v1, zero, bskip
    sll v1, v1, 2
    la t8, COLORS
    addu t8, t8, v1
    lw v1, 0(t8)
solid:
    addu t5, a0, t4
    addu t6, a1, t3
    sltu t8, t5, s3
    beq t8, zero, bskip
    nop
    sltu t8, t6, s4
    beq t8, zero, bskip
    nop
    srl t8, t5, 4
    mult t8, s5
    mflo t8
    srl a2, t6, 4
    mult a2, s0
    mflo a2
    addu t8, t8, a2
    andi a2, t6, 15
    sll a2, a2, 6
    addu t8, t8, a2
    andi a2, t5, 15
    sll a2, a2, 2
    addu t8, t8, a2
    addu t8, t8, s1
    sw v1, 0(t8)
bskip:
    b bcol
    addiu t4, t4, 1
bnext:
    b brow
    addiu t3, t3, 1
done:
    lw ra, 0(sp)
    lw s0, 8(sp)
    lw s1, 16(sp)
    lw s2, 24(sp)
    lw s3, 32(sp)
    lw s4, 40(sp)
    lw s5, 48(sp)
    lw s6, 56(sp)
    lw s7, 64(sp)
    jr ra
    addiu sp, sp, 80
CUR:
    .word 0, 0

VSND:
    sltiu t0, a0, 50
    beq t0, zero, vs_go
    sll t1, a0, 4
    la t2, VTAB
    addu t1, t1, t2
    lw t3, 0(t1)
    beq t3, zero, vs_go
    nop
    la t2, VCUR
    sw t3, 0(t2)
    lw t4, 4(t1)
    sw t4, 4(t2)
    lw t4, 8(t1)
    sw t4, 8(t2)
    lw t4, 12(t1)
    sw t4, 12(t2)
vs_go:
    addiu sp, sp, -0x30
    j SND_BACK
    sd ra, 0x20(sp)

VDRAW:
    addiu sp, sp, -96
    sd ra, 0(sp)
    sq s0, 16(sp)
    sq s1, 32(sp)
    sq s2, 48(sp)
    sq s3, 64(sp)
    sq s4, 80(sp)
    la s0, VCUR
    lw t1, 4(s0)
    blez t1, vd_out
    addiu t1, t1, -1
    sw t1, 4(s0)
    # the colour the game leaves: its last colour command this frame, else the current one
    li t0, CF_RGB
    lw s1, 0(t0)
    lw s2, 4(t0)
    lw s3, 8(t0)
    li t0, CF_IDX
    lw t1, 0(t0)
    li t2, CF_BUF
    move t3, zero
scan:
    slt t4, t3, t1
    beq t4, zero, scanned
    sll t5, t3, 1
    addu t5, t5, t2
    lh t6, 0(t5)
    addiu t7, zero, 3
    bne t6, t7, sc_len
    nop
    lh s1, 2(t5)
    lh s2, 4(t5)
    lh s3, 6(t5)
sc_len:
    addiu t7, zero, 1
    beq t6, t7, l5
    addiu t7, zero, 2
    beq t6, t7, l2
    addiu t7, zero, 3
    beq t6, t7, l4
    addiu t7, zero, 4
    beq t6, t7, l3
    nop
    b scanned
    nop
l5:
    b scan
    addiu t3, t3, 5
l4:
    b scan
    addiu t3, t3, 4
l3:
    b scan
    addiu t3, t3, 3
l2:
    b scan
    addiu t3, t3, 2
scanned:
    li t0, CF_SPACE
    lw s4, 0(t0)
    lw t1, 4(t0)
    sw t1, 8(sp)
    move a0, zero
    move a1, zero
    jal CfSetColor
    move a2, zero
    addiu a0, zero, 24
    jal CfSetSpace
    addiu a1, zero, 24
    lw a0, 0(s0)
    lw a1, 8(s0)
    addiu a1, a1, 2
    lw a2, 12(s0)
    addiu a2, a2, 2
    jal CfDrawString
    addiu a3, zero, 0x7ffe
    addiu a0, zero, 255
    addiu a1, zero, 255
    jal CfSetColor
    addiu a2, zero, 255
    lw a0, 0(s0)
    lw a1, 8(s0)
    lw a2, 12(s0)
    jal CfDrawString
    addiu a3, zero, 0x7ffe
    move a0, s1
    move a1, s2
    jal CfSetColor
    move a2, s3
    move a0, s4
    jal CfSetSpace
    lw a1, 8(sp)
vd_out:
    ld ra, 0(sp)
    lq s0, 16(sp)
    lq s1, 32(sp)
    lq s2, 48(sp)
    lq s3, 64(sp)
    lq s4, 80(sp)
    j CfUpdate
    addiu sp, sp, 96
    .align 4
VCUR:
    .word 0, 0, 0, 0
"""


def voices():
    """script/voices_dy.json -> {n: (text, seconds, y)} (n = the DY_nn sound)."""
    if not os.path.exists(VOICES):
        return {}
    d = json.load(open(VOICES, encoding="utf-8"))
    out = {}
    for k, v in d.items():
        if k.startswith("_"):
            continue
        text, secs = v[0], v[1]
        assert all(0x20 <= ord(c) < 0x7F for c in text) and len(text) <= 50, text
        out[int(k)] = (text, secs, d.get("_y", 380))
    return out


def build_blob(caps):
    sym = imgarc.symbols()
    ext = {k: sym[k][0] for k in ("strFileOpen", "sceMpegGetPicture")}
    ext.update(DY_EXT)
    ext.update(V_EXT)
    fonts = {st: font(st) for st in STYLES}
    order = list(STYLES)
    code, labels = mipsasm.assemble(ASM, ORG, dict(ext, TABLE=0, GLYPHS=0, COLORS=0, VTAB=0), ee=True)
    pos = ORG + ((len(code) + 15) & ~15)
    layout_ = {}
    layout_["COLORS"] = pos
    pos += 4 * len(COLORS)
    layout_["GLYPHS"] = pos
    pos += 8 * len(CHARS) * len(order)
    gdata = {}
    for st in order:
        for ch in CHARS:
            gdata[st, ch] = pos
            pos += fonts[st][ch][1].size
    pos = (pos + 15) & ~15
    layout_["TABLE"] = pos
    lists = {}
    pos += 16 * (len(caps) + 1)
    for name, items in caps.items():
        rec = bytearray()
        for start, end, text, *opt in items:
            opts = opt[0] if opt else {}
            st = style(name)
            boxes, letters = layout(text, opts, fonts[st], key(name)[1:3], STYLES[st][2])
            body = bytearray()
            for x, y, w, h in boxes:
                body += struct.pack("<4H", x, y, 0xFFFF, w | h << 9)
            for x, y, c in letters:
                body += struct.pack("<4H", x, y, order.index(st) * len(CHARS) + CHARS.index(c), 0)
            rec += struct.pack("<4H", int(round(seconds(start) * FPS)), int(round(seconds(end) * FPS)),
                               len(boxes) + len(letters), 0) + body
        rec += struct.pack("<4H", 0xFFFF, 0, 0, 0)
        lists[name] = (pos, bytes(rec))
        pos += (len(rec) + 15) & ~15
    vo = voices()
    layout_["VTAB"] = pos
    pos += 16 * 50
    vstr = {}
    for n, (text, _s, _y) in sorted(vo.items()):
        vstr[n] = pos
        pos += len(text) + 1
    pos = (pos + 15) & ~15
    end = pos
    if end > STACK_LOW:
        raise SystemExit("caption block too big: ends at %x, stack starts %x" % (end, STACK_LOW))
    code, labels = mipsasm.assemble(ASM, ORG, dict(ext, **layout_), ee=True)
    blob = bytearray(end - ORG)
    blob[:len(code)] = code
    for i, c in enumerate(COLORS):
        struct.pack_into("<I", blob, layout_["COLORS"] - ORG + 4 * i, c)
    for j, st in enumerate(order):
        for i, ch in enumerate(CHARS):
            g = fonts[st][ch][1]
            struct.pack_into("<BBHI", blob, layout_["GLYPHS"] - ORG + 8 * (j * len(CHARS) + i), g.shape[1],
                             g.shape[0], 0, gdata[st, ch])
            blob[gdata[st, ch] - ORG:gdata[st, ch] - ORG + g.size] = g.tobytes()
    for n, (name, (p, rec)) in enumerate(lists.items()):
        k, w, h, lay = key(name)
        struct.pack_into("<IIHHI", blob, layout_["TABLE"] - ORG + 16 * n, k, p, w, h, lay)
        blob[p - ORG:p - ORG + len(rec)] = rec
    for n, (text, secs, y) in vo.items():
        x = (640 - 12 * len(text)) // 2
        struct.pack_into("<4I", blob, layout_["VTAB"] - ORG + 16 * n, vstr[n], int(round(secs * VFPS)), x, y)
        blob[vstr[n] - ORG:vstr[n] - ORG + len(text)] = text.encode("ascii")
    return bytes(blob), labels, fonts


def apply(elf, log=print):
    caps = load()
    if not caps:
        return elf
    blob, labels, _ = build_blob(caps)
    e = bytearray(elf)
    off = imgarc.ELF_OFF - 0x100000
    hooks = [HOOK_OPEN, HOOK_PIC] + ([(CFU_HOOK, "CfUpdate", "VDRAW")] if voices() else [])
    for addr, callee, label in hooks:
        want = 0x0C000000 | (imgarc.symbols()[callee][0] >> 2) & 0x3FFFFFF
        have = struct.unpack_from("<I", e, addr + off)[0]
        assert have == want, "%x: %08x" % (addr, have)
        struct.pack_into("<I", e, addr + off, 0x0C000000 | (labels[label] >> 2) & 0x3FFFFFF)
    phoff, = struct.unpack_from("<I", e, 0x1C)
    phnum, = struct.unpack_from("<H", e, 0x2C)
    assert phoff + 32 * (phnum + 1) <= imgarc.ELF_OFF and not any(e[phoff + 32 * phnum:phoff + 32 * phnum + 32])
    # the block goes over the start of the debug information that follows the loaded data in the file (never
    # loaded, so the file keeps its size and its place on the disc)
    pos = max(off + o + fs for t, o, va, pa, fs, *_ in
              [struct.unpack_from("<8I", e, phoff + 32 * i) for i in range(phnum)] if t == 1 for off in [0])
    pos = (pos + 63) & ~63
    assert pos + len(blob) <= len(e)
    e[pos:pos + len(blob)] = blob
    struct.pack_into("<8I", e, phoff + 32 * phnum, 1, pos, ORG, ORG, len(blob), len(blob), 7, 0x10)
    struct.pack_into("<H", e, 0x2C, phnum + 1)
    log("movie captions: %d in %d movies, block %x-%x (%d bytes)" % (
        sum(len(v) for v in caps.values()), len(caps), ORG, ORG + len(blob), len(blob)))
    return bytes(e)


def apply_dy(ol, log=print):
    """OL_DY.BIN with IPU_IpuPlay's hook pointing at CAP_IPU (only when there are DY captions)."""
    caps = load()
    if not any(k.startswith("DY") for k in caps) and not voices():
        return ol
    _blob, labels, _ = build_blob(caps)
    o = bytearray(ol)
    assert o[:4] == b"MWo3"
    if voices():
        at = SND_HOOK - DY_BASE
        assert struct.unpack_from("<2I", o, at) == SND_WORDS, "DY_PLAY_SOUND changed"
        struct.pack_into("<2I", o, at, 0x08000000 | (labels["VSND"] >> 2) & 0x3FFFFFF, 0)
        log("voice subtitles: %d lines (hooks DY_PLAY_SOUND, CfUpdate)" % len(voices()))
    at = DY_HOOK - DY_BASE
    have = struct.unpack_from("<I", o, at)[0]
    assert have == 0x0C000000 | (DY_EXT["DY_AFTER"] >> 2), "%x: %08x" % (DY_HOOK, have)
    struct.pack_into("<I", o, at, 0x0C000000 | (labels["CAP_IPU"] >> 2) & 0x3FFFFFF)
    log("machine-screen captions: %d in %d clips (hook in OL_DY.BIN)" % (
        sum(len(v) for k, v in caps.items() if k.startswith("DY")), sum(k.startswith("DY") for k in caps)))
    return bytes(o)


def frame_png(name, t, png):
    import subprocess
    if name.startswith("DY"):
        n = int(round(t * FPS))
        subprocess.run(["ffmpeg", "-v", "error", "-f", "ipu", "-i", os.path.join(DYMOV, name[2:] + "_f.ipu"),
                        "-vf", r"select=eq(n\,%d)" % n, "-fps_mode", "vfr", "-frames:v", "1", "-y", png], check=True)
    else:
        subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.2f" % t, "-i",
                        os.path.join(ROOT, "work", "disc", "MOVIE", name + ".PSS"), "-frames:v", "1", "-y", png],
                       check=True)


def preview(outdir, only=()):
    caps = load()
    blob, labels, fonts = build_blob(caps)
    os.makedirs(outdir, exist_ok=True)
    for name, items in caps.items():
        W, H = key(name)[1:3]
        for k, (start, end, text, *opt) in enumerate(items):
            if only and name not in only:
                continue
            opts = opt[0] if opt else {}
            t = seconds(opts["at"]) if "at" in opts else (seconds(start) + seconds(end)) / 2
            png = os.path.join(outdir, "%s_%02d.png" % (name, k))
            frame_png(name, t, png)
            im = np.array(Image.open(png).convert("RGB"))
            st = style(name)
            fnt = fonts[st]
            boxes, letters = layout(text, opts, fnt, (W, H), STYLES[st][2])
            pal = [None, (0, 0, 0), (255, 255, 255), (160, 160, 160), (80, 80, 80)]
            for x, y, w, h in boxes:
                im[y:y + h, x:x + w] = 0
            for x, y, c in letters:
                g = fnt[c][1]
                for yy in range(g.shape[0]):
                    for xx in range(g.shape[1]):
                        if g[yy, xx] and 0 <= y + yy < H and 0 <= x + xx < W:
                            im[y + yy, x + xx] = pal[g[yy, xx]]
            if st == "lcd":       # as the machine screen shows it (300x155 in an 800x600 picture), doubled
                Image.fromarray(im).resize((600, 310), Image.LANCZOS).save(png)
            else:
                Image.fromarray(im).resize((W * 2, H * 2), Image.NEAREST).save(png)
    print("previews in", outdir)


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--preview":
        preview(sys.argv[2], sys.argv[3:])
    else:
        print(__doc__)
