"""Builds script/pictures/menus.json (menus helper)."""
import json, os

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
PLATE = [91, 62, 101]
GREY = [178, 186, 191]
specs = []

import numpy as np
from PIL import Image
_cache = {}
def img(n):
    if n not in _cache:
        _cache[n] = np.array(Image.open(os.path.join(ROOT, "work", "png", "IMAGE", "IMAGE_%03d.png" % n)).convert("RGB")).astype(int)
    return _cache[n]

def textcols(n, box, refs, tol=8, keep=()):
    """colours inside box that are not (within tol) any colour seen in the clean reference boxes."""
    a = img(n)
    x0, y0, x1, y1 = box
    inside = {tuple(c) for c in a[y0:y1, x0:x1].reshape(-1, 3)}
    bg = np.array(sorted({tuple(c) for r in refs for c in a[r[1]:r[3], r[0]:r[2]].reshape(-1, 3)}))
    out = []
    for c in inside:
        if tuple(c) in keep or np.abs(bg - c).max(1).min() > tol:
            out.append([int(v) for v in c])
    return sorted(out)

def clean(n, box, refs, tol=8, grow=1):
    return {"erase": list(box), "match": textcols(n, box, refs, tol), "tol": 2, "grow": grow}

def dil(m, r):
    for _ in range(r):
        g = m.copy(); g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]; m = g
    return m

def maskcols(n, box, core, ctol=40, r=4, frac=0.6, extra=()):
    """colours mostly found within r px of the letter cores (pixels within ctol of a `core` colour)."""
    a = img(n); x0, y0, x1, y1 = box; s = a[y0:y1, x0:x1]
    c = np.zeros(s.shape[:2], bool)
    for k in core:
        c |= np.abs(s - k).max(2) <= ctol
    m = dil(c, r)
    from collections import Counter
    ins = Counter(map(tuple, s[m])); outs = Counter(map(tuple, s[~m]))
    res = [list(map(int, k)) for k, v in ins.items() if v / (v + outs.get(k, 0)) >= frac or k in extra]
    return sorted(res)

def clean2(n, box, core, ctol=40, r=4, frac=0.6, grow=1):
    return {"erase": list(box), "match": maskcols(n, box, core, ctol, r, frac), "tol": 0, "grow": grow}


def bar(words, y0=402, y1=431, plate=PLATE, size=19, col=GREY):
    """words: (x0, x1, english) - plate area right of the icon, text left-aligned like example_bar."""
    ops = []
    for x0, x1, en in words:
        ops.append({"fill": [x0, y0, x1, y1], "color": plate})
        ops.append({"text": en, "box": [x0, y0 + 2, x1, y1 - 1], "size": size, "color": col, "align": "left"})
    return ops


def glow(text, box, size, outer, inner, core, ow1=5, ow2=2, align="left"):
    b2 = [box[0] + ow1 - ow2, box[1], box[2], box[3]] if align == "left" else box
    return [{"text": text, "box": box, "size": size, "color": inner, "outline": outer, "ow": ow1, "align": align},
            {"text": text, "box": b2, "size": size, "color": core, "outline": inner, "ow": ow2, "align": align}]


# ---------------------------------------------------------------- 0: warning
W = [
    "This game contains flashing lamps, flashes of light",
    "and similar effects.",
    "Some people who are sensitive to strong light or",
    "flashing may experience temporary muscle spasms,",
    "loss of consciousness or other symptoms.",
    "Before playing, please read \u201cHealth Precautions\u201d",
    "in the instruction manual.",
]
ops = [{"fill": [84, 112, 550, 306], "color": [50, 57, 121]}]
for i, line in enumerate(W):
    y = 116 + i * 27
    ops.append({"text": line, "box": [86, y, 548, y + 24], "size": 16, "color": [245, 249, 245],
                "outline": [5, 116, 114], "align": "left"})
specs.append({"arc": "IMAGE.BIN", "pic": 0, "note": "Photosensitivity warning", "ops": ops})

# ---------------------------------------------------------------- headers (screen titles)
def header(box, en, white, outl, extra=(), size=21, tolw=30, tolo=50):
    return [{"erase": box, "match": [white], "tol": tolw, "grow": 0},
            {"erase": box, "match": [outl] + list(extra), "tol": tolo, "grow": 1},
            {"text": en, "box": [box[0] + 2, box[1], box[2], box[3]], "size": size, "color": white,
             "outline": outl, "ow": 2, "align": "left"}]

# ---------------------------------------------------------------- 8: option screen bar
specs.append({"arc": "IMAGE.BIN", "pic": 8, "note": "Option screen: button bar",
              "ops": bar([(174, 238, "Select"), (297, 360, "OK"), (420, 483, "Back")])})

# ---------------------------------------------------------------- 14: game mode select
ops = bar([(174, 238, "Select"), (297, 360, "OK"), (420, 483, "Back")])
HB = [102, 25, 420, 53]
ops.append(clean(14, HB, [(102, 24, 430, 26), (102, 53, 430, 54), (408, 24, 440, 54)]))
ops.append({"text": "Choose a game mode", "box": [104, 25, 420, 53], "size": 21, "color": [253, 253, 253],
            "outline": [33, 99, 114], "ow": 2, "align": "left"})
TXT14, OUT14 = [184, 225, 223], [40, 94, 128]
for (x0, y0, x1, y1), en in [((146, 84, 480, 140), "Strategy Mode"), ((146, 164, 480, 220), "Ranking Mode"),
                            ((146, 244, 480, 300), "Extras")]:
    ops.append(clean2(14, [x0, y0, x1, y1], [TXT14], ctol=30, r=5))
    ops.append({"text": en, "box": [x0 + 2, y0 + 4, x1, y1 - 6], "size": 30, "color": TXT14, "outline": OUT14, "ow": 2,
                "align": "left"})
specs.append({"arc": "IMAGE.BIN", "pic": 14, "note": "Game mode select: title, mode buttons, button bar",
              "ops": ops})

# ---------------------------------------------------------------- 16: highlighted mode names (glow frames)
# cells 320x48; text placed like the base buttons of picture 14 (cell origin = button x 140, y 87)
WHITE = [251, 249, 251]
F16 = [  # (outer, inner, core)
    ([229, 148, 53], [177, 30, 177], WHITE),
    ([176, 36, 179], [211, 163, 81], WHITE),
    ([176, 43, 174], [226, 212, 41], WHITE),
    ([199, 122, 112], [236, 248, 13], [248, 249, 188]),
]
ops = []
CORES = [WHITE, [248, 249, 188], [244, 238, 198], [248, 245, 194]]
for col, en in ((0, "Strategy Mode"), (320, "Ranking Mode")):
    for f in range(4):
        y = f * 48
        ops.append(clean2(16, [col, y, col + 320, y + 48], CORES, ctol=12, r=11, frac=0.5))
for col in (0, 320):
    for f in range(2):
        y = 192 + f * 48
        ops.append(clean2(16, [col, y, col + 320, y + 48], CORES, ctol=12, r=11, frac=0.5))
for col, en in ((0, "Strategy Mode"), (320, "Ranking Mode")):
    for f in range(4):
        o, i, c = F16[f]
        ops += glow(en, [col + 5, f * 48 + 1, col + 320, f * 48 + 47], 30, o, i, c)
for col in (0, 320):
    for f in range(2):
        o, i, c = F16[{(0, 0): 0, (0, 1): 2, (320, 0): 1, (320, 1): 3}[(col, f)]]
        ops += glow("Extras", [col + 5, 192 + f * 48 + 1, col + 320, 192 + f * 48 + 47], 30, o, i, c)
specs.append({"arc": "IMAGE.BIN", "pic": 16, "note": "Highlighted mode names (glow animation frames)",
              "ops": ops})

def header2(n, box, en, white, outl, refs, size=21):
    return [clean(n, box, refs),
            {"text": en, "box": [box[0] + 2, box[1], box[2], box[3]], "size": size, "color": white,
             "outline": outl, "ow": 2, "align": "left"}]

# ---------------------------------------------------------------- 18 / 20: machine select (two colour themes)
for n, white, outl in ((18, [245, 249, 249], [25, 99, 93]), (20, [245, 249, 249], [173, 92, 60])):
    ops = bar([(122, 200, "Select"), (235, 312, "OK"), (347, 424, "Back"), (458, 622, "Color")])
    ops += header2(n, [100, 25, 348, 53], "Choose a machine", white, outl,
                   [(100, 24, 348, 26), (100, 53, 348, 54), (305, 24, 348, 54)])
    specs.append({"arc": "IMAGE.BIN", "pic": n, "note": "Machine select: title, button bar", "ops": ops})

# ---------------------------------------------------------------- 30: study mode select
ops = bar([(174, 238, "Select"), (297, 360, "OK"), (420, 483, "Back")])
ops += header2(30, [98, 25, 440, 53], "Choose a study mode", [244, 244, 244], [134, 76, 50],
               [(98, 24, 445, 26), (98, 53, 445, 54), (428, 24, 445, 54)])
TXT30, OUT30 = [158, 242, 193], [17, 99, 97]
for (x0, y0, x1, y1), en in [((146, 84, 480, 140), "Normal Study"), ((146, 164, 480, 220), "Monitor Study")]:
    ops.append(clean2(30, [x0, y0, x1, y1], [TXT30], ctol=30, r=5))
    ops.append({"text": en, "box": [x0 + 2, y0 + 4, x1, y1 - 6], "size": 30, "color": TXT30, "outline": OUT30,
                "ow": 2, "align": "left"})
specs.append({"arc": "IMAGE.BIN", "pic": 30, "note": "Study mode select: title, mode buttons, button bar",
              "ops": ops})

# ---------------------------------------------------------------- 32: highlighted study names (glow frames)
F32 = [([94, 73, 220], [198, 202, 244], WHITE), ([68, 71, 221], [239, 238, 200], WHITE),
       ([239, 148, 136], [239, 227, 36], WHITE), ([240, 169, 109], [239, 248, 9], WHITE)]
CORES32 = [WHITE, [249, 248, 191], [248, 247, 221], [198, 202, 244], [239, 238, 200]]
ops = []
for col in (0, 320):
    for f in range(4):
        ops.append(clean2(32, [col, f * 48, col + 320, f * 48 + 48], CORES32, ctol=8, r=11, frac=0.5))
for col, en in ((0, "Normal Study"), (320, "Monitor Study")):
    for f in range(4):
        o, i, c = F32[f]
        ops += glow(en, [col + 5, f * 48 + 1, col + 320, f * 48 + 47], 30, o, i, c)
specs.append({"arc": "IMAGE.BIN", "pic": 32, "note": "Highlighted study mode names (glow animation frames)",
              "ops": ops})

# ---------------------------------------------------------------- 28: machine descriptions
from PIL import ImageFont
FB = os.path.join(ROOT, "tools", "from_ps1", "fonts", "DejaVuSans-Bold.ttf")
def wrap(t, size, width):
    f = ImageFont.truetype(FB, size); lines = []; cur = ""
    for w in t.split():
        c = (cur + " " + w).strip()
        if f.getlength(c) <= width: cur = c
        else: lines.append(cur); cur = w
    return lines + [cur]
DESC = [  # (x0, y0 cell, line tops, size, lines)
    (0, 0, [6, 28, 51, 74], 12, ["A big gimmick with a giant bell and",
                                 "cute angels: an 8-line machine more",
                                 "powerful than ever. The debut of the",
                                 "new “VICTORY Model” cabinet."]),
    (272, 0, [6, 28, 51, 74], 12, ["A super-powered tie-up machine with",
                                   "“Dai Yamato”! Its high-performance",
                                   "movie chip delivers gorgeous visuals",
                                   "and effects never seen before."]),
    (0, 96, [102, 125, 147], 13, ["Main model of the Fever Lucky Bell",
                                  "Series. Full spec, with 100 spins of",
                                  "jitan after every jackpot."]),
    (272, 96, [102, 125, 147], 13, ["Slightly better jackpot odds than",
                                    "the FX, but a lower count, so",
                                    "jackpots pay out fewer balls."]),
    (0, 168, [174, 196, 219], 13, ["The best jackpot odds in the series,",
                                   "but jitan only comes after kakuhen",
                                   "ends."]),
    (272, 168, [174, 196, 219], 13, ["Better jackpot odds than the FX, but",
                                     "fewer rounds, so its jackpots pay",
                                     "out the fewest balls of all."]),
    (0, 240, [246, 269, 291], 13, ["Main model of the Fever Dai Yamato",
                                   "Series. Full spec, with 100 spins of",
                                   "jitan after every jackpot."]),
    (272, 240, [246, 269, 291], 13, ["Slightly better jackpot odds than",
                                     "the FX, but a lower count, so",
                                     "jackpots pay out fewer balls."]),
]
ops = []
for x0, y0, tops, size, lines in DESC:
    y1 = {0: 96, 96: 168, 168: 240, 240: 312}[y0]
    ops.append({"erase": [x0 + 2, y0 + 2, x0 + 270, y1 - 1], "match": [[0, 0, 0]], "tol": 175, "grow": 1})
    ops.append(clean2(28, [x0 + 2, y0 + 2, x0 + 270, y1 - 1], [[0, 0, 0]], ctol=120, r=3, frac=0.6, grow=0))
    for ln in lines:
        w = ImageFont.truetype(FB, size).getbbox(ln)[2]
        if w > 260: print("squeezed", w, ln)
    for ln, ty in zip(lines, tops):
        ops.append({"text": ln, "box": [x0 + 8, ty - 2, x0 + 268, ty + 18], "size": size, "color": [16, 16, 16],
                    "align": "left"})
specs.append({"arc": "IMAGE.BIN", "pic": 28, "note": "Machine descriptions (Lucky Bell FX/JX/MX/RX, Dai Yamato FX/JX)",
              "ops": ops})

# ---------------------------------------------------------------- 22: model select title + machine name labels
GREEN = [0, 255, 0]
ops = []
ops += header2(22, [2, 9, 238, 38], "Choose a model", [245, 249, 249], [26, 99, 94],
               [(2, 8, 240, 9), (2, 37, 240, 38), (232, 8, 240, 38)])
ops += header2(22, [2, 57, 238, 86], "Choose a model", [245, 249, 249], [172, 92, 59],
               [(2, 56, 240, 57), (2, 85, 240, 86), (232, 56, 240, 86)])
PURPLE = ([163, 39, 178], [138, 84, 60])   # letters, shadow
BLUE = ([34, 61, 177], [139, 69, 123])
ORANGE = ([188, 102, 3], [83, 93, 102])
W = [251, 251, 251]
def label(piece, tag, tagw, name, nx0, ny0, col):
    x0, y0, x1, y1 = piece
    fg, sh = col
    o = [{"fill": list(piece), "color": GREEN}]
    tb = [x0 + 1, y0, x0 + tagw, y0 + 18]
    o.append({"text": tag, "box": [tb[0] + 2, tb[1] + 2, tb[2] + 2, tb[3] + 1], "size": 12, "color": sh, "outline": sh,
              "ow": 2, "align": "left", "smooth": False})
    o.append({"text": tag, "box": tb, "size": 12, "color": W, "outline": fg, "ow": 2, "align": "left",
              "smooth": False})
    nb = [nx0, ny0, x1 - 2, y1 - 2]
    o.append({"text": name, "box": [nb[0] + 2, nb[1] + 2, nb[2] + 2, nb[3] + 2], "size": 20, "color": sh,
              "outline": sh, "ow": 2, "align": "right", "smooth": False})
    o.append({"text": name, "box": nb, "size": 20, "color": fg, "outline": W, "ow": 2, "align": "right",
              "smooth": False})
    return o
ops += label((245, 3, 456, 47), "CR Fever", 92, "Lucky Bell FX", 247, 19, PURPLE)
ops += label((245, 51, 456, 96), "CR Fever", 92, "Lucky Bell JX", 247, 67, PURPLE)
ops += label((5, 99, 216, 143), "CR Fever", 92, "Lucky Bell RX", 7, 115, PURPLE)
ops += label((245, 99, 456, 144), "CR Fever", 92, "Dai Yamato FX", 247, 115, BLUE)
ops += label((5, 147, 214, 192), "CR Fever", 92, "Dai Yamato JX", 7, 163, BLUE)
ops += label((250, 148, 459, 192), "Fever", 64, "Lucky Bell Series", 252, 164, ORANGE)
ops += label((10, 196, 219, 241), "Fever", 64, "Dai Yamato Series", 12, 212, ORANGE)
ops += label((5, 251, 219, 295), "CR Fever", 92, "Lucky Bell MX", 7, 267, PURPLE)
specs.append({"arc": "IMAGE.BIN", "pic": 22, "note": "Model select: title (2 themes) + machine/series name labels",
              "ops": ops})

# ---------------------------------------------------------------- 10: options / memory card screen atlas
LAV, LAVO = [165, 182, 201], [20, 97, 120]          # row labels: letters, outline
GL, GLO = [117, 102, 201], [237, 235, 247]          # glow style: letters, pale outline
ops = bar([(224, 345, "Next"), (402, 600, "Back")], y0=320, y1=352)
# Load / Save titles (white, teal outline), centred like the Japanese
for y0, en in ((9, "Load"), (57, "Save")):
    ops.append(clean2(10, [236, y0, 412, y0 + 29], [[249, 248, 247]], ctol=20, r=3))
    ops.append({"text": en, "box": [240, y0, 410, y0 + 29], "size": 24, "color": [249, 248, 247],
                "outline": [3, 114, 107], "ow": 2})
# memory card: use / don't use (glow plates)
for y0, en in ((8, "Use"), (40, "Don't use")):
    ops.append(clean2(10, [417, y0, 527, y0 + 24], [GLO, GL], ctol=30, r=3, frac=0.5))
    ops.append({"text": en, "box": [419, y0 + 1, 525, y0 + 23], "size": 16, "color": GL, "outline": GLO, "ow": 2})
# row labels (left aligned)
for y0, en in ((136, "Sound"), (168, "BGM Volume"), (200, "Voice Volume"), (232, "SFX Volume"), (264, "Vibration"),
               (296, "Pachinko Handle Controller")):
    ops.append(clean2(10, [97, y0 + 1, 318, y0 + 23], [LAV], ctol=25, r=3))
    ops.append({"text": en, "box": [99, y0 + 1, 318, y0 + 23], "size": 15, "color": LAV, "outline": LAVO, "ow": 2,
                "align": "left"})
# option values (centred in their columns)
for (x0, x1, y0), en in (((340, 456, 136), "Stereo"), ((468, 596, 136), "Mono"),
                         ((340, 456, 296), "Use"), ((468, 596, 296), "Don't use")):
    ops.append(clean2(10, [x0, y0 + 1, x1, y0 + 23], [LAV], ctol=25, r=3))
    ops.append({"text": en, "box": [x0, y0 + 1, x1, y0 + 23], "size": 15, "color": LAV, "outline": LAVO, "ow": 2})
# highlighted Stereo / Mono (glow), bottom row
for (x0, x1), en in (((100, 206), "Stereo"), ((222, 320), "Mono")):
    ops.append(clean2(10, [x0, 358, x1, 386], [GLO], ctol=20, r=2))
    ops.append({"text": en, "box": [x0, 359, x1, 385], "size": 17, "color": GL, "outline": GLO, "ow": 2})
specs.append({"arc": "IMAGE.BIN", "pic": 10, "note": "Options / memory card screen: titles, labels, values, button bar",
              "ops": ops})

# ---------------------------------------------------------------- 12: highlighted option labels + options bar
ops = bar([(54, 123, "Select"), (161, 296, "Change"), (331, 399, "OK"), (435, 511, "Back")], y0=1, y1=31)
for (x0, y0, x1), en in (((0, 32, 200), "Sound"), ((200, 32, 400), "BGM Volume"), ((400, 32, 600), "Voice Volume"),
                         ((0, 56, 200), "SFX Volume"), ((200, 56, 400), "Vibration"), ((400, 56, 600), "Brightness"),
                         ((0, 80, 223), "Pachinko Handle Controller")):
    ops.append(clean2(12, [x0, y0 + 1, x1, y0 + 24], [GLO], ctol=20, r=2))
    ops.append({"text": en, "box": [x0 + 2, y0 + 1, x1 - 1, y0 + 24], "size": 15, "color": GL, "outline": GLO,
                "ow": 2, "align": "left"})
specs.append({"arc": "IMAGE.BIN", "pic": 12, "note": "Options: button bar + highlighted labels", "ops": ops})

# ---------------------------------------------------------------- 34: parlor rules select (Ranking mode)
BLU, BLUS = [86, 203, 255], [4, 12, 20]
WH, WHS = [254, 253, 252], [8, 25, 43]
ops = bar([(111, 208, "Select"), (256, 416, "Change"), (457, 560, "OK")], y0=162, y1=191)
def piece(box, en, fg, sh, size, align="center"):
    x0, y0, x1, y1 = box
    return [{"fill": list(box), "color": GREEN},
            {"text": en, "box": [x0 + 2, y0 + 2, x1, y1], "size": size, "color": sh, "outline": sh, "ow": 1,
             "align": align, "smooth": False},
            {"text": en, "box": [x0, y0, x1 - 2, y1 - 2], "size": size, "color": fg, "outline": sh, "ow": 1,
             "align": align, "smooth": False}]
ops += piece([125, 5, 486, 30], "Choose today's parlor rules", BLU, BLUS, 19)
ops += piece([9, 35, 133, 62], "Exch. Rate", BLU, BLUS, 17)
ops += piece([167, 35, 295, 62], "Exch. Terms", BLU, BLUS, 17)
ops += piece([321, 37, 481, 64], "Lucky Number", BLU, BLUS, 17)
ops += piece([487, 35, 640, 62], "Out Number", BLU, BLUS, 17)
ops += piece([125, 66, 215, 92], "One-time", WH, WHS, 17)
ops += piece([357, 66, 427, 92], "Unlimited", WH, WHS, 17)
ops += piece([448, 66, 528, 93], "Kakuhen", WH, WHS, 17)
ops += piece([261, 100, 305, 125], "None", WH, WHS, 17)
specs.append({"arc": "IMAGE.BIN", "pic": 34, "note": "Parlor rules select: title, column headings, values, button bar",
              "ops": ops})

json.dump(specs, open(os.path.join(ROOT, "script", "pictures", "menus.json"), "w", encoding="utf8"),
          ensure_ascii=False, indent=1)
print("ok", len(specs))
