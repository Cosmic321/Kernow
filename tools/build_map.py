#!/usr/bin/env python3
"""
ECW 1642 -- stage 1 map builder.

Produces, from tools/cache/coastline.json + tools/ecw_counties.py:

    map/provinces.bmp          24-bit RGB, one colour per province
    map/definition.csv         id;r;g;b;type;coastal;terrain;continent  (CRLF)
    map/terrain.bmp            8-bit indexed graphical terrain
    map/heightmap.bmp          8-bit greyscale
    map/world_normal.bmp       24-bit RGB normal map
    map/rivers.bmp             8-bit indexed (no rivers drawn yet: index 12 = comment)
    map/trees.bmp              8-bit indexed (no tree models yet)
    map/continent.txt
    map/default.map
    tools/cache/world.json     province table consumed by build_world.py

Method (documented in docs/STAGE1_MAP.md):
  * Natural Earth 1:10m coastline is rasterised onto a 2048x2048 equirectangular
    canvas (both dimensions a multiple of 256, as the engine requires).
  * Every named province carries one map site, placed on its own gazetteer town
    coordinate (tools/ecw_towns.py) snapped onto the nearest land pixel.  A town
    therefore always falls inside the province that bears its name.
  * Province cells are an additive weighted Voronoi diagram of those sites.  The
    weight is solved per county, not per province, so the towns of a county
    together claim pixels in proportion to the county's real area (Yorkshire is
    large, Rutland is small) while the individual provinces stay town-sized.
  * Specks below 90 px are folded into the nearest sibling province, carrying the
    more important name with them; sea zones are a relaxed (Lloyd) hexagon grid
    named after the nearest of 190 named British waters.
  * Repair passes remove diagonal "X crossings", re-absorb specks, merge sliver sea
    zones and split any province whose bounding box exceeds 1/8 of the map -- all
    of which the engine reports as MAP_ERROR.
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ecw_counties as data  # noqa: E402
from ecw_towns import TOWNS  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "tools", "cache")

W = H = 2048                     # must stay a multiple of 256 on both axes
LON_C, LAT_C = -4.30, 55.40      # projection centre (canvas centre)
COS_LAT = math.cos(math.radians(54.5))
PX_PER_DEG_LAT = 160.0
PX_PER_DEG_LON = PX_PER_DEG_LAT * COS_LAT
MIN_CLUSTER_PX = 60              # k-means clusters below this are merged away
SEA_CELL = 200                   # nominal sea-zone spacing (engine cap: 256 px boxes)
MAX_BOX = 250                    # engine limit is map/8 = 256

TERRAIN_INDEX = {"plains": 5, "hills": 2, "forest": 1, "marsh": 9,
                 "mountain": 6, "ocean": 15}
TERRAIN_HEIGHT = {"plains": 0, "hills": 26, "forest": 7, "marsh": -2,
                  "mountain": 58, "ocean": 0}
TERRAIN_PALETTE = {
    0: (86, 124, 27), 1: (0, 86, 6), 2: (112, 74, 31), 3: (206, 169, 99),
    4: (6, 200, 11), 5: (255, 0, 24), 6: (134, 84, 30), 7: (252, 255, 0),
    8: (73, 59, 15), 9: (75, 147, 174), 10: (174, 0, 255), 11: (92, 83, 76),
    12: (255, 0, 240), 13: (240, 255, 0), 14: (55, 90, 220), 15: (8, 31, 130),
    16: (255, 255, 255), 17: (132, 255, 0),
}

# Waters that should always appear on the map, even though several other named
# areas compete for the same sea zone.
NO_TAG = {"Western Ocean"}
OPEN_WATER_R = 1.45               # degrees from a named water before a zone is open sea

MUST_USE = ("Solent", "Bristol Channel", "Cardigan Bay", "Lyme Bay", "Plymouth Sound",
            "Moray Firth", "Firth of Clyde", "The Wash", "Irish Sea", "English Channel",
            "St George's Channel", "North Channel", "Pentland Firth", "Dogger Bank",
            "Thames Estuary")

SEA_NAMES = [
    # the great waters (large zones take these names)
    ("North Sea", 2.4, 56.2), ("North Sea", 0.8, 54.4), ("Irish Sea", -4.9, 53.6),
    ("Irish Sea", -5.4, 52.4), ("English Channel", -1.6, 50.0), ("English Channel", -4.2, 49.8),
    ("St George's Channel", -5.7, 51.7), ("Celtic Sea", -7.6, 50.6),
    ("Atlantic Ocean", -13.6, 55.0), ("Atlantic Ocean", -11.0, 49.9),
    # deep water west of Ireland and Scotland
    ("Porcupine Bank", -13.0, 52.0), ("Porcupine Abyssal Plain", -13.8, 49.9),
    ("Goban Spur", -12.4, 49.4), ("Labadie Bank", -10.6, 51.4),
    ("Jones Bank", -11.6, 50.3), ("Hebrides Terrace", -9.6, 56.5),
    ("Rockall Bank", -14.2, 57.4), ("Anton Dohrn Seamount", -11.0, 55.0),
    ("George Bligh Bank", -13.4, 58.6), ("Donegal Bank", -9.4, 54.9),
    ("Wyville Thomson Ridge", -6.6, 59.8), ("Faroe-Shetland Channel", -5.6, 60.6),
    ("Hebridean Terrace", -8.0, 57.9), ("Barra Bank", -7.8, 56.0),
    # North Sea and east coast
    ("Firth of Forth", -2.6, 56.05), ("Firth of Tay", -2.7, 56.42), ("St Andrews Bay", -2.7, 56.3),
    ("Montrose", -2.45, 56.7), ("Aberdeen Bay", -2.0, 57.15), ("Buchan Ness", -1.7, 57.5),
    ("Peterhead", -1.7, 57.62), ("Fraserburgh", -2.0, 57.75), ("Moray Firth", -3.5, 57.85),
    ("Dornoch Firth", -4.0, 57.9), ("Wick Bay", -3.05, 58.45), ("Duncansby", -3.0, 58.65),
    ("Pentland Firth", -3.2, 58.75), ("Scapa Flow", -3.0, 58.9), ("Hoy Sound", -3.35, 58.85),
    ("Fair Isle Channel", -2.0, 59.4), ("Sumburgh", -1.2, 59.85), ("Muckle Flugga", -0.9, 60.85),
    ("Outer Silver Pit", 1.5, 54.5), ("Dogger Bank", 3.0, 55.2), ("Forties", 0.5, 57.0),
    ("Flamborough Head", 0.3, 54.1), ("Bridlington Bay", 0.0, 54.0), ("Spurn", 0.3, 53.55),
    ("Humber", 0.3, 53.6), ("The Wash", 0.4, 52.95), ("Norfolk Banks", 1.6, 53.1),
    ("Cromer", 1.4, 52.95), ("Blakeney", 1.0, 53.0), ("Southern Bight", 2.2, 52.1),
    ("Thames Estuary", 1.2, 51.5), ("Kentish Knock", 1.8, 51.6), ("Sandettie", 1.9, 51.2),
    ("Dover Strait", 1.45, 51.1), ("Rye Bay", 0.75, 50.9), ("Beachy Head", 0.3, 50.72),
    # English Channel and south coast
    ("Newhaven", 0.05, 50.78), ("Selsey Bill", -0.8, 50.7), ("Solent", -1.2, 50.75),
    ("Portland Race", -2.45, 50.5), ("Lyme Bay", -2.9, 50.6), ("Start Point", -3.6, 50.2),
    ("Plymouth Sound", -4.15, 50.3), ("Eddystone", -4.3, 50.2), ("The Lizard", -5.2, 49.95),
    ("Mount's Bay", -5.5, 50.1), ("Land's End", -5.8, 50.05), ("Isles of Scilly", -6.4, 49.9),
    ("Hartland Point", -4.5, 51.0), ("Bristol Channel", -4.0, 51.35), ("Severn Estuary", -3.2, 51.35),
    ("Steep Holm", -3.1, 51.35), ("Watchet", -3.3, 51.2), ("Minehead", -3.5, 51.22),
    ("Ilfracombe", -4.1, 51.22), ("Barnstaple Bay", -4.3, 51.1), ("Bude", -4.6, 50.85),
    # Celtic Sea and western approaches
    ("Western Approaches", -7.0, 49.9), ("Celtic Deep", -8.5, 50.3), ("Fastnet", -9.0, 51.1),
    ("Sole Bank", -6.0, 50.4), ("Lundy", -4.6, 51.15), ("St Govan's", -4.9, 51.5),
    ("Milford Haven", -5.1, 51.65), ("Strumble Head", -5.1, 52.05), ("Cardigan Bay", -4.4, 52.5),
    ("Aberystwyth", -4.15, 52.4), ("Barmouth", -4.1, 52.7), ("Tremadog Bay", -4.2, 52.9),
    ("Lleyn", -4.6, 52.8), ("Bardsey Sound", -4.75, 52.8), ("Caernarfon Bay", -4.5, 53.1),
    # Irish Sea
    ("Holyhead", -4.7, 53.3), ("Anglesey", -4.4, 53.4), ("Liverpool Bay", -3.5, 53.45),
    ("Mersey", -3.2, 53.45), ("Ribble", -3.0, 53.75), ("Morecambe Bay", -3.6, 54.0),
    ("Walney", -3.3, 54.05), ("Furness", -3.4, 54.15), ("Solway Firth", -3.7, 54.8),
    ("Dumfries", -3.6, 54.9), ("Wigtown Bay", -4.35, 54.65), ("Luce Bay", -4.8, 54.75),
    ("Mull of Galloway", -4.9, 54.6), ("Mull of Kintyre", -5.5, 55.3), ("Ailsa Craig", -5.0, 55.25),
    ("Firth of Clyde", -4.9, 55.7), ("Lamlash", -5.1, 55.5), ("Sound of Jura", -5.75, 55.85),
    ("Loch Linnhe", -5.5, 56.5), ("Firth of Lorne", -5.7, 56.4), ("Mull", -6.0, 56.5),
    ("Coll", -6.7, 56.6), ("Tiree", -6.9, 56.5), ("Iona", -6.4, 56.3),
    ("Colonsay", -6.1, 56.05), ("Islay", -6.4, 55.75), ("North Channel", -5.6, 54.95),
    ("Belfast Lough", -5.75, 54.75), ("Strangford Lough", -5.5, 54.4), ("Carlingford Lough", -6.1, 54.05),
    # Irish coast
    ("Dundalk Bay", -6.2, 53.95), ("Dublin Bay", -6.0, 53.35), ("Wicklow Head", -5.9, 52.95),
    ("Wexford", -6.3, 52.3), ("Waterford Harbour", -6.85, 52.15), ("Dungarvan", -7.5, 52.0),
    ("Cork Harbour", -8.3, 51.85), ("Ballycotton", -8.0, 51.8), ("Kinsale", -8.6, 51.6),
    ("Mizen Head", -9.8, 51.45), ("Fastnet Rock", -9.6, 51.3), ("Bantry Bay", -9.9, 51.65),
    ("Kenmare", -10.0, 51.85), ("Dingle Bay", -10.3, 52.1), ("Blasket Sound", -10.6, 52.1),
    ("Shannon Estuary", -9.9, 52.55), ("Loop Head", -9.9, 52.6), ("Galway Bay", -9.5, 53.15),
    ("Aran", -9.7, 53.1), ("Connemara", -10.2, 53.4), ("Killary", -9.9, 53.6),
    ("Clew Bay", -9.9, 53.85), ("Achill", -10.0, 53.95), ("Erris", -10.1, 54.3),
    ("Donegal Bay", -8.7, 54.55), ("Sligo Bay", -8.6, 54.35), ("Malin Head", -7.4, 55.4),
    ("Lough Swilly", -7.5, 55.2), ("Lough Foyle", -6.9, 55.15), ("Tory Island", -8.2, 55.3),
    # Hebrides, far north and open Atlantic
    ("The Minch", -6.3, 57.6), ("Little Minch", -6.8, 57.3), ("North Rona", -5.8, 59.1),
    ("Sule Skerry", -4.4, 59.1), ("St Kilda", -8.6, 57.8), ("Hebridean Sea", -7.5, 57.0),
    ("Butt of Lewis", -6.3, 58.5), ("Wester Ross", -5.8, 57.9), ("Skye", -6.3, 57.3),
    ("Sound of Sleat", -5.9, 57.05), ("Arisaig", -5.9, 56.85), ("Ardnamurchan", -6.2, 56.7),
    ("Cape Wrath", -5.4, 58.7), ("Orkney", -2.9, 59.2), ("Atlantic Ocean", -12.0, 57.0),
    ("Rockall Trough", -14.0, 56.5), ("Faroe Bank", -8.0, 60.0), ("Shetland Basin", -1.0, 61.0),
    ("Norwegian Trench", 2.0, 60.0), ("Devil's Hole", -10.0, 49.0),
]


# --------------------------------------------------------------------------- utils
def lonlat_to_px(lon, lat):
    return W / 2 + (lon - LON_C) * PX_PER_DEG_LON, H / 2 - (lat - LAT_C) * PX_PER_DEG_LAT


def province_colours(n):
    """Unique, well separated RGB triplets (8 levels per channel = 512 slots)."""
    out = []
    for i in range(n):
        r = (i % 8) * 32 + 16
        g = ((i // 8) % 8) * 32 + 16
        b = ((i // 64) % 8) * 32 + 16
        if i >= 512:                      # never expected, but stay unique
            r = (r + 7) % 256
        out.append((r, g, b))
    return out


def rasterise(rings):
    """Scanline fill of the coastline rings (even-odd), bucketed per row so the
    1:10m dataset stays fast."""
    per_row = [[] for _ in range(H)]
    for ring in rings:
        pts = [lonlat_to_px(lon, lat) for lon, lat in ring]
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            if y1 == y2:
                continue
            ylo, yhi = (y1, y2) if y1 < y2 else (y2, y1)
            r0 = max(0, int(math.ceil(ylo - 0.5)))
            r1 = min(H - 1, int(math.floor(yhi - 0.5)))
            inv = (x2 - x1) / (y2 - y1)
            for r in range(r0, r1 + 1):
                yc = r + 0.5
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    per_row[r].append(x1 + (yc - y1) * inv)
    land = np.zeros((H, W), dtype=bool)
    for y in range(H):
        xs = per_row[y]
        if not xs:
            continue
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            a = max(0, int(math.ceil(xs[i] - 0.5)))
            b = min(W, int(math.floor(xs[i + 1] - 0.5)) + 1)
            if b > a:
                land[y, a:b] = True
    return land


def snap_to_land(land, x, z, maxr=16):
    """Move a town coordinate onto the nearest land pixel (coastal towns are
    often a pixel or two offshore at this scale)."""
    x0, z0 = int(round(x)), int(round(z))
    x0 = min(max(x0, 0), W - 1)
    z0 = min(max(z0, 0), H - 1)
    if land[z0, x0]:
        return x0, z0
    for r in range(1, maxr + 1):
        zs = slice(max(0, z0 - r), min(H, z0 + r + 1))
        xs = slice(max(0, x0 - r), min(W, x0 + r + 1))
        sub = land[zs, xs]
        if sub.any():
            zz, xx = np.nonzero(sub)
            d = (xx + xs.start - x0) ** 2 + (zz + zs.start - z0) ** 2
            k = int(np.argmin(d))
            return int(xx[k] + xs.start), int(zz[k] + zs.start)
    return x0, z0


def snap_to_water(water, x, z, maxr=40):
    """Nearest water pixel to a grid point (inverse of snap_to_land)."""
    x0, z0 = int(round(x)), int(round(z))
    x0 = min(max(x0, 0), W - 1)
    z0 = min(max(z0, 0), H - 1)
    if water[z0, x0]:
        return x0, z0
    for r in range(1, maxr + 1):
        zs = slice(max(0, z0 - r), min(H, z0 + r + 1))
        xs = slice(max(0, x0 - r), min(W, x0 + r + 1))
        sub = water[zs, xs]
        if sub.any():
            zz, xx = np.nonzero(sub)
            d = (xx + xs.start - x0) ** 2 + (zz + zs.start - z0) ** 2
            k = int(np.argmin(d))
            return int(xx[k] + xs.start), int(zz[k] + zs.start)
    return x0, z0


def assign_power_diagram(points, sites, weights=None):
    pts = np.asarray(points, dtype=np.float32)
    out = np.zeros(len(pts), dtype=np.int32)
    best = np.full(len(pts), -1e9, dtype=np.float32)
    for i, (sx, sy) in enumerate(sites):
        w = 0.0 if weights is None else weights[i]
        d = (w - np.hypot(pts[:, 0] - sx, pts[:, 1] - sy)).astype(np.float32)
        m = d > best
        best[m] = d[m]
        out[m] = i
    return out


def components(mask):
    labels = np.zeros(mask.shape, dtype=np.int32)
    cur = 0
    sizes = [0]
    ys, xs = np.nonzero(mask)
    h, w = mask.shape
    for y0, x0 in zip(ys, xs):
        if labels[y0, x0]:
            continue
        cur += 1
        labels[y0, x0] = cur
        stack = [(y0, x0)]
        size = 0
        while stack:
            cy, cx = stack.pop()
            size += 1
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not labels[ny, nx]:
                    labels[ny, nx] = cur
                    stack.append((ny, nx))
        sizes.append(size)
    return labels, sizes


def stats(arr, provinces):
    flat = arr.ravel()
    maxid = max(p["id"] for p in provinces)
    cnt = np.bincount(flat, minlength=maxid + 1)
    xg = np.tile(np.arange(W, dtype=np.float64), H)
    yg = np.repeat(np.arange(H, dtype=np.float64), W)
    sx = np.bincount(flat, weights=xg, minlength=maxid + 1)
    sy = np.bincount(flat, weights=yg, minlength=maxid + 1)
    order = np.argsort(flat, kind="stable")
    sids = flat[order]
    uniq, starts = np.unique(sids, return_index=True)
    minx = np.minimum.reduceat(xg[order], starts)
    maxx = np.maximum.reduceat(xg[order], starts)
    miny = np.minimum.reduceat(yg[order], starts)
    maxy = np.maximum.reduceat(yg[order], starts)
    box = {int(u): (int(a), int(b), int(c), int(d))
           for u, a, b, c, d in zip(uniq, minx, miny, maxx, maxy)}
    for p in provinces:
        i = p["id"]
        n = int(cnt[i]) if i < len(cnt) else 0
        p["px"] = n
        if n:
            p["x"] = float(sx[i] / n)
            p["z"] = float(H - sy[i] / n)     # engine Z axis runs bottom-up
            p["bbox"] = box[i]
        else:
            p["x"] = p["z"] = 0.0
            p["bbox"] = (0, 0, 0, 0)
    return box


def border_pairs(arr):
    pairs = {}
    d1 = arr[:, :-1] != arr[:, 1:]
    for y, x in zip(*np.nonzero(d1)):
        a, b = int(arr[y, x]), int(arr[y, x + 1])
        pairs[(min(a, b), max(a, b))] = pairs.get((min(a, b), max(a, b)), 0) + 1
    d2 = arr[:-1, :] != arr[1:, :]
    for y, x in zip(*np.nonzero(d2)):
        a, b = int(arr[y, x]), int(arr[y + 1, x])
        pairs[(min(a, b), max(a, b))] = pairs.get((min(a, b), max(a, b)), 0) + 1
    return pairs


def renumber(arr, provinces):
    """Assign 1..N with no gaps (engine requires contiguous province ids)."""
    land_first = [p for p in provinces if p["region"] != "sea"]
    land_first.sort(key=lambda p: p["id"])
    sea = [p for p in provinces if p["region"] == "sea"]
    sea.sort(key=lambda p: p["id"])
    ordered = land_first + sea
    lut = np.zeros(max(p["id"] for p in provinces) + 1, dtype=np.int32)
    for new, p in enumerate(ordered, start=1):
        lut[p["id"]] = new
        p["id"] = new
    provinces[:] = ordered
    return lut[arr]


# ------------------------------------------------------------------------ build
def build():
    rng = np.random.default_rng(1642)
    cache = json.load(open(os.path.join(CACHE, "coastline.json")))
    print(f"rasterising {len(cache['rings'])} coastline rings ...", flush=True)
    land = rasterise(cache["rings"])
    print(f"  land pixels: {int(land.sum()):,}", flush=True)

    counties = data.COUNTIES
    land_rows = np.argwhere(land)
    pts = land_rows[:, ::-1].astype(np.float32)          # x, z  (col,row)
    coarse = (land_rows[:, 0] % 4 == 0) & (land_rows[:, 1] % 4 == 0)
    coarse_pts = pts[coarse]

    # ---- province sites: one per named province, snapped onto its own town ----
    site_xy, site_county, site_meta = [], [], []
    for ci, c in enumerate(counties):
        for spec in c["provinces"].split(","):
            if not spec.strip():
                continue
            nm, terr, vp = [t.strip() for t in spec.rsplit(":", 2)]
            co = TOWNS.get(nm)
            if co is None:
                print(f"    !! no gazetteer coordinate for {nm}", flush=True)
                co = (c["lon"], c["lat"])
            sx, sz = snap_to_land(land, *lonlat_to_px(*co))
            site_xy.append((float(sx), float(sz)))
            site_county.append(ci)
            site_meta.append([nm, terr, int(vp)])
    site_arr = np.array(site_xy, dtype=np.float64)

    # towns a couple of pixels apart are the same place at 1.4 km/px: keep the
    # more important name so no province can end up with a zero-area cell
    keep = np.ones(len(site_arr), dtype=bool)
    merged_towns = []
    for i in range(len(site_arr)):
        if not keep[i]:
            continue
        for j in range(i + 1, len(site_arr)):
            if not keep[j] or site_county[j] != site_county[i]:
                continue
            if np.hypot(*(site_arr[i] - site_arr[j])) < 3.0:
                lo, hi = (i, j) if site_meta[i][2] >= site_meta[j][2] else (j, i)
                keep[hi] = False
                merged_towns.append(f"{site_meta[hi][0]}->{site_meta[lo][0]}")
    if merged_towns:
        print(f"    merged same-place towns: {', '.join(merged_towns)}", flush=True)
    site_arr_all, site_meta = site_arr[keep], [m for m, k in zip(site_meta, keep) if k]
    site_county = [c for c, k in zip(site_county, keep) if k]
    site_arr = site_arr_all
    sc = np.array(site_county, dtype=np.int32)
    nsite = len(site_arr)
    print(f"  {nsite} province sites over {len(counties)} counties", flush=True)

    # ---- fit one weight per county so its towns together own the right area ---
    areas = np.array([c["area"] for c in counties], dtype=np.float64)
    targets = areas / areas.sum() * land.sum()
    targets_coarse = targets * (len(coarse_pts) / float(land.sum()))
    print(f"  fitting county weights to true area ({len(coarse_pts):,} coarse px) ...", flush=True)
    wc = np.zeros(len(counties), dtype=np.float64)
    for _ in range(120):
        owner = assign_power_diagram(coarse_pts, site_arr, wc[sc])
        counts = np.bincount(sc[owner], minlength=len(counties)).astype(np.float64)
        radius = np.sqrt(np.maximum(counts, 1.0) / math.pi) * 2.0
        wc += 0.45 * (targets_coarse - counts) / np.maximum(radius, 8.0)
        wc = np.clip(wc, -40.0, 80.0)
    print("  assigning province cells ...", flush=True)
    own = assign_power_diagram(pts, site_arr, wc[sc])
    cell_of = np.full((H, W), -1, dtype=np.int32)
    cell_of[land_rows[:, 0], land_rows[:, 1]] = own
    sizes = np.bincount(own, minlength=nsite).astype(np.int64)

    # fold specks (< 40 px) into the nearest sibling cell of the same county,
    # carrying the more important (higher victory point) name with them
    folded = 0
    for si in np.argsort(sizes):
        if sizes[si] >= 90:          # < 90 px (~43 km2) is a speck on this map
            continue
        sibs = [t for t in range(nsite) if sc[t] == sc[si] and t != si and sizes[t] > 0]
        if not sibs:
            continue
        if sizes[si] == 0:
            t = min(sibs, key=lambda t: ((site_arr[t] - site_arr[si]) ** 2).sum())
            if site_meta[si][2] > site_meta[t][2]:
                site_meta[t] = site_meta[si]
            sizes[si] = 0
            folded += 1
            continue
        t = min(sibs, key=lambda t: ((site_arr[t] - site_arr[si]) ** 2).sum())
        cell_of[cell_of == si] = t
        if site_meta[si][2] > site_meta[t][2]:
            site_meta[t] = site_meta[si]
        sizes[t] += sizes[si]
        sizes[si] = 0
        folded += 1
    if folded:
        print(f"    folded {folded} speck provinces into neighbours", flush=True)

    province_of = np.zeros((H, W), dtype=np.int32)
    provinces = []
    next_id = 1
    for ci, c in enumerate(counties):
        live = [si for si in range(nsite) if sc[si] == ci and sizes[si] > 0]
        live.sort(key=lambda si: -sizes[si])
        if not live:
            print(f"    !! county with no province: {c['key']}", flush=True)
            continue
        for si in live:
            nm, terr, vp = site_meta[si]
            selection = cell_of == si
            province_of[selection] = next_id
            provinces.append(dict(id=next_id, name=nm, terrain=terr, vp=vp,
                                  county=c["key"], region=c["region"], owner=c["owner"]))
            next_id += 1

    # ---- sea zones ------------------------------------------------------------
    print("  creating sea zones ...", flush=True)
    sea_sites = []
    ncol = int(math.ceil(W / SEA_CELL))
    nrow = int(math.ceil(H / SEA_CELL))
    for gy in range(nrow):
        for gx in range(ncol):
            cx = (gx + 0.5) * SEA_CELL + rng.uniform(-22, 22)
            cy = (gy + 0.5) * SEA_CELL + rng.uniform(-22, 22)
            sea_sites.append([min(max(cx, 2), W - 3), min(max(cy, 2), H - 3)])
    sea_rows = np.argwhere(~land)
    sea_pts = sea_rows[:, ::-1].astype(np.float32)
    water = ~land
    # grid sites fall on land often (Great Britain covers a fifth of the canvas):
    # push each one onto the nearest water pixel and then relax the whole set so
    # the zones are compact blobs of sea rather than slivers of whatever water
    # happens to be nearest to an inland grid point.
    for i, (cx, cy) in enumerate(sea_sites):
        x, z = snap_to_water(water, cx, cy)
        sea_sites[i] = [float(x), float(z)]
    for _ in range(3):
        owner = assign_power_diagram(sea_pts, np.array(sea_sites))
        cnt = np.bincount(owner, minlength=len(sea_sites)).astype(np.float64)
        sx = np.bincount(owner, weights=sea_pts[:, 0], minlength=len(sea_sites))
        sy = np.bincount(owner, weights=sea_pts[:, 1], minlength=len(sea_sites))
        for i in range(len(sea_sites)):
            if cnt[i] > 0:
                sea_sites[i] = [sx[i] / cnt[i], sy[i] / cnt[i]]
    sea_owner = assign_power_diagram(sea_pts, np.array(sea_sites))
    cnt = np.bincount(sea_owner, minlength=len(sea_sites)).astype(np.float64)
    cen_x = np.bincount(sea_owner, weights=sea_pts[:, 0], minlength=len(sea_sites))
    cen_y = np.bincount(sea_owner, weights=sea_pts[:, 1], minlength=len(sea_sites))
    sea_ids = {i: next_id + i for i in range(len(sea_sites))}
    next_id += len(sea_sites)
    ocean_of = np.zeros((H, W), dtype=np.int32)
    ocean_of[sea_rows[:, 0], sea_rows[:, 1]] = np.array(
        [sea_ids[int(o)] for o in sea_owner], dtype=np.int32)

    # name each sea zone by optimal matching between its true centroid and the
    # gazetteer of named British waters (scipy if available, greedy otherwise)
    live_zones = [i for i in range(len(sea_sites)) if cnt[i] > 0]
    zone_ll = []
    for i in live_zones:
        cx, cy = cen_x[i] / cnt[i], cen_y[i] / cnt[i]
        zone_ll.append((LON_C + (cx - W / 2) / PX_PER_DEG_LON,
                        LAT_C - (cy - H / 2) / PX_PER_DEG_LAT))
    # Each zone takes the nearest named water outright; where two zones want the
    # same name they are told apart by a compass qualifier (North / Central /
    # South), which keeps every label on the piece of sea it belongs to instead
    # of pushing leftovers to the far side of the map.
    zone_name = []
    for lon, lat in zone_ll:
        best, bd = None, 1e9
        for nm, nlon, nlat in SEA_NAMES:
            d = ((nlon - lon) * math.cos(math.radians(55.0))) ** 2 + (nlat - lat) ** 2
            if d < bd:
                best, bd = nm, d
        # far out in open water there is no landmark to name a zone after: the
        # seventeenth century called it the Western Ocean, so several offshore
        # zones legitimately share that name
        if bd > OPEN_WATER_R ** 2:
            best = "Western Ocean"
        zone_name.append(best)
    name_pos = {nm: (nlon, nlat) for nm, nlon, nlat in SEA_NAMES}
    for nm in MUST_USE:                      # keep the famous waters on the map
        if nm in zone_name or nm not in name_pos:
            continue
        nlon, nlat = name_pos[nm]
        best_a, bd = None, 1e9
        for a, (lon, lat) in enumerate(zone_ll):
            d = ((nlon - lon) * math.cos(math.radians(55.0))) ** 2 + (nlat - lat) ** 2
            if d < bd:
                best_a, bd = a, d
        if best_a is not None and bd < 1.4 ** 2:      # only if a zone is really there
            zone_name[best_a] = nm

    groups = {}
    for a, nm in enumerate(zone_name):
        groups.setdefault(nm, []).append(a)
    octants = ["E", "ENE", "NE", "NNE", "N", "NNW", "NW", "WNW",
               "W", "WSW", "SW", "SSW", "S", "SSE", "SE", "ESE"]
    for nm, members in groups.items():
        if len(members) == 1 or nm in NO_TAG:
            continue
        base = name_pos.get(nm)
        if base is None:
            mean_lon = sum(zone_ll[a][0] for a in members) / len(members)
            mean_lat = sum(zone_ll[a][1] for a in members) / len(members)
            base = (mean_lon, mean_lat)
        seen = {}
        for a in members:                     # compass octant round the named water
            lon, lat = zone_ll[a]
            bearing = math.degrees(math.atan2(lat - base[1],
                                              (lon - base[0]) * math.cos(math.radians(55.0))))
            tag = octants[int(((bearing + 11.25) % 360) // 22.5)]
            seen[tag] = seen.get(tag, 0) + 1
            if seen[tag] > 1:
                tag = f"{tag} {_roman(seen[tag])}"
            zone_name[a] = f"{nm} ({tag})"
    sea_name_of = {i: zone_name[a] for a, i in enumerate(live_zones)}
    spare = [nm for nm, _a, _b in SEA_NAMES if nm not in groups]
    for i in range(len(sea_sites)):
        nm = sea_name_of.get(i)
        if nm is None:                      # zone with no water pixels; pruned below
            nm = spare.pop(0) if spare else f"Open Sea {i}"
        provinces.append(dict(id=sea_ids[i], name=nm, terrain="ocean", vp=0,
                              county="_sea", region="sea", owner=None))

    arr = np.where(land, province_of, ocean_of)
    arr = renumber(arr, provinces)
    print(f"  {len(provinces)} provinces ({sum(1 for p in provinces if p['region'] != 'sea')} land)",
          flush=True)

    # ---- sea slivers ----------------------------------------------------------
    print("  pruning sliver sea zones ...", flush=True)
    stats(arr, provinces)
    pairs = border_pairs(arr)
    by_id = {p["id"]: p for p in provinces}
    merged = 0
    for p in sorted(provinces, key=lambda p: p["px"]):
        if p["region"] != "sea" or p["px"] >= 40:
            continue
        neigh = [(cnt, b if a == p["id"] else a) for (a, b), cnt in pairs.items() if p["id"] in (a, b)]
        neigh = [(cnt, n) for cnt, n in neigh if by_id.get(n, {}).get("region") == "sea"]
        if not neigh:
            continue
        tgt = max(neigh)[1]
        arr[arr == p["id"]] = tgt
        p["dead"] = True
        merged += 1
    provinces[:] = [p for p in provinces if not p.get("dead")]
    arr = renumber(arr, provinces)
    stats(arr, provinces)
    zero = [p for p in provinces if p["px"] == 0]
    if zero:
        provinces[:] = [p for p in provinces if p["px"] > 0]
        arr = renumber(arr, provinces)
    print(f"    merged {merged} slivers, dropped {len(zero)} empty cells", flush=True)

    # ---- topology repairs -----------------------------------------------------
    print("  repairing topology ...", flush=True)
    for _ in range(8):
        same = (land[:-1, :-1] == land[:-1, 1:]) & (land[:-1, 1:] == land[1:, :-1]) \
            & (land[1:, :-1] == land[1:, 1:])
        a, b, c, d = arr[:-1, :-1], arr[:-1, 1:], arr[1:, :-1], arr[1:, 1:]
        bad = same & (a == d) & (b == c) & (a != b)
        if not bad.any():
            break
        for y, x in zip(*np.nonzero(bad)):
            arr[y + 1, x + 1] = arr[y, x + 1]

    stats(arr, provinces)
    for p in provinces:
        if p["region"] == "sea" or p["px"] < 40:
            continue
        x0, y0, x1, y1 = p["bbox"]
        win = arr[y0:y1 + 1, x0:x1 + 1]
        winland = land[y0:y1 + 1, x0:x1 + 1]
        labels, sizes = components((win == p["id"]) & winland)
        if len(sizes) <= 2:
            continue
        main = int(np.argmax(sizes[1:]) + 1)
        for comp in range(1, len(sizes)):
            if comp == main or sizes[comp] >= 6:
                continue
            cy, cx = np.nonzero(labels == comp)
            neigh = []
            for yy, xx in zip(cy, cx):
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    gy, gx = y0 + yy + dy, x0 + xx + dx
                    if 0 <= gy < H and 0 <= gx < W and land[gy, gx]:
                        v = int(arr[gy, gx])
                        if v not in (0, p["id"]):
                            neigh.append(v)
            if neigh:
                arr[y0 + cy, x0 + cx] = max(set(neigh), key=neigh.count)

    # ---- bounding-box limit (engine: map/8 = 256 px) -------------------------
    print("  enforcing bounding-box limit ...", flush=True)
    splits = 0
    for _pass in range(6):
        stats(arr, provinces)
        offenders = [q for q in provinces
                     if max(q["bbox"][2] - q["bbox"][0], q["bbox"][3] - q["bbox"][1]) > MAX_BOX]
        if not offenders:
            break
        for p in offenders:
            x0, y0, x1, y1 = p["bbox"]
            ys, xs = np.nonzero(arr == p["id"])
            if len(xs) < 200:
                continue
            axis = 0 if (x1 - x0) >= (y1 - y0) else 1
            cut = int(np.median(xs if axis == 0 else ys))
            sel = (xs > cut) if axis == 0 else (ys > cut)
            if sel.sum() < 120 or (~sel).sum() < 120:
                continue
            nid = max(q["id"] for q in provinces) + 1
            arr[ys[sel], xs[sel]] = nid
            newp = dict(p)
            newp["id"] = nid
            if p["region"] != "sea":
                newp["name"] = f"{p['name']} ({_roman(2 + splits % 8)})"
            else:                       # keep sea names readable: parent keeps north/west
                ax, ay = ("North", "South") if axis == 1 else ("West", "East")
                base = p["name"].split(" (")[0]
                p["name"] = f"{base} ({ax})"
                newp["name"] = f"{base} ({ay})"
            newp["vp"] = 0
            provinces.append(newp)
            splits += 1
    if splits:
        print(f"    split {splits} oversized provinces", flush=True)
        arr = renumber(arr, provinces)

    # a split can leave a speck behind; absorb anything too small to be usable
    stats(arr, provinces)
    pruned = 0
    for _ in range(3):
        pairs = border_pairs(arr)
        by_id2 = {q["id"]: q for q in provinces}
        tiny = [q for q in provinces if q["px"] < (40 if q["region"] == "sea" else 25)]
        if not tiny:
            break
        for q in tiny:
            neigh = [(c, b if a == q["id"] else a) for (a, b), c in pairs.items() if q["id"] in (a, b)]
            neigh = [(c, n) for c, n in neigh if n in by_id2 and by_id2[n]["region"] == q["region"]]
            if not neigh:
                continue
            arr[arr == q["id"]] = max(neigh)[1]
            q["dead"] = True
            pruned += 1
        provinces[:] = [q for q in provinces if not q.get("dead")]
        arr = renumber(arr, provinces)
        stats(arr, provinces)
    if pruned:
        print(f"    absorbed {pruned} specks", flush=True)

    stats(arr, provinces)
    print("  adjacency ...", flush=True)
    pairs = border_pairs(arr)
    by_id = {p["id"]: p for p in provinces}
    for p in provinces:
        p["adj"] = []
    for (a, b) in pairs:
        if a in by_id and b in by_id:
            by_id[a]["adj"].append(b)
            by_id[b]["adj"].append(a)
    for p in provinces:
        p["coastal"] = any(by_id[n]["region"] == "sea" for n in p["adj"])

    problems = 0
    for p in provinces:
        x0, y0, x1, y1 = p["bbox"]
        if max(x1 - x0, y1 - y0) > MAX_BOX or p["px"] < 8:
            problems += 1
            print(f"    !! {p['id']} {p['name']} px={p['px']} box={x1 - x0}x{y1 - y0}", flush=True)

    write_bitmaps(arr, provinces, land)
    write_definition(provinces)
    write_static_files()
    json.dump({"width": W, "height": H, "provinces": provinces},
              open(os.path.join(CACHE, "world.json"), "w"))
    print(f"done ({problems} geometry warnings).", flush=True)
    return provinces


def _roman(n):
    vals = ((10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"))
    out = ""
    for v, sym in vals:
        while n >= v:
            out += sym
            n -= v
    return out


def write_bitmaps(arr, provinces, land):
    colours = province_colours(len(provinces))
    lut = np.zeros((max(p["id"] for p in provinces) + 1, 3), dtype=np.uint8)
    for p, rgb in zip(provinces, colours):
        p["rgb"] = rgb
        lut[p["id"]] = rgb
    Image.fromarray(lut[arr], "RGB").save(os.path.join(ROOT, "map", "provinces.bmp"))

    terrain_lut = np.full((max(p["id"] for p in provinces) + 1,), 15, dtype=np.uint8)
    for p in provinces:
        terrain_lut[p["id"]] = TERRAIN_INDEX[p["terrain"]]
    pal = [0, 0, 0] * 256
    for idx, rgbv in TERRAIN_PALETTE.items():
        pal[idx * 3:idx * 3 + 3] = list(rgbv)
    img = Image.fromarray(terrain_lut[arr], "P")
    img.putpalette(pal)
    img.save(os.path.join(ROOT, "map", "terrain.bmp"))

    small_land = land[::4, ::4]
    dist = np.where(small_land, 1e6, 0.0).astype(np.float32)
    for _ in range(60):
        nb = np.minimum.reduce([np.roll(dist, 1, 0), np.roll(dist, -1, 0),
                                np.roll(dist, 1, 1), np.roll(dist, -1, 1)])
        dist = np.where(small_land, np.minimum(dist, nb + 1.0), 0.0)
    dist = np.clip(dist, 0, 40)
    bump = np.zeros(small_land.shape, dtype=np.float32)
    for p in provinces:
        if p["region"] == "sea":
            continue
        ys, xs = np.nonzero(arr[::4, ::4] == p["id"])
        if len(ys):
            bump[ys, xs] = TERRAIN_HEIGHT[p["terrain"]]
    noise = value_noise(small_land.shape, 1642)
    hm_small = np.where(small_land, 100.0 + np.minimum(dist, 30) * 0.9 + bump * (0.6 + 0.4 * noise), 88.0)
    hm = np.repeat(np.repeat(np.clip(hm_small, 0, 245).astype(np.uint8), 4, 0), 4, 1)[:H, :W]
    Image.fromarray(hm, "L").save(os.path.join(ROOT, "map", "heightmap.bmp"))

    hf = hm.astype(np.float32)
    gy, gx = np.gradient(hf)
    nx, ny, nz = -gx * 0.6, gy * 0.6, np.full_like(hf, 255.0)
    norm = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2) + 1e-6
    normal = np.stack([nx / norm * 127 + 128, ny / norm * 127 + 128,
                       nz / norm * 127 + 128], -1).clip(0, 255).astype(np.uint8)
    Image.fromarray(normal, "RGB").save(os.path.join(ROOT, "map", "world_normal.bmp"))

    pal_r = [0, 0, 0] * 256
    pal_r[12 * 3:12 * 3 + 3] = [10, 10, 10]
    img = Image.fromarray(np.full((H, W), 12, dtype=np.uint8), "P")
    img.putpalette(pal_r)
    img.save(os.path.join(ROOT, "map", "rivers.bmp"))

    tw, th = int(W * 75 / 256), int(H * 75 / 256)
    img = Image.fromarray(np.zeros((th, tw), dtype=np.uint8), "P")
    img.putpalette([0, 0, 0] * 256)
    img.save(os.path.join(ROOT, "map", "trees.bmp"))


def value_noise(shape, seed):
    rng = np.random.default_rng(seed)
    small = rng.random((shape[0] // 8 + 2, shape[1] // 8 + 2)).astype(np.float32)
    big = np.repeat(np.repeat(small, 8, 0), 8, 1)[:shape[0], :shape[1]]
    return (big - big.min()) / (big.max() - big.min() + 1e-6)


def write_definition(provinces):
    rows = []
    for p in sorted(provinces, key=lambda p: p["id"]):
        if p["region"] == "sea":
            cont, typ, terr = 0, "sea", "ocean"
        else:
            cont, typ, terr = data.CONTINENT[p["region"]], "land", p["terrain"]
        r, g, b = p["rgb"]
        rows.append(f"{p['id']};{r};{g};{b};{typ};{'true' if p['coastal'] else 'false'};{terr};{cont}")
    with open(os.path.join(ROOT, "map", "definition.csv"), "w", newline="") as fh:
        fh.write("\r\n".join(rows) + "\r\n")


def write_static_files():
    with open(os.path.join(ROOT, "map", "continent.txt"), "w") as fh:
        fh.write("continents = {\n" + "".join(f"\t{x}\n" for x in
                 ["england", "wales", "scotland", "ireland"]) + "}\n")
    with open(os.path.join(ROOT, "map", "default.map"), "w") as fh:
        fh.write('''definitions = "definition.csv"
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

# indices in trees.bmp that count as trees for automatic terrain assignment
tree = { 3 4 7 10 }
''')


if __name__ == "__main__":
    os.makedirs(os.path.join(ROOT, "map"), exist_ok=True)
    build()
