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
# Dai Yamato machine voice subtitles (script/voices_dy.json) on the play screen, as a sprite of the game's own 2D
# system: the letters the lines need are drawn into the one free corner of the play-screen atlas (IMAGE #036 and
# #038, texture register 0; u 328-640, v 304-320: no sprite list of the program or the machine overlays reads it),
# written to script/pictures/voice_strips.json by `moviecap.py --strips`; each line is a run of letter sprites in
# our sprite list VLIST (VLN: its line number per entry), and our task VACT (made with Act_SetBottom in group 8,
# the play HUD's group, like the game's own windows) shows the entries of the line due.
# DY_PLAY_SOUND (n -> DY_SOUNDS) is hooked at its entry in OL_DY.BIN (VSND remembers the line and makes the task
# when it is not running), the main loop's `jal CfUpdate` counts frames (VTICK). Neither the game's font (its
# texture sits where the play screen draws) nor the machine screen (the reels are sprites, no video) can show
# them.
VOICES = os.path.join(ROOT, "script", "voices_dy.json")
VFPS = 60                    # main-loop frames a second
# DY_PLAY_SOUND's number n -> the clip's own name in SOUND_DY.BIN (n plays DyVoiceInfo $185330 entry n + 13,
# whose third word - 13 is the clip's place in SOUND_DY; stereo pairs take two places)
DY_SOUNDS = ("DY_03 DY_04 DY_05 DY_06 DY_07 DY_08 DY_09 DY_12 DY_13 DY_14 DY_15 DY_17 DY_18 DY_19 DY_20 DY_21 "
             "DY_22 DY_23 DY_25 DY_26 DY_27 DY_28 DY_29 DY_30 DY_31 DY_32 DY_33 DY_34 DY_35 DY_36 DY_37 DY_38 "
             "DY_41 DY_42 DY_43 DY_44 DY_45 DY_46 DY_47 DY_48 DY_00 DY_02_m DY_11_m DY_16_m DY_24_m DY_39_m "
             "DY_40_m").split()
SND_HOOK = 0x1ADB270         # DY_PLAY_SOUND: addiu sp, sp, -0x30 / sd ra, 0x20(sp)
SND_WORDS = (0x27BDFFD0, 0xFFBF0020)
CFU_HOOK = 0x125EDC          # jal CfUpdate in the main loop
V_EXT = {"SND_BACK": 0x1ADB278, "CfUpdate": 0x178490, "Act_SetBottom": 0x1375F0, "Act_SetPtn": 0x1379D0}
V_GROUP = 8
V_ATLAS = (36, 38)                      # play-screen atlases (same layout); 640x320, index 0 = transparent
V_FONT = (328, 304, 640)                # free atlas corner for the letters: x0, y, x1 (16 rows high)
V_H = 16
V_PAD = 5                               # dark margin at both ends of a line
V_SIZE = 13
V_Y = 356                               # screen line (640x448), above the reach window (384)
STRIPS = os.path.join(ROOT, "script", "pictures", "voice_strips.json")
DYMOV = os.path.join(ROOT, "work", "dymov")   # NN_f.ipu: the clips as plain .ipu files (previews only)


def key(name):
    """-> (table key, width, height, layout 0 = blocks column by column / 1 = row by row)."""
    if name.startswith("DY"):
        return 0x40000000 | int(name[2:]), 320, 240, 1
    if name.startswith("V"):
        return 0x50000000 | int(name[1:]), 320, 240, 1
    return (MOVIES[name],) + SIZES[name] + (0,)


def style(name):
    return "lcd" if name.startswith(("DY", "V")) else "movie"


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
    addiu sp, sp, -32
    sd ra, 0(sp)
    sd a0, 8(sp)
    la t0, VLAST
    lw t1, 0(t0)
    addiu t1, t1, 1
    sw t1, 0(t0)
    sw a0, 4(t0)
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
    # our task ran in the last few frames? if not, make it
    la t0, VTICKN
    lw t1, 0(t0)
    la t2, VHEART
    lw t3, 0(t2)
    subu t1, t1, t3
    sltiu t1, t1, 3
    bne t1, zero, vs_go
    nop
    la a0, VACT
    jal Act_SetBottom
    addiu a1, zero, V_GROUP
    la t0, VTICKN
    lw t1, 0(t0)
    la t2, VHEART
    sw t1, 0(t2)
vs_go:
    ld a0, 8(sp)
    ld ra, 0(sp)
    addiu sp, sp, 32
    addiu sp, sp, -0x30
    j SND_BACK
    sd ra, 0x20(sp)

VTICK:
    la t0, VTICKN
    lw t1, 0(t0)
    addiu t1, t1, 1
    sw t1, 0(t0)
    la t0, VCUR
    lw t1, 4(t0)
    blez t1, vt_out
    addiu t1, t1, -1
    sw t1, 4(t0)
vt_out:
    j CfUpdate
    nop

VACT:
    addiu sp, sp, -32
    sd ra, 0(sp)
    sd s0, 8(sp)
    move s0, a0
    lw t0, 0x6c(s0)
    bne t0, zero, va_run
    nop
    la a1, VLIST
    jal Act_SetPtn
    move a0, s0
    lw t0, 0x24(s0)
    sw zero, 0(t0)
    sw zero, 4(t0)
    addiu t1, zero, 0x7fed
    sw t1, 8(t0)
    la t1, VLIST
    sw t1, 0x30(s0)
    lw t1, 0(s0)
    ori t1, t1, 0x12
    sw t1, 0(s0)
    sw zero, 0x70(s0)
    addiu t1, zero, 1
    sw t1, 0x6c(s0)
va_run:
    la t0, VTICKN
    lw t1, 0(t0)
    la t2, VHEART
    sw t1, 0(t2)
    # the strip due: VCUR frames left > 0 and <= frames shown -> its strip number, else none
    la t0, VCUR
    addiu t5, zero, -1
    lw t1, 4(t0)
    blez t1, va_set
    lw t2, 12(t0)
    slt t2, t2, t1
    bne t2, zero, va_set
    nop
    lw t5, 8(t0)
va_set:
    la t3, VLIST
    la t4, VLN
    addiu t7, zero, -1
va_loop:
    lw t6, 0(t3)
    beq t6, t7, va_out
    lbu t8, 0(t4)
    xor t8, t8, t5
    sltiu t8, t8, 1
    sw t8, 40(t3)
    addiu t3, t3, 44
    b va_loop
    addiu t4, t4, 1
va_out:
    ld ra, 0(sp)
    ld s0, 8(sp)
    jr ra
    addiu sp, sp, 32

    .align 4
VCUR:
    .word 0, 0, 0, 0
VLAST:
    .word 0, 0
VTICKN:
    .word 0
VHEART:
    .word 0x80000000
"""


def voices():
    """script/voices_dy.json {"DY_nn": [...]} -> {n: (text, seconds, delay)} (n = DY_PLAY_SOUND's number)."""
    if not os.path.exists(VOICES):
        return {}
    d = json.load(open(VOICES, encoding="utf-8"))
    out = {}
    for k, v in d.items():
        if k.startswith("_"):
            continue
        text, secs = v[0], v[1]
        assert all(0x20 <= ord(c) < 0x7F for c in text), text
        out[DY_SOUNDS.index(k)] = (text, secs, v[2] if len(v) > 2 else 0)
    return out


def _vfont():
    return ImageFont.truetype(os.path.join(HERE, "from_ps1", "fonts", "DejaVuSans-Bold.ttf"), V_SIZE)


def voice_texts():
    out = []
    for text, *_r in voices().values():
        if text not in out:
            out.append(text)
    return out


def voice_glyphs():
    """-> {letter: (u, w)}: the letters of all lines (and "|" = a line's dark end margin) side by side in the
    free corner, edge to edge (as the game packs its own digits)."""
    f = _vfont()
    chars = sorted(set("".join(voice_texts())) - {" "}) + [" ", "|"]
    out, x = {}, V_FONT[0]
    for c in chars:
        w = V_PAD if c == "|" else max(1, int(round(f.getlength(c))))
        out[c] = (x, w)
        x += w
    if x > V_FONT[2]:
        raise SystemExit("voice letters don't fit in the atlas corner (%d > %d)" % (x, V_FONT[2]))
    return out


def voice_runs():
    """-> [(line number, u, w, x)]: every letter sprite of every line, x on the 640-wide screen (centred)."""
    g = voice_glyphs()
    out = []
    for n, t in enumerate(voice_texts()):
        cs = "|" + t + "|"
        x = (640 - sum(g[c][1] for c in cs)) // 2
        for c in cs:
            out.append((n, g[c][0], g[c][1], x))
            x += g[c][1]
    return out


def strips_spec():
    """script/pictures/voice_strips.json: the letters drawn into both atlases (white on a dark box)."""
    ops = []
    for c, (u, w) in voice_glyphs().items():
        ops.append({"fill": [u, V_FONT[1], u + w, V_FONT[1] + V_H],
                    "color": [16, 16, 32]})
        if c.strip() and c != "|":
            ops.append({"text": c, "box": [u, V_FONT[1], u + w, V_FONT[1] + V_H], "size": V_SIZE,
                        "color": [250, 250, 250], "align": "center", "vref": "Ay|", "squeeze": False})
    return [{"arc": "IMAGE.BIN", "pic": n, "note": "letters for the Dai Yamato machine's voice subtitles "
             "(tools/moviecap.py --strips; do not edit by hand)", "ops": ops} for n in V_ATLAS]


def build_blob(caps):
    sym = imgarc.symbols()
    ext = {k: sym[k][0] for k in ("strFileOpen", "sceMpegGetPicture")}
    ext.update(DY_EXT)
    ext.update(V_EXT)
    ext["V_GROUP"] = V_GROUP
    fonts = {st: font(st) for st in STYLES}
    order = list(STYLES)
    code, labels = mipsasm.assemble(ASM, ORG, dict(ext, TABLE=0, GLYPHS=0, COLORS=0, VTAB=0, VLIST=0, VLN=0, V_GROUP=V_GROUP), ee=True)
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
    runs = voice_runs() if vo else []
    layout_["VLIST"] = pos
    pos += 44 * (len(runs) + 1)
    layout_["VLN"] = pos
    pos += (len(runs) + 3) & ~3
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
    texts = voice_texts() if vo else []
    for n, (text, secs, delay) in vo.items():
        # VTAB / VCUR: 1, frames left (delay + shown), strip number, frames shown (shown while left <= this)
        struct.pack_into("<4I", blob, layout_["VTAB"] - ORG + 16 * n, 1,
                         int(round((delay + secs) * VFPS)), texts.index(text), int(round(secs * VFPS)))
    for k, (line, u, w, x) in enumerate(runs):
        # the game's sprite-list entry (44 bytes): 0, texture register, u, v, w, h, x, y (16 bit), priority, ..,
        # shown (word 10)
        struct.pack_into("<6IhhI", blob, layout_["VLIST"] - ORG + 44 * k, 0, 0, u, V_FONT[1], w, V_H, x, V_Y, 10)
        blob[layout_["VLN"] - ORG + k] = line
    if runs:
        struct.pack_into("<i", blob, layout_["VLIST"] - ORG + 44 * len(runs), -1)
    return bytes(blob), labels, fonts


def apply(elf, log=print):
    caps = load()
    if not caps:
        return elf
    if voices():
        cur = json.load(open(STRIPS, encoding="utf-8")) if os.path.exists(STRIPS) else None
        assert cur == strips_spec(), "run: python -X utf8 tools/moviecap.py --strips (then rebuild)"
    blob, labels, _ = build_blob(caps)
    e = bytearray(elf)
    off = imgarc.ELF_OFF - 0x100000
    hooks = [HOOK_OPEN, HOOK_PIC] + ([(CFU_HOOK, "CfUpdate", "VTICK")] if voices() else [])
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
    if len(sys.argv) > 1 and sys.argv[1] == "--strips":
        with open(STRIPS, "w", encoding="utf-8") as f:
            f.write("[\n" + ",\n".join("  " + json.dumps(e, ensure_ascii=False) for e in strips_spec()) + "\n]\n")
        print(STRIPS)
    elif len(sys.argv) > 2 and sys.argv[1] == "--preview":
        preview(sys.argv[2], sys.argv[3:])
    else:
        print(__doc__)
