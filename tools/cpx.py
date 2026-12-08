"""CPXa compression (the game's CPXexpand, $126150): unpack and pack.

Block: "CPXa0100", u32 unpacked size, u32 0, then a byte stream of commands (0 = end):
  0x00-0x0F  copy (b&15)+2 bytes from dist = next byte
  0x1n       copy n+2 bytes, dist = 16-bit (lo, hi)
  0x2n       copy n*256+next bytes, dist = 8-bit
  0x3n       copy n*256+next bytes, dist = 16-bit (lo, hi)
  0x40-0x5F  b&0x1F literal bytes follow
  0x60-0x7F  (b&0x1F)*256+next literal bytes follow
  0x80-0xFF  (b>>4)&7 literal bytes follow, then copy (b&15)+2 bytes, dist = next byte
"""
import struct

MAGIC = b"CPXa0100"


def unpack(data, off=0):
    if data[off:off + 8] != MAGIC:
        raise ValueError("not a CPXa block at %#x" % off)
    size = struct.unpack_from("<I", data, off + 8)[0]
    out = bytearray()
    p = off + 0x10

    def copy(n, dist):
        s = len(out) - dist
        for i in range(n):
            out.append(out[s + i])

    while True:
        b = data[p]
        if b == 0:
            p += 1
            break
        hi = b & 0xF0
        if hi == 0x30:
            n = (b & 15) * 256 + data[p + 1]
            copy(n, data[p + 2] + data[p + 3] * 256)
            p += 4
        elif hi == 0x20:
            copy((b & 15) * 256 + data[p + 1], data[p + 2])
            p += 3
        elif hi == 0x10:
            copy((b & 15) + 2, data[p + 1] + data[p + 2] * 256)
            p += 3
        elif hi == 0x00:
            copy((b & 15) + 2, data[p + 1])
            p += 2
        elif hi in (0x60, 0x70):
            n = (b & 0x1F) * 256 + data[p + 1]
            out += data[p + 2:p + 2 + n]
            p += 2 + n
        elif hi in (0x40, 0x50):
            n = b & 0x1F
            out += data[p + 1:p + 1 + n]
            p += 1 + n
        else:
            n = (b & 0x70) >> 4
            out += data[p + 1:p + 1 + n]
            p += 1 + n
            copy((b & 15) + 2, data[p])
            p += 1
    if not size <= len(out) <= size + 16:   # some blocks write 1-2 bytes past the end (harmless in the game)
        raise ValueError("CPXa at %#x: %d bytes, header says %d" % (off, len(out), size))
    return bytes(out[:size]), p - off


def pack(raw, window=0xFFFF, max_chain=64):
    """Greedy LZ with hash chains; output is accepted by CPXexpand (checked by unpack)."""
    n = len(raw)
    out = bytearray(MAGIC + struct.pack("<II", n, 0))
    lits = bytearray()
    head = {}
    prev = [-1] * n

    def flush():
        i = 0
        while i < len(lits):
            k = min(len(lits) - i, 0x1FFF)
            if k < 32:
                out.append(0x40 | k)
            else:
                out.extend((0x60 | (k >> 8), k & 0xFF))
            out.extend(lits[i:i + k])
            i += k
        lits.clear()

    def insert(i):
        if i + 2 < n:
            key = raw[i:i + 3]
            prev[i] = head.get(key, -1)
            head[key] = i

    i = 0
    while i < n:
        best_len, best_d = 0, 0
        if i + 2 < n:
            j = head.get(raw[i:i + 3], -1)
            chain = 0
            limit = min(n - i, 0xFFF)
            while j >= 0 and i - j <= window and chain < max_chain:
                l = 3
                while l < limit and raw[j + l] == raw[i + l]:
                    l += 1
                if l > best_len or (l == best_len and i - j < best_d):
                    best_len, best_d = l, i - j
                    if l == limit:
                        break
                j = prev[j]
                chain += 1
        if best_len >= 3 or (best_len == 2 and best_d < 256):
            L, d = best_len, best_d
            if d < 256 and L <= 17:
                if 0 < len(lits) <= 7:
                    out.append(0x80 | (len(lits) << 4) | (L - 2))
                    out += lits
                    lits.clear()
                    out.append(d)
                else:
                    flush()
                    out += bytes((L - 2, d))
            elif L <= 17:
                flush()
                out += bytes((0x10 | (L - 2), d & 0xFF, d >> 8))
            elif d < 256:
                flush()
                out += bytes((0x20 | (L >> 8), L & 0xFF, d))
            else:
                flush()
                out += bytes((0x30 | (L >> 8), L & 0xFF, d & 0xFF, d >> 8))
            for k in range(i, i + L):
                insert(k)
            i += L
        else:
            lits.append(raw[i])
            insert(i)
            i += 1
    flush()
    out.append(0)
    return bytes(out)


if __name__ == "__main__":
    import glob
    import os
    import re
    import sys
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    files = sys.argv[1:] or sorted(glob.glob(os.path.join(root, "work", "disc", "*IMG.BIN")) +
                                   [os.path.join(root, "work", "disc", "IMAGE.BIN")])
    for f in files:
        d = open(f, "rb").read()
        offs = [m.start() for m in re.finditer(re.escape(MAGIC), d)]
        bad = 0
        for o in offs:
            try:
                unpack(d, o)
            except Exception as e:  # noqa: BLE001
                bad += 1
                print(os.path.basename(f), hex(o), e)
        print(os.path.basename(f), len(offs), "blocks,", bad, "failed")
