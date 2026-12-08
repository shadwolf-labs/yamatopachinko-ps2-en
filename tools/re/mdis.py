import sys, capstone
sys.path.insert(0, "tools")
sym = {}
for l in open("work/symbols.tsv", encoding="utf-8"):
    a, s, *_r, n = l.rstrip("\n").split("\t"); sym.setdefault(int(a, 16), n)
ov = sys.argv[1]; start = int(sys.argv[2], 16); n = int(sys.argv[3], 16)
d = open(ov, "rb").read()
if d[:4] == b"MWo3":
    base, hdr = 0x1AD1D80, 0x0
else:
    base, hdr = 0x100000, 0x180
md = capstone.Cs(capstone.CS_ARCH_MIPS, capstone.CS_MODE_MIPS64 + capstone.CS_MODE_LITTLE_ENDIAN); md.skipdata = True
o = start - base + hdr
for i in md.disasm(d[o:o + n], start):
    t = i.op_str
    for w in t.replace(",", " ").split():
        try:
            v = int(w, 16)
            if v in sym: t += "   <%s>" % sym[v]
        except ValueError: pass
    lab = sym.get(i.address)
    if lab: print("%s:" % lab)
    print("  %08x  %-8s %s" % (i.address, i.mnemonic, t))
