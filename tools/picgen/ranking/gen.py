"""Builds script/pictures/ranking.json (ranking group)."""
import json, sys

GREY = [178, 186, 191]
PLATE = [90, 62, 101]


from PIL import ImageFont
import os
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "from_ps1", "fonts", "DejaVuSans-Bold.ttf")


def T(text, box, size, color, outline=None, ow=None, align="center", smooth=False):
    """Text op; words with descenders get their box top lowered so baselines line up with other words."""
    f = ImageFont.truetype(FONT, size)
    l, t, r, b = f.getbbox(text)
    _, t0, _, b0 = f.getbbox(text.translate(str.maketrans("", "", "gjpqy,;")) or "A")
    d = b - b0
    w = 2 * (ow or 0) if outline is not None else 0
    slack = (box[3] - box[1]) - (b - t + w)
    if d > 0 and slack > 0:
        box = [box[0], box[1] + min(d, slack), box[2], box[3]]
    o = {"text": text, "box": list(box), "size": size, "color": list(color), "align": align, "smooth": smooth}
    if outline is not None:
        o["outline"] = list(outline)
        o["ow"] = 1 if ow is None else ow
    return o


def clear(box):
    return {"fill": list(box), "index": 0}


def styled(box, text, size, fill, outline=None, ow=1, glow=None, gw=3, glow2=None, shadow=None, sd=(2, 2),
           do_clear=True, align="center", inset=0):
    """Layered label on a transparent piece: optional glow, optional drop shadow, outline, soft fill."""
    x0, y0, x1, y1 = box
    ops = [clear(box)] if do_clear else []
    m = (gw - ow) if glow else 0
    dx, dy = sd if shadow else (0, 0)
    ib = [x0 + m + inset, y0 + m, x1 - m - dx - inset, y1 - m - dy]          # main text box
    if glow:
        gb = [ib[0] - m, ib[1] - m, ib[2] + m, ib[3] + m]
        if glow2:   # two-tone glow: glow2 (lower) then glow (upper)
            ops.append(T(text, [gb[0], gb[1] + 1, gb[2], gb[3] + 1], size, glow2, glow2, gw, align))
            ops.append(T(text, [gb[0], gb[1] - 1, gb[2], gb[3] - 1], size, glow, glow, gw, align))
        else:
            ops.append(T(text, gb, size, glow, glow, gw, align))
    if shadow:
        sb = [ib[0] + dx, ib[1] + dy, ib[2] + dx, ib[3] + dy]
        ops.append(T(text, sb, size, shadow, shadow, ow, align))
    if outline is not None:
        ops.append(T(text, ib, size, fill, outline, ow, align))
    ops.append(T(text, ib, size, fill, None, None, align, smooth=True))
    # keep everything inside the piece
    for o in ops:
        if "text" in o:
            b = o["box"]
            o["box"] = [max(b[0], x0), max(b[1], y0), min(b[2], x1), min(b[3], y1)]
    return ops


def bar(x0, x1, y0, y1, text, size=20, plate=PLATE, color=GREY, align="left"):
    return [{"fill": [x0, y0, x1, y1], "color": list(plate)},
            T(text, [x0, y0 + 1, x1, y1], size, color, None, None, align, smooth=True)]


specs = []


def pic(n, note, ops):
    specs.append({"arc": "IMAGE.BIN", "pic": n, "note": note, "ops": ops})


# ------------------------------------------------------------------ 90: parlour / machine select atlas
ops = []
WHITE = [252, 252, 252]
for box, name in [([3, 5, 217, 31], "CR Fever Lucky Bell FX"), ([3, 53, 217, 79], "CR Fever Lucky Bell JX"),
                  ([3, 101, 219, 127], "CR Fever Lucky Bell RX"), ([3, 149, 221, 175], "CR Fever Lucky Bell MX"),
                  ([3, 196, 201, 223], "CR Fever Dai Yamato JX"), ([3, 324, 201, 351], "CR Fever Dai Yamato FX")]:
    ops += styled(box, name, 18, WHITE, [4, 134, 115], 2, shadow=[86, 132, 198], sd=(2, 2), align="center")
STATES = [([247, 244, 242], [125, 67, 5]), ([244, 193, 74], [252, 252, 252]),
          ([250, 155, 72], [245, 202, 158]), ([249, 188, 136], [201, 135, 65])]
GLOW = [241, 204, 61]
parl = {"Parlor Bell": [[227, 1, 376, 34], [227, 41, 376, 74], [227, 81, 376, 114], [227, 121, 376, 154]],
        "Parlor Crystal": [[225, 164, 381, 192], [225, 196, 381, 224], [225, 228, 381, 256], [225, 258, 381, 288]],
        "Parlor Earth": [[386, 1, 539, 32], [386, 33, 539, 64], [386, 65, 539, 96], [386, 97, 539, 128]],
        "Parlor Ohareido": [[386, 128, 543, 161], [386, 168, 543, 201], [386, 208, 543, 241], [386, 248, 543, 281]]}
for name, boxes in parl.items():
    for (f, o), b in zip(STATES, boxes):
        ops += styled(b, name, 20, f, o, 2, glow=GLOW, gw=5)
for x0, x1, t in [(74, 148, "Select"), (186, 262, "OK"), (298, 372, "Back"), (411, 600, "Regulars")]:
    ops += bar(x0, x1, 289, 319, t, plate=[89, 62, 101])
pic(90, "Ranking: parlour names (4 states), machine names, button bar", ops)

# ------------------------------------------------------------------ 94: contest choice
ops = []
CW, CO, CG, CG2 = [255, 255, 255], [191, 59, 29], [253, 214, 58], [251, 141, 34]
for box, t in [([0, 0, 232, 49], "Kakuhen Streak"), ([4, 49, 232, 97], "Time Attack"),
               ([0, 97, 232, 144], "Million Attack"), ([296, 81, 528, 129], "Big Dry Spell")]:
    ops += styled(box, t, 27, CW, CO, 2, glow=CG, glow2=CG2, gw=5)
ops += bar(233, 296, 112, 143, "Next")
ops += bar(561, 624, 113, 143, "Select")
for x0, x1, t in [(2, 64, "OK"), (64, 222, "Ranking"), (224, 290, "Back"), (440, 598, "Rules")]:
    ops += bar(x0, x1, 145, 176, t)
pic(94, "Ranking: contest names, Next, button bar", ops)


# ------------------------------------------------------------------ 96: machine info (spec labels, name parts, bars)
ops = []
NAVY, NAVY2 = [27, 55, 94], [35, 45, 99]
def small(box, t, size=12, align="center"):
    return styled(box, t, size, [255, 255, 255], NAVY, 1, shadow=NAVY2, sd=(1, 1), align=align)
for box, t in [([0, 0, 71, 16], "JP odds:"), ([71, 0, 114, 16], "Normal"), ([119, 0, 163, 16], "Kakuhen"),
               ([167, 0, 211, 16], "Payout"), ([215, 0, 283, 16], "Kakuhen type"), ([286, 0, 330, 16], "Entry %"),
               ([335, 0, 441, 16], "Rounds"), ([441, 0, 472, 16], "Max"), ([472, 0, 525, 16], "count"),
               ([527, 0, 584, 16], "Kakuhen sym."), ([584, 0, 640, 16], "Normal sym."),
               ([4, 16, 109, 32], "7 on 2+ lines"), ([112, 16, 180, 32], "All Bell"), ([188, 16, 262, 32], "7 on 1 line"),
               ([263, 16, 318, 32], "Features"), ([320, 16, 444, 32], "Jitan after single jackpot"),
               ([449, 16, 480, 32], "spins"), ([0, 152, 130, 170], "Jitan after kakuhen jackpot")]:
    ops += small(box, t, 11 if len(t) > 10 else 12)
NW, NT, NB = [255, 255, 255], [4, 134, 115], [59, 112, 192]
for box, t in [([108, 32, 215, 67], "Fever"), ([215, 32, 350, 67], "Lucky Bell"), ([357, 32, 447, 67], "Dai Yamato")]:
    ops += styled(box, t, 25 if len(t) < 9 else 22, NW, NT, 2, shadow=NB, sd=(3, 3))
for x0, x1, t in [(401, 496, "Info"), (497, 590, "Machine")]:
    ops += bar(x0, x1, 73, 104, t, plate=[91, 62, 101])
for x0, x1, t in [(1, 126, "Model"), (129, 192, "Zoom in"), (193, 285, "Check Nails"), (287, 440, "Hide Info")]:
    ops += bar(x0, x1, 121, 152, t, plate=[91, 62, 101])
pic(96, "Ranking/play: machine info atlas (spec labels, machine name parts, bars)", ops)

# ------------------------------------------------------------------ 98: machine number label, map bars
ops = [clear([160, 130, 216, 159]),
       T("No.", [160, 130, 216, 159], 26, [254, 254, 254], [154, 121, 185], 1),
       T("No.", [160, 130, 216, 159], 26, [254, 254, 254], None, None, smooth=True)]
for x0, x1, t in [(1, 95, "Move"), (97, 161, "OK"), (162, 223, "Back")]:
    ops += bar(x0, x1, 161, 192, t)
ops += bar(0, 208, 193, 224, "Clerk's Advice")
pic(98, "Ranking map: 番台 (machine number suffix), Move/OK/Back, Clerk's Advice", ops)

# ------------------------------------------------------------------ 100 / 102: Ranking play-screen atlas
BLUE, BOUT, BSH = [125, 202, 248], [4, 11, 19], [10, 33, 60]
def blue(box, t, size):
    return styled(box, t, size, BLUE, BOUT, 1, shadow=BSH, sd=(1, 1))
NEON = [[251, 251, 250], [188, 234, 237], [121, 215, 219], [71, 200, 204], [6, 179, 188]]
for n in (100, 102):
    ops = []
    ops += blue([0, 2, 61, 24], "Balls", 17)
    ops += blue([0, 52, 39, 72], "spins", 13)
    ops.append(clear([40, 52, 62, 72]))                       # 発 (balls-fired unit) dropped, as in play.json
    for y, t in ((3, "JITAN"), (35, "KAKUHEN")):
        ops.append({"erase": [245, y, 348, y + 26], "match": NEON, "tol": 45, "grow": 1})
        ops.append(T(t, [245, y, 348, y + 26], 18, [251, 251, 250], [6, 179, 188], 1, smooth=True))
    W, D = [251, 251, 250], [9, 28, 50]
    ops += styled([27, 112, 277, 137], "This can't be done now", 20, W, D, 1, shadow=D, sd=(1, 1))
    ops += styled([300, 111, 622, 137], "Can't PAUSE during a reach", 20, W, D, 1, shadow=D, sd=(1, 1))
    ops += blue([0, 137, 109, 161], "Since jackpot", 16)
    ops += blue([110, 136, 221, 161], "Balls fired", 16)
    ops += blue([0, 161, 97, 185], "Jackpots", 17)
    ops += blue([97, 161, 168, 185], "Net balls", 15)
    pic(n, "Ranking play screen: counters, JITAN/KAKUHEN plates, messages", ops)

# ------------------------------------------------------------------ banners (104, 110)
SHD, LB, WH = [19, 7, 34], [165, 207, 240], [254, 254, 254]
def banner(box, t, fill, outl, sh=3):
    """Big bubbly banner: fill, 2px dark outline, light-blue ring, white ring, dark drop shadow."""
    x0, y0, x1, y1 = box
    mb = [x0, y0, x1 - sh, y1 - sh]
    size = 80
    while True:
        f = ImageFont.truetype(FONT, size)
        l, tp, r, b = f.getbbox(t)
        if r - l + 12 <= mb[2] - mb[0] and b - tp + 12 <= mb[3] - mb[1]:
            break
        size -= 1
    ops = [clear(box), T(t, [x0 + sh, y0 + sh, x1, y1], size, SHD, SHD, 6),
           T(t, mb, size, WH, WH, 6), T(t, mb, size, LB, LB, 4),
           T(t, mb, size, fill, outl, 2), T(t, mb, size, fill, None, None, smooth=True)]
    return ops
PINK = ([236, 160, 248], [144, 43, 151])
GREEN = ([144, 207, 125], [28, 131, 4])
YELLOW = ([250, 245, 99], [133, 122, 5])

# ------------------------------------------------------------------ 104: Ranking contest screen atlas
ops = []
ops += banner([67, 6, 238, 83], "Finish!", *PINK)
ops += banner([248, 2, 554, 82], "Game Over!", *GREEN)
ops += banner([77, 96, 368, 170], "Start!", *YELLOW)
PUR = ([124, 124, 254], [91, 44, 110])
ORA = ([254, 254, 254], [189, 91, 3])
def status(box, t, st, size=15):
    return styled(box, t, size, st[0], st[1], 2)
ops += status([558, 5, 633, 27], "Reach", PUR) + status([558, 37, 633, 59], "Reach", ORA)
ops += status([564, 68, 626, 91], "Kakuhen", PUR, 14)
ops += status([539, 100, 633, 123], "Normal", PUR, 16) + status([539, 132, 633, 155], "Normal", ORA, 16)
ops += status([67, 181, 211, 203], "Jackpot Round", PUR, 16) + status([211, 181, 355, 203], "Jackpot Round", ORA, 16)
ops += status([452, 196, 514, 219], "Kakuhen", ORA, 14) + status([516, 196, 578, 219], "Jitan", PUR)
ops += status([580, 196, 640, 219], "Jitan", ORA)
PL, PW, PO = [210, 112, 35], [254, 254, 254], [53, 28, 9]
for (x0, y0, x1, y1), t in [((387, 91, 537, 109), "Kakuhen Streak"), ((387, 115, 537, 133), "Million Attack"),
                            ((387, 139, 537, 157), "Time Attack"), ((451, 227, 595, 244), "Big Dry Spell")]:
    ops += [{"fill": [x0, y0, x1, y1], "color": PL}, T(t, [x0, y0, x1, y1], 15, PW, PO, 1),
            T(t, [x0, y0, x1, y1], 15, PW, None, None, smooth=True)]
ops += bar(570, 632, 161, 191, "Back")
B2, BO2, BS2 = [125, 202, 248], [5, 11, 21], [8, 26, 44]
def blue2(box, t, size):
    return styled(box, t, size, B2, BO2, 1, shadow=BS2, sd=(1, 1))
ops += blue2([0, 241, 110, 265], "Since jackpot", 16)
ops += blue2([110, 243, 151, 265], "spins", 14)
ops += blue2([216, 240, 325, 265], "Balls fired", 16)
ops.append(clear([327, 244, 350, 264]))                     # 発 dropped
ops += blue2([350, 241, 413, 265], "Balls", 17)
ops += blue2([255, 265, 329, 289], "Net balls", 15)
ops += blue2([334, 265, 431, 289], "Jackpots", 17)
pic(104, "Ranking contest screen: Finish!/Game Over!/Start! banners, status labels, contest plates, counters", ops)

# ------------------------------------------------------------------ 110: Start! / Game Over! banners
ops = banner([12, 7, 305, 83], "Start!", *YELLOW) + banner([7, 89, 315, 171], "Game Over!", *GREEN)
pic(110, "Start! / Game Over! banners", ops)

# ------------------------------------------------------------------ 106: Ranking results screen
ops = []
TF, TO = [211, 242, 230], [5, 81, 57]
def teal(box, t, size):
    return styled(box, t, size, TF, TO, 2)
ops += teal([578, 0, 631, 23], "Time", 17)
ops += teal([578, 23, 640, 48], "Spins:", 17)
ops += teal([504, 116, 639, 144], "Max streak", 18)
ops += teal([512, 144, 615, 168], "Net balls", 18)
ops += teal([617, 144, 639, 168], "x", 20)
ops += teal([440, 167, 511, 193], "Balls", 18)
ops += teal([512, 166, 616, 193], "Balls fired", 17)
ops.append(clear([616, 166, 640, 193]))                     # 発 dropped
CWh, COu, CSh = [255, 255, 255], [51, 10, 1], [135, 65, 17]
for box, t in [([293, 168, 440, 191], "Kakuhen Streak"), ([26, 193, 151, 214], "Million Attack"),
               ([193, 193, 303, 214], "Time Attack"), ([312, 193, 455, 216], "Big Dry Spell")]:
    ops += styled(box, t, 16, CWh, COu, 1, shadow=CSh, sd=(1, 1))
for x0, x1, t in [(1, 64, "Next"), (97, 255, "Scroll"), (289, 505, "Change Rule"), (538, 599, "Back")]:
    ops += bar(x0, x1, 225, 256, t)
pic(106, "Ranking results: labels, contest names, button bar", ops)

# ------------------------------------------------------------------ 108: in-play settings / pause menu atlas
ops = []
SB, SBS = [85, 203, 254], [4, 12, 20]
def sky(box, t, size):
    return styled(box, t, size, SB, None, 0, shadow=SBS, sd=(1, 1))
ops += sky([440, 3, 550, 26], "Rental unit", 16)
ops += sky([203, 35, 391, 58], "Auto Card Purchase", 16)
ops += sky([392, 35, 516, 58], "Auto Zoom", 16)
ops += sky([0, 67, 131, 90], "Shot Adjust", 16)
ops += sky([138, 67, 291, 90], "Auto Ball Rental", 16)
ops += sky([5, 165, 150, 188], "Quit now?", 17)
WT, WTO = [254, 254, 254], [3, 69, 67]
ops += styled([303, 69, 422, 92], "Other Settings", 15, WT, WTO, 1)
ops += styled([427, 67, 503, 96], "Quit", 22, WT, WTO, 1)
ops += styled([530, 70, 573, 92], "Hold3", 14, WT, [8, 25, 43], 1)
ops += styled([581, 70, 623, 92], "Hold4", 14, WT, [8, 25, 43], 1)
ops += styled([309, 163, 431, 192], "Change Machine", 20, WT, WTO, 1)
ops += styled([435, 163, 562, 190], "Give Up", 22, WT, WTO, 1)
for x0, x1, t in [(140, 280, "Change"), (325, 400, "OK"), (446, 510, "Back")]:
    ops += bar(x0, x1, 97, 127, t)
for x0, x1, t in [(185, 262, "Select"), (298, 374, "OK"), (410, 480, "Back")]:
    ops += bar(x0, x1, 129, 159, t)
pic(108, "Play settings / pause menu: labels, Quit, Give Up, button bars", ops)

# ------------------------------------------------------------------ 112: award certificate (password) screen
ops = [{"erase": [38, 34, 168, 66], "match": [[41, 98, 185], [101, 136, 206], [154, 181, 222]],
        "tol": 30, "grow": 0},
       T("Award Certificate", [40, 36, 166, 64], 17, [41, 98, 185], [251, 251, 251], 3),
       T("Award Certificate", [40, 36, 166, 64], 17, [41, 98, 185], None, None, smooth=True),
       {"erase": [182, 213, 250, 231], "match": [[251, 251, 251], [191, 227, 239], [152, 165, 220], [121, 138, 214],
                                                [234, 241, 244], [113, 130, 211], [167, 189, 226]], "tol": 20, "grow": 0},
       T("Password", [182, 213, 250, 231], 13, [251, 251, 251], None, None, smooth=True)]
ops += bar(304, 400, 401, 431, "Next", plate=[87, 62, 98])
pic(112, "Award certificate screen: title, Password band, Next", ops)

# ------------------------------------------------------------------ 114: ranking table atlas
ops = []
LF, LO = [242, 246, 249], [76, 87, 145]
def nav(box, t, size=12):
    return styled(box, t, size, LF, LO, 2)
ops += nav([208, 0, 224, 16], ".", 14)
ops.append(clear([224, 0, 240, 16]))                        # 発 dropped
ops += nav([240, 0, 258, 16], "x", 13)
ops += nav([270, 0, 314, 16], "Rank", 12)
def navplate(box, t, size):
    return [{"fill": box, "color": LO}, T(t, box, size, LF, None, None, smooth=True)]
ops += navplate([352, 0, 429, 16], "Net balls", 13)
ops += navplate([432, 0, 509, 16], "Kakuhen streak", 12)
ops += navplate([80, 16, 121, 32], "Spins", 13)
HB, HW = [93, 134, 198], [251, 251, 251]
HM = [[93, 134, 198], [104, 141, 203], [135, 166, 213], [179, 198, 227], [251, 251, 251], [242, 246, 249]]
for box, t in [([160, 24, 262, 40], "Kakuhen Streak"), ([262, 24, 362, 40], "Million Attack"),
               ([362, 24, 472, 40], "Time Attack"), ([0, 40, 104, 56], "Big Dry Spell")]:
    ops += [{"erase": [box[0], box[1] - 4, box[2], box[3]], "match": HM, "tol": 22, "grow": 0},
            T(t, box, 12, HB, HW, 1), T(t, box, 12, HB, None, None, smooth=True)]
pic(114, "Ranking table: rank/unit labels, column headers, contest names", ops)

# ------------------------------------------------------------------ 118 / 120: Extras (movie) buttons
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import automatch
def wipe(n, box, thr=28, grow=1):
    return {"erase": list(box), "match": [list(c) for c in automatch.colours(n, box, thr)], "tol": 3, "grow": grow}
GF, GW, GG = [36, 133, 82], [246, 252, 247], [150, 225, 195]
def copyfill(x0, y0, x1, y1, sx, sy, w=30):
    out = []
    for x in range(x0, x1, w):
        out.append({"fill": [x, y0, min(x + w, x1), y1], "from": [sx, sy]})
    return out
def bright(n, ebox, tbox, t, size):
    return copyfill(*ebox) + [T(t, tbox, size, GG, GG, 3, smooth=True), T(t, tbox, size, GF, GW, 2),
            T(t, tbox, size, GF, None, None, smooth=True)]
ops = []
ops += bright(118, [36, 2, 290, 30, 8, 2], [6, 3, 314, 30], "Opening Movie", 20)
ops += copyfill(320, 2, 560, 30, 530, 2) + [T("Opening Movie", [322, 3, 566, 30], 20, [165, 206, 202], None, None, smooth=True)]
ops += bright(118, [36, 34, 290, 62, 8, 34], [6, 35, 314, 62], "Ending Movie", 20)
ops += bright(118, [324, 34, 636, 62, 8, 34], [326, 35, 636, 62], "Fever Dai Yamato Movie", 20)
ops += automatch.bgfill(118, [60, 73, 302, 103])
ops += [T("Ending Movie", [30, 73, 340, 103], 21, [170, 220, 228], None, None, smooth=True)]
pic(118, "Extras: movie button labels (selected / dim / locked)", ops)

ops = []
DT, DS = [140, 194, 188], [30, 86, 84]
for y0, t, eb in [(130, "Opening Movie", [200, 131, 440, 157]), (194, "Fever Dai Yamato Movie", [165, 195, 478, 221]),
                  (258, "Ending Movie", [200, 259, 440, 285])]:
    ops += copyfill(164, y0, 478, y0 + 28, 164, 130, 34) + [T(t, [165, y0 + 2, 476, y0 + 27], 20, DS, None, None, smooth=True),
            T(t, [164, y0 + 1, 475, y0 + 26], 20, DT, None, None, smooth=True)]
ops += copyfill(46, 16, 137, 46, 8, 16, 30)
ops += [T("Extras", [44, 16, 138, 48], 22, [255, 255, 255], [40, 20, 10], 2),
        T("Extras", [44, 16, 138, 48], 22, [255, 255, 255], None, None, smooth=True)]
for x0, x1, t in [(162, 300, "Choose"), (338, 410, "OK"), (450, 520, "Back")]:
    ops += bar(x0, x1, 401, 431, t, plate=[88, 63, 100])
pic(120, "Extras menu: title, movie buttons, button bar", ops)

json.dump(specs, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(specs), "pictures")
