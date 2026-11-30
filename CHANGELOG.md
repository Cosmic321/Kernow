# Changelog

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
