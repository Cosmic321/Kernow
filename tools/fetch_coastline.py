#!/usr/bin/env python3
"""
Fetch the coastline used by the map builder.

Source: Natural Earth 1:10m Admin-0 Countries (public domain), via the GitHub
blob API for nvkelso/natural-earth-vector.  Only the United Kingdom (GBR) and
Republic of Ireland (IRL) features are kept; everything is clipped to the
British Isles bounding box, simplified with Douglas-Peucker and written to
tools/cache/coastline.json so that build_map.py is reproducible offline.

Run once:  python3 tools/fetch_coastline.py
"""
import base64
import json
import os
import subprocess
import sys

BLOB = "5ebc66e25fc1af01edaebe9375c546655e04cf1e"  # ne_10m_admin_0_countries.geojson
API = f"https://api.github.com/repos/nvkelso/natural-earth-vector/git/blobs/{BLOB}"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cache", "coastline.json")
SCALE = "10m"

# British Isles working box (degrees).  Isle of Man / Channel Islands are
# outside the county list, so their rings are dropped (see EXCLUDE).
BOX = (-11.9, 49.4, 3.2, 61.4)          # lon_min, lat_min, lon_max, lat_max
EXCLUDE = [(-5.0, 53.9, -4.1, 54.7),    # Isle of Man  - Crown dependency, not in the 1642 county set
           (-2.7, 49.1, -1.9, 49.5)]    # Channel Islands
TOLERANCE = 0.0020                       # degrees (~220 m), Douglas-Peucker

GBR_IRE = ("GBR", "IRL")


def fetch():
    if os.path.exists(OUT):
        cached = json.load(open(OUT))
        if SCALE in cached.get("source", ""):
            print(f"cache already present: {OUT}")
            return cached
        print(f"replacing coarse cache at {OUT}")
    try:
        raw = subprocess.run(["curl", "-s", "--max-time", "120", API],
                             capture_output=True, check=True).stdout
        payload = json.loads(raw)
        data = base64.b64decode(payload["content"])
    except Exception as exc:                                   # pragma: no cover
        sys.exit(f"could not fetch Natural Earth data: {exc}\n"
                 f"place the file by hand at {OUT} if you are offline")
    gj = json.loads(data)

    rings = []
    attrs = []
    for feat in gj["features"]:
        a3 = feat["properties"].get("ADM0_A3")
        if a3 not in GBR_IRE:
            continue
        geom = feat["geometry"]
        polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        for poly in polys:
            for ring in poly:                 # holes are treated as land by the builder
                ring = [(round(x, 4), round(y, 4)) for x, y in ring]
                if not _in_box(ring):
                    continue
                if _in_any(ring, EXCLUDE):
                    continue
                simp = _simplify(ring, TOLERANCE)
                if len(simp) >= 4:
                    rings.append(simp)
                    attrs.append({"src": a3, "points": len(simp)})

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump({"source": "Natural Earth 1:10m Admin-0 Countries (public domain)",
               "blob": BLOB, "box": BOX, "tolerance": TOLERANCE,
               "rings": rings}, open(OUT, "w"))
    print(f"wrote {OUT}: {len(rings)} rings, {sum(len(r) for r in rings)} points")
    return {"rings": rings}


def _bbox(ring):
    xs = [p[0] for p in ring]
    ys = [p[1] for p in ring]
    return min(xs), min(ys), max(xs), max(ys)


def _intersects(ring, box):
    r = _bbox(ring)
    return not (r[2] < box[0] or r[0] > box[2] or r[3] < box[1] or r[1] > box[3])


def _in_box(ring):
    return _intersects(ring, BOX)


def _in_any(ring, boxes):
    """True if the ring sits entirely inside one of the excluded boxes."""
    r = _bbox(ring)
    return any(r[0] >= b[0] and r[1] >= b[1] and r[2] <= b[2] and r[3] <= b[3] for b in boxes)


def _simplify(points, tol):
    """Douglas-Peucker for a closed ring.

    A closed ring has identical first/last vertices, which makes the naive
    recursion degenerate, so the ring is split at the vertex farthest from the
    start and the two open halves are simplified independently.
    """
    pts = list(points)
    if len(pts) > 2 and pts[0] == pts[-1]:
        pts = pts[:-1]
    if len(pts) < 4:
        return pts + [pts[0]]

    ax, ay = pts[0]
    far_i = max(range(1, len(pts)),
                key=lambda i: (pts[i][0] - ax) ** 2 + (pts[i][1] - ay) ** 2)
    left = _dp(pts[:far_i + 1], tol)
    right = _dp(pts[far_i:] + [pts[0]], tol)
    ring = left[:-1] + right
    if ring[0] != ring[-1]:
        ring.append(ring[0])
    return ring


def _dp(points, tol):
    """Douglas-Peucker on an open polyline."""
    if len(points) < 3:
        return list(points)
    keep = [False] * len(points)
    keep[0] = keep[-1] = True
    stack = [(0, len(points) - 1)]
    while stack:
        first, last = stack.pop()
        if last <= first + 1:
            continue
        ax, ay = points[first]
        bx, by = points[last]
        dx, dy = bx - ax, by - ay
        norm = (dx * dx + dy * dy) ** 0.5 or 1e-9
        best, best_i = -1.0, None
        for i in range(first + 1, last):
            px, py = points[i]
            dist = abs(dy * (px - ax) - dx * (py - ay)) / norm
            if dist > best:
                best, best_i = dist, i
        if best > tol:
            keep[best_i] = True
            stack.append((first, best_i))
            stack.append((best_i, last))
    return [p for p, k in zip(points, keep) if k]


if __name__ == "__main__":
    fetch()
