#!/usr/bin/env python3
"""Turn the files an error log names into same-name stub overrides.

`replace_path` hides the base game's copy of a folder, but not the copy that a
DLC mounts under the same path: the round-six log still showed
`common/ai_navy/goals/goals_FRA.txt` and
`common/military_industrial_organization/organizations/RAJ_GOE_organization .txt`
being parsed after `replace_path="common/ai_navy"` and
`replace_path="common/military_industrial_organization"` were in place.  In the
VFS the mod is mounted last, so a file of the same name in the mod *does* win -
which is how these stubs work.

Run:  python3 tools/stub_from_log.py <error.log> [--dry-run]

It only writes stubs inside folders the mod already replaces (read from
``kernow.mod``), and never overwrites a file that has real content, so the worst
case of a stale log is a no-op.
"""
from __future__ import annotations

import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

STUB = (
    "# Kernow: stub that overrides the copy of this file that the base game or a\n"
    "# DLC mounts under the same path.  replace_path hides the base game's folder\n"
    "# but not a DLC's, and in the VFS the mod is mounted last, so this file wins.\n"
    "# The original is 1936 content keyed to tags, characters and focus trees this\n"
    "# total conversion removes.\n"
)


def replaced_folders():
    text = open(os.path.join(ROOT, "kernow.mod"), encoding="utf-8-sig").read()
    return [p for p in re.findall(r'replace_path="([^"]+)"', text)]


def paths_in_log(log_path):
    seen = set()
    text = open(log_path, encoding="utf-8-sig", errors="replace").read()
    for m in re.finditer(r'(?:in file|file):\s*"([^"]+)"', text):
        seen.add(m.group(1).strip())
    return seen


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    dry = "--dry-run" in argv
    log = [a for a in argv if not a.startswith("--")][0]
    folders = replaced_folders()
    written = kept = 0
    for rel in sorted(paths_in_log(log)):
        rel = rel.replace("\\", "/")
        if not rel.endswith(".txt"):
            continue
        folder = os.path.dirname(rel)
        if folder not in folders:
            continue
        target = os.path.join(ROOT, rel)
        if os.path.exists(target):
            body = open(target, encoding="utf-8", errors="replace").read()
            if body.strip() and body != STUB:
                kept += 1
                continue
        if dry:
            print("would stub", rel)
            written += 1
            continue
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "w", encoding="utf-8", newline="\n") as f:
            f.write(STUB)
        written += 1
    print(f"{'would write' if dry else 'wrote'} {written} stubs, left {kept} files "
          f"with real content alone")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
