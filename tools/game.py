"""Which game this project is (game 4: Fever 7, a Sankyo pachinko simulator with the CR Fever Dai Yamato
machines): the one place that names the original disc."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN_NAME = "Fever 7 (Japan) [SLPS-20265] [CRC32-ca6c2758].bin"   # Redump copy (CRC32 CA6C2758), CD, raw 2352
CUE_NAME = "Fever 7 (Japan) [SLPS-20265] [CRC32-ca6c2758].cue"
ORIGINAL = os.path.join(ROOT, BIN_NAME)     # PCSX2 2.x opens the .bin, not the .cue; ps2disc.py reads either
BOOT = "SLPS_202.65"
LOAD = 0x100000          # program load address (see NOTES.md)


def local_path(name, root=ROOT):
    """The extracted copy of a disc file in work/disc ("SLPS_202.65", "MOVIE/OPMOV.PSS" ...)."""
    return os.path.join(root, "work", "disc", *name.split("/"))
