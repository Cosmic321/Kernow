# Stage 1 — The map

Generated files, and the short answer to "how was this made and what is wrong with it".
Everything below is produced by two scripts and is safe to regenerate:

```
python3 tools/fetch_coastline.py     # once: Natural Earth 1:10m coast -> tools/cache/coastline.json
python3 tools/build_map.py           # map/*.bmp, definition.csv, strategic regions, weather, ...
python3 tools/build_world.py         # history/states/*, localisation, roads, straits, docs/STAGE1_DATA.md
python3 tools/preview_map.py         # docs/map_preview.png (diagnostic render, not shipped in the mod)
```

## What ships

| Path | Contents |
|---|---|
| `map/provinces.bmp` | 2048×2048 24-bit RGB, one unique colour per province |
| `map/definition.csv` | 477 rows, CRLF, `id;r;g;b;type;coastal;terrain;continent` |
| `map/terrain.bmp`, `heightmap.bmp`, `world_normal.bmp`, `trees.bmp`, `rivers.bmp` | 8-bit / 24-bit maps as the engine expects |
| `map/continent.txt`, `map/default.map` | continent definition, map manifest |
| `map/strategicregions/00_ecw_strategic_regions.txt` | 16 strategic regions (12 land, 4 naval) |
| `map/adjacencies.csv`, `map/adjacency_rules.txt` | 7 crossings (Solent, Menai, Clyde, Cromarty, Humber, Deal roads, North Channel) |
| `map/railways.txt` | 23 "roads" — the engine's railway graph, used as post roads |
| `map/buildings.txt`, `map/unitstacks.txt`, `map/supply_nodes.txt`, `map/weatherpositions.txt` | engine furniture |
| `history/states/*.txt` | 117 states, one per 1642 county |
| `localisation/english/ecw_states|provinces|victory_points_l_english.yml` | names and victory points |

## Projection and scale

Equirectangular, centred on 4.30° W / 55.40° N (the centroid of the British Isles),
160 px per degree of latitude. At 55° N that is **1.44 px per km**, so the 2048 px
canvas covers roughly 1,420 km east–west and 1,420 km north–south: the whole map is
Great Britain and Ireland plus their home waters, and nothing else. 160 px/degree
also keeps every province bounding box under the engine's map/8 = 256 px limit.

Natural Earth **1:10m** coastline (public domain) is rasterised with an even-odd
scanline fill; Douglas–Peucker at 0.002° (~220 m) keeps the Thames estuary, the
Solent, the Humber, Strangford Lough and the sea lochs without bloating the cache.
The Isle of Man and the Channel Islands are deliberately excluded — they are Crown
dependencies outside the 1642 county set — so they are water in this build.

## Provinces and states

| | Counties = states | Provinces |
|---|---|---|
| England | 40 | 162 |
| Wales | 12 | 27 |
| Scotland | 33 | 76 |
| Ireland | 32 | 89 |
| **land total** | **117** | **354** |
| sea zones | — | 123 |
| **grand total** | | **477** |

Every province is named after a real town. `tools/ecw_towns.py` is a hand-built
gazetteer of ~430 period towns (England, Wales, Scotland including the Hebrides,
Orkney and Shetland, and all 32 Irish counties). Each named province gets one site
at its town's coordinates, snapped onto the nearest land pixel, and owns the land
around it in an additive weighted Voronoi diagram. **A town therefore always sits
inside the province that carries its name** — 335 of 357 towns verify directly
(the rest are coastal towns whose raw coordinate is a pixel offshore).

Province *sizes* are controlled by a weight solved per **county**, not per
province: the towns of a county together claim pixels in proportion to the county's
real area (`AREA_KM2` in `tools/ecw_counties.py`, total 312,880 km² against the true
~315,000). Yorkshire ends up ~14,500 km² against a true 15,000; Rutland ~330 km²
against 390. Small counties that would otherwise be swallowed (Middlesex, Rutland,
Clackmannan) are protected by the same solve plus a speck-absorb pass, and any
county still far over its share gives up its outermost pixels to its neighbours.

Province sizes after the build: median 1,558 px (~750 km²), minimum 192 px
(Uppingham), maximum 10,038 px (Fort William — a Highland parish grouping).

Victory points: London 20, York / Oxford / Edinburgh / Dublin 10, Kilkenny 8,
Bristol 8, Norwich 6, then 5 for Newcastle, Hull, Glasgow, Limerick, Chester,
Exeter, Plymouth, etc. 311 of 354 provinces carry a VP; the 43 without one are the purely rural tail (Harrow, Skipton, Uppingham …).

## Sea

123 sea zones, one per ~200 px hexagon of open water, relaxed with three Lloyd
iterations so they are compact blobs rather than slivers. Zones are named after the
nearest of 190 named British waters (North Sea, Dogger Bank, The Wash, Solent,
Bristol Channel, St George's Channel, North Channel, Hebrides, Malin, Fastnet …),
with compass qualifiers when a large water needs several zones. Open ocean beyond
1.45° from any named water becomes **"Western Ocean"**, the seventeenth-century
name, and repeat zones legitimately share it.

Seven crossings are written to `adjacencies.csv` using the engine's `sea` adjacency
type with the sea province in the `through` column: the Solent ferry, the Menai
Strait, the Firth of Clyde, the Cromarty Firth, the Humber ferry, the Deal roads and
the North Channel. They are what lets armies hop the water without a navy in the
first weeks of the war.

## States, regions, weather, roads

* 117 states, ids 1–117 in county order, `STATE_<id>` localisation, one per county.
* `manpower` per state comes from the population table (see below); `local_supplies`
  from population; `infrastructure` 1–3 (London 3, the two trunk-road counties and
  the largest towns 2, everywhere else 1 — turnpikes are a century away);
  naval bases level 1–3 in coastal provinces with a victory point.
* 16 strategic regions: Northern England, The Midlands, East Anglia and the Fens,
  London and the Home Counties, Wessex and the West, Wales, The Scottish Lowlands,
  The Scottish Highlands, Ulster, Connacht, Leinster, Munster; naval: The North Sea,
  The English Channel, The Irish Sea, The Western Ocean.
* Weather: twelve monthly blocks with a British seasonal temperature/rain/snow/mud
  profile, so winter mud and summer campaigning matter from day one.
* 23 road routes at level 1 (post roads) and 2 (the Great North Road, Watling
  Street, the Bristol and Chester roads) written as BFS paths over land adjacency
  into `railways.txt`.

## Manpower model

`manpower = round(population × 0.26, -100)`. 0.26 is the share of a pre-industrial
population that is adult male (roughly 16–60). HOI4 multiplies a state's pool by
the conscription law, so a wartime law of ~10% puts about **120,000 men** under arms
in England and Wales at the 1644–45 peak, which matches the historical figure, out
of a national pool of about **1.25 million**. The full table is in
`docs/STAGE1_DATA.md`.

| | Population c.1642 | Manpower pool |
|---|---|---|
| England | 4,573,000 | 1,189,000 |
| Wales | 248,000 | 64,000 |
| Scotland | 992,000 | 258,000 |
| Ireland | 1,680,000 | 437,000 |
| **total** | **7,493,000** | **1,948,000** |

## Deliberate deviations and known limitations

1. **County boundaries are cartogram-accurate, not surveyed.** Cells follow town
   positions and each county's true area, which reproduces the shape of England
   well at 1.4 km/px but not to the field boundary. Border towns can fall a few
   kilometres on the wrong side of a county line; that is invisible at map scale
   and does not affect state membership (membership is decided by the county table,
   not by geometry).
2. **The Thames is not navigable.** Natural Earth cuts the estuary at about
   Tilbury, so **London is an inland province** with no naval base. Parliament's
   fleet must base at Dover/Chatham or the Thames Estuary zone. Fixing this means
   carving a two-pixel channel up to London Bridge in a later stage; it is not in
   this build.
3. **No rivers.** `rivers.bmp` is flat. River crossings, bridge battles and the
   Severn/Trent barriers arrive with the terrain and combat work in Stage 4–5.
4. **Isle of Man and Channel Islands are water**, as noted above.
5. **Sea zones are ~120 km across** because the engine caps a province bounding box
   at 1/8 of the map. Naval warfare will therefore be fought between large sea
   zones, closer to HOI4's North Sea than to a 17th-century chart.
6. **Adjacency typing is unverified in game.** The seven crossings use the `sea`
   type; if the engine rejects them the symptom is a map load error naming
   `adjacencies.csv`, and the fix is to re-type them as `impassable` or remove them.
   This is on the Stage 6 bug-check list.
7. **No straits around Ireland's coast** beyond the North Channel: the Irish Sea is
   crossed by sea zone, not by ferry.

## Validation status

* `provinces.bmp` ↔ `definition.csv`: 477 ids, no gaps, unique colours.
* 0 geometry warnings: no province bbox over 256 px, no province under 8 px, no
  diagonal X-crossings, no sliver sea zones, one empty sea cell dropped.
* 117 states cover all 354 land provinces; no province appears in two states; every
  province belongs to a strategic region.
* The map has **not** yet been loaded in a running copy of HOI4; a load test is the
  first item of the Stage 6 bug-check list.
