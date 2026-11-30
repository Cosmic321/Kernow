#!/usr/bin/env python3
# -*- coding: utf-8 -*-


# ---------------------------------------------------------------------------
# LEGACY AND REBUILD-ONLY.  From 0.6.1 the map in this repository is generated
# outside it (517 provinces, land ids 1-387 unchanged, the sea re-cut into 130
# zones, positions/unitstacks/strategic regions regenerated).  This script still
# rebuilds the whole map from the county tables - and it also rewrites
# history/states and the province name localisation - so running it by accident
# throws that work away.  It now refuses to run without --force.
#
# tools/repair_map.py is the tool that works on the current map; tools/validate.py
# is what checks it.
# ---------------------------------------------------------------------------
"""
Kernow 1642 map builder.

Generates a complete Hearts of Iron IV map (2048x2048) covering Great Britain
and Ireland only:

    map/provinces.bmp        province IDs encoded as RGB (id = R + G*256 + B*65536)
    map/heightmap.bmp        greyscale relief
    map/terrain.bmp          indexed terrain
    map/trees.bmp            indexed, all zero (no 3D tree clutter)
    map/rivers.bmp           indexed, all zero
    map/world_normal.bmp     flat normal map
    map/definition.csv       province table
    map/default.map          map manifest
    map/continent.txt        continents
    map/terrain.txt          terrain palette
    map/positions.txt        unit/building anchor points
    map/strategicregions/    one file per region, the 1.20 form
                             (supply areas are legacy: 1.20 supplies come from
                             the supply_node rows in map/buildings.txt)
    map/adjacencies.csv      straits
    history/states/*.txt     121 states, 1640 and 1642 history blocks
    localisation/english/kernow_map_l_english.yml

Run:  python3 tools/build_map.py --force [--quick]
Needs: numpy, pillow
"""

import os
import sys
import math
import json
import random
from collections import deque

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import counties, coastline as coast  # noqa: E402

import sys as _sys

if "--force" not in _sys.argv:
    _sys.exit("tools/build_map.py rebuilds the entire map and history/states.\n"
              "The map is now generated outside this repository - use\n"
              "tools/repair_map.py to fix its plumbing.  Pass --force to rebuild.")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

W = H = 2048
LON0, LON1 = -11.6, 3.2
LAT0, LAT1 = 49.2, 61.3

# ----------------------------------------------------------------------------
# projection
# ----------------------------------------------------------------------------


def merc(lat):
    return math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


M0, M1 = merc(LAT0), merc(LAT1)
SCALE = (H * 0.94) / (M1 - M0)
MID_LON = (LON0 + LON1) / 2.0
MID_M = (M0 + M1) / 2.0


def to_px(lon, lat):
    x = math.radians(lon - MID_LON) * SCALE + W / 2.0
    y = H / 2.0 - (merc(lat) - MID_M) * SCALE
    return x, y


def to_ll(x, y):
    lon = math.degrees((x - W / 2.0) / SCALE) + MID_LON
    m = (H / 2.0 - y) / SCALE + MID_M
    lat = math.degrees(2 * math.atan(math.exp(m)) - math.pi / 2)
    return lon, lat


# ----------------------------------------------------------------------------
# raster helpers
# ----------------------------------------------------------------------------


def poly_mask(poly):
    """Scanline fill of a (lon, lat) polygon -> bool mask."""
    m = np.zeros((H, W), bool)
    pts = [to_px(lon, lat) for lon, lat in poly]
    ys = [p[1] for p in pts]
    y0 = max(0, int(min(ys)) - 1)
    y1 = min(H - 1, int(max(ys)) + 1)
    n = len(pts)
    for y in range(y0, y1 + 1):
        yc = y + 0.5
        xs = []
        for i in range(n):
            ax, ay = pts[i]
            bx, by = pts[(i + 1) % n]
            if (ay <= yc < by) or (by <= yc < ay):
                xs.append(ax + (yc - ay) * (bx - ax) / (by - ay))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            a = max(0, int(round(xs[i])))
            b = min(W, int(round(xs[i + 1])))
            if b > a:
                m[y, a:b] = True
    return m


def ellipse_mask(lon, lat, rlon, rlat):
    x, y = to_px(lon, lat)
    rx, ry = math.radians(rlon) * SCALE, math.radians(rlat) * SCALE
    yy, xx = np.ogrid[0:H, 0:W]
    return ((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2 <= 1.0


def label_geodesic(mask, seeds, box):
    """Multi-source BFS inside mask (restricted to box) -> int16 labels, -1 = none."""
    x0, y0, x1, y1 = box
    sub = mask[y0:y1, x0:x1]
    h, w = sub.shape
    lab = np.full((h, w), -1, np.int16)
    q = deque()
    for i, (sx, sy) in enumerate(seeds):
        lx, ly = sx - x0, sy - y0
        if 0 <= lx < w and 0 <= ly < h and sub[ly, lx]:
            lab[ly, lx] = i
            q.append((lx, ly))
    while q:
        cx, cy = q.popleft()
        l = lab[cy, cx]
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < w and 0 <= ny < h and sub[ny, nx] and lab[ny, nx] == -1:
                lab[ny, nx] = l
                q.append((nx, ny))
    out = np.full((H, W), -1, np.int16)
    out[y0:y1, x0:x1] = lab
    return out


def bbox_of(mask, pad=3):
    ys, xs = np.nonzero(mask)
    if len(ys) == 0:
        return (0, 0, 1, 1)
    return (max(0, xs.min() - pad), max(0, ys.min() - pad),
            min(W, xs.max() + pad + 1), min(H, ys.max() + pad + 1))


def farthest_seeds(points, k):
    """Farthest-point sampling over an (n,2) array of pixel coords."""
    n = len(points)
    if n == 0:
        return []
    k = min(k, n)
    idx = [int(np.argmin(points[:, 0] + points[:, 1]))]
    dist = np.sum((points - points[idx[0]]) ** 2, axis=1)
    for _ in range(k - 1):
        idx.append(int(np.argmax(dist)))
        d = np.sum((points - points[idx[-1]]) ** 2, axis=1)
        dist = np.minimum(dist, d)
    return [tuple(int(v) for v in points[i]) for i in idx]


# ----------------------------------------------------------------------------
# build terrain masks
# ----------------------------------------------------------------------------

print("[map] rasterising coastlines")
gb = poly_mask(coast.GREAT_BRITAIN)
ie = poly_mask(coast.IRELAND)
island_masks = {}
for name, state, lon, lat, rlon, rlat in coast.ISLANDS:
    island_masks[name] = ellipse_mask(lon, lat, rlon, rlat)
islands_union = np.zeros((H, W), bool)
for m in island_masks.values():
    islands_union |= m
land = gb | ie | islands_union
mainland = land & ~islands_union
if land.sum() < 50000:
    raise SystemExit("coastline rasterised to almost nothing - projection is broken")

# ----------------------------------------------------------------------------
# counties -> county territory (Voronoi on town coordinates)
# ----------------------------------------------------------------------------

ISLAND_ONLY = {"Anglesey", "Orkney", "Shetland", "Isle of Man", "Buteshire"}
COUNTIES = counties.ALL_COUNTIES
NAME_TO_IDX = {c[0]: i for i, c in enumerate(COUNTIES)}

seeds = []
for c in COUNTIES:
    name, town, lat, lon = c[0], c[1], c[2], c[3]
    if name in ISLAND_ONLY:
        seeds.append(None)
        continue
    x, y = to_px(lon, lat)
    seeds.append((x, y))

# nudge seeds that landed in the sea onto the nearest mainland pixel
ys, xs = np.nonzero(mainland)
main_pts = np.stack([xs, ys], 1).astype(np.float32)
for i, s in enumerate(seeds):
    if s is None:
        continue
    sx, sy = s
    if mainland[int(np.clip(sy, 0, H - 1)), int(np.clip(sx, 0, W - 1))]:
        continue
    d = np.abs(main_pts[:, 0] - sx) + np.abs(main_pts[:, 1] - sy)
    best = int(np.argmin(d))
    seeds[i] = (float(main_pts[best, 0]), float(main_pts[best, 1]))
    print(f"[map]  nudged seed for {COUNTIES[i][0]} onto land")

valid = [(i, s) for i, s in enumerate(seeds) if s is not None]
seed_arr = np.array([s for _, s in valid], np.float32)

print(f"[map] {len(main_pts)} mainland pixels, {len(seed_arr)} county seeds")
owner = np.full(len(main_pts), -1, np.int32)
chunk = 20000
for start in range(0, len(main_pts), chunk):
    block = main_pts[start:start + chunk]
    d = ((block[:, None, :] - seed_arr[None, :, :]) ** 2).sum(-1)
    owner[start:start + chunk] = d.argmin(1)
owner = np.array([valid[i][0] for i in range(len(valid))], np.int32)[owner]

county_grid = np.full((H, W), -1, np.int32)
county_grid[ys, xs] = owner

# repair counties that won almost no territory
counts = np.bincount(owner, minlength=len(COUNTIES))
for i in range(len(COUNTIES)):
    if COUNTIES[i][0] in ISLAND_ONLY:
        continue
    if counts[i] < 40:
        print(f"[map]  county {COUNTIES[i][0]} won only {counts[i]} px - painting a seed disc")
        s = seeds[i]
        if s is None:
            continue
        sx, sy = int(s[0]), int(s[1])
        r = 7
        county_grid[max(0, sy - r):sy + r + 1, max(0, sx - r):sx + r + 1] = i
county_grid[~mainland] = -1

# ----------------------------------------------------------------------------
# split counties into provinces (geodesic, guaranteed contiguous)
# ----------------------------------------------------------------------------

print("[map] splitting counties into provinces")
prov_grid = np.zeros((H, W), np.int32)
state_provinces = []      # list of list of (prov_key, mask-independent)
prov_names = {}           # prov_key -> display name
prov_terrain = {}
prov_is_land = {}

next_key = 1
for i, c in enumerate(COUNTIES):
    name, town, lat, lon, pop, nprov = c[0], c[1], c[2], c[3], c[4], c[5]
    if name in ISLAND_ONLY:
        state_provinces.append([None] * 0)  # filled later
        continue
    mask = county_grid == i
    if mask.sum() == 0:
        state_provinces.append([])
        continue
    pts = np.stack(np.nonzero(mask)[::-1], 1).astype(np.float32)  # x,y
    seeds_local = farthest_seeds(pts, nprov)
    lab = label_geodesic(mask, seeds_local, bbox_of(mask))
    keys = []
    for k in range(len(seeds_local)):
        key = next_key
        next_key += 1
        keys.append(key)
        prov_names[key] = town if k == 0 else None
        prov_terrain[key] = c[7]
        prov_is_land[key] = True
    sub = lab >= 0
    prov_grid[sub] = np.array(keys, np.int32)[lab[sub]]
    # any county pixel not reached by BFS (disconnected coastal fragments)
    # is attached by iterative label propagation from its neighbours
    left = mask & (prov_grid == 0)
    guard = 0
    while left.any() and guard < 500:
        guard += 1
        nb = np.zeros((H, W), np.int32)
        for shift, axis in ((1, 1), (-1, 1), (1, 0), (-1, 0)):
            rolled = np.roll(prov_grid, shift, axis)
            take = (nb == 0) & (rolled != 0)
            nb[take] = rolled[take]
        fill = left & (nb != 0)
        prov_grid[fill] = nb[fill]
        left = mask & (prov_grid == 0)
    if left.any():
        for y, x in zip(*np.nonzero(left)):
            prov_grid[y, x] = keys[0]
    # name the extra provinces by direction from the county town
    tx, ty = to_px(lon, lat)
    for k in keys[1:]:
        yy, xx = np.nonzero(prov_grid == k)
        if len(xx) == 0:
            prov_names[k] = f"{town} Outskirts"
            continue
        dx, dy = xx.mean() - tx, yy.mean() - ty
        if abs(dx) > abs(dy):
            prov_names[k] = f"{'East' if dx > 0 else 'West'} of {town}"
        else:
            prov_names[k] = f"{'South' if dy > 0 else 'North'} of {town}"
    state_provinces.append(keys)
    if i % 20 == 0:
        print(f"[map]   {i + 1}/{len(COUNTIES)} counties")

# islands: one province each, added to their state
print("[map] placing islands")
island_by_state = {}
for isle_name, state_name, lon, lat, rlon, rlat in coast.ISLANDS:
    island_by_state.setdefault(state_name, []).append(isle_name)

for state_name, isles in island_by_state.items():
    si = NAME_TO_IDX[state_name]
    keys = state_provinces[si]
    for isle in isles:
        m = island_masks[isle]
        key = next_key
        next_key += 1
        prov_grid[m] = key
        prov_names[key] = isle
        prov_terrain[key] = "hills" if isle not in ("Anglesey", "Isle of Wight") else "plains"
        prov_is_land[key] = True
        keys.append(key)
    # island-only states need at least their declared province count
    if state_name in ISLAND_ONLY and len(keys) < COUNTIES[si][5]:
        # split the largest island into the shortfall
        m = island_masks[isles[0]]
        pts = np.stack(np.nonzero(m)[::-1], 1).astype(np.float32)
        extra = farthest_seeds(pts, COUNTIES[si][5])
        lab = label_geodesic(m, extra, bbox_of(m))
        for k in range(1, len(extra)):
            key = next_key
            next_key += 1
            sel = lab == k
            prov_grid[sel] = key
            prov_names[key] = f"{COUNTIES[si][1]} {k}"
            prov_terrain[key] = COUNTIES[si][7]
            prov_is_land[key] = True
            keys.append(key)

# ----------------------------------------------------------------------------
# sea provinces
# ----------------------------------------------------------------------------

print("[map] labelling sea zones")
sea_pixels = ~land
sy, sx = np.nonzero(sea_pixels)
sea_pts = np.stack([sx, sy], 1).astype(np.float32)
sea_seeds = np.array([to_px(lon, lat) for lon, lat, _, _ in coast.SEA_ZONES], np.float32)
area_owner = np.zeros(len(sea_pts), np.int32)
for start in range(0, len(sea_pts), chunk):
    block = sea_pts[start:start + chunk]
    d = ((block[:, None, :] - sea_seeds[None, :, :]) ** 2).sum(-1)
    area_owner[start:start + chunk] = d.argmin(1)

# One province per named sea area is not enough for the engine.  It prints
# "Province N has TOO LARGE BOX. Perhaps pixels are spread around the world in
# provinces.bmp" for any province whose bounding box is wider or taller than
# 256 px (EarthToHoI4's MAX_BOX_PX, measured against the base game, whose
# largest sea box is 173 x 280), and a Voronoi cell the size of the Atlantic is
# 850 x 925.  Each area is therefore cut into sub-cells on a grid, any cell that
# still has a long box or a stray island of pixels is split again, and every
# piece is broken into 4-connected parts - so each finished sea province is
# compact and contiguous.  Slivers under MIN_SEA_PX are then merged into the
# neighbour they share the longest border with, because the engine also
# complains about provinces with almost no pixels.  The 16 area names survive
# as the naval strategic regions and as the prefix of each sub-province's name.
MAX_SEA_BOX = 248          # engine warning threshold is 256
SEA_SUB_SPACING = 240      # grid spacing of the sub-cell seeds, in map pixels
MIN_SEA_PX = 5000          # smaller pieces are merged into a neighbour

area_grid = np.full((H, W), -1, np.int32)
area_grid[sy, sx] = area_owner


def bbox_of(mask):
    ys, xs = np.nonzero(mask)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def assign_to_seeds(mask, seeds):
    """Nearest-seed split of a boolean mask; returns one mask per seed."""
    ys, xs = np.nonzero(mask)
    pts = np.stack([xs, ys], 1).astype(np.float32)
    sd = np.asarray(seeds, np.float32)
    owner = np.zeros(len(pts), np.int32)
    for start in range(0, len(pts), chunk):
        block = pts[start:start + chunk]
        d = ((block[:, None, :] - sd[None, :, :]) ** 2).sum(-1)
        owner[start:start + chunk] = d.argmin(1)
    out = []
    for j in range(len(sd)):
        m = np.zeros_like(mask)
        sel = owner == j
        if sel.any():
            m[ys[sel], xs[sel]] = True
            out.append(m)
    return out


def split_seeds(mask):
    """Two seeds across the long side of a mask, so the next split halves it."""
    x0, y0, x1, y1 = bbox_of(mask)
    ys, xs = np.nonzero(mask)
    if x1 - x0 >= y1 - y0:
        a, b = x0 + (x1 - x0) // 4, x0 + 3 * (x1 - x0) // 4
        my = int(np.median(ys))
        pairs = [(a, my), (b, my)]
    else:
        a, b = y0 + (y1 - y0) // 4, y0 + 3 * (y1 - y0) // 4
        mx = int(np.median(xs))
        pairs = [(mx, a), (mx, b)]
    seeds = []
    for (px_, py_) in pairs:
        if not mask[py_, px_]:
            d = (xs - px_) ** 2 + (ys - py_) ** 2
            k = int(np.argmin(d))
            px_, py_ = int(xs[k]), int(ys[k])
        seeds.append((px_, py_))
    return seeds


def connected_pieces(mask):
    """Split a mask into its 4-connected components (each becomes one province)."""
    ys, xs = np.nonzero(mask)
    left = np.zeros_like(mask)
    left[ys, xs] = True
    pieces = []
    while left.any():
        ys, xs = np.nonzero(left)
        start = (int(xs[0]), int(ys[0]))
        seen = np.zeros_like(mask)
        seen[start[1], start[0]] = True
        stack = [start]
        comp = []
        while stack:
            x, y = stack.pop()
            comp.append((x, y))
            for nx_, ny_ in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= nx_ < W and 0 <= ny_ < H and left[ny_, nx_] and not seen[ny_, nx_]:
                    seen[ny_, nx_] = True
                    stack.append((nx_, ny_))
        piece = np.zeros_like(mask)
        cx = np.array([p[0] for p in comp]); cy = np.array([p[1] for p in comp])
        piece[cy, cx] = True
        left[cy, cx] = False
        pieces.append(piece)
    return pieces


def cut_into_cells(mask, seeds=None):
    """Sub-cells of mask whose bounding boxes fit MAX_SEA_BOX."""
    if seeds is None:
        x0, y0, x1, y1 = bbox_of(mask)
        seeds = [(gx, gy)
                 for gx in range(x0 + SEA_SUB_SPACING // 2, x1 + 1, SEA_SUB_SPACING)
                 for gy in range(y0 + SEA_SUB_SPACING // 2, y1 + 1, SEA_SUB_SPACING)
                 if mask[gy, gx]]
        if not seeds:
            ys, xs = np.nonzero(mask)
            seeds = [(int(xs.mean()), int(ys.mean()))]
    cells = []
    todo = [(mask, seeds)]
    rounds = 0
    while todo:
        rounds += 1
        m, s = todo.pop()
        if rounds > 4000:                      # safety valve: band-cut instead
            x0, y0, x1, y1 = bbox_of(m)
            nx = max(1, -(-(x1 - x0 + 1) // MAX_SEA_BOX))
            ny = max(1, -(-(y1 - y0 + 1) // MAX_SEA_BOX))
            for iy in range(ny):
                for ix in range(nx):
                    band = np.zeros_like(m)
                    ax = x0 + (x1 - x0 + 1) * ix // nx
                    bx = x0 + (x1 - x0 + 1) * (ix + 1) // nx
                    ay = y0 + (y1 - y0 + 1) * iy // ny
                    by = y0 + (y1 - y0 + 1) * (iy + 1) // ny
                    band[ay:by, ax:bx] = m[ay:by, ax:bx]
                    if band.any():
                        cells.append(band)
            continue
        for part in assign_to_seeds(m, s):
            x0, y0, x1, y1 = bbox_of(part)
            if x1 - x0 + 1 <= MAX_SEA_BOX and y1 - y0 + 1 <= MAX_SEA_BOX:
                cells.append(part)
            else:
                todo.append((part, split_seeds(part)))
    return cells


sea_prov_area = {}          # province id -> area key
for i, (lon, lat, akey, disp) in enumerate(coast.SEA_ZONES):
    mask = area_grid == i
    if not mask.any():
        continue
    pieces = []
    for cell in cut_into_cells(mask):
        pieces.extend(connected_pieces(cell))
    pieces.sort(key=lambda m: (bbox_of(m)[1], bbox_of(m)[0]))
    for part in pieces:
        pk = next_key
        next_key += 1
        ys, xs = np.nonzero(part)
        prov_grid[ys, xs] = pk
        prov_terrain[pk] = "ocean"
        prov_is_land[pk] = False
        sea_prov_area[pk] = akey


def border_contacts(pid):
    """How many touching pixels each neighbouring province shares with pid."""
    mask = prov_grid == pid
    counts = {}
    for cur, nb in ((mask[:, :-1], prov_grid[:, 1:]),
                    (mask[:, 1:], prov_grid[:, :-1]),
                    (mask[:-1, :], prov_grid[1:, :]),
                    (mask[1:, :], prov_grid[:-1, :])):
        ys, xs = np.nonzero(cur)
        if len(ys) == 0:
            continue
        vals, cnts = np.unique(nb[ys, xs], return_counts=True)
        for v, c in zip(vals, cnts):
            v = int(v)
            if v != pid:
                counts[v] = counts.get(v, 0) + int(c)
    return counts


sea_ids = sorted(sea_prov_area)
counts = {pid: int((prov_grid == pid).sum()) for pid in sea_ids}
boxes = {pid: bbox_of(prov_grid == pid) for pid in sea_ids}
merged = 0
for pass_no in range(4):
    again = False
    for pid in sorted(sea_prov_area):
        if pid not in sea_prov_area or counts[pid] >= MIN_SEA_PX:
            continue
        x0, y0, x1, y1 = boxes[pid]
        best = None
        for cand, contact in border_contacts(pid).items():
            if cand not in sea_prov_area:
                continue
            cx0, cy0, cx1, cy1 = boxes[cand]
            if max(x1, cx1) - min(x0, cx0) + 1 > MAX_SEA_BOX or \
                    max(y1, cy1) - min(y0, cy0) + 1 > MAX_SEA_BOX:
                continue
            if best is None or contact > best[1]:
                best = (cand, contact)
        if best is None:
            continue                             # try again in the next pass
        cand = best[0]
        prov_grid[prov_grid == pid] = cand
        counts[cand] += counts[pid]
        cx0, cy0, cx1, cy1 = boxes[cand]
        boxes[cand] = (min(x0, cx0), min(y0, cy0), max(x1, cx1), max(y1, cy1))
        del sea_prov_area[pid], counts[pid], boxes[pid]
        merged += 1
        again = True
    if not again:
        break

# A pocket of water smaller than the engine's minimum (8 px) that no sea zone can
# take without growing its box is swallowed by the land province around it.
micro = 0
for pid in sorted(sea_prov_area):
    if counts[pid] >= 64:
        continue
    contacts = border_contacts(pid)
    if not contacts:
        raise SystemExit(f"[map] sea province {pid} has {counts[pid]} pixels and "
                         f"no neighbour at all")
    cand = max(contacts, key=contacts.get)
    prov_grid[prov_grid == pid] = cand
    del sea_prov_area[pid], counts[pid], boxes[pid]
    micro += 1
print(f"[map] sea zones: {merged} slivers merged, {micro} water pockets absorbed")

# close the id gaps the merges left, so the province table stays 1..N
land_max = max(p for p in prov_names if prov_is_land[p])
remap = np.arange(int(prov_grid.max()) + 2, dtype=np.int32)
for n, pid in enumerate(sorted(sea_prov_area)):
    remap[pid] = land_max + 1 + n
prov_grid = remap[prov_grid]
sea_prov_area = {int(remap[p]): a for p, a in sea_prov_area.items()}
for pid in list(prov_names):
    if not prov_is_land[pid]:
        del prov_names[pid], prov_terrain[pid], prov_is_land[pid]
for pid, akey in sea_prov_area.items():
    prov_names[pid] = ""
    prov_terrain[pid] = "ocean"
    prov_is_land[pid] = False
next_key = land_max + len(sea_prov_area) + 1
boxes = {pid: bbox_of(prov_grid == pid) for pid in sea_prov_area}

# name them, area by area, in map order
sea_area_provs = {key: [] for (_, _, key, _) in coast.SEA_ZONES}
for i, (lon, lat, akey, disp) in enumerate(coast.SEA_ZONES):
    ids_here = sorted([p for p in sea_prov_area if sea_prov_area[p] == akey],
                      key=lambda p: (boxes[p][1], boxes[p][0]))
    if not ids_here:
        pk = next_key
        next_key += 1
        prov_terrain[pk] = "ocean"
        prov_is_land[pk] = False
        prov_names[pk] = disp
        sea_area_provs[akey] = [pk]
        continue
    for n, pk in enumerate(ids_here):
        prov_names[pk] = disp if n == 0 else f"{disp} {n + 1}"
        sea_area_provs[akey].append(pk)

# ----------------------------------------------------------------------------
# ambiguous province corners ("X crossings")
# ----------------------------------------------------------------------------
# Where four pixels meet like
#     A | B
#     --+--
#     C | D
# and all four are different provinces (or the two provinces alternate A/B, A/B
# like a chequerboard) there is no edge between any pair, so the engine cannot
# decide which provinces are adjacent and logs
#     Map invalid X crossing. Please fix pixels at coords: x,y
# once per corner.  Giving the corner pixel to the province above it turns the
# block into an ordinary vertical edge contact.  The build refuses to finish if
# the pass cannot clear every corner or if it tears a province apart.

print("[map] removing ambiguous province corners")


def ambiguous_corners(grid):
    a = grid[:-1, :-1]
    b = grid[:-1, 1:]
    c = grid[1:, :-1]
    d = grid[1:, 1:]
    all_diff = (a != b) & (a != c) & (a != d) & (b != c) & (b != d) & (c != d)
    chequer = (a == d) & (b == c) & (a != b)
    return np.argwhere(all_diff | chequer)


def corner_is_ambiguous(grid, y, x):
    a = grid[y, x]
    b = grid[y, x + 1]
    c = grid[y + 1, x]
    d = grid[y + 1, x + 1]
    all_diff = a != b and a != c and a != d and b != c and b != d and c != d
    chequer = a == d and b == c and a != b
    return all_diff or chequer


def is_connected(mask):
    """Is this province's pixel set one 4-connected piece?"""
    ys, xs = np.nonzero(mask)
    if len(ys) == 0:
        return False
    seen = np.zeros_like(mask)
    h, w = mask.shape
    stack = [(int(xs[0]), int(ys[0]))]
    seen[stack[0][1], stack[0][0]] = True
    n = 0
    while stack:
        x, y = stack.pop()
        n += 1
        for nx_, ny_ in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx_ < w and 0 <= ny_ < h and mask[ny_, nx_] and not seen[ny_, nx_]:
                seen[ny_, nx_] = True
                stack.append((nx_, ny_))
    return n == len(ys)


# Each candidate reassignment moves one pixel of the 2x2 block onto one of the
# other three provinces: ((target dy, dx), (source dy, dx)).
CANDIDATES = (((1, 1), (0, 1)),    # bottom-right takes the province above it
              ((1, 0), (0, 0)),    # bottom-left takes the province above it
              ((0, 1), (0, 0)),    # top-right takes the top-left province
              ((1, 1), (1, 0)))    # bottom-right takes the bottom-left province

def clean_corners():
    """Resolve every ambiguous corner; refuses to return if any survive."""
    before = len(ambiguous_corners(prov_grid))
    touched = set()
    for _ in range(256):
        spots = ambiguous_corners(prov_grid)
        if len(spots) == 0:
            break
        for y, x in spots:
            y, x = int(y), int(x)
            if not corner_is_ambiguous(prov_grid, y, x):
                continue                  # an earlier fix already resolved it
            for (dy, dx), (sy_, sx_) in CANDIDATES:
                donor = int(prov_grid[y + sy_, x + sx_])
                loser = int(prov_grid[y + dy, x + dx])
                if donor == loser:
                    continue
                prov_grid[y + dy, x + dx] = donor
                if corner_is_ambiguous(prov_grid, y, x):
                    prov_grid[y + dy, x + dx] = loser
                    continue
                if is_connected(prov_grid == loser) and is_connected(prov_grid == donor):
                    touched.update((loser, donor))
                    break
                prov_grid[y + dy, x + dx] = loser
            else:
                raise SystemExit(f"[map] could not resolve the corner at {x},{y} "
                                 f"without splitting a province")
    left = len(ambiguous_corners(prov_grid))
    if left:
        raise SystemExit(f"[map] {left} ambiguous corners could not be removed")
    return before, touched


before, touched = clean_corners()
print(f"[map] ambiguous corners: {before} fixed, 0 left "
      f"({len(touched)} provinces re-checked for contiguity)")

# ----------------------------------------------------------------------------
# disconnected land fragments
# ----------------------------------------------------------------------------
# The county splitter can leave a province with a stray pixel or a small
# offshore piece that does not touch its main body - one such province is
# already in the 0.5.9 map.  A province has to be one contiguous blob, so every
# fragment but the largest is handed to the neighbour it shares the most border
# with.

print("[map] repairing disconnected province fragments")
repaired = 0
for pid in sorted(p for p in prov_names if prov_is_land[p]):
    pieces = connected_pieces(prov_grid == pid)
    if len(pieces) <= 1:
        continue
    pieces.sort(key=lambda m: -int(m.sum()))
    for piece in pieces[1:]:
        contacts = {}
        for cur, nb in ((piece[:, :-1], prov_grid[:, 1:]),
                        (piece[:, 1:], prov_grid[:, :-1]),
                        (piece[:-1, :], prov_grid[1:, :]),
                        (piece[1:, :], prov_grid[:-1, :])):
            ys, xs = np.nonzero(cur)
            if len(ys) == 0:
                continue
            vals, cnts = np.unique(nb[ys, xs], return_counts=True)
            for v, c in zip(vals, cnts):
                v = int(v)
                if v != pid:
                    contacts[v] = contacts.get(v, 0) + int(c)
        if not contacts:
            raise SystemExit(f"[map] province {pid} has a fragment with no neighbour")
        target = max(contacts, key=contacts.get)
        ys, xs = np.nonzero(piece)
        prov_grid[ys, xs] = target
        repaired += 1
print(f"[map] disconnected fragments: {repaired} reassigned to neighbours")

before, touched = clean_corners()
if before:
    print(f"[map] ambiguous corners: {before} fixed after the fragment repair")

# ----------------------------------------------------------------------------
# adjacency / coastal flags
# ----------------------------------------------------------------------------

land_ids = np.array([k for k in prov_names if prov_is_land[k]], np.int32)
coastal = set()
b = prov_grid
pairs = [(np.roll(b, 1, 1), b), (np.roll(b, -1, 1), b), (np.roll(b, 1, 0), b), (np.roll(b, -1, 0), b)]
sea_mask_arr = np.isin(b, np.array([k for k in prov_names if not prov_is_land[k]], np.int32))
for a, _ in pairs:
    touch = (a != b) & sea_mask_arr & ~np.isin(a, np.array(sorted(coastal), np.int32) if coastal else np.array([0]))
    ids = np.unique(a[touch])
    coastal.update(int(v) for v in ids if v != 0)
coastal.discard(0)

# ----------------------------------------------------------------------------
# province table
# ----------------------------------------------------------------------------

print("[map] writing definition.csv")
prov_rows = []
for key in sorted(prov_names):
    r, g, bl = key & 0xFF, (key >> 8) & 0xFF, (key >> 16) & 0xFF
    typ = "land" if prov_is_land[key] else "sea"
    cont = "1" if prov_is_land[key] else "0"
    prov_rows.append((key, r, g, bl, typ, "true" if key in coastal else "false",
                      prov_terrain[key], cont))

os.makedirs(os.path.join(ROOT, "map"), exist_ok=True)
with open(os.path.join(ROOT, "map", "definition.csv"), "w", newline="\n") as f:
    f.write("province;red;green;blue;type;coastal;terrain;continent\n")
    for row in prov_rows:
        f.write(";".join(str(v) for v in row) + "\n")

# provinces.bmp  (id = R + G*256 + B*65536)
print("[map] writing provinces.bmp")
rgb = np.zeros((H, W, 3), np.uint8)
rgb[..., 0] = (prov_grid & 0xFF).astype(np.uint8)
rgb[..., 1] = ((prov_grid >> 8) & 0xFF).astype(np.uint8)
rgb[..., 2] = ((prov_grid >> 16) & 0xFF).astype(np.uint8)
Image.fromarray(rgb, "RGB").save(os.path.join(ROOT, "map", "provinces.bmp"))

# heightmap: sea 60, land 100 + relief bumps
print("[map] writing heightmap.bmp")
height = np.full((H, W), 60, np.uint8)
height[land] = 104
MOUNTAINS = [
    (-3.10, 53.07, 0.35, 0.22, 90),   # Snowdonia
    (-4.90, 56.80, 0.45, 0.35, 95),   # Highlands
    (-3.20, 54.50, 0.25, 0.20, 80),   # Lake District
    (-2.10, 54.40, 0.55, 0.45, 70),   # Pennines
    (-6.30, 52.90, 0.35, 0.25, 60),   # Wicklow
    (-8.50, 54.10, 0.30, 0.30, 45),   # Nephin
]
yy, xx = np.ogrid[0:H, 0:W]
rng = np.random.default_rng(1642)
for lon, lat, rlon, rlat, amp in MOUNTAINS:
    cx, cy = to_px(lon, lat)
    rx, ry = math.radians(rlon) * SCALE, math.radians(rlat) * SCALE
    g = np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2))
    bump = (g * amp).astype(np.int16)
    height[land] = np.clip(height[land].astype(np.int16) + bump[land], 0, 255).astype(np.uint8)
noise = rng.integers(-6, 7, size=(H, W), dtype=np.int16)
height[land] = np.clip(height[land].astype(np.int16) + noise[land], 0, 255).astype(np.uint8)
Image.fromarray(height, "L").save(os.path.join(ROOT, "map", "heightmap.bmp"))

# terrain.bmp  (index 0 = ocean, 1 = plains, 2 = hills, 3 = mountains, 4 = forest, 5 = marsh)
TERRAIN_IDS = {"ocean": 0, "plains": 1, "hills": 2, "mountains": 3, "forest": 4, "marsh": 5}
TERRAIN_RGB = {0: (40, 80, 140), 1: (199, 191, 143), 2: (163, 145, 110),
               3: (120, 105, 90), 4: (90, 125, 70), 5: (120, 150, 120)}
print("[map] writing terrain.bmp")
tid = np.zeros((H, W), np.uint8)
for key in prov_names:
    tid[prov_grid == key] = TERRAIN_IDS[prov_terrain[key]]
terr_img = Image.fromarray(tid, "P")
pal = []
for i in range(256):
    pal.extend(TERRAIN_RGB.get(i, (0, 0, 0)))
terr_img.putpalette(pal)
terr_img.save(os.path.join(ROOT, "map", "terrain.bmp"))

# trees.bmp and rivers.bmp: all zero, but they must still be *valid* 8-bit BMPs.
# Pillow writes no palette at all for a "P" image that has never been given one,
# and the engine says so on load: 'MAP_ERROR: Palette in rivers.bmp is probably
# not correct'.  A 256-entry table is mandatory.
#
# The other half of that message is the DIB header.  The engine *expects*
# biClrUsed = 0 for these two files: a 256-entry colourmap has to be physically
# present, but the header must claim no colours so that the loader skips it,
# which is exactly how the base game's own rivers.bmp and trees.bmp are written.
# Saying "256 colours" - what Pillow does, and what 0.5.7 wrongly enforced - is
# what the engine calls "probably not correct".  terrain.bmp is the opposite
# case: vanilla declares 255 entries there and never complains, so it is left
# alone.
print("[map] writing trees.bmp and rivers.bmp")
TREE_PALETTE = {3: (24, 48, 20), 4: (32, 60, 26), 7: (40, 72, 32), 10: (48, 84, 38)}


def clear_colour_count(fp):
    """Set biClrUsed and biClrImportant to 0, keeping the 256-entry colourmap."""
    with open(fp, "rb") as fh:
        raw = bytearray(fh.read())
    if raw[:2] != b"BM":
        raise SystemExit(f"{fp} is not a BMP")
    raw[46:54] = b"\0" * 8
    with open(fp, "wb") as fh:
        fh.write(raw)


def write_indexed(name, palette_of, header_colours=0, size=None):
    hh, ww = size or (H, W)
    img = Image.fromarray(np.zeros((hh, ww), np.uint8), "P")
    pal = []
    for i in range(256):
        pal.extend(palette_of(i))
    img.putpalette(pal)
    fp = os.path.join(ROOT, "map", name)
    img.save(fp)
    if header_colours == 0:
        clear_colour_count(fp)


# rivers: index 0 is land; 1..255 are river pixels, shaded from dark to light blue
write_indexed("rivers.bmp",
              lambda i: (0, 0, 0) if i == 0 else (40 + i // 3, 90 + i // 4, 160 + i // 3))
# trees: only the palette indices listed in default.map count as trees
# trees.bmp is 75/256 of provinces.bmp in each direction (vanilla: 5632x2048 ->
# 1650x600), so a 2048-square map takes a 600-square tree map.
write_indexed("trees.bmp", lambda i: TREE_PALETTE.get(i, (0, 0, 0)),
              size=(H * 75 // 256, W * 75 // 256))

# world_normal.bmp: flat normal
normal = np.zeros((H, W, 3), np.uint8)
normal[..., 0] = 128
normal[..., 1] = 128
normal[..., 2] = 255
Image.fromarray(normal, "RGB").save(os.path.join(ROOT, "map", "world_normal.bmp"))

# ----------------------------------------------------------------------------
# states
# ----------------------------------------------------------------------------

print("[map] building states")
PORT_LEVEL = {
    "London": 5, "Chatham": 6, "Portsmouth": 5, "Plymouth": 4, "Dover": 3,
    "Hull": 3, "Bristol": 4, "Liverpool": 2, "Yarmouth": 2, "Ipswich": 2,
    "Newcastle": 2, "Chester": 2, "Cardiff": 1, "Swansea": 1, "Pembroke": 2,
    "Edinburgh": 3, "Leith": 2, "Dundee": 2, "Aberdeen": 2, "Inverness": 1,
    "Kirkwall": 1, "Lerwick": 1, "Dublin": 3, "Waterford": 2, "Cork": 2,
    "Limerick": 2, "Galway": 2, "Belfast": 1, "Carrickfergus": 2, "Derry": 2,
    "Wexford": 1, "Douglas": 1, "Beaumaris": 1, "Southampton": 2, "Boston": 1,
}
FORT_LEVEL = {
    "Middlesex": 3, "Oxfordshire": 3, "Gloucestershire": 4, "Kent": 3,
    "Hampshire": 3, "North Riding of Yorkshire": 3, "Cheshire": 3,
    "Northumberland": 3, "Devon": 3, "Pembrokeshire": 2, "Denbighshire": 2,
    "Edinburghshire": 4, "Stirlingshire": 4, "Dumbartonshire": 2,
    "Lanarkshire": 2, "County Dublin": 4, "County Kilkenny": 3,
    "County Londonderry": 3, "County Antrim": 3, "County Cork": 3,
    "County Waterford": 3, "County Limerick": 2, "County Wexford": 2,
    "County Meath": 2, "Isle of Man": 2, "Anglesey": 1, "Orkney": 1,
    "Shetland": 1, "Nottinghamshire": 3, "Warwickshire": 2, "Wiltshire": 2,
    "Cornwall": 2, "Somerset": 2, "Lancashire": 2, "Lincolnshire": 2,
}
ARMS_FACTORY = {"Middlesex": 4, "Staffordshire": 2, "Warwickshire": 1,
                "Gloucestershire": 1, "Edinburghshire": 1, "County Dublin": 1}
DOCKYARDS = {"Middlesex": 3, "Kent": 2, "Hampshire": 2, "Devon": 1,
             "Edinburghshire": 1, "County Dublin": 1}

# province lookup helpers -----------------------------------------------------

prov_centroid = {}
for key in prov_names:
    ys_, xs_ = np.nonzero(prov_grid == key)
    prov_centroid[key] = (float(xs_.mean()), float(ys_.mean()))

vp_lookup = {}
for c in COUNTIES:
    name, town, lat, lon = c[0], c[1], c[2], c[3]
    for entry in c[9]:
        if len(entry) == 2:
            tname, tlat, tlon = entry[0], lat, lon
        else:
            tname, tlat, tlon = entry[0], entry[1], entry[2]
        vp_lookup.setdefault(tname, (tlat, tlon))

prov_at_ll_cache = {}


def prov_at(lat, lon):
    x, y = to_px(lon, lat)
    xi, yi = int(round(x)), int(round(y))
    for r in range(0, 26):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                xx, yy = xi + dx, yi + dy
                if 0 <= xx < W and 0 <= yy < H:
                    k = int(prov_grid[yy, xx])
                    if k and prov_is_land.get(k):
                        return k
        if r > 2:
            break
    return None


# ----------------------------------------------------------------------------
# write state files
# ----------------------------------------------------------------------------

state_ids = {}
files = {
    "england": open(os.path.join(ROOT, "history", "states", "01_england_states.txt"), "w"),
    "wales": open(os.path.join(ROOT, "history", "states", "02_wales_states.txt"), "w"),
    "scotland": open(os.path.join(ROOT, "history", "states", "03_scotland_states.txt"), "w"),
    "ireland": open(os.path.join(ROOT, "history", "states", "04_ireland_states.txt"), "w"),
}

IRELAND_NAMES = {c[0] for c in counties.IRELAND}

CLAIM = {"ENG": "ROY", "ROY": "ENG", "SCO": "SCT", "SCT": "SCO",
         "IRE": "", "IRL": "", "ULS": ""}

summary = {"states": [], "counties": len(COUNTIES)}


def cat_for(pop):
    if pop >= 280:
        return "metropolis"
    if pop >= 150:
        return "city"
    if pop >= 90:
        return "large_town"
    if pop >= 45:
        return "town"
    if pop >= 20:
        return "rural"
    return "pastoral"


for sid, c in enumerate(COUNTIES, start=1):
    name, town, lat, lon, pop, nprov, infra, terr, res, vps, owner = (
        c[0], c[1], c[2], c[3], c[4], c[5], c[6], c[7], c[8], c[9], c[10])
    keys = [k for k in state_provinces[NAME_TO_IDX[name]] if k in prov_names]
    if not keys:
        print(f"[map] !! state {name} has no provinces")
        continue
    state_ids[name] = sid
    region = counties.STATE_REGION.get(name, "England: Midlands")
    if name in [x[0] for x in counties.ENGLAND]:
        fh = files["england"]
    elif name in [x[0] for x in counties.WALES]:
        fh = files["wales"]
    elif name in [x[0] for x in counties.SCOTLAND]:
        fh = files["scotland"]
    else:
        fh = files["ireland"]

    manpower = int(pop * 180)  # ~18% military-age men, in raw men
    lines = []
    lines.append("state = {")
    lines.append(f"\tid = {sid}")
    state_key = name.upper().replace(" ", "_").replace("-", "_").replace("'", "")
    lines.append(f'\tname = "STATE_{state_key}"')
    lines.append(f"\tmanpower = {manpower}")
    lines.append(f"\tstate_category = {cat_for(pop)}")
    if res:
        lines.append("\tresources = {")
        for k, v in res.items():
            lines.append(f"\t\t{k} = {v}")
        lines.append("\t}")
    lines.append("\thistory = {")
    # 1640: the king rules
    if owner in ("ENG", "ROY"):
        owner_1640 = "ROY" if owner == "ROY" else "ENG"
    elif owner in ("SCO", "SCT"):
        owner_1640 = "SCO"
    else:
        owner_1640 = "IRL"
    lines.append("\t\t1640.11.1 = {")
    lines.append(f"\t\t\towner = {owner_1640}")
    lines.append(f"\t\t\tadd_core_of = {owner_1640}")
    lines.append("\t\t}")
    # war dates: Ireland changes hands with the rebellion (Oct 1641),
    # England and Wales with the raising of the standard (Aug 1642)
    if name in IRELAND_NAMES:
        war_date = "1641.10.23" if owner in ("IRE", "ULS") else "1642.8.22"
        if owner == "ULS":
            lines.append("\t\t1641.10.23 = {")
            lines.append("\t\t\towner = IRE")
            lines.append("\t\t\tadd_core_of = IRE")
            lines.append("\t\t}")
    else:
        war_date = "1642.8.22"
    lines.append(f"\t\t{war_date} = {{")
    lines.append(f"\t\t\towner = {owner}")
    lines.append(f"\t\t\tadd_core_of = {owner}")
    rival = CLAIM.get(owner, "")
    if rival:
        lines.append(f"\t\t\tadd_core_of = {rival}")
    # victory points are a *history-level* key (their own scope), never inside a
    # dated block: writing them inside 1642.8.22 = { } makes the engine parse a
    # "set victory points" command and log "takes 2 parameters".
    vp_pairs = {}
    for entry in vps:
        if len(entry) == 2:
            tname, tval = entry[0], entry[1]
            tl, tn = lat, lon
        else:
            tname, tl, tn, tval = entry[0], entry[1], entry[2], entry[3]
        pk = prov_at(tl, tn)
        if pk and pk in keys:
            vp_pairs[pk] = max(vp_pairs.get(pk, 0), int(tval))
    bld = [f"\t\t\t\tinfrastructure = {infra}"]
    if name in ARMS_FACTORY:
        bld.append(f"\t\t\t\tarms_factory = {ARMS_FACTORY[name]}")
    if name in DOCKYARDS:
        bld.append(f"\t\t\t\tdockyard = {DOCKYARDS[name]}")
    # naval bases on port provinces, land forts on the county town
    per_prov = []
    if name in FORT_LEVEL:
        town_prov = prov_at(lat, lon)
        if town_prov:
            per_prov.append((town_prov, FORT_LEVEL[name], "bunker"))

    for pname, lvl in PORT_LEVEL.items():
        if pname in vp_lookup:
            tl, tn = vp_lookup[pname]
            pk = prov_at(tl, tn)
            if pk and pk in keys:
                if pk not in coastal:
                    # a port town whose centre falls in an inland province still
                    # needs its naval base: use a coastal province of the same county
                    alt = [p for p in keys if p in coastal]
                    if not alt:
                        continue
                    pk = alt[0]
                per_prov.append((pk, lvl, "naval_base"))
    if per_prov:
        bld.append("")
        grouped = {}
        for pk, lvl, kind in per_prov:
            slot = grouped.setdefault(pk, {})
            slot[kind] = max(slot.get(kind, 0), lvl)
        for pk, entries in grouped.items():
            inner = " ".join(f"{kind} = {lvl}" for kind, lvl in sorted(entries.items()))
            bld.append(f"\t\t\t\t{pk} = {{ {inner} }}")
    lines.append("\t\t\tbuildings = {")
    for b in bld:
        lines.append(b if b == "" else b)
    lines.append("\t\t\t}")
    lines.append("\t\t}")
    # 1.20 treats victory_points as a history command taking exactly two
    # parameters (province, value): one command per victory point, not a block
    # of pairs.  A block with two pairs is rejected with 'set victory points
    # takes 2 parameters: victory_points' at the second pair.
    for pk in sorted(vp_pairs):
        lines.append(f"\t\tvictory_points = {{ {pk} {vp_pairs[pk]} }}")
    lines.append("\t}")
    lines.append(f"\tprovinces = {{ {' '.join(str(k) for k in keys)} }}")
    lines.append("\tlocal_supplies = 0.0")
    lines.append("}")
    lines.append("")
    fh.write("\n".join(lines) + "\n")

    summary["states"].append({
        "id": sid, "name": name, "owner": owner, "pop": pop,
        "manpower": manpower, "provinces": keys, "region": region,
        "town": town, "infra": infra,
    })

for fh in files.values():
    fh.close()

with open(os.path.join(ROOT, "tools", "build", "state_summary.json"), "w") as f:
    json.dump(summary, f, indent=1)

# ----------------------------------------------------------------------------
# strategic regions + supply areas
# ----------------------------------------------------------------------------

print("[map] writing strategic regions, supply areas, continents")
region_names = []
sea_state_keys = [k for k in prov_names if not prov_is_land[k]]
LAND_REGIONS = [
    "England: South East", "England: South West", "England: East Anglia",
    "England: Midlands", "England: North", "Wales",
    "Scotland: Lowlands", "Scotland: Highlands",
    "Ireland: Leinster", "Ireland: Munster", "Ireland: Connacht", "Ireland: Ulster",
]
NAVAL_REGIONS = [
    ("The Narrow Seas", ["THAMES_ESTUARY", "STRAIT_OF_DOVER", "NORTH_SEA", "DOGGER_BANK"]),
    ("Western Approaches", ["ENGLISH_CHANNEL", "WESTERN_APPROACHES", "CELTIC_SEA", "BRISTOL_CHANNEL"]),
    ("Irish Sea", ["IRISH_SEA", "ST_GEORGES_CHANNEL"]),
    ("The Minch and the North", ["MINCH", "MORAY_FIRTH", "ORKNEY_WATERS", "SHETLAND_WATERS", "NORTH_ATLANTIC", "ATLANTIC"]),
]
reg_lines = []
reg_id = 1
reg_records = []
for rname in LAND_REGIONS:
    provs = []
    for st in summary["states"]:
        if st["region"] == rname:
            provs.extend(st["provinces"])
    if not provs:
        continue
    reg_lines.append("strategic_region = {")
    reg_lines.append(f"\tid = {reg_id}")
    reg_lines.append(f'\tname = "STRATEGICREGION_{reg_id}"')
    reg_lines.append(f"\tprovinces = {{ {' '.join(str(p) for p in sorted(provs))} }}")
    reg_lines.append("}")
    reg_lines.append("")
    reg_records.append((reg_id, rname, provs, False))
    reg_id += 1
for rname, zones in NAVAL_REGIONS:
    provs = [k for z in zones for k in sea_area_provs[z]]
    reg_lines.append("strategic_region = {")
    reg_lines.append(f"\tid = {reg_id}")
    reg_lines.append(f'\tname = "STRATEGICREGION_{reg_id}"')
    reg_lines.append(f"\tprovinces = {{ {' '.join(str(p) for p in provs)} }}")
    reg_lines.append("\tnaval_terrain = ocean")
    reg_lines.append("}")
    reg_lines.append("")
    reg_records.append((reg_id, rname, provs, True))
    reg_id += 1

# 1.20 reads one file per region from map/strategicregions/; the old single
# strategicregions.txt is ignored by the engine.
_reg_dir = os.path.join(ROOT, "map", "strategicregions")
os.makedirs(_reg_dir, exist_ok=True)
for _f in os.listdir(_reg_dir):
    if _f.endswith(".txt"):
        os.remove(os.path.join(_reg_dir, _f))
_rid = 0
for _line in reg_lines:
    if _line.startswith("strategic_region"):
        _rid += 1
        _buf = []
    _buf.append(_line)
    if _line == "}":
        with open(os.path.join(_reg_dir, f"{_rid}-STRATEGICREGION_{_rid}.txt"), "w") as f:
            f.write("\n".join(_buf) + "\n")
        _buf = []

sup_lines = []
for i, (rid, rname, provs, naval) in enumerate([r for r in reg_records if not r[3]], start=1):
    states_here = [st["id"] for st in summary["states"] if st["region"] == rname]
    sup_lines.append("supply_area = {")
    sup_lines.append(f"\tid = {i}")
    sup_lines.append(f'\tname = "SUPPLYAREA_{i}"')
    sup_lines.append("\tvalue = 10.0")
    sup_lines.append(f"\tstates = {{ {' '.join(str(s) for s in states_here)} }}")
    sup_lines.append("}")
    sup_lines.append("")
with open(os.path.join(ROOT, "map", "supplyareas.txt"), "w") as f:
    f.write("\n".join(sup_lines))

# 1.20: continent.txt is the *list* of continents; each province names its
# continent by 1-based index in the eighth column of definition.csv.
with open(os.path.join(ROOT, "map", "continent.txt"), "w") as f:
    f.write("continents = {\n\teurope\n}\n")

with open(os.path.join(ROOT, "map", "terrain.txt"), "w") as f:
    f.write("terrain = {\n\tcategories = {\n")
    for tname, tidx in sorted(TERRAIN_IDS.items()):
        r, g, b = TERRAIN_RGB[tidx]
        f.write(f"\t\t{tname} = {{\n\t\t\tcolor = {{ {r} {g} {b} }}\n\t\t}}\n")
    f.write("\t}\n}\n")

# 1.20 removed max_provinces from default.map - the province count comes from
# definition.csv - and the engine aborts the whole file on the first unknown key,
# which leaves it with no province table at all.  Keep the key order the 1.20
# vanilla file uses; files we do not ship (adjacency_rules, ambient_object,
# seasons) are read from the base game, which is how a partial map folder works.
with open(os.path.join(ROOT, "map", "default.map"), "w") as f:
    f.write('definitions = "definition.csv"\n')
    f.write('provinces = "provinces.bmp"\n')
    f.write('positions = "positions.txt"\n')
    f.write('terrain = "terrain.bmp"\n')
    f.write('rivers = "rivers.bmp"\n')
    f.write('heightmap = "heightmap.bmp"\n')
    f.write('tree_definition = "trees.bmp"\n')
    f.write('continent = "continent.txt"\n')
    f.write('adjacency_rules = "adjacency_rules.txt"\n')
    f.write('adjacencies = "adjacencies.csv"\n')
    f.write('ambient_object = "ambient_object.txt"\n')
    f.write('seasons = "seasons.txt"\n')
    f.write("\n")
    f.write("# Palette indices in trees.bmp that count as trees\n")
    f.write("tree = { 3 4 7 10 }\n")

# ----------------------------------------------------------------------------
# positions
# ----------------------------------------------------------------------------

print("[map] writing positions.txt")
pos_lines = []
for key in sorted(prov_names):
    cx, cy = prov_centroid[key]
    pos_lines.append(f"{key}={{")
    pos_lines.append(f"\tposition={{ {cx:.1f} 0.0 {cy:.1f} }}")
    pos_lines.append("\trotation={ 0.0 0.0 0.0 }")
    pos_lines.append("\tbuildings={ { 0.0 0.0 0.0 0.0 0.0 0.0 } }")
    pos_lines.append("}")
with open(os.path.join(ROOT, "map", "positions.txt"), "w") as f:
    f.write("\n".join(pos_lines) + "\n")

# ----------------------------------------------------------------------------
# straits
# ----------------------------------------------------------------------------

print("[map] writing adjacencies.csv")
adj = ["From;To;Type;Through;start_x;start_y;stop_x;stop_y;adjacency_rule_name;Comment"]
for lon_a, lat_a, lon_b, lat_b, label in coast.STRAITS:
    a = prov_at(lat_a, lon_a)
    b = prov_at(lat_b, lon_b)
    if a and b and a != b:
        adj.append(f"{a};{b};sea;-1;-1;-1;-1;-1;;{label}")
with open(os.path.join(ROOT, "map", "adjacencies.csv"), "w") as f:
    f.write("\n".join(adj) + "\n")

# ----------------------------------------------------------------------------
# localisation
# ----------------------------------------------------------------------------

print("[map] writing localisation")
loc = ['l_english:']
for st in summary["states"]:
    key = st["name"].upper().replace(" ", "_").replace("-", "_").replace("'", "")
    loc.append(f' STATE_{key}:0 "{st["name"]}"')
for key, disp in sorted(prov_names.items()):
    loc.append(f' PROV{key}:0 "{disp}"')
for rid, rname, provs, naval in reg_records:
    loc.append(f' STRATEGICREGION_{rid}:0 "{rname}"')
for i, (rid, rname, provs, naval) in enumerate([r for r in reg_records if not r[3]], start=1):
    loc.append(f' SUPPLYAREA_{i}:0 "{rname} Supply Area"')
with open(os.path.join(ROOT, "localisation", "english", "kernow_map_l_english.yml"),
          "w", encoding="utf-8-sig") as f:
    f.write("\n".join(loc) + "\n")

# ----------------------------------------------------------------------------
# report
# ----------------------------------------------------------------------------

land_count = sum(1 for k in prov_names if prov_is_land[k])
sea_count = sum(1 for k in prov_names if not prov_is_land[k])
print(f"[map] done: {len(summary['states'])} states, {land_count} land provinces, "
      f"{sea_count} sea zones, {len(prov_names)} provinces total")
print(f"[map] land pixels: {land.sum()} ({100.0 * land.sum() / (W * H):.1f}% of map)")
