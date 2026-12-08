"""Build the translated test disc: test_j.bin (+ .cue) in the project folder, from the original .bin (only
read) and the extracted files in work/disc.

  python -X utf8 tools/build.py [OUT.bin]

Steps: pictures (tools/picedit.py, script/pictures), program text (tools/entext.py), movie captions
(tools/moviecap.py, script/moviecaps*.json: an extra program block, so it comes last; machine-screen clip
captions also hook the Dai Yamato overlay OL_DY.BIN).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "ps2"))
import binpatch  # noqa: E402
import entext  # noqa: E402
import moviecap  # noqa: E402
import picedit  # noqa: E402
from game import ROOT, BIN_NAME, BOOT, local_path  # noqa: E402


def main(argv):
    out = argv[0] if argv else os.path.join(ROOT, "test_j.bin")
    files = {}
    elf = open(local_path(BOOT), "rb").read()
    elf, arcs = picedit.apply_all(elf)
    files.update(arcs)
    files[BOOT] = moviecap.apply(entext.apply(elf))
    ol = moviecap.apply_dy(open(local_path("OL_DY.BIN"), "rb").read())
    if ol != open(local_path("OL_DY.BIN"), "rb").read():
        files["OL_DY.BIN"] = ol
    binpatch.patch(os.path.join(ROOT, BIN_NAME), out, files)
    print("built", out)


if __name__ == "__main__":
    main(sys.argv[1:])
