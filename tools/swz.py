"""PS2 8-bit swizzle (from games 2/3 tools/vrm.py): an 8-bit picture uploaded to the GS as 32-bit (PSMCT32)
and read back as PSMT8. Full-screen backgrounds in the image archives are stored this way; UI atlases are not."""
import numpy as np


def swz8_index(x, y, width):
    block = (y & ~0xF) * width + (x & ~0xF) * 2
    swap = (((y + 2) >> 2) & 1) * 4
    pos_y = (((y & ~3) >> 1) + (y & 1)) & 7
    column = pos_y * width * 2 + ((x + swap) & 7) * 4
    return block + column + ((y >> 1) & 1) + ((x >> 2) & 2)


_cache = {}


def index_map(width, height):
    k = (width, height)
    if k not in _cache:
        y, x = np.mgrid[0:height, 0:width]
        block = (y & ~0xF) * width + (x & ~0xF) * 2
        swap = (((y + 2) >> 2) & 1) * 4
        pos_y = (((y & ~3) >> 1) + (y & 1)) & 7
        column = pos_y * width * 2 + ((x + swap) & 7) * 4
        _cache[k] = (block + column + ((y >> 1) & 1) + ((x >> 2) & 2)).ravel()
    return _cache[k]


def unswizzle8(src, width, height):
    a = np.frombuffer(bytes(src[:width * height]), np.uint8)
    return a[index_map(width, height)].tobytes()


def swizzle8(values, width, height):
    out = np.zeros(width * height, np.uint8)
    out[index_map(width, height)] = np.frombuffer(bytes(values), np.uint8)
    return out.tobytes()


def noise(idx, width, height, pal):
    """Mean colour jump between neighbouring pixels (lower = more likely the right reading)."""
    p = np.array([c[:3] for c in pal], np.int32)
    rgb = p[np.frombuffer(bytes(idx), np.uint8)].reshape(height, width, 3)
    return float(np.abs(np.diff(rgb, axis=1)).mean() + np.abs(np.diff(rgb, axis=0)).mean())
