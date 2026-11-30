#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Write the loading screens, the main-menu art and the background-picker data.

Hearts of Iron IV does not read a settings file for loading screens.  The
frontend picks every ``.dds`` it finds in ``gfx/loadingscreens`` and shows the
ones declared in ``common/frontend/backgrounds/base_backgrounds.txt`` in the
background picker, each with a 192 x 144 ``_small`` tile whose sprite is
``GFX_<name>_small`` (``interface/small_background.gfx``).  Vanilla ships 126
screens in that folder, so the mod *replaces* ``gfx/loadingscreens`` outright -
otherwise the base-game art keeps rotating behind our five pictures.

This script regenerates, from the paintings recorded in
``tools/data/backgrounds.py``:

    gfx/loadingscreens/<name>.dds           1920 x 1440 DXT1, no mipmaps
    gfx/loadingscreens/<name>_small.dds      192 x 144 DXT1, no mipmaps
    gfx/main_menu/main_menu.dds             1920 x 1440 DXT1, no mipmaps
    gfx/main_menu/main_menu_small.dds        192 x 144 DXT1, no mipmaps
    common/frontend/backgrounds/base_backgrounds.txt
    interface/small_background.gfx

    python3 tools/make_backgrounds.py           # regenerate
    python3 tools/make_backgrounds.py --check   # verify only, exit 1 on drift
"""

import os
import struct
import subprocess
import sys
import tempfile

from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import backgrounds as BG  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SCREEN_DIR = os.path.join(ROOT, "gfx", "loadingscreens")
MENU_DIR = os.path.join(ROOT, "gfx", "main_menu")
FRONTEND = os.path.join(ROOT, "common", "frontend", "backgrounds",
                        "base_backgrounds.txt")
SMALL_GFX = os.path.join(ROOT, "interface", "small_background.gfx")

THUMB_SUFFIX = "_small"


def four_three(img, crop=None):
    """Crop to the requested window, then to 4:3, then scale to 1920 x 1440."""
    w, h = img.size
    if crop:
        l, t, r, b = crop
        img = img.crop((int(l * w), int(t * h), int(r * w), int(b * h)))
        w, h = img.size
    target = BG.SCREEN_SIZE[0] / BG.SCREEN_SIZE[1]
    if w / h > target:                      # too wide - trim the sides
        nw = int(round(h * target))
        x = (w - nw) // 2
        img = img.crop((x, 0, x + nw, h))
    elif w / h < target:                    # too tall - trim top and bottom
        nh = int(round(w / target))
        y = (h - nh) // 2
        img = img.crop((0, y, w, y + nh))
    scale = BG.SCREEN_SIZE[0] / img.size[0]
    img = img.resize(BG.SCREEN_SIZE, Image.LANCZOS)
    if scale > 1.15:                        # upscaled: give the paint edges back
        img = img.filter(ImageFilter.UnsharpMask(radius=1.6, percent=55,
                                                 threshold=2))
    return img.convert("RGB")


def write_dds(img, out_path):
    """DDS via ImageMagick: DXT1, no mipmaps - the format the engine expects."""
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    fd, tmp = tempfile.mkstemp(suffix=".png")
    os.close(fd)
    try:
        img.save(tmp)
        subprocess.run(["convert", tmp, "-define", "dds:compression=dxt1",
                        out_path], check=True)
    finally:
        os.unlink(tmp)


def read_dds_header(fp):
    """(width, height, mipmaps, fourcc) from a DDS file, without decoding it."""
    with open(fp, "rb") as fh:
        head = fh.read(128)
    if len(head) < 128 or head[:4] != b"DDS ":
        raise ValueError(f"{fp} is not a DDS file")
    height, width = struct.unpack("<II", head[12:20])
    mips = struct.unpack("<I", head[28:32])[0]
    fourcc = head[84:88].decode("ascii", "replace")
    return width, height, mips, fourcc


def expected_size(size, dxt1=True):
    w, h = size
    return 128 + (w * h // 2 if dxt1 else w * h * 4)


def build():
    written = []
    for name, src, crop in BG.SCREENS:
        img = four_three(Image.open(os.path.join(ROOT, src)).convert("RGB"),
                         crop)
        out = os.path.join(SCREEN_DIR, name + ".dds")
        write_dds(img, out)
        written.append(out)
        thumb = os.path.join(SCREEN_DIR, name + THUMB_SUFFIX + ".dds")
        write_dds(img.resize(BG.THUMB_SIZE, Image.LANCZOS), thumb)
        written.append(thumb)

    name, src, crop = BG.MAIN_MENU
    img = four_three(Image.open(os.path.join(ROOT, src)).convert("RGB"), crop)
    menu = os.path.join(MENU_DIR, name + ".dds")
    write_dds(img, menu)
    written.append(menu)
    menu_small = os.path.join(MENU_DIR, name + THUMB_SUFFIX + ".dds")
    write_dds(img.resize(BG.THUMB_SIZE, Image.LANCZOS), menu_small)
    written.append(menu_small)

    write_defs()
    return written


def main(argv):
    if "--check" in argv:
        return check()
    for p in build():
        w, h, mips, fourcc = read_dds_header(p)
        print(f"  {os.path.relpath(p, ROOT)}  {w}x{h} {fourcc} mips={mips}"
              f"  {os.path.getsize(p)} B")
    print("wrote %d DDS, %s and %s" % (
        len(BG.SCREENS) * 2 + 2,
        os.path.relpath(FRONTEND, ROOT), os.path.relpath(SMALL_GFX, ROOT)))
    return 0


def write_defs():
    """Regenerate the picker database and the thumbnail sprites."""
    lines = [
        "# Loading screens and main-menu backgrounds for Kernow.",
        "#",
        "# The rotation shows every .dds in gfx/loadingscreens, and the frontend",
        "# background picker lists the entries below, reading each tile from",
        "# GFX_<name>_small.  Generated by tools/make_backgrounds.py - do not",
        "# hand-edit.  Both this file and gfx/loadingscreens replace the vanilla",
        "# set, so no 1936 art is offered.",
        "",
    ]
    for name, _src, _crop in BG.SCREENS:
        lines.append("%s = { }" % name)
    lines.append("")
    lines.append("# The main menu image itself is wired by GFX_frontend_bg in")
    lines.append("# interface/frontendmainviewbg.gfx; only its picker tile is")
    lines.append("# listed here.")
    lines.append("%s = { }" % BG.MAIN_MENU[0])
    lines.append("")
    os.makedirs(os.path.dirname(FRONTEND), exist_ok=True)
    with open(FRONTEND, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))

    gfx = [
        "# Preview art for the frontend background picker.",
        "#",
        "# Generated by tools/make_backgrounds.py - do not hand-edit.  The",
        "# sprite names are fixed by the engine: a background named <x> in",
        "# common/frontend/backgrounds/ reads its tile from GFX_<x>_small.",
        "",
        "spriteTypes = {",
    ]
    for name, _src, _crop in BG.SCREENS:
        gfx.extend([
            "\tspriteType = {",
            '\t\tname = "GFX_%s_small"' % name,
            '\t\ttexturefile = "gfx/loadingscreens/%s_small.dds"' % name,
            "\t}",
            "",
        ])
    gfx.extend([
        "\tspriteType = {",
        '\t\tname = "GFX_main_menu_small"',
        '\t\ttexturefile = "gfx/main_menu/main_menu_small.dds"',
        "\t}",
        "}",
        "",
    ])
    with open(SMALL_GFX, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(gfx))


def check():
    """:return: 0 when every DDS, entry and sprite agrees with the manifest."""
    problems = []
    for name, _src, _crop in BG.SCREENS:
        for suffix, size in (("", BG.SCREEN_SIZE),
                             (THUMB_SUFFIX, BG.THUMB_SIZE)):
            fp = os.path.join(SCREEN_DIR, name + suffix + ".dds")
            problems += check_dds(fp, size)
    for suffix, size in (("", BG.SCREEN_SIZE), (THUMB_SUFFIX, BG.THUMB_SIZE)):
        problems += check_dds(os.path.join(MENU_DIR, "main_menu" + suffix +
                                           ".dds"), size)

    db = open(FRONTEND, encoding="utf-8").read() if os.path.exists(FRONTEND) \
        else ""
    gfx = open(SMALL_GFX, encoding="utf-8").read() if os.path.exists(SMALL_GFX) \
        else ""
    if not db:
        problems.append("common/frontend/backgrounds/base_backgrounds.txt "
                        "missing")
    if not gfx:
        problems.append("interface/small_background.gfx missing")
    for name, _src, _crop in BG.SCREENS + [BG.MAIN_MENU]:
        if "%s = {" % name not in db:
            problems.append("%s is not declared in base_backgrounds.txt" % name)
        if 'GFX_%s_small' % name not in gfx:
            problems.append("%s has no GFX_%s_small sprite" % (name, name))
    for name in os.listdir(SCREEN_DIR) if os.path.isdir(SCREEN_DIR) else []:
        if name.endswith(".dds") and not name.startswith("kernow_load"):
            problems.append("gfx/loadingscreens/%s is not in the manifest "
                            "(vanilla-style name?)" % name)
        if not name.endswith(".dds"):
            problems.append("gfx/loadingscreens/%s is not a DDS" % name)

    mod = open(os.path.join(ROOT, "descriptor.mod"), encoding="utf-8-sig",
               errors="replace").read()
    if 'replace_path="gfx/loadingscreens"' not in mod:
        problems.append("descriptor.mod does not replace gfx/loadingscreens")

    for p in problems:
        print("  ERROR background: " + p)
    if problems:
        return 1
    print("backgrounds: %d screens + main menu, all 1920x1440 DXT1, "
          "thumbnails 192x144, %d picker entries"
          % (len(BG.SCREENS), len(BG.SCREENS) + 1))
    return 0


def check_dds(fp, size):
    rel = os.path.relpath(fp, ROOT)
    if not os.path.exists(fp):
        return ["%s missing" % rel]
    w, h, mips, fourcc = read_dds_header(fp)
    out = []
    if (w, h) != size:
        out.append("%s is %dx%d, expected %dx%d"
                   % (rel, w, h, size[0], size[1]))
    if fourcc != "DXT1":
        out.append("%s is %s, expected DXT1" % (rel, fourcc))
    if mips not in (0, 1):
        out.append("%s carries %d mipmaps" % (rel, mips))
    if os.path.getsize(fp) != expected_size(size):
        out.append("%s is %d bytes, expected %d"
                   % (rel, os.path.getsize(fp), expected_size(size)))
    return out


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
