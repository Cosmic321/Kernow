#!/usr/bin/env python3
"""Render a diagnostic PNG of the built map.

Colours each province by county, draws province borders, marks every gazetteer
town and labels the biggest towns.  Writes docs/map_preview.png.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import build_map as bm          # noqa: E402
from ecw_towns import TOWNS     # noqa: E402

ROOT = HERE.parent
W = H = bm.W


def load():
    rgb = np.asarray(Image.open(ROOT / "map" / "provinces.bmp").convert("RGB"))
    defs = {}
    with open(ROOT / "map" / "definition.csv", newline="") as fh:
        for line in fh:
            f = line.strip().split(";")
            if len(f) >= 5 and f[0].isdigit():
                defs[(int(f[1]), int(f[2]), int(f[3]))] = int(f[0])
    idx = np.zeros((H, W), dtype=np.int32)
    keys, inv = np.unique(rgb.reshape(-1, 3), axis=0, return_inverse=True)
    lut = np.array([defs.get(tuple(int(c) for c in k), 0) for k in keys], dtype=np.int32)
    idx = lut[inv.ravel()].reshape(H, W)
    world = json.load(open(HERE / "cache" / "world.json"))
    return idx, {p["id"]: p for p in world["provinces"]}


def main():
    idx, prov = load()
    counties = sorted({p["county"] for p in prov.values() if p["region"] != "sea"})
    cnum = {c: i for i, c in enumerate(counties)}
    rng = np.random.default_rng(4)
    hues = rng.uniform(0, 1, len(counties))
    img = np.zeros((H, W, 3), dtype=np.uint8)
    img[:] = (18, 28, 46)
    for pid, p in prov.items():
        m = idx == pid
        if not m.any():
            continue
        if p["region"] == "sea":
            img[m] = (30, 58, 96)
        else:
            h = hues[cnum[p["county"]]]
            r, g, b = __import__("colorsys").hsv_to_rgb(h, 0.45, 0.55 + 0.25 * ((pid % 7) / 7))
            img[m] = (int(r * 255), int(g * 255), int(b * 255))
    # province borders
    edge = np.zeros((H, W), dtype=bool)
    edge[:, 1:] |= idx[:, 1:] != idx[:, :-1]
    edge[1:, :] |= idx[1:, :] != idx[:-1, :]
    img[edge] = (12, 12, 12)

    # county borders on top
    cid = np.zeros((H, W), dtype=np.int32)
    for pid, p in prov.items():
        cid[idx == pid] = cnum.get(p["county"], -1) + 1
    cedge = np.zeros((H, W), dtype=bool)
    cedge[:, 1:] |= cid[:, 1:] != cid[:, :-1]
    cedge[1:, :] |= cid[1:, :] != cid[:-1, :]
    cedge &= idx > 0
    img[cedge] = (255, 235, 120)

    im = Image.fromarray(img)
    dr = ImageDraw.Draw(im)
    labels = []
    for pid, p in prov.items():
        if p["region"] == "sea":
            continue
        labels.append((p["vp"], p["name"], p["x"], H - p["z"]))
    labels.sort(reverse=True)
    for vp, name, x, z in labels[:40]:
        dr.ellipse([x - 3, z - 3, x + 3, z + 3], fill=(255, 60, 60))
        dr.text((x + 5, z - 4), name, fill=(255, 255, 255))
    # every gazetteer town as a small dot to show naming targets
    for name, (lon, lat) in TOWNS.items():
        x, z = bm.lonlat_to_px(lon, lat)
        if 0 <= x < W and 0 <= z < H and idx[int(z), int(x)] > 0 and prov[idx[int(z), int(x)]]["region"] != "sea":
            dr.ellipse([x - 1, z - 1, x + 1, z + 1], fill=(120, 255, 140))
    out = ROOT / "docs" / "map_preview.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    print("wrote", out, im.size)


if __name__ == "__main__":
    main()
