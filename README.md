# Kernow 1642

A Hearts of Iron IV total conversion mod for the English Civil Wars, 1642–1651.

The map is the British Isles alone: 117 states, one per 1642 county
(40 English, 12 Welsh, 33 Scottish, 32 Irish), cut into 354 provinces and ringed by
123 sea zones.

* `descriptor.mod` — mod manifest
* `common/`, `history/`, `localisation/`, `map/` — the mod itself
* `tools/` — the Python pipeline that generates the map, states and localisation
* `docs/STAGE1_MAP.md` — how the map was built, its numbers and its known limitations
* `docs/STAGE1_DATA.md` — per-county population, manpower and ownership table

Regenerate everything with:

```
python3 tools/fetch_coastline.py
python3 tools/build_map.py
python3 tools/build_world.py
```
