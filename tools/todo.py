"""Messages still to translate, with who says them and the fit limits.

  python -X utf8 -I tools/todo.py [GROUP]          GROUP = a speaker tag (geji, aris, ...) or a symbol (@2959)
                                                  or "all" (default); "--done" lists translated ones too

Columns: KEY, SPEAKER/WHERE, LIMIT (letters per line x lines), Japanese (\\n = line, \\f = page, @ = wait).
Speakers come from the program's per-character tables (MsgGeji ... at $25E5D0-$25FD40).
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import entext  # noqa: E402
import imgarc  # noqa: E402

TABLES = {"MsgGeji": "geji", "MsgAris": "aris", "MsgKugim": "kugim", "MsgMasa": "masa", "MsgRoyf": "royf",
          "MsgSaya": "saya", "MsgTena": "tena", "MsgTenr": "tenr", "MsgYasu": "yasu", "MsgYuta": "yuta",
          "MsgProf": "prof"}
NAMES = {"geji": "Gaugero", "aris": "Arisa", "kugim": "Kugimi", "masa": "Masae", "royf": "Roy",
         "saya": "Sayaka", "tena": "Clerk (shop talk)", "tenr": "Clerk (as rival)", "yasu": "Mikio",
         "yuta": "Yuta", "prof": "profile"}


def speakers():
    """message address -> (tag, index in its table)."""
    d = imgarc.elf()
    sym = imgarc.symbols()
    out = {}
    for name, tag in TABLES.items():
        a, size = sym[name]
        for i in range(size // 4):
            p = struct.unpack_from("<I", d, imgarc.va2off(a) + 4 * i)[0]
            if p:
                out.setdefault(p, (tag, i))
    return out


def limit(entry):
    _va, _room, ja, sym, _n = entry
    w, n = entext.limits(_va, sym)
    pages = [p.split("\n") for p in ja.split("\f")]
    w = max(w, max(entext.width(x.replace("@", "")) for p in pages for x in p))
    n = max(n, max(len(p) for p in pages))
    return w // 12, n


def main(argv):
    group = next((a for a in argv if not a.startswith("--")), "all")
    cat = entext.catalogue()
    en = entext.english()
    spk = speakers()
    for k, e in cat.items():
        tag, idx = spk.get(e[0], ("", 0))
        where = tag or e[3]
        if group != "all" and group not in (tag, e[3]):
            continue
        if k in en and "--done" not in argv:
            continue
        w, n = limit(e)
        ja = e[2].replace("\n", "\\n").replace("\f", "\\f")
        line = "%s\t%s\t%dx%d\t%s" % (k, ("%s#%d" % (tag, idx)) if tag else where, w, n, ja)
        if k in en:
            line += "\t= " + en[k][0].replace("\n", "\\n").replace("\f", "\\f")
        print(line)


if __name__ == "__main__":
    main(sys.argv[1:])
