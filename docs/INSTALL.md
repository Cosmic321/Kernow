# Installing and shipping the mod

## Player install

1. Copy the repository contents to
   `Documents/Paradox Interactive/Hearts of Iron IV/mod/kernow`.
2. Copy `kernow.mod` (the file of that name, not `descriptor.mod`) to
   `Documents/Paradox Interactive/Hearts of Iron IV/mod/kernow.mod`.
3. Launch Hearts of Iron IV, open the launcher's mod list and enable
   **Kernow: The Wars of the Three Kingdoms**.

Step 2 is not optional, and getting it wrong is the difference between the mod
working and a broken map. The launcher only reads `mod/*.mod` files, and the
`replace_path` lines in that file are what tell the game to drop vanilla's
states, countries, focus trees and technologies. A folder dropped into `mod/`
without the matching `.mod` file loads as a plain mod: vanilla keeps its 1936
content and the game ends up with two countries per province, two states per
province id, and a map that cannot be initialised. If `error.log` contains
`Both "Worcestershire" and "South Tyrol"`, or hundreds of `prov N has no
continent` lines, the `.mod` file is missing.
3. Start a new game and choose a bookmark:
   * *The Standard at Nottingham* — 22 August 1642, the war already begun.
   * *The Long Parliament* — 1 November 1640, the Bishops' Wars and the Irish
     rebellion still ahead.

The mod replaces thirty-two vanilla content folders outright (see `kernow.mod`), so
it cannot be combined with other total conversions; it can be combined with
cosmetic or music mods.

## Release checklist

```
python3 tools/build_map.py          # only if tools/data changed
python3 tools/build_countries.py
python3 tools/build_characters.py
python3 tools/gen_tech.py
python3 tools/fix_localisation.py   # rewrites every .yml with a UTF-8 BOM
python3 tools/validate.py           # must print "OK - no errors"
python3 tools/check_focus.py        # must print "all focus trees pass"
python3 tools/audit.py              # must print "OK - no content errors"
```

Then zip the folder, keeping `descriptor.mod` at the top level, and upload. The
workshop description should carry the bookmark names, the seven playable tags and
the known limitations.

## What is deliberately not included

* Music — no `.ogg` assets; the hook is a `music/*.asset` entry once audio exists.
* Loading-screen fonts or new UI skin — the mod uses the vanilla interface.
* Workshop-only metadata — the repository ships both `descriptor.mod` (inside the
  folder, read by the launcher's mod detail pane) and `kernow.mod` (outside it,
  read by the launcher's mod list, and the file that carries `replace_path`).

## Bisecting a load crash

If the game dies while loading and `error.log` has no error of ours left in it, the
next step is to halve the mod rather than read the log harder. Because every content
folder is listed in `replace_path`, **renaming a folder is the same as deleting it
from the game** — the folder arrives empty and the engine simply has no content of
that kind.

Copy the mod to a scratch folder first (`kernow_test`), then run these in order,
renaming back to `kernow` before each launch:

| Rename before launching | What a clean load proves |
|---|---|
**When it crashes, make the crash name the file.** Add `-crash_data_log` to the
launch options in Steam (right-click HOI4 → Properties → Launch Options:
`-debug -crash_data_log`). The next crash writes
`Documents/Paradox Interactive/Hearts of Iron IV/crashes/hoi4_*/meta.yml`, whose
last line is `LastRead: <file>` - the file the engine was reading when it died.
That single line is worth more than any log: the sixth log had 39,171 lines and
none of them was the last thing read.

**One 30-second experiment worth doing before anything else:** disable every DLC
in the launcher's playset and start the mod again. DLC content is mounted
separately from the base game and `replace_path` does not reach it; if the game
starts without DLCs, the culprit is a DLC file, and `tools/stub_from_log.py`
turns the next error log into same-named stub overrides for exactly those files.

| ~~`map` → `map_off`~~ **done** | **it still crashed, so the map is not the fault** — the run ends on vanilla's map complaining that our states claim provinces 1–387, which is the expected signature of the folder being gone. Do not test the map again |
| `gfx` → `gfx_off` | the fault is in a texture (loading screens, main menu, portraits, flags) rather than in data |
| `interface` → `interface_off` | the fault is in a `.gfx` sprite definition |
| `common/doctrines` → `doctrines_off` | the doctrine tree is the fault |
| `events` → `events_off` | an event is the fault |
| `common/national_focus` → `focus_off` | a focus tree is the fault |
| `common/characters` → `characters_off` | a character is the fault |

The `map` rung is spent: it crashed with the folder gone (Cycle 17 of
`docs/BUGCHECK.md`), so start at `gfx` and then `interface`. In every log so far the
crash lands after content has finished loading, which is where the UI textures and
the sprite atlas are built. If a rung does load cleanly, restore it and bisect
*inside* it — for `map/` the order would have been `definition.csv` +
`provinces.bmp`, `heightmap.bmp`, `terrain.bmp`, `rivers.bmp`/`trees.bmp`,
`default.map`, `strategicregions.txt` + `supplyareas.txt`, `positions.txt`,
`adjacencies.csv`, because that is the order the engine reads them. Note that
`gfx_off` also removes the loading screens and the main menu, so a clean load will
show vanilla's 1936 art: that is expected and is not a fault.

## Reading your `error.log`

The game writes `Documents/Paradox Interactive/Hearts of Iron IV/logs/error.log`.
Before reporting anything from it, check that the file named in the message is one
this mod actually ships:

* `history/states/1-bedfordshire.txt`, `338-Gloucestershire.txt` and the like are
  **not** Kernow's — this mod ships four regional state files
  (`01_england_states.txt` … `04_ireland_states.txt`). Those names come from an
  older build, or from a second state mod loading alongside this one. Delete every
  other mod that touches `history/states`, or start a fresh mod folder.
* `Malformed token` on a number above 526 is a vanilla province id belonging to
  another mod's states; this mod's provinces are numbered 1–526.
* `Both "Worcestershire" and "South Tyrol"`, `prov N has no continent` and
  `division_types has unknown token` are the signature of the `.mod` file being
  missing: vanilla's 1936 states, provinces and division-name files are loading
  beside ours. See the install steps above.
* `Unexpected token: max_provinces` means `map/default.map` is from 0.5.5 or
  earlier; the engine discards the whole file and the game crashes at the map.
* `Invalid trigger '='` on a `has_global_flag` line, `Unknown wargoal type: annex`,
  `Invalid trigger-type: is_at_war`, `Unknown modifier: planning_effect`, 584
  `Unexpected token: title` lines in `common/national_focus`, `Invalid effect` on
  every line of a `history/countries` file, `Unknown modifier: movement` (or
  `attack`) on a leader trait were all bugs of ours against 1.20, fixed in 0.5.9;
  if you see them you are running an older build. The `history/countries` files are
  bare bodies — the country tag comes from the file name, never from a
  `TAG = { }` wrapper.
* Still-plausible 1936 art (loading screens with a mark IV tank, the 1936 main
  menu) means the mod folder is installed without `kernow.mod`, or is from 0.5.8 or
  earlier: `gfx/loadingscreens` is in `replace_path` from 0.5.9, which is what
  removes the base game's 126 screens.
* `Unexpected token: <BOM>ideas` (an invisible byte before `ideas`) means
  `common/ideas/00_kernow_spirits.txt` from 0.5.9, whose byte order mark made the
  engine drop every national spirit. Fixed in 0.6.0.
* `MAP_ERROR: Palette in rivers.bmp is probably not correct` on 0.5.7 or 0.5.9 is
  the DEB header claiming 256 palette colours; 0.6.0 writes 0, which is what the
  engine expects. `Province N has TOO LARGE BOX` and `Map invalid X crossing` on
  any build before 0.6.0 mean the sea zones are too big or two provinces meet only
  at a corner - both are fixed in the 0.6.0 map, which `tools/validate.py` now
  refuses to build without.
* Six hundred lines from `portraits`, `common/ai_navy`,
  `common/factions`, `common/raids`, `common/operations`, `common/technology_sharing`,
  `common/military_industrial_organization`, `common/country_leader/00_traits.txt`
  or the vanilla decision files mean the build predates 0.6.0, which replaces all
  of those folders.
* `File exception! ... Exception in: , line: 524. Description: Could not open
  file: .  Reason: not found` means the build predates 0.6.1: `map/default.map`
  was missing its `adjacency_rules`, `ambient_object` and `seasons` keys, and the
  engine opens an empty path for each one it does not find. If it still appears on
  0.6.1 or later, the name in the message will no longer be empty - that is a file
  this install lacks, usually because the base game's `map/adjacency_rules.txt`,
  `map/ambient_object.txt` or `map/seasons.txt` is missing (verify the game files
  in Steam). Running with `-debug -crash_data_log` and reading `LastRead:` in
  `Documents/Paradox Interactive/Hearts of Iron IV/crashes/hoi4_*/meta.yml` names
  the last file the engine opened.
* **Expected in every log, on any build:** the voice-over DLC's duplicate sound
  names (`Sound with name 'bel_fr_idle_001' already added` and friends, ~544
  lines), `incorrect checksum for DLC`, the `GER_paratrooper_*.dds` duplicate
  textures, and the `equipmentdesigner/graphic_db` tag lines (~47). They come from
  base-game and DLC files; no mod can remove them without deleting the content
  they belong to.
* `Unknown trigger-type: GER` (or any tag) inside `common/ideas/*` means the build
  is **working as designed**: `common/ideas` is the one vanilla folder this mod
  may not replace, because the laws live in it (see below), so the ~168 lines the
  base game's national spirits produce stay in the log. Do not "fix" them.
* `Unexpected token: navy_morale_factor`, `Invalid subunit category`,
  `Malformed token: support_equipment`, `set victory points takes 2 parameters` and
  `has mismatched number of tracks and milestones` were bugs of ours against 1.20,
  fixed in 0.5.5; if you see them you are running an older build against the newer
  game.
* Temperature-interval, `bel_fr_idle_001 already added`, `aus_de_*`, `ui_raid_*`
  and DLC checksum messages come from the base game and its DLC. This mod ships no
  weather data, no sound files and no `.asset` files, so it cannot cause them.
* A genuine Kernow error names a file in `history/`, `common/`, `events/` or
  `localisation/` that exists in this repository. `python3 tools/validate.py`,
  `tools/check_focus.py` and `tools/audit.py` catch most of those statically.

`docs/BUGCHECK.md` Cycles 11 and 13 walk through two real logs line by line.

## Known limitations

| Limitation | Why | Workaround |
|---|---|---|
| The Air technology tab carries Siegecraft, not aircraft | a mod cannot remove UI tabs without shipping a replacement `interface/countrytechtreeview.gui`, so the dead Air tab is reused | none needed: there is no air war in 1642 |
| There is no air doctrine folder | `common/doctrines` is replaced outright and only the land and navy folders are defined | none needed: nothing flies, so nothing needs a doctrine about flying |
| No music | requires `.ogg` files | add tracks to `music/` and list them in a `.asset` file |
| Vanilla 1936 equipment still exists in the database | equipment archetypes cannot be deleted, only left unlocked | nothing unlocks them, so they never appear in production |

## Unattended testing

`python tools\autotest.py` (or `tools\autotest.bat`) launches the game, reads the
log, applies the mechanical fixes and relaunches, ~90 s per iteration. It needs the
game installed and closed, and nothing else. See `docs/AUTOTEST.md`; for a local
coding agent working the same loop, `AGENT.md` in the repository root.

