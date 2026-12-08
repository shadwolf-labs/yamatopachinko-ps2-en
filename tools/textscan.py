"""Every Japanese message in the program (SLPS_202.65) -> work/text_ja.tsv

Columns: KEY (address, e.g. 1B82D9), ROOM (bytes up to the next message or data: the most an in-place English
line may use, its 0 terminator included), PTRS (32-bit words in the program equal to the address), the symbol
the message sits in, and the text (\\n for a line break). Messages are Shift-JIS, ended by a 0 byte; '@' and
'^' are control marks kept as they are (see NOTES.md).

  python -X utf8 -I tools/textscan.py          (writes work/text_ja.tsv, prints a summary)
"""
import bisect
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import imgarc  # noqa: E402
from game import ROOT, LOAD  # noqa: E402

OUT = os.path.join(ROOT, "work", "text_ja.tsv")
MAIN_END = 0x100000 + 0x174B80        # end of the loaded program image
JP = re.compile("[ぁ-ヿ一-鿿！-～　-〿]")


KANA = re.compile("[ぁ-ヿ]")
# Where the game's text is (the rest of the scan hits code and tables): diary/memory-card windows (font 2),
# menus and system lines, rivals' names and chatter, profiles, rules, the shop clerk.
REGIONS = [(0x1B82B0, 0x1B9D30), (0x263A10, 0x273A40)]
BINARY = ("btCfFontData", "FileList_", "ltLbLcdClut", "_text_size", "_data_size")


def level1(ch):
    """Common kanji (JIS level 1, Shift-JIS 889F-9872) or full-width signs/kana: what real text uses."""
    b = ch.encode("cp932")
    return len(b) == 1 or 0x8140 <= int.from_bytes(b, "big") <= 0x9872


def plausible(t, raw):
    if not all(c >= " " or c == "\n" for c in t):
        return False
    if not JP.search(t) or not all(level1(c) for c in t):
        return False
    if KANA.search(t):
        return True
    return len(t) <= 12 and sum(1 for c in t if ord(c) < 128) <= len(t) // 2


def messages(d):
    """(address, raw bytes) of each 0-terminated string holding Japanese, inside the data part."""
    start = imgarc.va2off(0x15F000)    # data begins after the code (first strings ~$160E98)
    end = imgarc.va2off(MAIN_END)
    i = start
    while i < end:
        if d[i] == 0:
            i += 1
            continue
        j = d.index(b"\0", i)
        raw = d[i:j]
        if 2 <= len(raw) <= 400:
            try:
                t = raw.decode("cp932")
            except UnicodeDecodeError:
                t = None
            if t and JP.search(t) and all(c >= " " or c in "\n\f" for c in t) and "\x7f" not in t:
                yield i - imgarc.ELF_OFF + LOAD, raw
        i = j + 1


def main():
    d = imgarc.elf()
    sym = sorted((a, n) for n, (a, s) in imgarc.symbols().items() if a >= 0x15F000)
    sym_addr = [a for a, _ in sym]
    words = {}
    for o in range(imgarc.ELF_OFF, imgarc.va2off(MAIN_END), 4):
        w = struct.unpack_from("<I", d, o)[0]
        if 0x15F000 <= w < MAIN_END:
            words[w] = words.get(w, 0) + 1
    rows = []
    for va, raw in messages(d):
        o = imgarc.va2off(va)
        k = o + len(raw)
        while k < len(d) and d[k] == 0:      # zero padding after the message is free room
            k += 1
        room = k - o
        s = bisect.bisect_right(sym_addr, va) - 1
        sname = sym[s][1] if s >= 0 else ""
        if any(sname.startswith(b) or sname.endswith(b) for b in BINARY):
            continue
        if not any(a <= va < b for a, b in REGIONS) or len(raw) <= 2:   # name-entry letters: one per slot
            continue
        rows.append((va, room, words.get(va, 0), sname, raw.decode("cp932")))
    with open(OUT, "w", encoding="utf-8") as f:
        for va, room, n, sname, t in rows:
            f.write("%X\t%d\t%d\t%s\t%s\n" % (va, room, n, sname, t.replace("\n", "\\n").replace("\f", "\\f")))
    chars = sum(len(t) for *_, t in rows)
    print("%d messages, %d characters, %d with no direct pointer -> %s" % (
        len(rows), chars, sum(1 for r in rows if r[2] == 0), OUT))
    by = {}
    for va, room, n, sname, t in rows:
        by.setdefault(sname, [0, 0])
        by[sname][0] += 1
        by[sname][1] += len(t)
    for k, (n, c) in sorted(by.items(), key=lambda x: -x[1][1])[:40]:
        print("%5d %6d  %s" % (n, c, k))


if __name__ == "__main__":
    main()
