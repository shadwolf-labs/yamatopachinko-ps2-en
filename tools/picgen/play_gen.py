import json, sys
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from genlib import word, bar, WARN
OUT = []

def add(n, note, o):
    OUT.append({"arc": "IMAGE.BIN", "pic": n, "note": note, "ops": o})

def maker(n, o):
    return lambda *a, **k: o.extend(word(n, *a, **k))

# ---------------------------------------------------------------- 36 / 38 (same layout, ball colour differs)
def p36(n):
    o = []; W = maker(n, o)
    W("Since jackpot", [1, 2, 106, 24], 'blueA')
    W("spins", [114, 4, 148, 24], 'blueA')
    W("Jackpots", [209, 2, 303, 24], 'blueA')
    W("x", [307, 5, 323, 24], 'blueA')
    W("", [331, 4, 348, 24])               # 発 (ball counter): no English unit needed
    W("Balls", [353, 2, 411, 24], 'blueA')
    W("Reach", [86, 24, 139, 41], 'blueA')
    W("Freq:", [157, 25, 198, 41], 'blueA')
    W("Hit%:", [221, 25, 264, 41], 'blueA')
    W("Blue Sky Reach", [475, 24, 595, 41])
    for t, b in [("Normal Reach", [3, 48, 96, 64]), ("Sky Castle Reach", [107, 48, 206, 64]),
                 ("Winter Bell Reach", [211, 48, 342, 64]), ("Chance Up Reach", [363, 48, 492, 64]),
                 ("Slide Reach", [515, 48, 600, 64]),
                 ("Sky Castle Reach: Devil", [3, 64, 147, 80]), ("Big Spin All Sevens", [154, 64, 286, 80]),
                 ("Rotary All Sevens", [307, 64, 456, 80]), ("Warp Reach", [459, 64, 539, 80]),
                 ("Space Zero Reach", [3, 80, 126, 96]), ("Space Zero Reach: Warning", [3, 96, 209, 112]),
                 ("Yamato Cannon Reach: Single", [2, 112, 179, 128]),
                 ("Yamato Cannon Reach: Double", [2, 128, 166, 144])]:
        W(t, b)
    for t, b in [("KAKUHEN", [245, 84, 348, 107]), ("JITAN", [245, 116, 348, 139])]:
        o.append({"erase": b, "match": [[251, 251, 250], [188, 234, 237], [121, 215, 219], [71, 200, 204], [6, 179, 188]],
                  "tol": 45, "grow": 1})
        o.append({"text": t, "box": b, "size": 17, "color": [251, 251, 250], "outline": [6, 179, 188]})
    W("This can't be done now", [206, 193, 450, 216], ((251, 251, 250), (9, 28, 50), (9, 28, 50)))
    W("Can't PAUSE during a reach", [176, 216, 491, 243])
    W("Reaches", [1, 242, 91, 270], 'blueA')
    W("JP Odds", [97, 242, 189, 265], 'blueA')
    W("Reach Odds", [193, 242, 282, 265], 'blueA')
    W("Info Window Settings", [288, 245, 579, 270])
    W("Show", [2, 270, 46, 293])
    W("Hide", [71, 270, 134, 293])
    o += bar("Select", [272, 273, 333, 303], 17) + bar("OK", [338, 273, 400, 303], 17) + bar("Back", [405, 273, 468, 303], 17)
    add(n, "Play screen info window / pause atlas (reach names, counters, messages, KAKUHEN/JITAN plates)", o)

p36(36); p36(38)

# ---------------------------------------------------------------- 40 controls help
o = []; W = maker(40, o)
o.append({"erase": [509, 19, 580, 31], "match": [[250, 251, 252], [43, 43, 44], [32, 32, 32], [0, 0, 0]], "tol": 25, "grow": 0})
for b in ([510, 20, 544, 31], [543, 20, 578, 31]):
    o.append({"text": "Stick", "box": b, "size": 11, "color": [250, 251, 252], "outline": [32, 32, 32], "smooth": False})
for t, b in [("Screen Position", [1, 35, 138, 54]), ("Zoom-", [145, 35, 180, 54]),
             ("Show/Hide Info Window", [201, 35, 501, 54]), ("Reset Screen", [505, 35, 588, 54]),
             ("Handle Power", [1, 59, 142, 77]), ("Submenu", [145, 59, 269, 77]),
             ("Pause", [289, 59, 339, 77]), ("Angle", [345, 59, 414, 77]),
             ("Zoom+", [457, 59, 492, 77]), ("Handle", [513, 59, 573, 77]),
             ("Zoom In/Out", [1, 83, 126, 102]), ("Fire / Stop", [145, 83, 299, 102]),
             ("Rent Balls / Buy Card", [338, 83, 524, 102]),
             ("Handle", [1, 107, 61, 126]), ("Cancel, etc.", [186, 107, 280, 126])]:
    W(t, b, size=15)
add(40, "Controls help atlas (button icons + function names)", o)

# ---------------------------------------------------------------- 42 card purchase
o = []; W = maker(42, o)
W("Choose a card", [2, 100, 235, 127], ((253, 253, 253), (0, 0, 0), (4, 12, 20)))
W("Funds", [247, 100, 296, 127], "blue2", size=18)        # G after it kept
W("Card Cost", [324, 100, 453, 128], 'blue2')    # G after it kept
o += bar("Select", [123, 129, 184, 159]) + bar("OK", [234, 129, 296, 159]) + bar("Back", [348, 129, 407, 159]) + bar("Buy", [459, 129, 519, 159])
add(42, "Pachy Card purchase window", o)

# ---------------------------------------------------------------- 44 data menu
o = []; W = maker(44, o)
for t, b in [("Payout Data", [9, 4, 129, 32]), ("Balance Data", [136, 4, 257, 32]), ("Spin Data", [265, 4, 385, 32]),
             ("Reach Data", [398, 4, 510, 32]), ("Odds Setting", [516, 4, 640, 32]),
             ("Jackpot Data", [9, 36, 128, 63]), ("Nail Setting", [152, 36, 253, 64]),
             ("Other Settings", [275, 36, 387, 63]), ("Save", [398, 36, 472, 63]), ("Quit", [478, 36, 548, 64])]:
    W(t, b, 'teal', ow=2)
o += bar("Back", [554, 33, 616, 63])
o += bar("Select", [386, 65, 448, 95]) + bar("OK", [481, 65, 544, 95])
add(44, "Submenu (data screens / settings / save / quit)", o)

# ---------------------------------------------------------------- 46 payout data
o = []; W = maker(46, o)
for t, b in [("Balls Now", [7, 4, 137, 28]), ("Balls Fired", [151, 4, 277, 28]), ("Payout", [296, 4, 361, 28]),
             ("Net Balls", [375, 4, 501, 28]), ("", [515, 4, 535, 28]),
             ("Balls Rented", [7, 36, 110, 61]), ("Payout%", [152, 36, 216, 61]),
             ("Payout/min", [296, 36, 396, 61])]:
    W(t, b, 'blue2', size=18)
W("Net balls", [226, 35, 287, 47], ((251, 251, 250), (1, 0, 0), None), size=10)
W("Time", [226, 48, 287, 63])
o += bar("Payout Graph", [182, 65, 335, 95]) + bar("Back", [419, 65, 480, 95])
o += bar("Scroll", [75, 97, 230, 127]) + bar("Zoom in", [281, 97, 345, 127]) + bar("Zoom out", [393, 97, 456, 127]) + bar("Back", [507, 97, 568, 127])
add(46, "Payout data screen labels + button bars", o)

# ---------------------------------------------------------------- 48 balance / exchange
o = []; W = maker(48, o)
for t, b in [("Money In", [4, 4, 92, 28]), ("Money Out", [109, 4, 196, 28]), ("Card Balance", [211, 4, 307, 28]),
             ("Net Gain", [314, 4, 402, 28]), ("Rate", [434, 4, 499, 28]), ("Exch. Rule", [522, 4, 609, 28]), ("", [611, 4, 631, 28]),
             ("Spins", [245, 37, 355, 60]), ("Balls", [361, 37, 421, 60]), ("Total", [428, 37, 471, 60]),
             ("Total Spins", [481, 37, 572, 60]),
             ("Total In", [1, 69, 110, 92]), ("Total Balls", [124, 69, 213, 92]), ("Total Out", [224, 69, 333, 92]),
             ("Exchange your balls?", [338, 69, 562, 92]),
             ("Balls Now", [1, 101, 131, 124]), ("Current", [137, 101, 244, 124]), ("Card Balance", [274, 101, 392, 124])]:
    W(t, b, 'blue2', size=18)
W("One-time", [133, 228, 221, 252], ((253, 253, 253), (0, 0, 0), (115, 116, 116)))
W("Unlimited", [337, 228, 402, 252], ((253, 253, 253), (0, 0, 0), (115, 116, 116)))
o += bar("Balance Sheet", [145, 129, 240, 159]) + bar("Exchange", [321, 129, 385, 159]) + bar("Back", [467, 129, 528, 159])
o += bar("Scroll", [178, 161, 334, 191]) + bar("Back", [419, 161, 480, 191])
o += bar("Select", [170, 193, 233, 223]) + bar("OK", [297, 193, 361, 223]) + bar("Back", [427, 193, 488, 223])
o += bar("OK", [297, 257, 361, 287])
add(48, "Balance sheet / ball exchange screen", o)

# ---------------------------------------------------------------- 50 spin data
o = []; W = maker(50, o)
for t, b in [("Spins", [11, 4, 76, 28]), ("Spins/min", [91, 4, 213, 28]), ("Spins/1000G", [235, 4, 382, 28]),
             ("Longest Dry Spell", [426, 4, 592, 28]), ("x", [611, 4, 631, 28]),
             ("Shortest Dry Spell", [10, 36, 176, 61])]:
    W(t, b, 'blue2', size=18)
W("No.", [481, 32, 512, 47], size=11)
W("x", [481, 48, 496, 63], size=11)
o += bar("Scroll", [75, 65, 230, 95]) + bar("Zoom in", [281, 65, 345, 95]) + bar("Zoom out", [393, 65, 456, 95]) + bar("Back", [507, 65, 568, 95])
o += bar("Jackpot Graph", [137, 97, 393, 127]) + bar("Back", [434, 97, 497, 127])
add(50, "Spin data screen labels + button bars", o)

# ---------------------------------------------------------------- 52 reach / jackpot data
o = []; W = maker(52, o)
for t, b in [("Reaches", [6, 4, 105, 28]), ("Reach Odds", [118, 4, 217, 28]), ("Reach", [231, 4, 307, 28]),
             ("Count", [327, 4, 392, 28]), ("Jackpots", [408, 4, 505, 28])]:
    W(t, b, 'blue2', size=18)
# reach-name parts (white), joined by the game like the Japanese
for t, b in [("Reach", [169, 37, 222, 60]), ("All Sevens", [225, 37, 344, 60]), ("Normal", [347, 37, 424, 60]),
             ("Sky Castle", [427, 37, 513, 60]), ("Blue Sky", [515, 37, 622, 60]),
             ("Winter Bell", [3, 69, 130, 92]), ("Chance Up", [131, 69, 256, 92]), ("Slide", [260, 69, 328, 92]),
             (": Devil", [341, 69, 396, 92]), ("Big Spin", [403, 69, 464, 92]), ("Rotary", [467, 69, 552, 92]),
             ("Warp", [555, 69, 616, 92]),
             ("Space Zero", [4, 101, 120, 123])]:
    W(t, b)
for t, b in [("Space Zero Reach: Warning", [123, 106, 330, 123]),
             ("Yamato Cannon Reach", [331, 106, 440, 123]), (": Single", [444, 106, 511, 123]),
             (": Double", [516, 106, 571, 123])]:
    W(t, b, size=13)
W("x", [619, 69, 639, 92], 'blue2')
for t, b in [("Avg JP Odds", [7, 165, 141, 188]), ("Kakuhen Streaks", [160, 165, 317, 188]), ("Max", [327, 165, 369, 188]),
             ("Avg", [375, 165, 416, 188]), ("Symbol", [420, 164, 461, 188]), ("Payout", [464, 164, 506, 188]),
             ("Time", [516, 165, 558, 188]), ("Spins", [565, 164, 607, 188])]:
    W(t, b, 'blue2', size=18)
W("Jackpots", [30, 224, 85, 240], size=11)
W("Spins", [25, 240, 69, 256], size=11)
o += bar("Scroll", [186, 129, 342, 159]) + bar("Back", [379, 129, 440, 159]) + bar("Zoom in", [477, 129, 566, 159])
o += bar("Zoom out", [295, 193, 358, 223]) + bar("Jackpot Graph", [399, 193, 582, 223])
add(52, "Reach data / jackpot data labels, reach-name parts, button bars", o)

# ---------------------------------------------------------------- 54 settings
o = []; W = maker(54, o)
WH = ((253, 253, 253), (0, 0, 0), (66, 67, 67))
for t, b in [("Odds Setting", [2, 4, 111, 27]), ("Rental Unit", [371, 4, 476, 27]), ("Auto Rental", [486, 4, 632, 27]),
             ("Auto Card Buy", [6, 35, 188, 58]), ("Auto Zoom", [195, 35, 313, 58]), ("Firing Adjust", [323, 35, 448, 58]),
             ("Jackpot Skip", [459, 35, 596, 58]),
             ("Reach Guide", [3, 67, 102, 92]), ("Ball Color", [107, 67, 217, 92]),
             ("Save the game?", [15, 100, 172, 124]), ("Quit the game?", [184, 100, 323, 124]),
             ("Info Window Settings", [331, 99, 549, 123]),
             ("Speed", [3, 163, 90, 187]), ("Reach Guide Window", [355, 163, 540, 187])]:
    W(t, b, 'blue2', size=18)
for t, b in [("Silver", [331, 69, 359, 92]), ("Gold", [362, 69, 390, 92]), ("Red", [394, 69, 422, 92]),
             ("Blue", [426, 69, 454, 92]), ("Black", [459, 69, 487, 92]),
             ("Custom", [557, 100, 634, 123]),
             ("Normal", [103, 164, 146, 188]), ("Slow", [157, 164, 200, 188]), ("Medium", [205, 164, 248, 188]),
             ("Fast", [253, 164, 296, 188]), ("Hold 3", [550, 166, 587, 189]), ("Hold 4", [601, 166, 637, 189])]:
    W(t, b, WH, size=(18 if t == "Custom" else 15))
W("Can't save while the symbols spin", [7, 293, 326, 316], 'blue2')
o += bar("Change", [142, 129, 267, 159]) + bar("OK", [325, 129, 389, 159]) + bar("Back", [447, 129, 508, 159])
o += bar("Back", [387, 193, 448, 223])
o += bar("Select", [186, 225, 249, 255]) + bar("OK", [297, 225, 361, 255]) + bar("Back", [411, 225, 472, 255])
o += bar("Back", [291, 257, 352, 287])
add(54, "Settings screen (odds, rental, auto card, zoom, firing, skip, reach guide, ball colour, speed, save/quit)", o)

# ---------------------------------------------------------------- 56 nail settings
o = []; W = maker(56, o)
for t, c, b in [("Best", (28, 164, 194), [9, 2, 88, 45]), ("Good", (75, 91, 238), [105, 2, 183, 45]),
                ("Normal", (175, 76, 238), [201, 2, 281, 45]), ("Bad", (196, 42, 194), [297, 2, 375, 45]),
                ("Worst", (196, 42, 74), [393, 2, 472, 45])]:
    W(t, b, (c, (251, 250, 249), None), ow=2, size=28)
for t, b in [("Change nail settings", [6, 96, 270, 128]), ("Auto", [283, 100, 393, 128]), ("Manual", [404, 100, 556, 128])]:
    W(t, b, 'nail', ow=2)
for t, b in [("OK", [561, 97, 624, 127]), ("Change", [6, 129, 131, 159]), ("Back", [139, 129, 200, 159]),
             ("Nail Status", [201, 129, 327, 159]), ("Move Frame", [329, 129, 455, 159]), ("Pick Nail", [457, 129, 552, 159]),
             ("Select", [554, 129, 616, 159]), ("Adjust Nails", [1, 161, 95, 191])]:
    o += bar(t, b, 22, 'center')
add(56, "Nail settings: nail ratings, auto/manual, button words", o)

with open('script/pictures/play.json', 'w', encoding='utf-8') as f:
    f.write('[\n' + ',\n'.join(
        ' {"arc": "IMAGE.BIN", "pic": %d, "note": %s,\n  "ops": [\n%s\n  ]}' % (
            e["pic"], json.dumps(e["note"], ensure_ascii=False),
            ',\n'.join('   ' + json.dumps(op, ensure_ascii=False) for op in e["ops"])) for e in OUT) + '\n]\n')
print('\n'.join(WARN))
