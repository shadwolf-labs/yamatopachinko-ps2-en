"""English program text: script/en/*.json ({"KEY": "English", "_note": ...}, KEY = message address as in
work/text_ja.tsv) written over the Japanese in a copy of the program.

A line goes in place when it fits the message's room (bytes up to the next data, 0 terminator included);
a longer one moves into space freed by other messages and its pointers are updated (only messages that have
pointers in the program's data can move). "\\n" breaks lines, "\\f" breaks pages; '@' (wait for a button)
and page breaks must match the Japanese.
Letters: ASCII (the game's own 12-px English letters) plus the font's signs in SYMBOLS (24 px).
Fit: no more lines than the Japanese and no line wider than its widest, or the window's own limits (LIMITS).
  python -X utf8 -I tools/entext.py      (check only: lists lines that don't fit)
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import imgarc  # noqa: E402
from game import ROOT  # noqa: E402

EN_DIR = os.path.join(ROOT, "script", "en")
# (widest line px, most lines) allowed per symbol where the window is known to hold more than the Japanese.
LIMITS = {"@1244": (576, 3),       # rivals' and clerk's chatter window: 48 letters, 3 lines
          "prof": (504, 4)}        # character profiles (Ranking mode character select), PROFILES range
CHATTER = (0x2674B0, 0x273A40)    # all chatter, whatever symbol the linker gave each piece
SYMBOLS = "○×△□▼♪～　？、／ー"   # and full-width letters (U+FF01-FF5E)
DATA_START, DATA_END = 0x15F000, 0x274B80


PROFILES = (0x266CD0, 0x266FD8)


def limits(va, sym):
    if CHATTER[0] <= va < CHATTER[1]:
        return LIMITS["@1244"]
    if PROFILES[0] <= va < PROFILES[1]:
        return LIMITS["prof"]
    if 0x266B70 <= va < 0x266CD0:      # contest/parlour/machine names on the data screen: 18 letters
        return (216, 1)
    return LIMITS.get(sym, (0, 0))


def width(line):
    return sum(12 if ord(c) < 128 else 24 for c in line)


def encode(t):
    for c in t:
        if ord(c) >= 128 and c not in SYMBOLS and not 0xFF01 <= ord(c) <= 0xFF5E:
            raise UnicodeEncodeError("ascii", t, t.index(c), t.index(c) + 1, "not allowed")
    return t.encode("cp932")


def catalogue():
    """KEY -> (address, room, Japanese, symbol, pointer count)."""
    out = {}
    with open(os.path.join(ROOT, "work", "text_ja.tsv"), encoding="utf-8") as f:
        for line in f:
            k, room, n, sym, t = line.rstrip("\n").split("\t", 4)
            t = t.replace("\\n", "\n").replace("\\f", "\f")
            out[k] = (int(k, 16), int(room), t, sym, int(n))
    return out


def english():
    out = {}
    for p in sorted(glob.glob(os.path.join(EN_DIR, "*.json"))):
        with open(p, encoding="utf-8") as f:
            for k, v in json.load(f).items():
                if not k.startswith("_"):
                    out[k.upper()] = (v, os.path.basename(p))
    return out


def font2_chars():
    """Letters of the diary / memory-card windows' font (FontList_Han + FontList_Zen in the program)."""
    d = imgarc.elf()
    han = d[imgarc.va2off(0x1B8FE0):imgarc.va2off(0x1B8FE0) + 0x48].decode("latin-1")
    zen = d[imgarc.va2off(0x1B8D80):imgarc.va2off(0x1B8D80) + 0x258].decode("cp932")
    return set(han) | set(zen) | {chr(10)}


FONT2 = (0x1B82B0, 0x1B9D30)     # messages drawn with font 2


def check(k, t, entry):
    """Problem text for one line, or None."""
    _va, room, ja, sym, nptr = entry
    if FONT2[0] <= _va < FONT2[1]:
        missing = sorted(set(t) - font2_chars())
        if missing:
            return "font 2 has no %r: %r" % ("".join(missing), t)
    try:
        b = encode(t)
    except UnicodeEncodeError:
        return "not plain ASCII: %r" % t
    if len(b) + 1 > room and nptr == 0:
        return "%d bytes, room %d (can't move: no pointer): %r" % (len(b) + 1, room, t)
    jpages = [p.split("\n") for p in ja.split("\f")]
    epages = [p.split("\n") for p in t.split("\f")]
    lim_w, lim_n = limits(_va, sym)
    nmax = max(max(len(p) for p in jpages), lim_n)
    wmax = max(max(width(x.replace("@", "")) for p in jpages for x in p), lim_w)
    n_en = max(len(p) for p in epages)
    w_en = max(width(x.replace("@", "")) for p in epages for x in p)
    if n_en > nmax or w_en > wmax:
        return "%d lines (allowed %d), widest %d px (allowed %d px = %d letters): %r" % (
            n_en, nmax, w_en, wmax, wmax // 12, t)
    if t.count("@") != ja.count("@") or t.count("\f") != ja.count("\f"):
        return "'@' waits / page breaks differ from the Japanese (%d / %d): %r" % (
            ja.count("@"), ja.count("\f"), t)
    return None


def problems(cat=None, en=None):
    cat = cat or catalogue()
    en = en or english()
    bad = []
    for k, (t, src) in en.items():
        if k not in cat:
            bad.append((k, src, "no such message"))
            continue
        msg = check(k, t, cat[k])
        if msg:
            bad.append((k, src, msg))
    return bad


def pointer_words(d, va):
    """File offsets of aligned words in the program's data that equal VA."""
    out = []
    needle = va.to_bytes(4, "little")
    o, end = imgarc.va2off(DATA_START), imgarc.va2off(DATA_END)
    while True:
        o = d.find(needle, o, end)
        if o < 0:
            return out
        if (o - imgarc.ELF_OFF) % 4 == 0:
            out.append(o)
        o += 1


def apply(elf_bytes, log=print):
    cat, en = catalogue(), english()
    bad = problems(cat, en)
    for b in bad:
        log("SKIPPED %s (%s): %s" % b)
    skip = {b[0] for b in bad}
    d = bytearray(elf_bytes)
    todo = {k: encode(t) + b"\0" for k, (t, _s) in en.items() if k not in skip}
    free = []                        # [offset, length] no message uses any more
    movers = []
    for k, b in todo.items():
        va, room = cat[k][0], cat[k][1]
        o = imgarc.va2off(va)
        movable = CHATTER[0] <= va < CHATTER[1] and pointer_words(elf_bytes, va)
        if len(b) <= room and not movable:
            d[o:o + room] = b + bytes(room - len(b))
            if room - len(b) >= 8:
                free.append([o + len(b), room - len(b)])
        else:
            d[o:o + room] = bytes(room)
            free.append([o, room])
            movers.append(k)
    merged = []
    for f in sorted(free):            # neighbouring gaps join into one
        if merged and merged[-1][0] + merged[-1][1] == f[0]:
            merged[-1][1] += f[1]
        else:
            merged.append(list(f))
    free = merged
    moved = 0
    # chatter lines with pointers are all repacked (in address order, first fit) into the space their slots and
    # the other freed slots leave, so it stays in a few big pieces instead of many small ones
    for k in sorted(movers, key=lambda k: (-len(todo[k]) if not CHATTER[0] <= cat[k][0] < CHATTER[1] else 0,
                                           cat[k][0])):
        b = todo[k]
        slot = next((f for f in free if f[1] >= len(b)), None)
        ptrs = pointer_words(elf_bytes, cat[k][0])
        if slot is None or not ptrs:
            raise SystemExit("NO ROOM for %s (%d bytes): shorten it (free space is in small pieces)" % (k, len(b)))
        o = slot[0]
        d[o:o + len(b)] = b
        slot[0] += len(b)
        slot[1] -= len(b)
        new_va = o - imgarc.ELF_OFF + 0x100000
        for p in ptrs:
            d[p:p + 4] = new_va.to_bytes(4, "little")
        moved += 1
    log("program text: %d English messages written (%d moved), %d skipped; %d bytes still free" % (
        len(todo), moved, len(skip), sum(f[1] for f in free)))
    return bytes(d)


if __name__ == "__main__":
    bad = problems()
    for b in bad:
        print("%s (%s): %s" % b)
    print(len(english()), "English messages,", len(bad), "problems")
