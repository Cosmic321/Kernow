#!/usr/bin/env python3
"""Ensures every localisation .yml is UTF-8 with BOM and has l_english: first."""
import glob, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
changed = 0
for p in glob.glob(os.path.join(ROOT, "localisation", "**", "*.yml"), recursive=True):
    raw = open(p, "rb").read()
    text = raw.decode("utf-8-sig")
    if not text.lstrip().startswith("l_english:"):
        print("  WARN no l_english header:", os.path.basename(p))
    data = text.replace("\r\n", "\n").rstrip("\n") + "\n"
    if not raw.startswith(b"\xef\xbb\xbf") or b"\r\n" in raw:
        open(p, "wb").write(b"\xef\xbb\xbf" + data.encode("utf-8"))
        changed += 1
print(f"localisation: {changed} file(s) rewritten as UTF-8 BOM")
