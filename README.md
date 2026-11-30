# Kernow: The Wars of the Three Kingdoms (1642–1651)

A total conversion for **Hearts of Iron IV 1.20.x** set in the English, Scottish and
Irish civil wars. The map covers **Great Britain and Ireland only** — 121 states,
387 land provinces, 130 sea zones.

```
descriptor.mod            mod manifest (inside the folder)
kernow.mod                launcher manifest + replace_path list (goes in mod/)
map/                      custom 2048x2048 map (provinces, heightmap, terrain, regions)
history/states/           121 county states, 1640 / 1641 / 1642 history
history/countries/        the seven factions
history/units/            historical orders of battle
common/ideologies/        five period ideologies (no fascism/democracy/communism)
common/characters/        69 leaders, generals, admirals and advisors
common/ai_templates/      the AI's period division templates (vanilla's are replaced)
common/country_leader/    advisor traits
common/unit_leader/       commander traits
common/doctrines/         five period grand doctrines, 26 subdoctrines
common/national_focus/    292 focuses across seven trees
common/decisions/         24 political actions
gfx/loadingscreens/       five real period paintings as loading screens
gfx/main_menu/            the frontend background (a sixth painting)
events/                   the war, the rebellion, the Covenant
tools/                    generators + three checkers
docs/                     player guide, design notes, stage tracker
```

## Status

| Stage | Content | State |
|---|---|---|
| 1 | Map: 121 county states, 518 provinces, VPs, resources, strategic regions | **done** |
| 2 | 7 factions, 5 ideologies, 69 characters, 39 advisors, 9 commander traits | **done** |
| 3 | Seven focus trees (292 focuses), 125 events, 15 news events, 24 decisions | **done** |
| 4 | 81 period technologies; tanks, aircraft and 1944 doctrines removed | **done** |
| 5 | 9 pike-and-shot units, 8 equipment types, era org/speed/supply, war weariness | **done** |
| 6 | War declarations, AI, art, 5 doctrines, 6 cosmetic tags, 160 ship names | **done** except music |

Run `python3 tools/validate.py`, `python3 tools/check_focus.py` and
`python3 tools/audit.py` before shipping; all three currently report no errors
(121 states, 518 provinces, 69 characters, 39 advisors, 7 countries, 292 focuses,
125 events, 85 divisions, 20 ships, 81 technologies, 5 grand doctrines with 13
tracks and 26 subdoctrines, 10 AI division templates).

New to the mod? Start with **`docs/GAMEPLAY.md`** — a player's guide to the seven
factions, the doctrine system, the cabinet and the historical timeline. Recent
changes are in `CHANGELOG.md`.

Known limitations (and the workaround for each) are listed in `docs/STAGES.md`:
music needs `.ogg` assets that cannot be generated here, and the Air technology tab
holds the Siegecraft tree rather than aircraft because a mod cannot delete GUI tabs
without shipping a replacement `countrytechtreeview.gui`. The army and navy doctrine
tabs now carry period doctrines of their own.

## Installing

1. Copy this folder to `Documents/Paradox Interactive/Hearts of Iron IV/mod/kernow`.
2. Copy `kernow.mod` to `Documents/Paradox Interactive/Hearts of Iron IV/mod/kernow.mod`
   — it carries the `replace_path` list, without which vanilla's 1936 content
   loads on top of ours.
3. Enable **Kernow: The Wars of the Three Kingdoms** in the launcher.
4. Start a new game and pick *The Standard at Nottingham* (22 August 1642) or
   *The Long Parliament* (1 November 1640).

## Rebuilding the generated content

Everything under `map/`, `history/states/`, `history/units/`, `common/characters/`
and the map/character localisation is **generated** from `tools/data/*.py`:

```bash
pip install numpy pillow
python3 tools/build_map.py          # map binaries, definition.csv, states, regions
python3 tools/build_characters.py   # characters, portraits, flags
python3 tools/build_countries.py    # country history, OOBs, country localisation
python3 tools/fix_localisation.py   # UTF-8 BOM for every .yml
python3 tools/validate.py           # static checks (exit 1 on error)
```

Edit the data files, never the generated output — the next build overwrites it.

## Design decisions

* **One state per historic county, with the requested large-county exception.**
  Yorkshire is split into its three ridings and Inverness-shire into north and
  south, giving 42 English and 34 Scottish states (total 121 including the Isle of
  Man, which is a separate lordship and a real naval prize). Set `split` in
  `tools/data/counties.py` back to 40/33 if you want the strict county count.
* **Population, not fantasy manpower.** Every state carries an estimate of its
  1642 population; state manpower is 18% of that (men of military age). England
  and Wales total 4.9 m, Scotland 0.84 m, Ireland 1.88 m — 1.25 m manpower in
  total, so a 5% recruitment law yields about 60,000 men under arms, which is the
  right order of magnitude for 1642–46.
* **Both English parties core every English state**, exactly like a vanilla civil
  war, so occupation and re-occupation behave properly.
* **Ireland changes hands on 23 October 1641**, not 1642: the state history has a
  separate date block for the rebellion.
* **Resources are relocalised, not replaced** (steel → iron, tungsten → saltpetre,
  chromium → tin, aluminium → copper, oil → timber, rubber → hemp) because resource
  *types* are hardcoded. See `docs/MAP.md`.
* **The 1640 bookmark is a political standoff**, not a second civil war: the
  factions already exist as power blocs and the shooting starts in 1642. The
  Confederate and Royalist-Scottish tags are dormant until their events.

## Known limitations (honest list)

* The map is **generated**, not hand-painted. Shapes are Voronoi counties on a
  coarse coastline; it is recognisable and geographically sane but not survey
  accurate. Rivers are flat (no river combat penalty yet) and the relief shading
  is procedural. Validate in the map editor before release.
* Advisors are not implemented yet: HOI4 advisors need idea tokens, which arrive
  with the political mechanics in Stage 5.
* Technology is still vanilla until Stage 4, so units use 1936 equipment names.
* Nothing has been loaded in the actual game yet in this environment — the
  validator catches syntax and reference errors, not runtime behaviour.

## Roadmap

Stages 3, 4 and 5 are complete and Stage 6 is nearly done: seven focus trees (292 focuses), 81 period technologies, nine period sub-units and eight equipment types, 125 events and 24 decisions, five real period paintings for the loading screens plus a main-menu background, 21 real portraits, and the AI's own division templates. What is left is music — which needs `.ogg` tracks that cannot be generated here — and a per-county second pass on the orders of battle. The whole list is in docs/STAGES.md.
focuses per branch, four mutually exclusive decision points per tree, merge and
cross-branch links, and a self-check table for every tree. See `docs/STAGES.md`.
