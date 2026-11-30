#!/usr/bin/env python3
"""Cut the real portraits out of the found paintings and engravings.

    tools/make_portraits.py [SRC_DIR]

Reads ``tools/data/portraits.py``, crops each source image to the box recorded
there, normalises the aspect to 156 x 210 and writes an uncompressed TGA to
``gfx/leaders/kernow/<id>.tga`` — the size and format the game wants for a
character portrait.

``SRC_DIR`` defaults to ``image-search/``, where the image search drops its
downloads. That folder is gitignored: the raw paintings are not shipped, only
the small TGA, and ``docs/ART_CREDITS.md`` records what each one is.
"""
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"))
from portraits import PORTRAITS  # noqa: E402
from tga import write_tga  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "gfx", "leaders", "kernow")
SIZE = (156, 210)
ASPECT = SIZE[0] / SIZE[1]


def crop_box(w, h, box):
    """Turn fractional corners into an exact-aspect pixel box, clamped inside."""
    x0, y0, x1, y1 = (int(round(v * d)) for v, d in zip(box, (w, h, w, h)))
    cw, ch = max(1, x1 - x0), max(1, y1 - y0)
    # shrink the long edge to the exact 156:210 aspect, keeping the centre
    if cw / ch > ASPECT:
        want = int(round(ch * ASPECT))
        drop = cw - want
        x0 += drop // 2
        cw = want
    else:
        want = int(round(cw / ASPECT))
        drop = ch - want
        y0 += drop // 2
        ch = want
    x0 = max(0, min(x0, w - cw))
    y0 = max(0, min(y0, h - ch))
    return x0, y0, x0 + cw, y0 + ch


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "image-search")
    os.makedirs(OUT, exist_ok=True)
    missing = []
    for cid, (fn, box, _credit) in sorted(PORTRAITS.items()):
        path = os.path.join(src, fn)
        if not os.path.exists(path):
            missing.append(cid)
            continue
        im = Image.open(path).convert("RGB")
        px = crop_box(im.width, im.height, box)
        write_tga(im.crop(px).resize(SIZE, Image.LANCZOS),
                  os.path.join(OUT, cid + ".tga"))
        print(f"{cid:22s} {fn:52s} {im.size} -> {px}")
    print(f"wrote {len(PORTRAITS) - len(missing)} portraits to "
          f"{os.path.relpath(OUT, ROOT)}")
    if missing:
        print("no source image for: " + ", ".join(missing))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
