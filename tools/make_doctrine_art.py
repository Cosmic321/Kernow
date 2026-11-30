#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Turn the doctrine emblems into the DDS textures the game loads.

The source emblems live in ``docs/previews/doctrine`` as 512 px JPEGs (the
generated PNG originals were 28 MB and are not kept in the repository).  This
script writes:

    gfx/interface/doctrines/kw_gd_*.dds        128x128 grand doctrine icons
    gfx/interface/doctrines/kw_icon_*.dds      128x128 track / subdoctrine icons
    gfx/interface/doctrines/kw_bg_*.dds        512x128 parchment track bars

DDS is written with ImageMagick, DXT1, which is the recipe the rest of the
mod's art uses (the loading screens are DXT1 too).  Pillow is only used for the
cropping and the matches, because its TGA/DDS handling has a bottom-left origin.

    python3 tools/make_doctrine_art.py
"""

import os
import subprocess
import sys

from PIL import Image, ImageEnhance, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "docs", "previews", "doctrine")
OUT = os.path.join(ROOT, "gfx", "interface", "doctrines")

ICONS = [
    "kw_gd_war_of_posts", "kw_gd_war_of_motion", "kw_gd_new_model",
    "kw_gd_narrow_seas", "kw_gd_privateers",
    "kw_icon_foot", "kw_icon_horse", "kw_icon_ordnance",
    "kw_icon_screens", "kw_icon_operations",
]

# background bars are cut from the parchment margin of these two emblems
BACKGROUNDS = {
    "kw_bg_land": "kw_gd_war_of_posts",
    "kw_bg_naval": "kw_gd_narrow_seas",
}

ICON_SIZE = 128
BG_SIZE = (512, 128)


def square(img, size):
    w, h = img.size
    side = min(w, h)
    left = (w - side) // 2
    top = (h - side) // 2
    return img.crop((left, top, left + side, top + side)).resize(
        (size, size), Image.LANCZOS)


def to_dds(img, out_path):
    """Write a DDS through ImageMagick (Pillow cannot write DDS)."""
    tmp = out_path + ".png"
    img.convert("RGB").save(tmp)
    subprocess.run(
        ["convert", tmp, "-define", "dds:compression=dxt1", out_path],
        check=True)
    os.remove(tmp)


def parchment_bar(img, size):
    """Take the left-hand parchment margin of an emblem and stretch it out."""
    w, h = img.size
    band = img.crop((0, int(h * 0.05), int(w * 0.18), int(h * 0.95)))
    band = band.resize(size, Image.LANCZOS)
    band = band.filter(ImageFilter.GaussianBlur(1.2))
    band = ImageEnhance.Brightness(band).enhance(0.92)
    return band


def main():
    if not os.path.isdir(SRC):
        print(f"missing {SRC}")
        return 1
    os.makedirs(OUT, exist_ok=True)
    written = 0
    for name in ICONS:
        src = os.path.join(SRC, name + ".jpg")
        if not os.path.exists(src):
            print("missing source", src)
            return 1
        img = square(Image.open(src), ICON_SIZE)
        to_dds(img, os.path.join(OUT, name + ".dds"))
        written += 1
    for out_name, from_name in BACKGROUNDS.items():
        src = os.path.join(SRC, from_name + ".jpg")
        img = parchment_bar(Image.open(src), BG_SIZE)
        to_dds(img, os.path.join(OUT, out_name + ".dds"))
        written += 1
    print(f"wrote {written} doctrine textures to gfx/interface/doctrines")
    return 0


if __name__ == "__main__":
    sys.exit(main())
