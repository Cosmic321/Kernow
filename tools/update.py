#!/usr/bin/env python3
"""Update this folder from GitHub without git.

The first machine to run `tools/autotest.py` had Python but no git, so updates
were a manual ZIP download.  This is that download, done properly: it fetches the
branch archive, compares versions and copies the files over the top of the
current folder.

    python tools\\update.py --check     # is there anything newer?
    python tools\\update.py             # update in place

It never deletes anything: files it does not ship (runs\\, your edits to a file
the branch does not have) are left alone, and a file the branch *changed* is
overwritten - that is the point.  `runs\\` is skipped.
"""
from __future__ import annotations

import argparse
import io
import os
import re
import shutil
import sys
import tempfile
import urllib.request
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = "arena/3af52ad9-kernow"
ZIP_URL = "https://codeload.github.com/Cosmic321/Kernow/zip/refs/heads/" + BRANCH
SKIP_DIRS = {"runs", ".git", "__pycache__"}


def version_of(root):
    try:
        text = open(os.path.join(root, "kernow.mod"), encoding="utf-8-sig").read()
        m = re.search(r'version\s*=\s*"([^"]+)"', text)
        return m.group(1) if m else "?"
    except OSError:
        return "?"


def fetch(url):
    print(f"downloading {url}")
    with urllib.request.urlopen(url, timeout=120) as r:
        data = r.read()
    print(f"  {len(data) / 1e6:.1f} MB")
    return zipfile.ZipFile(io.BytesIO(data))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Update Kernow from GitHub, no git needed.")
    ap.add_argument("--dest", default=ROOT, help="folder to update (default: this one)")
    ap.add_argument("--check", action="store_true", help="report, change nothing")
    ap.add_argument("--branch", default=BRANCH)
    args = ap.parse_args(argv)

    url = ZIP_URL.replace(BRANCH, args.branch)
    try:
        zf = fetch(url)
    except Exception as exc:                      # noqa: BLE001 - report, don't traceback
        print(f"download failed: {exc}")
        print("Check the connection, or download the ZIP by hand from")
        print(f"  https://github.com/Cosmic321/Kernow/tree/{args.branch}")
        return 1

    names = [n for n in zf.namelist() if not n.endswith("/")]
    prefix = os.path.commonprefix(names)
    print(f"{len(names)} files in the archive, root '{prefix}'")

    theirs = os.path.join(tempfile.mkdtemp(prefix="kernow_upd_"), "root")
    for name in names:
        rel = name[len(prefix):]
        if not rel or rel.split("/")[0] in SKIP_DIRS:
            continue
        dest = os.path.join(theirs, rel.replace("/", os.sep))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with zf.open(name) as src, open(dest, "wb") as out:
            shutil.copyfileobj(src, out)

    old, new = version_of(args.dest), version_of(theirs)
    print(f"on disk: {old}    on GitHub: {new}")
    if old == new and not args.check:
        print("same version string - copying anyway (the branch may hold fixes)")
    if args.check:
        print("up to date" if old == new else "an update is available: run without --check")
        return 0

    copied = 0
    for base, dirs, files in os.walk(theirs):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            rel = os.path.relpath(os.path.join(base, f), theirs)
            target = os.path.join(args.dest, rel)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copy2(os.path.join(base, f), target)
            copied += 1
    print(f"copied {copied} files into {args.dest}")
    print(f"version is now {version_of(args.dest)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
