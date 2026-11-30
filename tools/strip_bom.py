#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Remove UTF-8 BOMs from the mod's game files.

Hearts of Iron IV's ``.txt``/``.gfx``/``.gui``/``.csv`` parsers treat a leading
BOM as a token, so a file that starts with one has its first key rejected — in
the 0.5.9 playtest that silently dropped every national spirit, because
``common/ideas/00_kernow_spirits.txt`` began with a BOM and the engine answered
``Unexpected token: \ufeffideas``.

Localisation is the exception: ``.yml`` files *must* keep their BOM, and this
script never touches them.

    python3 tools/strip_bom.py            # report and fix
    python3 tools/strip_bom.py --check    # report only, exit 1 on a BOM
"""

import glob
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATTERNS = ("common/**/*.txt", "events/*.txt", "history/**/*.txt",
            "interface/*.gfx", "interface/*.gui", "gfx/**/*.gfx",
            "gfx/**/*.gui", "map/*.txt", "map/*.csv")
BOM = b"\xef\xbb\xbf"


def main(argv):
    check_only = "--check" in argv
    found = 0
    for pat in PATTERNS:
        for p in glob.glob(os.path.join(ROOT, *pat.split("/")), recursive=True):
            with open(p, "rb") as fh:
                body = fh.read()
            if not body.startswith(BOM):
                continue
            found += 1
            print("  BOM: " + os.path.relpath(p, ROOT))
            if not check_only:
                with open(p, "wb") as fh:
                    fh.write(body[3:])
    if not found:
        print("no BOMs in game files")
        return 0
    if check_only:
        return 1
    print(f"stripped {found} BOM(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
