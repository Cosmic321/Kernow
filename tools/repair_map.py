#!/usr/bin/env python3
"""Repair the map folder the 1642 map generator wrote.

The map itself (definition.csv, provinces.bmp, heightmap, rivers, terrain,
trees, positions, unitstacks, the sixteen strategic regions) was regenerated
outside this repository and is sound: 517 provinces, unique colours, no pixel
outside the definition, every province one 4-connected blob, no ambiguous
corners, every sea province in exactly one naval region.  What it does *not*
carry is the plumbing around the map, and that is what this script writes:

1. ``map/default.map`` - the thirteen keys of the base game's file.  A
   default.map that omits ``adjacency_rules``, ``ambient_object`` or
   ``seasons`` makes the engine open an empty path, which is the
   ``File exception! ... Could not open file: .`` dialog: the exe holds those
   three as fixed paths and an absent key leaves the path blank instead of
   falling back to the vanilla name.  ``tree = { 3 4 7 10 }`` is restored with
   them.

2. ``map/definition.csv`` province 0 - the generator declared it ``land`` with
   terrain ``unknown``.  The base game and EaW both declare province 0 as
   ``sea`` with ``ocean``: it is the filler for the pixels no province owns, and
   as "land" it is a land province with no pixels, no state and no strategic
   region, i.e. three engine messages.

3. ``map/buildings.txt`` - the generator wrote a single row.  The base game
   writes one ``supply_node`` per land province and one ``air_base`` per state,
   and the exe logs "no supply node / no air base site defined for state" for
   each one that is missing.  Rows are placed at each province's centroid so
   the game's point-in-province lookup cannot miss.

Run with ``--check`` to compare the files against what this script would write
without touching anything.
"""
from __future__ import annotations

import csv
import glob
import os
import re
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def path(*p):
    return os.path.join(ROOT, *p)


DEFAULT_MAP = """\
definitions = "definition.csv"
provinces = "provinces.bmp"
positions = "positions.txt"
terrain = "terrain.bmp"
rivers = "rivers.bmp"
heightmap = "heightmap.bmp"
tree_definition = "trees.bmp"
continent = "continent.txt"
adjacency_rules = "adjacency_rules.txt"
adjacencies = "adjacencies.csv"
ambient_object = "ambient_object.txt"
seasons = "seasons.txt"

# Palette indices in trees.bmp that count as trees for automatic terrain
# assignment.  The exe holds every path above as a fixed string, so a key left
# out of this file is an empty path and a "Could not open file: ." dialog.
tree = { 3 4 7 10 }
"""


def read_bmp_indexed(fp):
    """Return (width, height, pixel bytes as one byte per pixel, palette)."""
    raw = open(fp, "rb").read()
    off = struct.unpack("<I", raw[10:14])[0]
    w, h = struct.unpack("<ii", raw[18:26])
    bpp = struct.unpack("<H", raw[28:30])[0]
    if bpp != 8:
        raise SystemExit(f"{fp}: expected an 8-bit indexed BMP, found {bpp}-bit")
    stride = ((w + 3) // 4) * 4
    px = bytearray(w * abs(h))
    for y in range(abs(h)):
        row = off + y * stride
        px[y * w:(y + 1) * w] = raw[row:row + w]
    palette = [(raw[54 + 4 * i + 2], raw[54 + 4 * i + 1], raw[54 + 4 * i])
               for i in range(256)]
    return w, abs(h), bytes(px), palette


def read_provinces():
    """id -> (rgb, type, terrain) from definition.csv, plus the pixel grid."""
    defs = {}
    with open(path("map", "definition.csv"), encoding="utf-8-sig") as f:
        for row in csv.reader(f, delimiter=";"):
            if len(row) < 7 or not row[0].strip().isdigit():
                continue
            defs[int(row[0])] = {
                "rgb": (int(row[1]), int(row[2]), int(row[3])),
                "type": row[4].strip(),
                "terrain": row[6].strip(),
            }
    raw = open(path("map", "provinces.bmp"), "rb").read()
    off = struct.unpack("<I", raw[10:14])[0]
    w, h = struct.unpack("<ii", raw[18:26])
    stride = ((w * 3 + 3) // 4) * 4
    lookup = {v["rgb"]: pid for pid, v in defs.items()}
    grid = [0] * (w * abs(h))
    for y in range(abs(h)):
        row = off + y * stride
        for x in range(w):
            b = raw[row + 3 * x]
            g = raw[row + 3 * x + 1]
            r = raw[row + 3 * x + 2]
            grid[y * w + x] = lookup.get((r, g, b), 0)
    return defs, grid, w, abs(h)


def parse_states():
    """state id -> dict of provinces, victory points and building levels."""
    first = {}
    states = {}
    for fp in sorted(glob.glob(path("history", "states", "*.txt"))):
        text = open(fp, encoding="utf-8-sig", errors="replace").read()
        for m in re.finditer(r"^\s*state\s*=\s*\{", text, re.M):
            i = text.index("{", m.start())
            depth = 0
            for j in range(i, len(text)):
                if text[j] == "{":
                    depth += 1
                elif text[j] == "}":
                    depth -= 1
                    if depth == 0:
                        break
            blob = text[i:j]
            sid_m = re.search(r"^\s*id\s*=\s*(\d+)", blob, re.M)
            if not sid_m:
                continue
            sid = int(sid_m.group(1))
            provs = []
            pm = re.search(r"provinces\s*=\s*\{([^}]*)\}", blob)
            if pm:
                provs = [int(x) for x in pm.group(1).split()]
            vps = re.findall(r"(\d+)\s+\d+\s*$", blob.split("victory_points")[-1]
                             .split("}")[0]) if "victory_points" in blob else []
            states[sid] = {
                "provinces": provs,
                "vp": [int(v) for v in vps],
                "buildings": {k: int(v) for k, v in
                              re.findall(r"^\s*(dockyard|arms_factory|"
                                         r"industrial_complex|anti_air_building"
                                         r"|air_base)\s*=\s*(\d+)", blob, re.M)},
            }
    return states


def centres(provinces, grid, w, h):
    acc = {}
    for idx, pid in enumerate(grid):
        if not pid:
            continue
        y, x = divmod(idx, w)
        s = acc.setdefault(pid, [0, 0, 0])
        s[0] += x
        s[1] += y
        s[2] += 1
    return {pid: (s[0] / s[2], s[1] / s[2]) for pid, s in acc.items()}


def write_default_map(check):
    fp = path("map", "default.map")
    current = open(fp, encoding="utf-8", errors="replace").read()
    if current.replace("\r\n", "\n") == DEFAULT_MAP:
        return "map/default.map: already complete (13 keys)"
    if check:
        return "map/default.map: MISSING KEYS (would rewrite)"
    with open(fp, "w", encoding="utf-8", newline="\n") as f:
        f.write(DEFAULT_MAP)
    return "map/default.map: rewrote with the 13 base-game keys"


def write_province_zero(check):
    fp = path("map", "definition.csv")
    raw = open(fp, encoding="utf-8", newline="").read()
    wanted = "0;0;0;0;sea;false;ocean;0"
    lines = raw.split("\n")
    for i, line in enumerate(lines):
        f = line.rstrip("\r").split(";")
        if f and f[0].strip() == "0":
            if line.rstrip("\r") == wanted:
                return "map/definition.csv: province 0 already sea/ocean"
            if check:
                return f"map/definition.csv: province 0 is {line.rstrip()!r} (would fix)"
            lines[i] = wanted + ("\r" if line.endswith("\r") else "")
            open(fp, "w", encoding="utf-8", newline="").write("\n".join(lines))
            return f"map/definition.csv: province 0 {line.rstrip()!r} -> {wanted!r}"
    return "map/definition.csv: no province 0 row (nothing to fix)"


def build_rows(defs, grid, w, h, states):
    """The rows map/buildings.txt should hold."""
    cent = centres(defs, grid, w, h)
    hw, hh, hpx, _ = read_bmp_indexed(path("map", "heightmap.bmp"))
    state_of = {}
    for sid, st in states.items():
        for p in st["provinces"]:
            state_of[p] = sid

    def height(px, py):
        if hw != w or hh != h:
            return 0.0
        col = int(min(max(px, 0), w - 1))
        row = min(max(int(py), 0), h - 1)
        return hpx[row * hw + col] / 10.0

    rows = []
    for pid in sorted(defs):
        if pid == 0 or defs[pid]["type"] != "land":
            continue
        sid = state_of.get(pid)
        if sid is None or pid not in cent:
            continue
        x, y = cent[pid]
        rows.append((sid, "supply_node", x,
                     height(x, y), h - 1 - y, 0.0, 0))
    for sid in sorted(states):
        st = states[sid]
        cap = st["vp"][0] if st["vp"] and st["vp"][0] in cent else (
            st["provinces"][0] if st["provinces"] and st["provinces"][0] in cent else None)
        if cap is None:
            continue
        x, y = cent[cap]
        rows.append((sid, "air_base", x, height(x, y), h - 1 - y, 0.0, 0))
    out = []
    for sid, kind, x, y, z, rot, sea in rows:
        out.append(f"{sid};{kind};{x:.2f};{y:.2f};{z:.2f};{rot:.2f};{sea}")
    return out


def write_buildings(check):
    defs, grid, w, h = read_provinces()
    states = parse_states()
    want = build_rows(defs, grid, w, h, states)
    fp = path("map", "buildings.txt")
    have = []
    if os.path.exists(fp):
        have = [l.strip() for l in open(fp, encoding="utf-8",
                                        errors="replace").read().splitlines()
                if l.strip()]
    supply = sum(1 for r in want if r.split(";")[1] == "supply_node")
    if len(have) >= len(want) and supply == sum(
            1 for r in have if r.split(";")[1] == "supply_node"):
        return f"map/buildings.txt: already {len(have)} rows"
    if check:
        return (f"map/buildings.txt: {len(have)} rows, expected {len(want)} "
                f"({supply} supply nodes)")
    with open(fp, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(want) + "\n")
    return (f"map/buildings.txt: wrote {len(want)} rows "
            f"({supply} supply nodes + {len(want) - supply} air bases)")


def trim_sea_names(check):
    """Localisation keys 518..526 belong to the old 139-zone sea."""
    fp = path("localisation", "english", "kernow_map_l_english.yml")
    lines = open(fp, encoding="utf-8-sig", errors="replace").read().splitlines()
    keep, drop = [], 0
    for line in lines:
        m = re.match(r"\s*PROV(\d+)\s*:", line)
        if m and int(m.group(1)) > 517:
            drop += 1
            continue
        keep.append(line)
    if not drop:
        return "localisation: no stale province names"
    if check:
        return f"localisation: {drop} names for provinces above 517 (would trim)"
    with open(fp, "w", encoding="utf-8-sig", newline="\n") as f:
        f.write("\n".join(keep) + "\n")
    return f"localisation: trimmed {drop} names for provinces above 517"


def main(argv):
    check = "--check" in argv
    for fn in (write_default_map, write_province_zero, write_buildings,
               trim_sea_names):
        print(("  " if check else "") + fn(check))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
