# Changelog

## 0.8.0 - rebuilt as a core mod and four add-ons

Every build since round four has died at the same address (`0x…03BD`) while
initialising the game. Fixing the errors the logs named did not move it, and
neither did rebuilding the map on the real coastline in 0.7.0. So this version
changes what every one of those builds had in common.

### The map is now the base game's size

Every Kernow map so far was 2048 × 2048. The base game's is 5632 × 2048, and
every map texture the mod does not ship (`map/terrain`, the colour and water
maps, the city lights) is made for that size. The map is now 5632 × 2048 with
the islands in the middle:

* `provinces`, `heightmap`, `terrain` and `rivers` 5632 × 2048,
  `world_normal` 2816 × 1024, and `trees` 1650 × 600, all at the base game's sizes;
* 398 land provinces (the same counties and coastline as 0.7.0) and 826 sea zones;
* every province's bounding box is under the engine's 256 px limit. 0.7.0's open
  sea zones went over it, which is the `TOO LARGE BOX` warning;
* two new sea regions for the open water: 17 *The Western Ocean* and
  18 *The German Ocean*;
* all state, building, port, victory-point, railway, supply, airport and army
  references moved to the new province ids, and checked against the new map.

### A core that runs on the base game's systems

The mod is split in five, so that the first launch carries as little of our own
content as possible, and so that a crash names the part that causes it:

* **Core** (`Kernow: The Wars of the Three Kingdoms`, the repository root): the
  map, 121 states, the seven countries, 45 rulers, generals and admirals, the five
  creeds and the two bookmarks. Technologies, doctrines, units, equipment, laws,
  national spirits and advisor traits are the base game's own. The starting armies
  are the same regiments in base-game infantry, cavalry and artillery, without
  fleets. `replace_path` drops from 27 folders to 15.
* **Armies of 1642** (`addons/kernow_armies`): units, equipment, the
  technology tree, AI templates, the 1642 regiments and fleets, ship and division
  names.
* **Doctrines of 1642** (`addons/kernow_doctrines`).
* **Politics of 1642** (`addons/kernow_politics`): focus trees, events,
  decisions, laws and spirits, advisors, traits, cosmetic names, AI plans, and the
  blank copies of the base game's scripted triggers and effects.
* **Menu and Loading Screens** (`addons/kernow_frontend`).

Each add-on is its own mod, with a `dependencies` line naming the core and a
`.mod` file for the launcher in `addons/`. Install and test order are in the
README.

### Other changes

* **The doctrine add-on no longer redefines the base game's doctrine folders.**
  `common/doctrines/folders/00_kernow_folders.txt` defined `land` and `naval`
  under a different file name from the base game's. `replace_path` does not reach
  that subfolder, so both definitions loaded. The file is gone, and the 1642
  grand doctrines now sit in the base game's own folders.
* **Four names were shared between two game databases.** They are renamed on the
  doctrine and opinion side:
  * subdoctrine `kw_siege_train` (also an Armies unit) is now `kw_sd_siege_train`;
  * `kw_ordnance_train` and `kw_fire_ships` (also technologies) are now
    `kw_sd_ordnance_train` and `kw_sd_fire_ships`;
  * opinion modifier `kernow_covenant_bond` (also a national spirit) is now
    `kernow_covenant_bond_opinion`.
* **Ideologies** are rewritten in the shape of the base game's: each has
  `dynamic_faction_names` (with localisation) and an AI flag (`ai_neutral` or
  `ai_democratic`), as the base game's four do.
* **`common/countries/colors.txt`** is new. `common/countries` is a replaced
  folder, which hid the base game's copy, so the core now ships one for all 57
  tags.
* **Dropped**:
  * `common/achievements.txt`, an empty override of an engine database;
  * the frontend overrides (`base_backgrounds.txt`, `small_background.gfx`), which
    are now only in the optional Menu add-on.
* **Characters**: the core's copy keeps rulers, generals and admirals without
  add-on traits. Politics ships the full files (traits and advisors). The ten
  advisor-only characters that the country histories used to recruit are now
  recruited by a Politics `on_startup` action, so the core's and the Armies
  add-on's country histories name only characters the core defines.
* `docs/INSTALL.md` and the README are rewritten for the new layout. The old map
  previews (`docs/map_preview_*.png`) are removed, and `docs/previews/map.png` is
  redrawn from the new map.

Untested in the game. Start with the core alone.

## 0.7.0 - a new map

The map is rebuilt from scratch on the real geography of the British Isles.
Preview: `docs/previews/map.png`.

- **Coastline:** Natural Earth 10 m land and minor islands (public domain),
  projected onto the same 2048 x 2048 map. Orkney, Shetland, the Hebrides,
  Skye, Mull, Islay, Arran, Anglesey, Man and Wight are all real islands now.
  Islands under about 75 km2 are left out, and lakes are filled.
- **Counties:** the same 121 states with the same ids, names, owners, cores,
  manpower and buildings. Each is grown from its historic county's
  approximate centre, sized by its approximate historic area.
- **Provinces:** 499 (393 land, 106 sea), each one contiguous, with no
  X-crossings. Land provinces per county are as before, and every land
  province keeps one of the old province names. Sea provinces are smaller
  near the coast.
- **Relief and terrain:** a new heightmap from the main uplands (Highlands,
  Southern Uplands, Lakes, Pennines, Wales, the moors, and the Irish
  mountains), with 21 mountain, 64 hills, 3 forest and 2 marsh provinces.
  `world_normal.bmp` is now half the map size, as the engine expects.
- **Every coordinate file is regenerated** in one convention (z measured from
  the bottom of the map): `positions.txt`, `unitstacks.txt`, `buildings.txt`
  (all building types, with ports facing their sea province) and
  `weatherpositions.txt`. The old `buildings.txt` and `positions.txt` measured
  z from the top, which put every building in the wrong place.
- **Supply:** 121 supply hubs (`supply_nodes.txt`, one per county seat) joined
  by 115 roads (`railways.txt`). Both files were empty before.
- **Other files:** 11 island straits in `adjacencies.csv`. The 16 strategic
  regions are reassigned; the four sea regions now follow the real seas. One
  airport and rocket site per county seat. An empty `ambient_object.txt`, so
  the base game's 1936 objects are not placed off the map. `rivers.bmp` uses
  white for land and grey for sea.
- **History:** `history/states` and `history/units` point at the new province
  ids. Ports, forts, victory points and starting armies stay in their own
  county, at the new province nearest the old one. The old Anglesey fort that
  sat on a province outside Anglesey is fixed.

## 0.6.16 - stop emptying the AI databases

0.6.15 loaded (its bookmark and Mexico fixes show in the log) and still crashed
at `0x…03BD`; the flags are ruled out too (crashed with `gfx/flags` renamed).
The 0.6.6 bisect found that this crash depends on the replace_path set: with
no replacements the game gets further and dies somewhere else. Several
replacements still left an engine database completely empty: every
`common/ai_equipment` file was hidden or blanked, including the generic
`generic_naval.txt`, so the AI had no equipment-design roles at all. The
crash meta keeps naming the equipment-designs file.

- No longer replaced, and their 122 blank stubs deleted: `common/ai_equipment`,
  `common/ai_strategy`, `common/ai_strategy_plans`, `common/ai_navy`,
  `common/ai_faction_theaters`, `common/scorers`,
  `common/military_industrial_organization` (and its `organizations` and
  `policies`), `common/peace_conference/ai_peace`, `common/scripted_guis`. The
  base game's versions load again. Expect error lines about 1936 tags from
  them; those are harmless.
- `common/ai_strategy/kernow_ai.txt` (the mod's own AI weighting) is kept.
- 28 replace_path entries remain, all for folders the mod fills itself or
  whose 1936 content is purely tag-specific.

## 0.6.15 - every state had no owner

- **Main crash suspect.** None of the 121 states had an undated owner: each
  state's history began with `1640.11.1 = { owner = X add_core_of = X }`. The
  base game always gives a state an undated `owner =`, and a state with no
  owner is a known crash at game initialisation. This has been the case since
  the map was first generated, which fits a crash that survived every other
  change, including removing the map folder. The 1640 owners and cores are now
  undated; the `1642.8.22` blocks are unchanged.
- The two bookmarks now list their countries with ideologies, as the base
  game's bookmarks do. The 1640 bookmark lists only the four countries that own
  land in 1640 (ROY, ENG, SCO, IRL).
- ENG, IRL, ROY and SCO now load their 1642 armies in a `1642.8.22` block, like
  IRE, SCT and ULS already did, so the 1640 start does not place 1642 regiments
  in provinces their country does not yet own.

## 0.6.14

- Crash suspect: each of the five ideologies had a single type with the same
  name as the ideology itself (`covenanter = { types = { covenanter = { } } }`).
  The base game never does this; its fascist type is called `fascism_ideology`
  for this reason. A character's `ideology = covenanter` could resolve to the
  ideology instead of a type. The types are now `<ideology>_creed`, the seven
  country leaders use them, and they have localisation. `ruling_party` and
  `has_government` still take the ideology names.
- Crash suspect: the seven starting armies in `history/units/` were each
  wrapped in a `TAG_1642 = { ... }` block. An order-of-battle file must have
  `division_template`, `units` and `instant_effect` at the top level, so the
  game was not reading them as intended. The wrapper is removed.
- Crash suspect: all 20 starting ships used `definition = ship_hull_light_1`.
  `definition` takes a ship unit type, not a hull, so each ship had no valid
  type. They are now `definition = destroyer`, keeping the `Frigate` design on
  `ship_hull_light_1` that each country's history creates.
- Blank-override the base game's `MEX_scripted_effects .txt` (the file name
  contains a space; 26 error lines).

## 0.6.13

- Blank-override the base game's country-specific scripted effects, triggers
  and localisation files (109 files, e.g. `JAP_scripted_effects.txt` and
  `FR_SCRIPTING_FULL_AUTOMATED.txt`). They referenced 1936 tags, focuses and
  ideas and produced about 9,000 error lines in 0.6.12.
- Keep the generic files (`00_scripted_effects.txt`, `00_scripted_triggers.txt`,
  `00_scripted_localisation.txt`, `diplomacy_scripted_triggers.txt`,
  `laws_war_support.txt`, `zz_debug_effects.txt`) from the base game. Vanilla
  factions, medals, raids and peace files need their triggers.

## 0.6.12

- Restore the base game's scripted triggers, scripted effects and scripted
  localisation. The mod no longer replaces those folders, and its 86 blank stubs
  are gone. Vanilla factions, unit medals, raids, operations and peace files call
  triggers such as `is_controlled_by_ROOT_or_ally`. With the stubs those calls
  were undefined, which caused about 1,500 "Unknown trigger/effect" errors.
- Ship 1642 regiment name lists (`common/units/names_divisions`) for the seven
  countries, with Foot and Horse groups. Hide vanilla's 1936 division name lists
  (about 1,060 error lines).
- Hide vanilla's 1936-specific balance-of-power files (`common/bop`) and
  equipment name lists (`common/units/names`).
- Empty `common/achievements.txt` again. Every vanilla achievement is keyed to
  1936 countries (367 error lines).

## 0.6.11 — the flags, the naval focus icons, and the doctrine regression

The 19:24 crash is unchanged: `0x…03BD`, `PHYSFS_swapULE64 (+921293)`, in a loader
thread, after `equipment_designs.txt`. The 0.6.10 fixes loaded (the log is 6,043
lines now that vanilla's portraits, traits and factions are back), but none of
them was the crash. The crash has been identical in every run since round four,
including the one with the map folder removed. So it comes from content that
never changed between those runs.

### Flags: wrong format, and two of three sizes missing

All 78 flags were 24-bit TGAs with no alpha channel, and only the large size
(82x52) existed. HOI4 flags are 32-bit TGAs in three sizes: `gfx/flags`,
`gfx/flags/medium` (41x26) and `gfx/flags/small` (10x7). The game packs every flag
into texture sheets in a loader thread right after the database loads, which is
where the crash happens, and a 24-bit image read as 32-bit runs past its own data.

Every flag is now an uncompressed 32-bit BGRA TGA with bottom-left origin, the
format Photoshop and GIMP export, in all three sizes (234 files). The 69 portraits
got the same encoding. The decoded pixels are identical to the old files; only
the encoding changed.

### Naval focus icons

0.6.7 swapped `GFX_goal_generic_navy_effort` for `GFX_goal_generic_navy_anchor`,
which does not exist either: 11 "Missing icon for focus" lines in the Parliament
tree. They now use `GFX_goal_generic_construct_naval_dockyard`.

### Doctrine change from 0.6.7 reverted

Replacing the doctrine subfolders did not remove vanilla's naval subdoctrines:
they come from DLC files a mod cannot hide. It only removed the tracks they belong
to, which took the "Subdoctrine ... has no track assigned" lines from 8 to 34.
The seven doctrine `replace_path` entries and the empty air folder are gone (39
entries remain). The 8 special-forces lines were there even in the run with no
`replace_path` at all.

## 0.6.10 — the start date, the capitals, and the dynamic tags

The 04:42 crash files (`exception.txt`, `meta.yml`) show the same crash as every
full-mod run since round four: `0x…03BD`, `PHYSFS_swapULE64 (+921293)`, in the
loader thread, right after `session_persistence/equipment_designs.txt`. It happens
whether that file holds the player's designs (line 9) or is empty (line 1). So the
designs are not the cause; the crash is the next step, where the game builds its
starting world from the history files.

### The game built its world in 1936

The mod never set `NDefines.NGame.START_DATE`, so it stayed at vanilla's
1936.1.1. By 1936 the ruling-party leaders of four countries have expired: Pym
(1643), Charles I (1649), Montrose (1650) and Argyll (1661). The engine then
generates replacement leaders, drawing their faces from the `portraits` database,
which up to 0.6.8 was an empty folder. New
`common/defines/00_kernow_defines.lua` sets `START_DATE = "1640.11.1.12"` (the
earliest bookmark) and `END_DATE = "1700.1.1.1"`.

### Every capital was a province ID

`capital =` in country history takes a **state** ID. All seven files gave a
province ID instead. England's `capital = 69` pointed at North Inverness-shire, a
Covenanter state, and the other six (`308`, `289`, `200`, `173`, `370`, `91`)
pointed at states that do not exist or are not theirs. They are now London (state
22), Oxford (28), Edinburgh (66), Aberdeen (55), Dublin (97), Kilkenny (102) and
Londonderry (120). Each is owned by its country on the 1642 date.

### Armies of countries that do not exist yet

With the world now built in 1640, IRE, SCT and ULS own no state at the start, yet
their history files loaded their armies unconditionally. Their orders of battle
now load in a `1642.8.22 = { load_oob = ... }` block instead.

### Dynamic tags

`replace_path="common/country_tags"` also hid the base game's `D01`-`D50`, the
pool of dynamic tags the engine uses for civil wars, collaboration governments and
released countries. They are now declared in
`common/country_tags/01_kernow_dynamic_tags.txt`, with a country file for each.

### Two more vanilla overrides removed

* `common/technology_tags/00_technology.txt` replaced the base game's file of the
  same name with a cut-down copy written for an older version. Every 1.20
  technology category and folder it omitted was missing (the log's "Unknown
  technology category" lines). The mod's techs only use 8 standard categories and
  8 standard folders, so the copy is deleted and vanilla's file loads again.
* `common/achievements.txt` blanked the achievements list; deleted.

## 0.6.9 — stop emptying the databases the engine reads

The 04:42 log (971 lines) confirms both 0.6.8 fixes. The ten error lines are gone,
and nothing left in it names a Kernow file. The game still dies right after
its post-load checks, with no error line, which points to the engine itself
reading something that is missing.

### Map: airports and rocket sites

`map/airports.txt` and `map/rocketsites.txt` were never shipped, so the base game's
copies loaded. They name a 1936 province for each state (state 1 -> province
#11666, and so on up to #13,000) on a map with 518 provinces. Both files are now
generated for the 121 states, using each state's victory-point province.

### Folders no longer replaced (19)

Earlier rounds replaced these folders, or blanked their files by name, to cut error
lines. Each one left the engine with an empty database it reads on its own:

* `portraits` - the random-portrait pools the game draws from when it creates a
  character without a picture;
* `common/unit_leader` plus the blank `00_traits.txt` stub (the mod's own
  `kernow_traits.txt` says vanilla's traits are meant to stay);
* `common/autonomous_states`, `common/operations`, `common/intelligence_agencies`,
  `common/intelligence_agency_upgrades`, `common/raids`, `common/bop`,
  `common/technology_sharing`, `common/special_projects`,
  `common/peace_conference/cost_modifiers`;
* `common/factions`, `common/factions/templates` and the three blank faction-goal
  stubs - the focus trees call `add_to_faction` and every ideology can create
  factions, but even the generic template had been blanked;
* `common/collections`, `common/unit_medals`, the seven blank `common/ai_navy/goals`
  stubs;
* `common/units/names`, `names_divisions`, `codenames_operatives`,
  `names_railway_guns`.

Their vanilla files mention 1936 tags and log errors for them. An error line is
harmless; an empty database is not. 46 `replace_path` entries remain.

### Doctrines

0.6.7 replaced the vanilla doctrine folders, which removed vanilla's `air`
folder. `00_kernow_folders.txt` now defines an empty `air` folder alongside
`land` and `naval`, in case the engine or the GUI looks it up by name.

## 0.6.8 — repository cleanup, and two errors in our own laws

* `AGENT.md`, `RUN/`, `tools/` and `docs/AUTOTEST.md` removed: the repository now
  holds the mod itself, plus the docs and this changelog.
* The 04:37 log (981 lines, down from 24,098) has 7 errors in a Kernow file:
  `unit_limit_law_bonus` is not a modifier in 1.20, so it has been dropped from the
  mobilisation laws in `common/ideas/00_kernow_laws.txt`.
* Vanilla special projects add `special_project_consumer_costs_low/medium/high` as
  timed ideas. Those ideas lived in the vanilla ideas this mod replaces, so they are
  now defined in `00_kernow_laws.txt`.

## 0.6.7 — the 07:51 crash: blanked inlay windows, and replace_path is not recursive

The crash uploaded from 30 Nov 07:51 (`0x…BECD2304`, 24,098 log lines,
`LastRead: common/national_focus/australia_taog.txt (49)`) is the
`--bisect-replaces` run with **no** replace_path at all: vanilla `1-France.txt`,
the vanilla decisions and the vanilla focus trees all load, and ENG/IRE/SCO are
duplicate tags. The last line before the access violation is

```
Focus inlay window ast_right_vs_left_campaign_inlay_window not found in database
```

The vanilla Australian tree asks for an inlay window that the mod had blanked with a
same-name stub, and the engine dereferences the missing window. The three
inlay-window stubs (`ast_right_vs_left_campaign`, `jap_imperial_influence`,
`cze_industry_focus`) are deleted. With replace_path on they did nothing (the folder
is already hidden); with it off they crash the game.

### replace_path does not reach subfolders

The real-config log (`RUN/020`) still loaded 1,670 lines' worth of vanilla
`common/military_industrial_organization/organizations` (MIOs whose `include`d
generic MIOs and parent traits had been stubbed away) and vanilla
`common/doctrines/subdoctrines/land` ("Subdoctrine marines_1 has no track
assigned"). Ten new entries, each with a placeholder folder (65 in all):
`common/military_industrial_organization/{organizations,policies}`,
`common/doctrines/{folders,grand_doctrines,tracks,subdoctrines}` and
`common/doctrines/subdoctrines/{land,naval,air}`.

### Also

* `common/scorers/country/ai_decryption_scorer.txt` defines
  `ai_decryption_target_scorer` again. The engine looks it up by name ("non existing
  country scorer"), so the blank stub left it with nothing;
* `kw_ordnance` and `kw_siege_train` are line battalions in the regiments grid, so
  `group = infantry` instead of `support` (which also needs `support` in the type
  list);
* four focuses gave `cavalry_equipment`, which does not exist. They now give
  `kw_swords_and_pistols`;
* 65 "Missing icon shine" lines: `GFX_goal_generic_army_effort`, `navy_effort` and
  `army_doctrine` are not vanilla sprites. They are now `allies_build_infantry`,
  `navy_anchor` and `army_doctrines`.

## 0.6.6 — vanilla runs, so the mod is the problem: the laws are ours now

The control run is the news: `--no-mod` reached the main menu and stayed there for
150 seconds. **The game, the drivers and the installation are fine.** Everything
that has crashed for eight rounds is inside this mod.

The replace_path bisect then showed the shape of it. With all 55 replacements the
mod dies at `0x7FF6BECD03BD` after 6,235 log lines; with none of them it dies at
`0x7FF6EBCD2304` after 24,098 - so the replacements change *which* crash happens,
and half-and-half subsets kept flipping between the two. (The "fatal entry:
common/ai_equipment" printed by the previous build was an artefact: that bisect
treated "crashed" as evidence without checking *where* it crashed. It now compares
crash fingerprints, and says so plainly when every subset crashes.)

### What was left standing

`common/ideas` was the one folder we deliberately did **not** replace, because the
economy, trade and recruitment laws live in it. But the mod replaces
`common/scripted_triggers`, `common/scripted_effects` and
`common/scripted_localisation` - and the vanilla ideas call into exactly those. Left
in place, they are 580 error lines *and* a pile of calls to scripted triggers and
effects that no longer exist, evaluated at game initialisation.

So the laws are restated in `common/ideas/00_kernow_laws.txt` (21 laws: economy,
trade, mobilisation, both spellings of the ids that differ between versions) and
`replace_path="common/ideas"` joins the list - 55 entries. The vanilla ideas, their
dangling triggers and their 580 error lines are gone.

The law blocks were taken from Kaiserreich's `00 Laws.txt`, which is the same
approach every total conversion takes: keep the ids the history files use, drop the
`on_add` effects, availability triggers and country-specific modifiers.

### Tools

* `--no-mod` control run (vanilla, no mods at all);
* `--bisect-replaces` compares crash fingerprints instead of merely crashing;
* `--bisect` gained bookmarks, country history and localisation groups;
* logs: `system.log` is copied too, not just `error.log`.

## 0.6.5 — twenty identical runs: the stubs lose to the DLCs, and the resistance crash

`RUN/` says it plainly: twenty launches, **7,504 lines every time, 541 distinct
errors, 0 new after the first run**. Run 1 wrote its 11 stubs and run 2 hit exactly
the same errors, which means the stubs did nothing. `common/factions/goals/faction_manifests.txt`
was stubbed in run 1 and was still being parsed in run 20.

The mechanism, finally pinned down: **a DLC's copy of a folder is mounted after the
mod**, so a same-name file in the mod does not win against DLC content — the rule
that holds for the base game does not hold for a DLC. Nothing a mod ships can remove
DLC content; only disabling the DLC can. `tools/autotest.py --disable-dlcs` now
writes `dlc_load.json` with every `.dlc` next to the game in `disabled_dlcs`
(backed up as `dlc_load.json.kernow-bak`), which is also the cleanest way to test
whether DLC content is what kills a 1642 conversion.

### The last line of the crash log

```
common/resistance_activity/resistance_activity.txt:710: add_dynamic_modifier
    Invalid dynamic modifier sabotaged_resources
```

Seven of those, on the last lines before the access violation. `common/dynamic_modifiers`
was replaced in 0.6.2 to silence 96 error lines, and the resistance activities apply
named modifiers that live in exactly that folder — names that then did not exist.
The folder is **restored** (the 96 lines were benign parse errors about 1936 tags),
because a missing dynamic modifier is a much worse thing to hand the engine than a
log line.

### Also

* seven more vanilla folders replaced: `common/scripted_guis`, `common/autonomous_states`,
  `common/intelligence_agencies`, `common/intelligence_agency_upgrades`, `common/bop`,
  `common/peace_conference/cost_modifiers`, `common/special_projects` (54 `replace_path`
  entries now);
* `map/adjacency_rules.txt` overridden — the vanilla canal rules test
  `TUR_is_friend_for_bosphorus`, and 1642 has no Bosporus canal;
* `tools/autotest.py` stall detection now hashes the log: two identical logs stop the
  loop, instead of the twenty runs the session-clear logic allowed;
* `RUN/` reduced to the first and last run (the other eighteen are identical and
  remain in commit `74b7706`).

### Where that leaves the crash

Two things changed that could matter and one that definitely is a test: the dynamic
modifiers are back, and the DLC content can be switched off. If the next run still
dies at the same address with DLCs disabled, the crash is inside Kernow's own
content, and that is bisect territory rather than guesswork.

## 0.6.4 — tooling: a loop that runs the game itself

No content change. `tools/autotest.py` closes the loop the last seven rounds were
spent on by hand: it runs the mod's checks, launches `hoi4.exe -debug
-crash_data_log` against a generated `.mod` with an absolute path (so no playset is
involved), waits, copies `crashes\hoi4_*\` and `logs\error.log` into `runs\NNN\`,
diffs the error signatures against every previous run, applies the one fix that is
mechanically decidable — a same-name stub for a file a DLC mounts inside a folder
the mod already replaces — validates, commits, and relaunches. It stops when the
game survives 150 s (menu reached) or when two runs in a row produce the same
errors with nothing left to fix.

`--classify <error.log>` runs the whole classification offline against a log you
already have; `--dry-run` launches once and reports; `--no-fix` only observes.
It never edits the mod's own script: errors in a Kernow file are reported in
`runs\NNN\summary.md` for an agent, not guessed at.

The first real run on a machine with the game — 7,504 log lines, 541 errors, none
of them in our own script, and the game surviving 54 s instead of 19 — ended with a
crash `meta.yml` whose `LastRead` was
`session_persistence/equipment_designs/equipment_designs.txt`: state the game
carries between launches, not content. The loop now moves that folder aside before
each launch (backed up once per session, `--keep-session` to disable), and says so
when a crash's `LastRead` points into it.

`AGENT.md` at the repository root is the instruction file for a local coding agent
(Claude Code, Codex CLI, Cursor) on the machine with the game: the invariants, the
rules learned the hard way, and the shape of a good iteration. `docs/AUTOTEST.md`
is the setup guide.

## 0.6.3 — the crash: vanilla strategic regions were loading alongside ours

The seventh log is 9,963 lines - down from 39,171 - and **not one of them names a
Kernow file**. What it did have was 168 `MAP_ERROR` lines, and 121 of them are the
same message:

```
MAP_ERROR: State "County Kildare"(#101) has provinces (#305, #306, #307)
  belonging to different strategic areas: "Transvolga" (#40), "Belarus" (#131),
  "Trans-Urals" (#14)
```

Those are 1936 strategic regions. `map/strategicregions/` had never been in
`replace_path`, so the base game's ~80 regions were loaded *as well as* the 16 the
map ships: every Irish county ended up split between a Kernow region and
"Belarus". The engine aborts map initialisation on that, which is the crash at
`0x…BECD03BD` - the same address round four died at, when the same 121 lines
appeared. It is now `replace_path="map/strategicregions"` (the way EaW hides the
same folder), with `map/supplyareas` beside it, and the mod ships one supply area
over the 121 states instead of letting vanilla's name states that do not exist.

`tools/validate.py` now reproduces the engine's check: every state's provinces
must sit in exactly one strategic region. Fault-injected (one province moved into
another region → one error) and restored.

### The other nine tenths of the log

29 more stub overrides for DLC-mounted files (`tools/stub_from_log.py` on the
seventh log), and eight more folders replaced outright:

| Folder | Lines |
|---|---|
| `common/ideas` (still kept: the vanilla laws live there) | 567 |
| `common/achievements.txt` (overridden: an empty `achievements = { }`) | 115 |
| `common/unit_medals` | 104 |
| `common/factions/templates` | 68 |
| `common/military_industrial_organization` (stubs) | 51 |
| `common/peace_conference/cost_modifiers`, `ai_peace` | 70 |
| `gfx/interface/equipmentdesigner/graphic_db` (left alone: the designer's icons) | 47 |
| `music` (left alone: it is the game's soundtrack) | 47 |
| `common/focus_inlay_windows` | 32 |
| `common/ai_equipment` | 26 |
| `common/collections` | 10 |

That leaves about 700 lines expected in the next log, of which the 567 from
`common/ideas` are deliberate - the folder holds the vanilla laws, and the mod's
history files set `volunteer_only`, `civilian_economy` and `free_trade` by name.

### What to do next

If the next run still dies at "initialising game", run it with
`-debug -crash_data_log`: the crash `meta.yml` then ends with `LastRead: <file>`,
which names the file the engine was reading. With the log down to a few hundred
lines, that line should be decisive.

## 0.6.2 — the round-six log: DLC content that replace_path cannot reach

The file exception is gone; the game now loads content and dies at "initialising
game" (`C0000005` at `0x…BECD03BD`, 19 s after device creation). The sixth log is
39,171 lines long and, for the first time, only five of them are ours.

### Our five lines

* `common/ai_templates/kernow_templates.txt:62` — `manpower > 0.5` inside an
  `upgrade_prio` modifier. `manpower` is not a trigger; the term is gone and the
  proven `has_war = yes` beside it carries the intent.
* `common/on_actions/00_kernow_on_actions.txt:128` — `stability < 0.45`; the
  trigger is `has_stability`.
* four `add_equipment_to_stockpile = { type = naval_equipment }` (three focus
  rewards, one event) — `naval_equipment` is a technology *category*, not an
  equipment. They now give `ship_hull_light_1`, which is the equipment our OOBs
  already use for the frigates.

All three classes are build errors from now on.

### Why the log was still full of vanilla 1936 content

`replace_path` hides the *base game's* copy of a folder. It does not hide a copy
mounted from a DLC - and the log proved it: `replace_path="common/ai_navy"` was in
place, yet `common/ai_navy/goals/goals_FRA.txt` was parsed, and the MIO folder it
was parsing contained `organizations/RAJ_GOE_organization .txt`, a Graveyard of
Empires file. In the VFS the mod is mounted last, so a file of the same name in
the mod wins: those copies are now stubbed.

Eight more folders are replaced outright - `common/scripted_localisation` (1,675
lines), `common/ai_strategy` (1,467), `common/scripted_effects` (1,086),
`common/on_actions` (567), `common/scripted_triggers` (175),
`common/ai_strategy_plans` (121), `common/unit_leader` (109) and
`common/dynamic_modifiers` (43) - and every folder the mod replaces now exists in
the mod, so the replacement is unambiguous. 202 stub files cover the DLC-mounted
copies the log named, written by the new `tools/stub_from_log.py`, which reads an
error log and stubs exactly the files in folders we already replace.

Nothing in this mod used a vanilla scripted effect, trigger or on_action: the
mod ships none of its own, and the log showed no unknown-effect or unknown-trigger
line from our files, so replacing those folders costs us nothing.

### The crash

Still standing, and now the whole log around it is base-game/DLC content
referencing tags, characters, focuses and decisions this conversion removes
(~5,300 lines before this release, dominated by `Unknown trigger-type: <TAG>`,
`Invalid country leader trait`, `Unable to find focus tree with ID` and
`Invalid Decision ID`). Those are the files that were being processed when it
died. Next steps for the next test are in `docs/INSTALL.md`: run with
`-crash_data_log` (the crash `meta.yml` then ends with `LastRead: <file>`, which
names the file the engine was on) and, as a 30-second experiment, disable the
DLCs in the launcher - if the game starts without them, the culprit is a
DLC-mounted file and `tools/stub_from_log.py` will stub it.

## 0.6.1 — the regenerated map, and the file exception it exposed

The map folder was replaced with a regenerated one (517 provinces, land ids 1-387
unchanged, the sea re-cut from 139 zones to 130). It checks out better than the
map it replaces - unique colours, no stray pixel, every province one 4-connected
blob, no ambiguous corner, no box over 256 px, every sea zone in exactly one naval
region - but it arrived without the files around the map, and the engine answered
with

```
File exception!   Exception in: , line: 524.
Description: Could not open file: .    Reason: not found
```

### The exception: `map/default.map`

`virtualfilesystem.cpp:524` with an **empty** file name. Our `default.map` had
lost four lines - `adjacency_rules`, `ambient_object`, `seasons` and
`tree = { 3 4 7 10 }`. The exe holds each of those paths as a fixed string, so a
key missing from the file is an empty path, not "fall back to vanilla"; the empty
path is the dot in "Could not open file: .". The base game's own file and
Millennium Dawn's both declare the same thirteen keys, and ours does again.

`tools/validate.py` now fails the build if any of the thirteen is missing, and if
`trees.bmp` is not 75/256 of `provinces.bmp` in each direction - 600x600 on a
2048-square map, which is the engine's rule (vanilla 5632x2048 maps carry a
1650x600 tree map) and which our own builder had wrong at 2048x2048.

### Three repairs around the map (`tools/repair_map.py`)

* **province 0** was `land` with terrain `unknown`. It is the filler for pixels no
  province owns and owns no pixels itself, so as land it is a province with no
  state, no strategic region and no terrain. It is now `sea` / `ocean`, as in the
  base game and EaW.
* **`map/buildings.txt`** held one row. The base game writes one `supply_node` per
  land province (10,154 of them) and one `air_base` per state, and the exe logs
  "no supply node / no air base site defined for state" for every gap. The map now
  has 387 supply nodes, placed at each province's centroid so the game's
  point-in-province lookup cannot miss, and 121 air bases.
* nine localisation keys `PROV518`-`PROV526` named sea provinces that no longer
  exist.

### What stays deleted, and why

* `map/strategicregions.txt` - the engine reads one file per region from
  `map/strategicregions/`, which the new map supplies (12 land + 4 naval regions
  covering all 517 provinces exactly once).
* `map/supplyareas.txt` - 1.20 has no path string for it; supply comes from the
  supply nodes.
* `map/terrain.txt` - legacy colour table. Provincial terrain comes from
  definition.csv, which the new map preserved (244 hills, 143 plains), and neither
  Millennium Dawn nor the base game needs a mod-side copy.

### Checkers

`validate.py` no longer assumes our old generator: definition.csv needs neither a
header nor id-encoded colours (unique colours are what the engine maps pixels by),
province 0 is exempt from the geometry rules, and the strategic regions are read
from the folder. New `check_map_plumbing()` covers default.map's keys, the bitmap
sizes, the buildings table and the positions table - each fault-injected and seen
to fail. `build_map.py` refuses to run without `--force`, because it would
overwrite the new map and `history/states` with the old ones.

## 0.6.0 — the round-five log: every error line accounted for

Checked by `tools/validate.py`, `tools/check_focus.py`, `tools/audit.py` and
`tools/make_backgrounds.py --check`; all four report no errors.

The fifth playtest log (2,118 lines) is the first one in which **not a single
line is an error in a Kernow file** except one, and that one was ours: a byte
order mark. Everything else is base-game or DLC content keyed to the 1936 world
this mod removes. This release fixes that last line, removes the base-game
content that produces the rest, and fixes two map properties the engine was
warning about.

### The one error of ours: a BOM that deleted the national spirits

```
Error: "Unexpected token: ﻿ideas, near line: 1" in file: "common/ideas/00_kernow_spirits.txt"
```

The file began with a UTF-8 byte order mark, which the engine's `.txt` parser
treats as a token — so it rejected the first key and **loaded none of the 28
national spirits**. (The BOM was introduced by the 0.5.9 edit pass itself.)
Removed, and `tools/validate.py` now fails the build on a BOM in any `.txt`,
`.gfx`, `.gui` or `.csv`, while insisting that `.yml` localisation keeps its own.
`tools/strip_bom.py` is the fixer.

Two more of our own names that the *fourth* log had flagged were still in the
spirit file — `navy_morale_factor`, `navy_coordination_factor` and a bare
`defence_factor` — and are now `naval_morale_factor`, `naval_coordination` and
`army_defence_factor`. All three classes are build errors from now on.

### The map: two warnings, both real, both gone

* **`MAP_ERROR: Palette in rivers.bmp is probably not correct`** — 0.5.7 gave
  rivers.bmp and trees.bmp a 256-entry palette and told the DIB header there were
  256 colours. That is backwards: the colourmap must be *physically* present but
  the header must say **zero** colours, because the engine then skips reading it.
  The base game writes 0 (checked against Kaiserreich's map: rivers 0, trees 0,
  terrain 255). `build_map.py` now clears `biClrUsed`/`biClrImportant` for those
  two files only.
* **`Province N has TOO LARGE BOX`** — one line for each of the sixteen sea
  zones, because one Voronoi cell covered the whole Atlantic (850 × 925 px
  against the engine's 256 px limit). The sea is now cut into **139 compact
  zones**: sub-cells on a grid, split again while a box is too long, broken into
  4-connected pieces, slivers under 5,000 px merged into the neighbour they share
  the most border with, and a 2-pixel water pocket that could not be merged
  absorbed by the land around it. The 16 area names survive as the four naval
  strategic regions and as the name prefix of each zone ("North Sea 3").
* **`Map invalid X crossing. Please fix pixels at coords: x,y`** — seven lines.
  Each was a 2 × 2 block where four different provinces met at one corner, so no
  pair shares an edge; an eighth corner of the same kind was created by the sea
  split and cleared with it. `build_map.py` finds every such corner, hands one
  pixel to a neighbour, and refuses to finish if that would tear a province
  apart — it also repairs the one disconnected province the old map shipped.
* `tools/validate.py` now checks all of it on every build: box sizes, ambiguous
  corners, contiguity of all 526 provinces, sea provinces each in exactly one
  naval strategic region, and the palette-header rule for each indexed BMP.

### The rest of the log: base-game content a 1642 conversion cannot use

About 600 of the remaining lines come from vanilla folders that only make sense
in 1936. Thirty-two folders are now in `replace_path` — the mod ships its own
decisions, decision categories, advisor traits and loading screens, and deletes
the rest outright (`history/provinces`, `common/units/names` and the other
"no content of ours" entries already worked that way):

| Replaced | Lines it produced |
|---|---|
| `portraits` | 129 + 26 `Unexpected token: continent` + 6 `unknown continent` |
| `common/ai_navy` | 65 + 36 `Invalid country tag: blocked_for` |
| `common/military_industrial_organization` | 48 + 11 `PHI_vicente_lava` |
| `common/operations` | 23 (incl. 4 `Unknown technology folder naval_folder`) |
| `common/technology_sharing` | 21 |
| `common/factions` | 21 + the `math expression`/`Error: ""` lines |
| `common/raids` | 15 |
| `common/units/codenames_operatives`, `common/units/names_railway_guns` | 24 |
| `common/country_leader` | 7 |
| `common/decisions` (+ its `categories`) | the vanilla decision files and their focus/idea triggers |
| `common/ai_faction_theaters`, `common/scorers` | 3 |

`common/ideas` is the one folder that **cannot** go: the vanilla laws live in it
(`common/ideas/00 Laws.txt` in Kaiserreich's copy, `_manpower.txt`/`_economic.txt`
in EaW's), and every one of this mod's history files sets vanilla laws by name
(`volunteer_only`, `civilian_economy`, `free_trade`) - the mod renames them in
localisation rather than redefining them. Replacing the folder would have deleted
conscription, economy and trade. It stays merged, so its ~168 lines
(`Unknown trigger-type: GER` and friends - vanilla ideas whose `allowed` blocks
name tags this conversion does not have) stay too.

Replacing `common/decisions` is what stops the flood the fourth log showed
(1,871 `has_completed_focus` lines from vanilla `SPR.txt`, `GER.txt`, `SOV.txt`
and friends): those files are 1936 political actions, and every one of them
references a focus this mod does not have.

What is left in the log, and why it is not fixable from here:

* `Unknown trigger-type: <TAG>` inside `common/ideas/*` (~168): vanilla national
  spirits for countries that do not exist here, in the folder the laws live in.
* `Sound with name 'bel_fr_idle_001' already added` and the matching
  `Could not load sound file` / `SoundEffect ... already has category` lines
  (~544): the base game and its voice-over DLC both define the same sound. A mod
  can only silence them by replacing `sound` outright, which would delete every
  effect in the game.
* `incorrect checksum for DLC` (1), `Duplicate texture 'GER_paratrooper_*.dds'`
  (6) and `has no original tag` (16): base-game/DLC data, untouched by this mod.
* `Expected 'default', a continent name or a country tag` in
  `gfx/interface/equipmentdesigner/graphic_db` (47): vanilla tank/plane/ship icon
  databases keyed to 1936 tags. They are cosmetic lookups for a designer a 1642
  mod barely uses, and replacing the folder would blank the ship designer's hull
  icons, so they stay.

### Crash

Unchanged: `C0000005` at `0x00007FF6BF48FA20`, 17 seconds after `Done creating
device`. With no error left in our own content, the next rung of the bisect
ladder in `docs/INSTALL.md` is `gfx` → `gfx_off`, then `interface` →
`interface_off`.

## 0.5.9 — the round-four log, and the frontend art

Checked by `tools/validate.py`, `tools/check_focus.py`, `tools/audit.py` and
`tools/make_backgrounds.py --check`; all four report no errors.

### The map is cleared

The fourth log is the run with the `map` folder renamed away — the decisive step
of the bisect ladder. **The game crashed anyway**, at 04:10:45, same
`C0000005` in the loader thread. The map is therefore not the fault, and every
palette and bounding-box theory about it can be dropped; those messages are
warnings the engine logs and survives. The log does end with the vanilla map
complaining that our 121 states claim provinces 1–403, exactly as
`docs/INSTALL.md` predicted, which confirms the folder really was off.

### What the run did find: our own files, 800-odd error lines

Turning the map off let the world build far enough that the parsers reached
content they had never got to before, and the fourth log is dominated by errors
in *our* files. All of them are fixed here:

* **584 `title =` / `desc =` lines in the seven focus trees.** Focuses have no
  such keys — localisation reads `<focus_id>` and `<focus_id>_desc` — so every
  one of them was a parse error, 122 in `eng_parliament` alone.
* **`has_global_flag = kw_x = no`** in `common/on_actions` — 30 blocks that the
  engine rejected with `Invalid trigger '='`. They are now
  `NOT = { has_global_flag = kw_x }`.
* **`type = annex`** in 14 `declare_war_on` blocks. The 1.20 name is
  `annex_everything` (Millennium Dawn uses it 19 times and plain `annex` never).
* **`is_at_war`** in 19 triggers (18 in the decisions and the AI strategy, one
  more in `on_actions`) — the trigger is `has_war`.
* **`planning_effect`** in two spirits — the modifier is `max_planning`.
* **`history/countries/*.txt` were wrapped in `TAG = { … }`.** The tag comes from
  the file name; the wrapper made `capital`, `oob` and `research_slots` parse as
  "Invalid effect" in all seven files. They are now bare bodies with
  `set_research_slots` instead of `research_slots`.
* **`movement` / `attack`** as leader-trait modifiers — the names are
  `army_speed_factor` and `army_attack_factor`.

`tools/validate.py` was also reading the country tag out of those files by
splitting on `=`, so after the rewrite it reported forty errors against a tag
called `set_politics`. It takes the tag from the file name now, like every other
checker.

Every one of those names is now a build error rather than a log line:
`check_retired_names()` in `tools/validate.py` rejects `is_at_war`,
`planning_effect`, `type = annex`, `research_slots =`, a doubled
`has_global_flag = x = no`, a `title`/`desc` key inside a focus tree and a
`TAG = { }` wrapper in a country history file, with the line number. Each was
fault-injected in a scratch copy and failed the build as intended.

### Every loading screen replaced

The vanilla 1936 loading screens were still rotating between Kernow's five
because nothing removes them: the frontend shows **every** `.dds` in
`gfx/loadingscreens`, and the old `loadingscreen_settings.txt` this mod shipped
is not a file the engine reads. The folder is now in `replace_path`, so the
base game's 126 screens never load.

* All five screens are rebuilt from the paintings at **1920 × 1440** (vanilla's
  size; the old 1280 × 720 files were being stretched), DXT1, no mipmaps.
* `gfx/main_menu/main_menu.dds` is new — the main menu is no longer 1936 art.
* `common/frontend/backgrounds/base_backgrounds.txt` and
  `interface/small_background.gfx` are generated, so the frontend background
  picker lists Kernow's six pictures with their 192 × 144 tiles instead of the
  vanilla set.
* `tools/make_backgrounds.py` regenerates the images and both definition files
  from `tools/data/backgrounds.py`, and `--check` fails if a DDS, its thumbnail,
  its picker entry or its sprite goes missing. `tools/validate.py` runs the same
  checks on every build.

## 0.5.8 — technology file corrections

Checked by `tools/validate.py`, `tools/check_focus.py` and `tools/audit.py`; all
three report no errors.

The third log is from the 0.5.6 build — `max_provinces`, the doctrine categories
and the bare `attack` are all gone from it, which confirms those fixes, but the
`rivers.bmp` palette message is still there, so 0.5.7 has not been through the game
yet. The crash is unchanged (same address, same loader-thread write), and the run
ends *immediately* after content loading — the last error lines are vanilla
`common/technology_sharing` files — so it dies on the transition into the world, not
in the parsers.

What the run did surface is nine errors in our own technology files, all of them
ours and all now fixed at the generator:

* **`Unknown modifier: military_experience_gain_factor`** (9 lines) — the 1.20 name is
  `experience_gain_army_factor`.
* **`Unknown modifier: construction_speed_factor`** (3 lines) — the 1.20 name is
  `production_speed_buildings_factor`.
* **`Malformed token: planning_speed` plus `Unknown modifier: =`** in
  `common/technologies/infantry.txt` — one entry in the marine tree read
  `"naval_speed_factor"` with no value, so the parser took the next line as the
  value. It now reads `naval_speed_factor = 0.05`.
* **`Unknown trigger-type: has_dlc_nsb` / `has_dlc_bba`** (4 lines) — the technology
  folders were copied from vanilla with its DLC gating still on them. Neither is a
  trigger in 1.20 (the form is `has_dlc = "<DLC name>"`), and gating a 1642 tech
  folder on No Step Back was nonsense anyway: the gating is gone.

`gen_tech.py` now refuses to write a technology whose effect is not
`<modifier> = <number>` with a modifier from a known list, which is the check that
would have caught all four.

## 0.5.7 — the rivers palette

Checked by `tools/validate.py`, `tools/check_focus.py` and `tools/audit.py`; all
three report no errors.

The second 1.20 log contains exactly one error-level map message, and it is ours:

```
MAP_ERROR: Palette in rivers.bmp is probably not correct
```

`rivers.bmp` and `trees.bmp` were written by `Image.fromarray(zeros, "P").save()`.
Pillow writes **no palette at all** for a `P` image that was never given one, so
both files were 8-bit indexed bitmaps with a zero-length colour table — five
hundred kilobytes of indices pointing into nothing. `heightmap.bmp` and
`terrain.bmp` were fine only because they happen to pass through `putpalette()`
first. That is a malformed file the engine complains about while building the map,
which is where this crash lands (sixteen seconds after `Done creating device`), so
it heads the suspect list for it.

Both files are now written with a real 256-entry table — rivers as a dark-to-light
blue ramp with index 0 as land, trees as greens on the four palette indices
`default.map` names (3, 4, 7, 10) — and `validate.py` rejects any indexed map
bitmap whose colour table is not the full 256 entries or whose file is shorter than
palette + pixels.

Also in this release, from the same review:

* the `TOO LARGE BOX` warnings on provinces 388–403 are the sixteen **sea zones**,
  not stray pixels: their fill ratios (pixels ÷ bounding box) are 0.28–0.83, i.e.
  solid blobs, and the warning is a box-size test. Vanilla has hundreds of sea
  provinces where this map has sixteen, so each one spans a third of the map. It is
  a map-granularity job, not a bug fix, and is queued as such.
* `max_provinces` in `map/default.map` was already removed in 0.5.6 — the engine
  logs the token but keeps reading the rest of the file (it found and used our
  provinces and rivers), so that was noise rather than the cause.

## 0.5.6 — the second 1.20 log

Checked by `tools/validate.py`, `tools/check_focus.py` and `tools/audit.py`; all
three report no errors.

The second playtest log is **1,622 lines instead of 12,664**, and the eight classes
from 0.5.5 are gone from it: no `unexpected token … ( 214 )`, no ideology errors,
no `Invalid subunit category: category_infantry`, no dead equipment archetypes, no
`prov N has no continent`, no `set victory points`, no `Both "Worcestershire" and
"South Tyrol"`, no `names_divisions`. The `.mod` file is doing its job — vanilla's
1936 states and countries are no longer loading beside ours. What was left was 21
lines in five classes, and four of them were mine from 0.5.5:

* **`category_conventional_infantry` does not exist.** Nine errors across
  `kw_units_infantry.txt` and the land doctrines. I borrowed the name from
  Millennium Dawn, which ships `common/unit_tags/00_categories.txt` and declares 73
  sub-unit categories of its own — a name that works in a mod that declares it
  proves nothing about vanilla. The mod now uses only names a run has actually
  accepted: `category_front_line`, `category_army`, `category_all_infantry`
  (foot), `category_cavalry` (horse), `category_artillery` (ordnance), plus
  `category_mountaineers` and `category_marines` where they belong. Horse and guns
  drop `category_all_infantry` so the foot mastery track is fed by foot units only.
* **A bare `attack` is not a sub-unit modifier.** Four errors in the artillery
  subdoctrines: inside a `category_* = { }` block the engine takes `soft_attack`,
  `hard_attack`, `breakthrough`, `defense`, `max_organisation` — but not `attack`.
* **`map/default.map` was being discarded whole.** The file opened with
  `max_provinces = 453`, which 1.20 removed: `Unexpected token: max_provinces, near
  line: 1`. The engine abandons the file at the first unknown key rather than
  skipping it, which leaves the game with no province table, heightmap, rivers or
  terrain. The crash in this dump lands sixteen seconds after `Done creating
  device` — exactly where the map mesh and its textures are built — so this is the
  prime suspect for it, though the file was broken regardless. `build_map.py` now
  writes the 1.20 key set in vanilla's order and no `max_provinces`, and the map is
  regenerated.
* **`replace_path="common/units/names"`.** Vanilla's name lists are keyed by
  country tag; with seven tags in the game, all of them reported
  `Invalid country tag: blocked_for` / `expecting country tag or (generic) keyword`
  — 90 lines. We ship no division names, so the folder is replaced. 17 replaced
  folders.

`validate.py` now refuses a category outside the proven set, refuses a non-sub-unit
modifier inside a `category_* = { }` block, and refuses a `default.map` that has
`max_provinces` or is missing any of the nine keys the engine needs.

## 0.5.5 — the Operation Postern release

Checked by `tools/validate.py`, `tools/check_focus.py` and `tools/audit.py`; all
three report no errors.

The mod was written against 1.16 and the newest playtest ran on 1.20.1
("Operation Postern", build `0fd124c53`, 25 November 2026). The game's own
`error.log` from that run named sixteen files of ours, and eight of the classes it
reported were format changes between the two versions rather than slips of ours.
This release is the port.

* **`common/country_tags` was not a tag file.** It held `TAG = { color = … }`
  blocks; 1.20 wants `TAG = "countries/<TAG>.txt"`. The engine rejected the file
  at the first colour (`unexpected token … ( 214 )`), so *no tag existed at all*: the
  bookmark's default country, all seven `history/countries` files and every order of
  battle pointed at countries the game had never created. Colours moved to
  `common/countries/<TAG>.txt` beside the graphical culture, which is where 1.20
  vanilla and Millennium Dawn both keep them, and the culture names are the real
  `western_european_gfx` / `western_european_2d` pair.
* **Ideologies were one block too deep.** The `can_*` rules, the two world-tension
  weights and the country `modifiers` sat inside the party *type*; they belong on
  the ideology, with the type listed under `types = { }` and the rules wrapped in
  `rules = { }`. Forty errors, one per key per ideology.
* **Three unit files shadowed vanilla's.** `common/units/{infantry,cavalry,
  artillery}.txt` replaced the vanilla files of those names rather than adding to
  them, so vanilla's `infantry`, `cavalry` and `artillery` sub-units ceased to
  exist while everything else in the game still referred to them (support
  companies, `common/raids/land_infiltration_custom.txt`). They are now
  `kw_units_*.txt`.
* **Sub-unit categories renamed.** `category_infantry` is
  `category_conventional_infantry` in 1.20; `category_mobile_infantry` and
  `category_support` no longer exist. Horse and dragoons keep `category_cavalry`,
  ordnance keeps `category_artillery`.
* **`support_equipment` and `motorized_equipment` are gone.** Pikes and
  sword-and-pistol troops become `infantry_equipment` — the same production line as
  matchlocks, which is what a pike-and-shot army wants — the unit `need` blocks
  fold their support share into `infantry_equipment`, and the wagon equipment is
  deleted rather than left buildable and unusable.
* **Doctrine vocabulary.** `navy_morale_factor` and `navy_coordination_factor` are
  `naval_morale_factor` and `naval_coordination`; `category_infantry` becomes
  `category_conventional_infantry`; and inside a `category_* = { }` reward the
  sub-unit modifier is `defense`, not the British `defence` (which is only valid in
  terrain blocks). All four were in `gen_doctrines.py`'s vocabulary, so the file is
  regenerated, not patched.
* **Victory points are a history command.** 1.20 accepts exactly two parameters per
  block, so a state with two victory points needs two commands. The 21 errors were
  the second pair in each multi-VP state; `build_map.py` now emits one line per
  point. 139 victory points, unchanged.
* **Every grand doctrine was rejected.** `Grand doctrine kw_war_of_posts has
  mismatched number of tracks and milestones`, and the same for all five of ours
  (the naval one is `kw_letters_of_marque`, the name that surfaced in the crash
  dump). A milestone is the reward for *finishing a track* and the engine pairs
  `milestone[i]` with `track[i]`, so a doctrine with three tracks must list three
  milestones — ours listed four. Each doctrine now has one milestone per track,
  matched to the arm it belongs to, with the dropped effects folded into the
  doctrine's own activation bonus. The generator refuses a mismatch outright.
* **`map/continent.txt` is a list, not a table.** 1.20 lists the continents and each
  province gives its continent as a 1-based index in the eighth column of
  `definition.csv`. Ours was still the old province table, so all 387 land provinces
  reported `prov N has no continent`.
* **`kernow.mod` now ships.** The `replace_path` list never applied, because the
  launcher reads `mod/*.mod` and we only shipped the `descriptor.mod` inside the
  folder: vanilla states, countries and division names loaded alongside ours (the
  `Both "Worcestershire" and "South Tyrol"` conflicts, the thousand
  `names_divisions` reports). `common/units/names_divisions` joins the replaced
  list, `supported_version` is `1.20.*`, and both install guides spell out that the
  folder on its own is not an install. 16 replaced folders.
* **Two localisation files lost their BOM** to a shell append; `fix_localisation.py`
  restored them.
* **The loading screens were checked, not changed.** The crash dump had
  `kernow_load_0.dds` and `kernow_load_2.dds` in memory, so all 21 textures were
  examined: every one is DDS, none carries a DX10 header, and the five 1280×720
  DXT1 screens are exactly 460,928 bytes each — the size their dimensions imply.
  Nothing to fix; `validate.py` now checks the format and payload size of every
  `.dds` so that this stays true.
* **`validate.py` grew nine guards** so none of the above can come back quietly:
  tag-file format, BOM on every `.yml`, `kw_`-prefixed unit files, sub-unit
  categories, equipment archetypes, ideology rules outside `types`, two-parameter
  `victory_points`, continent indices, and `kernow.mod` agreeing with
  `descriptor.mod`. Each was verified by re-introducing the fault in a scratch
  worktree.

Counts: 403 provinces, 121 states, 139 victory points, 69 characters, 39 advisors,
24 decisions, 125 events, 292 focuses, 9 sub-units, 8 equipment types, 81
technologies, 5 grand doctrines with 13 tracks and 26 subdoctrines, 10 AI division
templates.

## 0.5.4 — the Cornish army release

Checked by `tools/validate.py`, `tools/check_focus.py` and `tools/audit.py`; all
three report no errors.

* Six Cornish characters for the royalists: Sir Bevill Grenville, Sir Nicholas
  Slanning, John Trevanion, Sir John Arundell of Terrice, Sir Richard Grenville
  and Sir William Godolphin (political advisor). The three who died in 1643 carry
  expiry dates.
* Two ROY decisions — *Call Out the Cornish Muster* (3,500 men and an event) and
  *Coin the Tin* (600 matchlocks for political power).
* Two linked events: the Cornish muster (`kernow_roy.24`) and, three months on,
  the Cornish regiments refusing to cross the Tamar (`kernow_roy.25`).
* Sir Bevill Grenville also gets a real portrait — the seventeenth-century NPG
  engraving — so 22 of the 69 characters now have a period likeness.
* Counts: 69 characters, 39 advisors, 24 decisions, 125 events.

## 0.5.3 — the AI templates release

Checked by `tools/validate.py`, `tools/check_focus.py` and `tools/audit.py`; all
three report no errors.

* `common/ai_templates` is replaced and filled with two groups, `kw_line` and
  `kw_highland`: ten division templates built from the mod's own sub-units
  (pike-and-shot, shot-heavy after 1644, trained bands, horse, dragoons,
  ordnance; Highland warbands, raiders and horse for Montrose). Sizes match the
  starting orders of battle rather than vanilla's nine-battalion divisions.
* The AI no longer tries to build vanilla divisions out of sub-units this mod
  never enables.
* `validate.py`: new AI-template check — role, tag coverage (exactly one group
  per tag), sub-unit ids and division sizes — reported as
  `ai templates: 2 groups, 10 division templates`.
* Replaced folders are now 15.

## 0.5.2 — the portraits release

Checked by `tools/validate.py`, `tools/check_focus.py` and `tools/audit.py`; all
three report no errors.

* 21 of the 63 characters now have a real public-domain portrait — Van Dyck's
  Charles I, Rupert, Warwick and the Newcastle portrait, Cooper's Cromwell,
  Dobson's Montrose, Faithorne's Fairfax, Glover's Pym, the Honthorst Maurice and
  a dozen more — cut to 156 × 210 TGA by `tools/make_portraits.py` from the crop
  boxes and credits in `tools/data/portraits.py`. The rest keep placeholders.
* `docs/previews/portraits.jpg`: contact sheet of all 21 at game size.
* **Fixed: every TGA in the mod was upside down.** Pillow writes TGA bottom-up and
  the engine reads top-down, so all 63 portraits and 78 flags rendered flipped.
  `tools/data/tga.py` writes top-down BGRA with the origin bit set; both
  generators use it and `validate.py` now rejects any TGA with a bottom-left
  origin.
* `docs/ART_CREDITS.md` gained the portrait table and the explanation of the TGA
  bug.

## 0.5.1 — the paintings and victory points release

Checked by `tools/validate.py`, `tools/check_focus.py` and `tools/audit.py`; all
three report no errors.

### Art
* The three generated loading screens are replaced by five real public-domain
  paintings of the period — the Edge Hill engraving, Gow's *Cromwell at Dunbar*,
  Landseer's *The Eve of the Battle of Edge Hill*, a 19th-century cavalry melee
  and Van Dyck's equestrian Charles I — cropped to 1280 × 720 DXT1.
* New `docs/ART_CREDITS.md`: artist, date, collection, licence and the exact
  crop/convert command for every texture in the mod, plus an explicit statement
  that no AI-generated or stock art ships.
* `docs/previews/loading_0…4.jpg` replaced with previews of the new screens,
  written from the shipped DDS.

### Fixes
* **Victory points were never being set.** `victory_points` was written inside the
  dated `1642.8.22 = { }` history block, where the engine reads it as the effect
  `set_victory_points` and errors out ("takes 2 parameters"). Eleven blocks also
  listed the same province twice or listed a province from another state. All 121
  states now carry one sorted, de-duplicated block at history level; 139 victory
  points, every one inside the state that claims it.
* `validate.py`: new brace-walking victory-point check (nesting, odd token count,
  duplicate province, province outside the state) that reproduces the engine's
  error on the old data.
* `docs/BUGCHECK.md` Cycle 11: triage of a player's whole `error.log`, separating
  our one real bug from vanilla weather/voice/DLC noise and from a second state
  mod's files (`1-bedfordshire.txt`, the "Malformed token" province ids).

## 0.5.0 — the cabinets, doctrines and decisions release

Everything below is checked by `tools/validate.py`, `tools/check_focus.py` and
`tools/audit.py`, which all report no errors.

### Doctrines
* The two empty doctrine tabs are gone. `common/doctrines` is replaced outright
  and carries five period grand doctrines — the War of Posts, the War of Motion,
  the New Model, the Narrow Seas and Letters of Marque — with 13 tracks, 26
  subdoctrines and 78 named rewards.
* Mastery accrues from the arm the track watches (infantry, cavalry, artillery,
  or the `screen_ship` equipment type at sea). `on_startup` grants 25 army and
  10 navy experience so the first doctrine is affordable on day one.
* Generated by `tools/gen_doctrines.py` from one table; twelve DDS emblems by
  `tools/make_doctrine_art.py`.

### Cabinets
* 38 advisors across the seven tags, in five slots (political advisor, army
  chief, navy chief, theorist, high command) with 25 period traits. Fifteen new
  characters fill out the cabinets.
* The advisor role had been declared in the character data since Stage 2 and was
  never written out; it is now emitted, validated and localised.

### Commanders
* Nine period commander traits on all 37 commanders and admirals: Cavalry
  Leader, Ironside, Psalm Singer, Leads the Charge, Master of the Siege, Old
  Soldier, The King's Person, Sea Dog, Convoy Commander.

### Decisions
* Seventeen new per-tag decisions, 22 in all: fasts, councils of war, volunteer
  appeals, impressment, the articles of war, the City loan, sequestration, the
  commission of array, the Queen's purse, the Covenant, the Committee of
  Estates, the Highland levy, the General Assembly, an appeal to Rome, the Pale
  garrison, the Laggan muster and the Scottish army.

### Cosmetic tags
* Six: the Commonwealth of England, the Protectorate, the Covenanted Kingdom,
  the Confederation of Kilkenny, the Protestant Kingdom and the King's Scotland,
  each with its own flag and set by its settlement focus.

### Ships
* `common/units/names_ships` is replaced and carries 160 period ship names
  across seven lists, filtered against the starting fleets because a duplicate
  name makes the game delete the ship.

### Tooling
* `audit.py` now parses every fleet (ports, hulls, equipment ownership, variant
  names, duplicate ship names), cross-references ideas, events, equipment and
  focuses across all content files, and audits the ship-name lists.
* `validate.py` checks the doctrine system, the cabinet, commander traits and
  cosmetic tags, including that every mastery category is declared by a sub-unit
  and every displayed string is localised.

### Documentation
* New `docs/GAMEPLAY.md` player guide; `docs/STAGES.md` carries the full account
  of stages 6j–6o; `docs/BUGCHECK.md` records every bug those stages fixed.

## 0.4.0 — earlier stages

Map, countries and ideologies, seven focus trees, the technology tree, units and
equipment, fleets, news events, loading screens and the first three checker
tools. See `docs/STAGES.md` stages 1–6i.
