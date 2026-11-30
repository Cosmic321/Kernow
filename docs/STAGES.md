# Build tracker

Running log of what exists, what was fixed, and what is next. Kept in the repo so
work survives between sessions.

---

## Stage 1 — Map

Done.

* 2048×2048 Mercator-ish map, `lon -11.6..3.2`, `lat 49.2..61.3`, equal-area
  scaling at 55°N so Britain is not stretched.
* Coastline: hand-authored 164-vertex Great Britain, 67-vertex Ireland, ten
  islands (Wight, Man, Anglesey, Orkney, Shetland, Lewis, Skye, Mull, Islay,
  Arran).
* 121 states (42 English after the Yorkshire riding split, 12 Welsh, 34 Scottish
  after the Inverness split, 32 Irish, plus the Isle of Man).
* 387 land provinces, 2–6 per county, cut by geodesic Voronoi so every province is
  contiguous. 130 sea zones (re-cut on 0.6.1; every bounding box stays under the
  engine's 256 px limit - see Stages 6x and 6y).
* Victory points on 130 towns, weighted (London 6, Bristol 4, Oxford 3, York 4,
  Edinburgh 5, Dublin 4, Kilkenny 4 …).
* Resources placed by period industry: Wealden and Forest of Dean iron, Staffordshire
  and South Wales iron, Cornish and Devon tin, saltpetre in London and East Anglia,
  timber in the Highlands and west Ireland, hemp in Norfolk/Suffolk/Somerset.
* Buildings: infrastructure 1–4, land forts (`bunker`) on the county town of 35
  states, naval bases on 33 port provinces, dockyards at London, Chatham,
  Portsmouth, Plymouth, Leith and Dublin, armonies in London, Staffordshire,
  Warwickshire, Gloucestershire, Edinburgh and Dublin.
* 12 land strategic regions + 4 naval regions, 12 supply areas, 8 straits.

### Fixes during the build (bug log)

1. Mercator projection was mixing degrees and radians → map 30× oversize, Ireland
   empty. Fixed `to_px`/`to_ll` to work in radians.
2. Island ellipses had the same degree/radian bug, so the "islands" mask covered the
   whole map and no mainland existed.
3. Disconnected coastal fragments were assigned by an O(n²) nearest-province loop
   that ran for ten minutes. Replaced with iterative label propagation.
4. Island-only counties (Anglesey, Orkney, Shetland, Man, Bute) were painting
   mainland seed discs and stealing territory from Lleyn and Renfrewshire. Skipped.
5. `bunker` was written at state level; it is a province-level building. Moved onto
   the county-town province.
6. Naval bases were being placed on inland provinces in coastal states. Now gated on
   the province's `coastal` flag.
7. OOB division templates put infantry and cavalry on the same grid square (`0 0`).
   Now laid out one slot each.
8. State history used a single 1642 date for Ireland; split out 23 October 1641.

---

## Stage 2 — Countries and ideologies

Done (the cabinet was added in Stage 6k).

* Seven tags: `ENG` Parliamentary England, `ROY` Royalist England, `SCO`
  Covenanter Scotland, `SCT` Royalist Scotland (Aberdeenshire), `IRE` Confederate
  Ireland, `IRL` Royalist Ireland (the Pale), `ULS` Ulster Protestants.
* Five ideologies: absolutist royalist, Presbyterian, Independent, Covenanter,
  Catholic Confederate. No vanilla ideologies remain.
* 44 characters with skills on a period scale (Cromwell 5/5/4/5/4, Rupert 5/6/4/4/3,
  Essex 3/3/4/3/3), expiry dates (Charles I 30 Jan 1649, Montrose 1650, Pym 1643),
  and generated placeholder portraits.
* Historical orders of battle for autumn 1642: Essex's army, the London trained
  bands, Newcastle's northern army, Hopton's Cornish army, Leven's Army of the
  Covenant, Ormond's Dublin army, Owen Roe O'Neill's Ulster army, the Laggan army.
* Flags and ideology flag variants generated as TGA.

### Starting armies (autumn 1642)

| Tag | Divisions | Composition |
|---|---|---|
| ENG | 24 | Essex's twelve foot regiments, six horse, dragoons, London trained bands, Fairfax and the Eastern Association, Hull and Portsmouth garrisons |
| ROY | 20 | the King's foot at Shrewsbury, Rupert/Wilmot/Maurice/Digby horse, Newcastle's northern army, Hopton's Cornish army, artillery train |
| SCO | 8 | Leven's Army of the Covenant, Leslie's horse, Argyll's highlanders |
| SCT | 5 | Montrose, Mac Colla's Irish brigade, Gordon levies (Aberdeenshire and Banffshire) |
| IRE | 8 | Owen Roe's Ulster army, Preston's Leinster army, Munster, Connacht |
| IRL | 5 | Ormond's Dublin army, Inchiquin's horse, Pale garrisons |
| ULS | 5 | the Laggan army, Derry, Enniskillen, Carrickfergus |

75 divisions in total. Regiments are one battalion each so that 12 foot regiments
read as ~12,000 men at Edgehill, which is what the sources give.

### Fixes

9. SCT's capital (Angus) was owned by SCO at the 1642 start — a stateless country.
   Gave the Royalist Scots the Gordon country (Aberdeenshire) and moved the capital.
10. Owner corrections against the historical record for August 1642: Durham to the
    Royalists, the West Riding to Parliament (Fairfax), Ulster reduced to the
    Protestant heartland (Antrim, Down, Derry) with Armagh, Tyrone, Fermanagh and
    Monaghan to the Confederates.
11. Localisation files rebuilt as UTF-8 with BOM (HOI4 requirement).
12. Event options reference opinion modifiers — created
    `common/opinion_modifiers/00_kernow_opinion.txt`.
13. First OOBs used abstract "field army" blocks. Replaced with the named Edgehill
    regiments and their actual muster towns.
14. Divisions were mustering in states held by the other side (Kent for Goring,
    Meath for the Confederates, Fermanagh for the Laggan). Moved, and the validator
    now fails the build if a regiment musters in enemy territory.
15. Hull and the East Riding moved to Parliament — the King besieged Hull in July
    1642, so it cannot be Royalist at the start.

### Population / manpower audit

| Realm | Population | State manpower (18%) |
|---|---|---|
| England (both parties) | 4.50 m | 809,000 |
| Wales | 0.41 m | 74,000 |
| Scotland | 0.84 m | 151,000 |
| Ireland | 1.88 m | 339,000 |
| **Total** | **6.93 m** | **1.25 m** |

At 5% recruitment this is ~62,000 men; at 8% (New Model Army rates) ~100,000. Vanilla
conscription laws will be replaced with period ones in Stage 5.

---

## Stage 3 — Focus trees — DONE

Seven trees, one per playable tag. All pass `tools/check_focus.py` (full report in
`docs/focus_report.txt`).

| Tree | Tag | Focuses | Tiers | Branches (focuses) | Mutex pairs | Cross-links | Merges | Chains |
|---|---|---|---|---|---|---|---|---|
| `eng_tree` Parliament | ENG | 61 | 8 | 4 (9/9/8/8) | 4 | 17 | 24 | 3 |
| `roy_tree` Royalists | ROY | 47 | 7 | 4 (14/9/8/8) | 5 | 7 | 11 | 3 |
| `sco_tree` Covenanters | SCO | 38 | 7 | 4 (8/8/8/8) | 5 | 5 | 10 | 3 |
| `sct_tree` Montrose | SCT | 42 | 6 | 4 (8/8/8/8) | 4 | 6 | 10 | 3 |
| `ire_tree` Confederates | IRE | 36 | 7 | 4 (9/8/8/8) | 4 | 2 | 9 | 3 |
| `irl_tree` Ormond | IRL | 34 | 7 | 4 (8/8/8/8) | 4 | 1 | 7 | 3 |
| `uls_tree` Ulster | ULS | 34 | 7 | 4 (8/8/8/8) | 4 | 1 | 8 | 3 |

292 focuses in total; 77 of them fire a 2–3 option country event (77 national
events across six namespaces). Chronological arcs: 1642 raising of the standard,
1643 cessation and Oxford treaty, 1644 Marston Moor / Tippermuir, 1645 Naseby /
Kilsyth / Philiphaugh, 1646 end of the first war, 1647 Engagement, 1648 second
war / Preston / the Ulster war, 1649 Charles I executed / Ormond peace /
Cromwell lands, 1650–51 Montrose's last rising, Worcester, the settlement.

Alternate paths implemented as mutually exclusive pairs: negotiated settlement vs
conquest (Parliament), royalist victory vs Oxford treaty (Royalists), kirk party vs
Engagers (Covenanters), Catholic church vs toleration and King vs Pope (Irish
Confederates), Presbyterian vs Independent Ulster, London peace vs second war
(Ormond). Timed unlocks (`available = { date > 1643.9.15 }` etc.) gate the
historical turning points, and each tree carries a what-if early unlock through
political power costs on the expensive focuses.

## Stage 4 — Technology — DONE

`python3 tools/validate.py` now parses the technology tree too: 72 technologies in
7 files, unique ids, every `leads_to_tech`/`dependencies` target defined, every
`folder` and `categories` entry declared in `common/technology_tags/00_technology.txt`,
every technology localised, and every `start_year` a period year.

| File (vanilla name reused) | Tree | Root technology | Technologies |
|---|---|---|---|
| `infantry.txt` | Foot | `infantry_weapons` | 16 — pike drill, shot drill, battalion, drill and discipline, veterans; small arms (matchlock, firelock, bayonet); highland warfare (clan levy, highland charge); seaborne raids |
| `support.txt` | Support | `tech_support`, `motorised_infantry`, `basic_train` | 12 — engineers, field works, circumvallation, saps and mines; pack trains, commissariat, living off the country; baggage and artillery train |
| `artillery.txt` | Ordnance | `gw_artillery` | 7 — culverin, saker, field batteries, siege mortars, bombard, ordnance train |
| `armor.txt` | Horse | `gwtank` | 7 — cuirassiers, dragoons, scouts, the charge, mounted infantry, galloper guns |
| `electronic_mechanical_engineering.txt` | Learning | `radio`, `electronic_mechanical_engineering` | 8 — scouts and patrols, ciphers, field intelligence; gunfoundry, ballistics, engineering science |
| `industry.txt` | Industry | `construction1`, `basic_machine_tools`, `fuel_silos` | 12 — fortification, bastion, Italian trace, roads and bridges; weapon works, powder mills, clothing; storehouses, remount depots |
| `siege.txt` | Siegecraft | `early_fighter`, `early_bomber` | 9 — approaches, trenches, mines and petards, circumvallation, storming parties, bombardment, great mortars. The root ids are vanilla aircraft ids, which is how the siegecraft tree occupies the otherwise dead Air tab (both the base and BBA air folders, so it shows with or without the DLC) |
| `MTG_naval.txt` | Navy | `early_ship_hull_light`, `early_ship_hull_cruiser`, `basic_battery`, `mtg_transport` | 11 — frigates, fire ships, convoy and escort; second and first rates; broadside; transport service |

How the 1940s content was removed without touching the game's interface file: the
technology screen draws one gridbox per *root technology id* (`infantry_weapons_tree`,
`gw_artillery_tree`, `gwtank_tree`, ...). The mod reuses those ids, so the vanilla
screen draws the period trees; and the vanilla technology files that define tanks,
aircraft and the 1944 doctrines are overwritten with empty `technologies = { }`
blocks — the only mechanism HOI4 gives a mod for deleting a technology. 21 files are
blanked this way (`armor.txt` is the one exception: it now carries the Horse tree).
Consequence: tank and aircraft equipment can no longer be unlocked by any
technology, and the Air tab is reused for Siegecraft. Drill and discipline are
delivered as ordinary technologies inside the Foot tree
(`kw_drill_and_discipline`, `kw_veteran_regiments`); doctrines proper are a separate
system of their own, implemented in Stage 6j below.

Every tag starts with the 1642 baseline (`set_technology` in `history/countries/`,
3 research slots): pike and shot, small arms, engineers, logistics, baggage,
ordnance, horse, signals, natural philosophy, works, manufactures, magazines, and
the four naval roots. Scotland and Montrose additionally start with Highland levies;
Parliament with seaborne raids; Ireland and Ulster with clan levies.

Known limitation: a mod cannot delete the technology *tabs* without shipping a
replacement `interface/countrytechtreeview.gui`; the Air tab therefore carries
Siegecraft rather than aircraft. Workaround if that matters later: put the siegecraft technologies into
the unused `early_fighter` gridbox, which the anchor notes in
`docs/tech_gui_anchors.txt` describe.

## Stage 5 — Units and warfare — DONE (first pass)

Nine period sub-units in `common/units/` (overriding the vanilla infantry and cavalry
files so the 1940s battalions are gone):

| Unit | Men | Org | Speed | Equipment needed |
|---|---|---|---|---|
| Pike and Shot | 1,000 | 60 | 4 | 100 musket + 60 pike |
| Musketeers | 1,000 | 55 | 4 | 150 musket |
| Highland Clansmen | 750 | 50 | 5 | 60 musket + 40 pike |
| Trained Band | 1,000 | 40 | 4 | 80 musket + 40 pike |
| Seaborne Raiders | 1,000 | 55 | 4 | 120 musket + 40 pike |
| Cavaliers (horse) | 500 | 65 | 10 | 60 musket + 40 sword |
| Dragoons | 600 | 55 | 8 | 100 musket |
| Field Ordnance | 250 | 30 | 3 | 12 guns |
| Siege Train | 300 | 20 | 2 | 20 guns |

Nine period equipment types in `common/units/equipment/kernow_equipment.txt`
(matchlock, firelock, flintlock, pikes, swords and pistols, culverin, saker, siege
mortar, wagons), unlocked by the technology tree. Manpower, organisation, speed and
terrain modifiers are period values; the vanilla 1940s battalions are replaced, so
there are no tanks, motorised or airborne units, and no aircraft at all because no
technology unlocks air equipment.

Every starting division was regenerated onto these units (85 divisions at the 1642
bookmark: ENG 27, ROY 27, SCO 8, SCT 5, IRE 8, IRL 5, ULS 5), one battalion per
1642 regiment, each mustered in its recruiting county. Against the manpower pool of
the states each tag holds, that is ENG 6.0 %, ROY 7.5 %, SCO 7.0 %, IRE 3.8 %,
IRL 20.3 %, SCT 35.9 % and ULS 31.7 % — the last three are the 1641–42 mobilisations
that really were total: Dublin's garrison, Montrose's clan rising and the Ulster
settlers at war for their lives.

Mechanics: war weariness is applied by `on_monthly` to any of the seven tags at war
after 1644 that is either past 1648 or below 45 % stability. Religious and political
identity is carried by the 28 country ideas (Puritan zeal, kirk authority, the
Confederation, the Covenant bond, the King's army, the Laggan army).

Each tag also starts on period-appropriate laws: Parliament and the Covenanters on
county levies, early mobilisation and limited exports; the King and Ormond on
trained bands, household economy and free trade; the Confederation on general muster,
magazines and closed ports; Ulster on county levies and export of cloth; Montrose on
volunteers and an undisturbed country.

Recruitment and economy laws are relocalised to period terms in
`localisation/english/kernow_overrides_laws_l_english.yml` — conscription runs from
*No Standing Army* through *Trained Bands and Volunteers*, *County Levies*, *General
Muster*, *Press and Parish Levy* and *The Whole Kingdom in Arms* to *The Last
Levies*; trade and economy laws are similarly reworded. The validator treats files
named `kernow_overrides_*` as deliberate replacements of vanilla keys rather than
duplicate-key errors.

## Stage 6 — Polish — PARTIAL

Done: five period decisions (`kernow_raise_the_trained_bands`,
`kernow_quarter_a_regiment`, `kernow_impose_a_contribution`,
`kernow_storm_or_starve`, `kernow_call_out_the_posse`) in the ordinary
political-action category, with cooldowns, AI weighting and localisation; the
war-weariness rule in `on_monthly`; idea, unit, equipment and decision localisation;
and the three checkers (`validate.py`, `check_focus.py`, `audit.py`) that are meant
to be run before every release.

Also done: **starting fleets** (20 ships: Parliament 6 frigates at Portsmouth, the
King 3 at Exeter, the Covenanters 3 in the Forth, the Confederates 2 at Galway,
Ulster 2 at Carrickfergus, Montrose 2 at Aberdeen, Ormond 2 in Dublin Bay), each ship a `ship_hull_light_1`
"Frigate" variant with a battery and engine module, and the hull, battery and engine
equipment unlocked by the naval technologies so more can be built; **loading
screens** (three generated period paintings converted to DXT5 `.dds` and registered
in `gfx/loadingscreens/loadingscreen_settings.txt`, long since replaced — see
Stage 6w); and `replace_path` entries in
`kernow.mod` for seventeen vanilla folders (thirty-two from Stage 6x), so no 1936 country, state, order of
battle, focus tree, event or technology loads alongside the 1642 content.

Six **political turning-point events** were added in the `kernow_pol` namespace and
fired by date from `on_monthly` (each behind a global flag, each scoped to the tag it
belongs to): the Solemn League and Covenant (Aug 1643, Covenanters choose whether to
march south), the Cessation in Ireland (Sep 1643, Royalists), the Treaty of Oxford
(Dec 1643, Royalists), the Engagement (Dec 1647, Covenanters), Pride's Purge (Dec
1648, Parliament) and the Regicide (Feb 1649, Royalists proclaim Charles II or seek
terms). Every option is localised.

Also done: seven dated war declarations fired from `on_startup`/`on_monthly` (the mod
previously had no war at all at start — a game-breaking gap caught by the audit);
eight news events with four generated period paintings registered as sprites; an AI
strategy file (arms-works and dockyard weighting, no air bases); and starting
experience, equipment and manpower factors on every division template.

## Stage 6t — The Cornish army — DONE

The mod is called Kernow and had no Cornishmen in it. The western royalist army of
1643 was raised in Cornwall, officered by Cornishment and paid out of the stannaries,
and none of that was on the map.

* **Six new characters**, all recruited by ROY: Sir Bevill Grenville (the foot that
  broke Waller's horse at Stratton), Sir Nicholas Slanning and John Trevanion (both
  killed at Bristol), Sir John Arundell of Terrice (who held Pendennis to the last),
  Sir Richard Grenville (the son, and the most feared and least loved royalist
  colonel in the west) and Sir William Godolphin as the tin-money minister in the
  cabinet. Grenville, Slanning and Trevanion carry death dates, so they leave the
  roster on the days they fell.
* **Two decisions**, ROY only: *Call Out the Cornish Muster* raises 3,500 men and
  fires a new event, and *Coin the Tin* advances money against the next stannary
  coinage and buys 600 matchlocks.
* **Two linked events.** `kernow_roy.24` is the Cornish muster answering the drum,
  with the choice of marching on Stratton; `kernow_roy.25`, three months later, is
  the historical sequel — the Cornish regiments refusing to cross the Tamar, because
  they enlisted to clear their own county and not to march on Bristol.

Counts after the stage: 69 characters, 39 advisors, 24 decisions, 125 events.

## Stage 6s — AI division templates — DONE

`common/ai_templates` is now replaced and filled from this mod's own sub-units.
Vanilla's templates were still loading — they ask the AI to build nine-battalion
infantry divisions with artillery brigades out of `infantry`, `artillery` and the
rest, sub-units that exist in the base game but are never enabled by this mod's
technology tree, so the computer was trying to build divisions it could never
equip.

`common/ai_templates/kernow_templates.txt` defines two groups:

* `kw_line`, for the six tags that raise county armies — pike-and-shot foot as the
  backbone, a shot-heavy variant that gains weight after 1 January 1644, trained
  bands as the cheap filler, single-regiment horse and dragoons, and one train of
  ordnance that is suppressed below three military factories;
* `kw_highland`, for Montrose's royalists — Highland warbands first, then a small
  pike-and-shot line, seaborne raiders and a little horse.

Sizes follow the starting orders of battle (one or two battalions a regiment, not
ten), all ten templates use only ids declared in `common/units`, and the two
groups are mutually exclusive so no tag can double-count its line.
`validate.py` walks the folder, checks the role, every tag named in
`available_for`/`blocked_for`, every sub-unit id and the "exactly one group per
tag" rule — feeding it a made-up sub-unit fails the build.

## Stage 6r — Real portraits — DONE

Twenty-one of the sixty-three characters now carry a real period likeness instead of
the flat placeholder: Charles I (Van Dyck), Cromwell (Cooper's unfinished miniature),
Rupert and Newcastle (after Van Dyck), Montrose (after Dobson), Essex, Fairfax
(Faithorne), Pym (Glover), Hopton, Henrietta Maria, Prince Maurice (Honthorst),
Goring, Waller, Ireton (Walker), Argyll (Scougal), Leven, David Leslie, Owen Roe
O'Neill, Inchiquin, Warwick (Van Dyck, the Met's picture) and Skippon (NPG).

Each is cut by `tools/make_portraits.py` from a crop box recorded, with its credit, in
`tools/data/portraits.py`; the portraits are 156 x 210 uncompressed TGA, the size the
game draws. `build_characters.py` now leaves those files alone and only paints
placeholders for the other forty-two, so re-running the build cannot overwrite a
painting. `docs/previews/portraits.jpg` is a contact sheet at game size and
`docs/ART_CREDITS.md` credits every one.

The stage also fixed a bug that had been in the tree since the first art pass: Pillow
stores TGA rows bottom-up while the engine reads them top-down, so every portrait and
all 78 flags were rendering flipped. `tools/data/tga.py` writes top-down files and
`validate.py` checks the header of every TGA in `gfx/`. See Cycle 12 of
`docs/BUGCHECK.md`.

## Stage 6q — Real art, and a victory-point bug that mattered — DONE

Two jobs in one pass: replace the placeholder loading screens with paintings, and fix
what a player's `error.log` turned out to be pointing at.

### Loading screens
The three generated images are gone. Five public-domain paintings of the wars of the
three kingdoms are shipped at 1280 × 720 DXT1 and listed in
`gfx/loadingscreens/loadingscreen_settings.txt` (both superseded in Stage 6w: the
screens are 1920 × 1440 now and the settings file does not exist — the engine never
read it):

0. *The Battle of Edge Hill, 23 October 1642* — Victorian coloured engraving;
1. Andrew Carrick Gow, *Cromwell at Dunbar* (1886);
2. Charles Landseer, *The Eve of the Battle of Edge Hill* (1845) — the painted
   companion to screen 0, and the two read as one pair;
3. an unattributed 19th-century cavalry melee, traditionally *Marston Moor*;
4. Van Dyck, *Equestrian Portrait of Charles I* (c. 1637–38), cropped to the King,
   his horse and the page with the helmet.

Each is cropped on its subject rather than letterboxed, so nothing is padded or
stretched. `docs/ART_CREDITS.md` records artist, date, collection and the exact
`convert` command for each; `docs/previews/loading_<n>.jpg` are 960 × 540 previews
written straight from the shipped DDS, so the crop and orientation can be checked
without the game. No AI-generated or stock image is used anywhere in the mod, and the
reason is written down where the next person will look for it.

### Victory points
`build_map.py` had been emitting `victory_points` *inside* the dated history block,
which the engine parses as the effect `set_victory_points` and rejects with "takes 2
parameters"; duplicated provinces and out-of-state provinces were in the same block.
All 121 states now carry a single, sorted, de-duplicated `victory_points` block
directly under `history`, 139 sites in total. `validate.py` grew a brace-walking
check that fails on a nested block, an odd token count, a duplicate province or a
province outside the state, and reproduces the engine's complaint when fed the old
data.

### Log triage
Everything else in the pasted log — the mysterious `1-bedfordshire.txt`, the
"Malformed token" province ids, the temperature-interval warnings, the German voice
lines and DLC checksums — was traced to vanilla data or to a second state mod, not to
this tree. The full reasoning, including how to tell the two apart, is Cycle 11 of
`docs/BUGCHECK.md`.

## Stage 6p — War endings and AI — DONE

**Capitulation news.** `events/kernow_end_events.txt` adds seven news events, one
per tag, fired from `on_capitulation` in the on-actions file: *Parliament's Cause
Broken*, *The King's Standard Falls*, *The Covenant Laid Aside*, *Montrose's
Banners Taken*, *The Confederation Dissolved*, *The Pale Lost* and *The Laggan
Overrun*. Before this the war simply ended when the last enemy province fell,
with no word said about it; now the rest of the three kingdoms hears.

**Per-tag AI.** `common/ai_strategy/kernow_ai.txt` gained two blocks: the
royalists and Montrose weight arms works for horse, while the Pale, Ulster and
Montrose build land forts and more artillery. The maritime block already existed
for Parliament, the King and the Covenanters.

That second block is a good example of a bug that hides well: `kernow_ai_dockyards`
already existed further up the same file, and the new block reused the id, so the
game would have thrown a duplicate-definition error and used whichever came last.
`audit.py` now reads every AI strategy block and fails on a duplicate id, a block
without an `enable` trigger, or a tag that is not one of the seven.

## Stage 6o — Ship names — DONE

`common/units/names_ships` is now replaced outright (14th `replace_path`), which
removes the vanilla *HMS Daring* lists, and `tools/gen_ship_names.py` writes a
period list for each of the seven tags — 160 names in all, from Parliament's
*Constant Reformation* and *Nonsuch* to Ormond's *Swan of Chester* and the
Laggan's *Loyalty of Derry*. Frigates built during the war now come out of the
yards with names the period actually used.

The list generator filters its own output against the tag's starting fleet, and
`audit.py` checks it again, because of a nasty rule in the game: if a country has
a ship and a name list that both use the same name, the ship is **deleted** —
whether it came from the OOB or the yard. Twelve names had to go for that reason
(*Constant Warwick*, *Warwick*, *Expedition*, *Assurance*, *Providence*, …).

## Stage 6n — Cosmetic tags — DONE

A focus that decides what the country *is* should change what it is called.
`common/countries/cosmetic.txt` defines six cosmetic tags, each set by
`set_cosmetic_tag` in the completion reward of the focus that earns it:

| Tag set | Focus | Name |
|---|---|---|
| Parliament | `ENG_the_commonwealth` | The Commonwealth of England |
| Parliament | `ENG_the_protectorate` | The Protectorate |
| Covenanters | `SCO_a_covenanted_kingdom` | The Covenanted Kingdom |
| Confederates | `IRE_the_confederation_of_kilkenny` | The Confederation of Kilkenny |
| Ulster | `ULS_the_protestant_kingdom` | The Protestant Kingdom |
| Montrose | `SCT_the_kingdom_won` | The King's Scotland |

Each has a colour, its own flags (base plus the five ideology variants, generated
by `tools/build_characters.py`) and the three localisation keys the game asks for
(`<tag>`, `<tag>_DEF`, `<tag>_ADJ`). `validate.py` checks that no focus sets a
cosmetic tag that is not defined, and that every defined tag has its name keys
and its flag file.

## Stage 6m — Decisions — DONE

The mod had five generic war measures. `common/decisions/kernow_tag_decisions.txt`
adds seventeen more, so every tag now has something to do with its political
power besides waiting for a focus:

* common to the seven tags — call a fast, hold a council of war, appeal for
  volunteers, impress seamen, read the articles of war;
* Parliament — borrow from the City, sequestrate a delinquent's estate;
* the King — grant a commission of array, open the Queen's purse;
* the Covenanters — enforce the Covenant, call the Committee of Estates, call the
  Highland levy (shared with Montrose);
* the Confederation — convene the General Assembly, appeal to Rome;
* the Pale — garrison the Pale;
* Ulster — muster the Laggan, call in the Scottish army.

Every decision is gated on its own tag, costs 20–40 political power, has a
120–300 day cooldown, gives a small AI weight, and pays in the currency the tag
actually lacks: manpower for the royalists and the Laggan, equipment for the City
loan, army experience for councils of war, navy experience for the press gang.
The validator checks that each decision is localised and that no key collides with
an idea — `kernow_city_loan` had to become `kernow_borrow_from_the_city` because
the City loan already existed as a national spirit.

## Stage 6l — Commander traits — DONE

Stage 2 stripped the empty `traits = { }` blocks from the character files, which
was right at the time — an empty block is an error — but it left every commander
featureless. `common/unit_leader/kernow_traits.txt` now defines nine period
traits, and all 37 commanders and admirals carry one or two of them:

| Trait | Arm | Effect |
|---|---|---|
| Cavalry Leader | land | attack skill +1, movement +5 % |
| Ironside | land | defence skill +1, max dig-in +25 % |
| Psalm Singer | land | army morale +5 % |
| Leads the Charge | land | attack skill +1, attack +3 % |
| Master of the Siege | land | planning speed +10 %, max planning +5 % |
| Old Soldier | land | defence and planning skill +1, experience gain +10 % |
| The King's Person | land | army morale +3 % (Charles I) |
| Sea Dog | navy | naval hit chance +5 %, speed +5 % |
| Convoy Commander | navy | screening +5 %, retreat chance +5 % |

So Rupert, Maurice and Goring are cavalry leaders, Cromwell and Fairfax are
Ironsides, Skippon, Cromwell and Manchester are psalm singers, Montrose, Mac Colla
and Owen Roe O'Neill lead the charge, Preston and William Stewart are masters of
the siege, Warwick is a sea dog and Batten a convoy commander. Traits here use
leader-scope modifiers (`attack`, `movement`, `max_dig_in`, `naval_hit_chance`),
not the country-scope `army_*` ones the advisors use — the two systems are
different files and different scopes, and `validate.py` checks that a navy trait
is not sitting on an army commander and that every trait is defined, localised
and actually held by somebody.

## Stage 6k — Cabinets — DONE

Stage 2 left the advisor role declared but never written out: fourteen characters
carried `roles=["advisor"]` in `tools/data/characters.py` and produced no advisor
slot at all, so no country had a cabinet. That is fixed, and every tag now has one.

An advisor is a character with an `advisor` block naming a slot, an `idea_token`,
a cost and a **trait**. The trait is the only thing the advisor does, and it is
defined in `common/country_leader/00_kernow_advisor_traits.txt` (a vanilla
`leader_traits` block; vanilla's own traits are untouched):

| Slot | Cost | Period traits |
|---|---|---|
| Political advisor (3 slots) | 150 | settlement man, committee fixer, court intriguer, peace party, war party, Leveller agitator, Engager, papal envoy, of the Supreme Council, covenant lawyer, lord chancellor, lord treasurer, Highland chief |
| Army chief | 100 | drill, the field, the siege, the rising, the Highlands |
| Navy chief | 100 | the squadron, the convoy |
| Theorist | 100 | scripture and the sword, the manege, the Highland way |
| High command | 100 | field general, the new model |

38 advisors across the seven tags, 25 traits, every trait used and localised.
Generals and admirals double as chiefs where the period did: Rupert is the King's
army chief as well as his cavalry commander, Warwick is Parliament's navy chief,
Leven and Fairfax sit on high command, Monro is Ulster's army chief, Ormond's Pale
gets Taaffe and Tichborne. Fifteen new characters fill the gaps (St John,
Hesilrige, Hugh Peter, Wariston, Loudoun, Rutherford, Airlie, Wishart,
Mountgarret, Peter Walsh, Antrim, Taaffe, Tichborne, Mervyn, Henry Leslie).

`validate.py` now reads the characters and checks that every `idea_token` is
unique, every slot is a real slot, every `kw_` trait exists and is localised with
a description, every trait is actually used, and that each tag has at least a
political advisor and an army chief.

## Stage 6j — Doctrines — DONE

HOI4 1.14 moved doctrines out of the technology tree into `common/doctrines/`:
a folder holds mutually exclusive grand doctrines, a grand doctrine holds tracks,
a track is a slot for a subdoctrine, and a subdoctrine hands out rewards as mastery
accrues. The mod replaces `common/doctrines` outright (13th `replace_path`), so
Mobile Warfare, Superior Firepower and the rest of the 1944 set are gone, and the
army and navy doctrine screens carry period content instead of opening empty.

| Folder | Grand doctrines (mutually exclusive) | Tracks | Subdoctrines | Rewards |
|---|---|---|---|---|
| Land | The War of Posts, The War of Motion, The New Model | 9 | 18 | 54 |
| Naval | The Narrow Seas, Letters of Marque | 4 | 8 | 24 |
| **Total** | **5** | **13** | **26** | **78** |

* **The War of Posts** — garrisons, fortresses and lines of communication:
  entrenchment, defence, supply. The Oxford and Westminster war of the cautious
  council.
* **The War of Motion** — marches, raids and the charge: speed, cavalry attack,
  planning. Rupert's war.
* **The New Model** — one paid, uniformed, drilled army: organisation, reinforcements,
  experience. The answer of the committee men to the ruin of local levies.
* **The Narrow Seas** — cruisers on station and convoys under escort: screening,
  spotting, repair.
* **Letters of Marque** — privateers, fire ships and prize money: cheap, deniable
  and ruinous to the enemy's trade.

Each grand doctrine carries four (land) or three (naval) milestones, unlocked as its
tracks complete. Tracks accrue mastery from the arm they watch — `category_infantry`,
`category_cavalry` and `category_artillery` for the land tracks, and the `screen_ship`
equipment type for both naval tracks, which is what the mod's frigates are. Each of
the 26 subdoctrines costs 25–40 XP and hands out three named rewards (shire musters,
the trot, gunfoundry, convoy escort, hellburners …), 78 in all; grand doctrines cost
60 army or 50 navy XP. `on_startup` grants every tag 25 army and 10 navy experience so
the screen is usable on day one.

Content and art are generated: `tools/gen_doctrines.py` holds the whole table and
writes the folders, grand doctrines, tracks, subdoctrines, localisation and sprite
definitions, failing the build on an unknown modifier, a dangling track reference, a
duplicate reward key or a missing sprite. `tools/make_doctrine_art.py` cuts the twelve
DDS textures (5 grand-doctrine emblems, 5 track icons and 2 parchment bars) from the
emblems in `docs/previews/doctrine/`. `validate.py` re-reads the generated files and
checks the same references from the outside, plus that every mastery category is
actually declared by a sub-unit and every displayed string is localised.

## Stage 6u — 1.20 compatibility — DONE

The playtest that produced the 0.5.5 log ran on 1.20.1 *Operation Postern*
(`0fd124c53`), not the 1.16 the mod was written against, and eight of the error
classes in it were version changes rather than mistakes. This stage is the port;
the reasoning is Cycle 13 of `docs/BUGCHECK.md` and the player-facing summary is
the 0.5.5 entry in `CHANGELOG.md`.

| What 1.16 accepted | What 1.20 wants | Errors |
|---|---|---|
| `TAG = { color = … }` in `common/country_tags` | `TAG = "countries/TAG.txt"`; colour in `common/countries/TAG.txt` | 2, and no country existed at all |
| `can_*`/`modifiers` inside an ideology *type* | a `rules = { }` block on the ideology, types listed under `types = { }` | 40 |
| `common/units/infantry.txt` as a file name | any name; ours are now `kw_units_*.txt` | 5 + vanilla fallout |
| `category_infantry`, `category_mobile_infantry`, `category_support` | `category_conventional_infantry`, `category_cavalry`, `category_artillery` | 9 |
| `archetype = support_equipment` / `motorized_equipment` | both removed; use `infantry_equipment` / `artillery_equipment` | 3 |
| `navy_morale_factor`, `navy_coordination_factor`, `category_infantry` in doctrines, `defence` inside a category block | `naval_*`, `category_conventional_infantry`, `defense` | 26 |
| one `victory_points = { … }` block holding several pairs | one two-parameter command per victory point | 21 |
| `map/continent.txt` as a province→continent table | a bare list of continents; index in `definition.csv` column 8 | 387 |
| all five grand doctrines | — (our own data): one milestone per track, in track order | 5 doctrines, none loaded |

Two things were not version changes but plain omissions, and both are now
structural:

* **The `replace_path` list was never in force.** The launcher reads `mod/*.mod`;
  the repository shipped only `descriptor.mod` *inside* the folder, so the mod
  loaded as a plain folder mod with no replacement rules. That is why vanilla's
  states, countries and division-name files appear in every log alongside ours.
  `kernow.mod` now ships, `common/units/names_divisions` is added to the replaced
  list (we ship no division names, so this deletes a thousand vanilla reports and
  nothing else), and both install guides say the folder on its own is not an
  install.
* **Two localisation files lost their UTF-8 BOM** when they were appended to with
  a shell heredoc in the previous two stages. `fix_localisation.py` rewrote them;
  the point is to run it after every append, which the release checklist already
  said.

`validate.py` gained seven guards for the table above, each verified by
re-introducing the fault in a scratch `git worktree`: tag-file format, BOM on
every `.yml`, `kw_`-prefixed unit files, sub-unit categories, equipment
archetypes, ideology rules outside `types`, two-parameter `victory_points`,
`definition.csv` continent indices and `kernow.mod` matching `descriptor.mod`.

## Stage 6v — second 1.20 log — DONE

The 0.5.5 build was installed with `kernow.mod` for the first time and the log
collapsed from 12,664 lines to 1,622. The state, country, state-id, continent,
victory-point and division-name message classes are gone entirely, which is the
proof that `replace_path` is now in force. Five classes of our own remained:

| Message | Cause | Fix |
|---|---|---|
| `Invalid subunit category: category_conventional_infantry` ×5 | name borrowed from Millennium Dawn, which declares its own categories in `common/unit_tags` | foot units use the proven `category_all_infantry` |
| `Unexpected token: category_conventional_infantry` ×8 | same name in the land doctrines | same change, in the generator |
| `Unexpected token: attack` ×4 | `attack` is not a sub-unit modifier inside `category_* = { }` | `soft_attack` |
| `Unexpected token: max_provinces` ×1 | 1.20 dropped the key; the engine abandons the file at the first unknown one | `build_map.py` writes the 1.20 key set, no `max_provinces` |
| `Invalid country tag: blocked_for` ×36, `expecting country tag` ×54 | vanilla `common/units/names` keyed by tags we do not have | `replace_path="common/units/names"` (17th replaced folder) |

The crash itself moved: 0.5.4 died during content load with a parse error on the
last `system.log` line, 0.5.5 dies sixteen seconds **after** `Done creating
device`. That is the map-mesh/texture stage, and a discarded `default.map` (no
province table, heightmap, rivers or terrain) is the prime suspect — hence the fix
above. It is a hypothesis, not a proof: the next log decides.

Known-benign noise in the new file, for future triage: `Province N has TOO LARGE
BOX` (16 — our sea zones span the map), `common/ai_navy/goals/goals_<TAG>.txt`
("Expected 'default', a continent name or a country tag", 65) and
`common/military_industrial_organization/organizations/*` ("Invalid trigger 'PRC'",
60) are vanilla folders keyed to the 1936 tags this mod deliberately removes.

Still to do across the whole mod:
* music — needs `.ogg` tracks, which cannot be generated here (the hook itself is
  a one-line `music/*.asset` entry once audio exists);
* a per-county second pass on the starting orders of battle;
* a second OOB pass against per-county troop strengths rather than per-regiment
  establishments;
* an air doctrine folder — deliberately absent, because nothing flies and the tab
  would be empty content of the kind this stage exists to remove.

## Stage 6w — the round-four log and the frontend art — DONE

The fourth playtest log is the `map` folder renamed away, and the game crashed
anyway (04:10:45, `C0000005`, loader thread). **The map is not the fault**; the
palette and bounding-box messages are warnings the engine survives, and no further
map theory is worth a launch. What the run did produce is the largest class of our
own errors yet, because with no map the world got far enough to reach content the
parsers had never read: 584 focus `title`/`desc` keys, 30 flag blocks and 14
wargoals in `on_actions`, 18 `is_at_war`, 2 `planning_effect`, seven
`history/countries` files wrapped in `TAG = { }`, and two leader traits using
`movement`/`attack`. All fixed at the source; the table of names is the 0.5.9 entry
in `CHANGELOG.md` and the line-by-line reading is Cycle 17 of `docs/BUGCHECK.md`.

`validate.py` also had to be corrected: it derived the country tag of a
`history/countries` file by splitting the text on `=`, which only worked while the
files carried the invalid wrapper. It takes the tag from the file name now.

The second half of the stage is the frontend. Vanilla's 126 loading screens were
still in the rotation because nothing removes them — the frontend shows every
`.dds` in `gfx/loadingscreens`, and the `loadingscreen_settings.txt` this mod used
to ship is not a file the engine reads. The folder is now replaced, the five
screens are rebuilt from their paintings at vanilla's 1920 × 1440, the main menu
gets its own painting (`gfx/main_menu/main_menu.dds`), and the background picker is
declared in `common/frontend/backgrounds/base_backgrounds.txt` with a generated
192 × 144 tile per picture in `interface/small_background.gfx`.

`tools/make_backgrounds.py` owns all of it, driven by `tools/data/backgrounds.py`;
`--check` verifies every DDS is 1920 × 1440 DXT1 with a matching thumbnail, picker
entry and sprite, and `validate.py` runs the same checks plus the `replace_path`
line on every build (verified by deleting a thumbnail and the `replace_path` in a
scratch copy — both failed the build, both restored).

Still to do across the whole mod:

* the crash itself: with `map` cleared, the next rungs of the ladder in
  `docs/INSTALL.md` are `gfx` → `gfx_off` (now also the loading screens and the
  main menu) and then `interface` → `interface_off`;
* music — needs `.ogg` tracks, which cannot be generated here (the hook itself is
  a one-line `music/*.asset` entry once audio exists);
* a per-county second pass on the starting orders of battle;
* a second OOB pass against per-county troop strengths rather than per-regiment
  establishments;
* an air doctrine folder — deliberately absent, because nothing flies and the tab
  would be empty content of the kind this stage exists to remove.

## Stage 6x — every error line, and a three-times-checked pass — DONE

The fifth playtest log contains exactly one error in a Kernow file, and it is a
byte order mark: `common/ideas/00_kernow_spirits.txt` began with a BOM, the
engine's `.txt` parser read it as a token, and **every national spirit in the mod
silently stopped loading** from 0.5.9 onward. The BOM came from the 0.5.9 edit
pass itself. Removed; `validate.py` now checks both directions (never a BOM in
`.txt`/`.gfx`/`.gui`/`.csv`, always one in `.yml`) and `tools/strip_bom.py` fixes
an accidental one.

Three names the fourth log had already flagged were still in the same file
(`navy_morale_factor`, `navy_coordination_factor`, bare `defence_factor`) and are
now `naval_morale_factor`, `naval_coordination`, `army_defence_factor`. Five
retired names are build errors now.

The map got the two fixes the engine had been asking for since 0.5.5:

* `MAP_ERROR: Palette in rivers.bmp` was self-inflicted in 0.5.7 - the DIB header
  must declare **0** palette colours (the colourmap is present but skipped), and
  0.5.7 enforced 256. Kaiserreich's map confirms 0/0/255 for rivers/trees/terrain.
* All sixteen sea zones tripped `TOO LARGE BOX` because each was one Voronoi cell
  of an ocean (the Atlantic's box was 850 × 925 px against a 256 px limit). The
  sea is now 139 zones: grid sub-cells, re-split while a box is long, broken into
  4-connected pieces, slivers merged into their longest-border neighbour, water
  pockets absorbed by the land around them. The sixteen area names survive as the
  four naval strategic regions and as each zone's name prefix.
* The seven `Map invalid X crossing` corners - four different provinces meeting at
  one 2 × 2 block - are cleared, with a contiguity check that refuses to finish if
  a province would be torn, and the one disconnected province the map shipped is
  repaired.

The remaining ~600 log lines were vanilla 1936 content, and the folders behind
them are now in `replace_path` (32 folders in total): decisions and their
categories, portraits, leader traits, naval AI goals, faction goals, MIOs,
operations, raids, tech-sharing groups, operative codenames, railway-gun names,
AI faction theatres and scorers. The mod ships its own decisions, one decision
category, advisor traits and loading screens; the rest have no 1642 equivalent
and are deleted outright, the way `history/provinces` already was.

**`common/ideas` is the exception, and it is deliberate.** Replacing it looked
like the single biggest win - 168 lines - until the law check: the vanilla laws
are defined in that folder, and all seven of the mod's history files set
`volunteer_only`, `civilian_economy` and `free_trade` by name, renaming them in
localisation instead of redefining them. Replacing the folder would have deleted
conscription, economy and trade from a mod that cannot start without them. The
spirits file merges with the vanilla ones instead, and `validate.py` now records
that decision so a later pass does not "tidy" it away.

`validate.py` gained six guards this stage - BOMs, retired names, province boxes,
contiguity and corners, sea/naval-region coverage, the palette-header rule and the
"a replace_path folder must contain what we say it does" check - each verified by
fault-injecting the bug in a scratch copy.

The crash itself did not move (`0x...BF48FA20`, 17 s after device creation). With
nothing of ours left in the log, the ladder continues at `gfx` → `gfx_off`.

## Stage 6y — the regenerated map, and the plumbing it did not bring  — DONE

The map folder was regenerated outside this repository: 517 provinces, land ids
1-387 unchanged, the sea re-cut from 139 zones to 130, with new definition.csv
colours, positions, unitstacks, buildings and sixteen strategic-region files.
The result is measurably better than what it replaced - unique colours, no stray
pixel, every province one 4-connected blob, no ambiguous corner, every box under
256 px, every sea zone in exactly one naval region - so it is kept, and this stage
is about the files around it that the generator did not write.

**The dialog this stage fixes:**

```
File exception!   Exception in: , line: 524.
Description: Could not open file: .    Reason: not found
```

`virtualfilesystem.cpp:524`, with the offending name *empty*. `map/default.map`
had lost four lines - `adjacency_rules`, `ambient_object`, `seasons` and
`tree = { 3 4 7 10 }` - and the exe holds each of those paths as a fixed string:
a key left out of the file is not "use the vanilla default", it is an empty path,
which is the dot in "Could not open file: .". The base game's file and Millennium
Dawn's both declare the same thirteen keys; ours declares them again.

Three more repairs, all in `tools/repair_map.py` (new, and `--check`-able):

* **province 0** was declared `land` with terrain `unknown`. It is the filler for
  pixels no province owns and has no pixels at all, so as land it is a land
  province with no state, no strategic region and no terrain. The base game and
  EaW both declare it `sea` / `ocean`.
* **`map/buildings.txt`** had one row. The base game writes one `supply_node` per
  land province and one `air_base` per state, and the exe logs a line for every
  gap. It now has 387 supply nodes (at each province's centroid, so the game's
  point-in-province lookup cannot miss) and 121 air bases.
* **nine localisation keys** (`PROV518`..`PROV526`) named sea provinces that no
  longer exist.

Two legacy files stay deleted: `map/strategicregions.txt` (the engine reads the
folder) and `map/supplyareas.txt` (1.20 has no path string for it; supply comes
from the supply nodes). `map/terrain.txt` is legacy too and is now optional -
it only maps terrain.bmp palette colours to categories, and provincial terrain
comes from definition.csv, which the new map preserved (244 hills, 143 plains,
the same mix as before).

`tools/validate.py` grew a `check_map_plumbing()` and lost the rules that were
really assumptions about *our* generator: definition.csv no longer has to carry a
header or id-encoded colours (unique colours are what the engine needs), province
0 is exempt from the geometry rules, and the strategic regions are read from the
folder. It also learned the engine's tree-map rule - `trees.bmp` is 75/256 of
`provinces.bmp` in each direction, i.e. **600x600** on a 2048-square map, which
is what the base game does (5632x2048 -> 1650x600) and what our own builder had
wrong.

`tools/build_map.py` still rebuilds a map from the county tables, so it now
refuses to run without `--force`: it would overwrite the new map and
`history/states` with the old one.

## Stage 6z — round six: DLC content, and only five lines of ours  — DONE (crash open)

The sixth log is 39,171 lines and five of them are ours: `manpower` and
`stability` used as triggers, and four `add_equipment_to_stockpile = { type =
naval_equipment }` calls, where the field wants an equipment and not the
technology category. Fixed, and all three are build errors now.

The rest is the discovery that matters: **`replace_path` hides the base game's
folder but not a DLC's copy of it.** The log parsed
`common/ai_navy/goals/goals_FRA.txt` with the replacement in place, and showed a
Graveyard of Empires file inside the MIO folder. The mod is mounted last, so a
file of the same name in the mod wins - `tools/stub_from_log.py` reads an error
log and writes exactly those stubs (202 this cycle).

Eight folders are now replaced outright: scripted_localisation, scripted_effects,
scripted_triggers, on_actions, ai_strategy, ai_strategy_plans, dynamic_modifiers
and unit_leader. The mod ships nothing in the first five, and the log proved none
of its files calls a vanilla scripted effect or trigger, so nothing is lost.

The crash is unchanged (`0x…BECD03BD`, 19 s after device creation, "initialising
game"). The next test is instrumented: `-crash_data_log` writes `LastRead:` into
the crash `meta.yml`, and a DLC-off run tells us whether a DLC-mounted file is
involved.

## Stage 7a — the strategic-region crash  — CAUSE FOUND, awaiting a playtest

The seventh log halved twice over (39,171 -> 9,963 lines) and contains no line
from a Kernow file, but it does contain the crash: 121 states whose provinces sit
in different strategic areas, because the base game's strategic regions were
loading alongside the map's own - `map/strategicregions` had never been in
`replace_path`. Vanilla's "Belarus" and "Transvolga" were claiming Irish counties.

`replace_path="map/strategicregions"` and `replace_path="map/supplyareas"` hide
them (the same pair EaW uses for the same reason), a single supply area now covers
the 121 states, and `validate.py` reproduces the engine's check so a state can
never straddle two regions again.

Round four died at the same address with the same 121 lines, which is the
strongest evidence this is the crash rather than a symptom. It is still a
hypothesis until a playtest runs with the fix.
