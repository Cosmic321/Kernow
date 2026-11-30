# Review and bug-check log

The brief asks for the code first, then a ten-cycle review-and-improvement loop over
historical accuracy, game mechanics, starting orders of battle against published
sources, period manpower and events. Each cycle below has its own tool, its
findings and the fixes that were made.

Run order for every cycle:

```
python3 tools/validate.py        # syntax, ids, localisation, cross-file references
python3 tools/check_focus.py     # focus-tree design rules
python3 tools/audit.py           # content audit (rewards, events, politics, OOBs)
```

## Cycle 1 — content audit  ✔

Built `tools/audit.py` (292 focuses, 102 events, 75 starting divisions, seven
countries). It found:

* 19 focus rewards that were byte-identical to another focus's reward, which
  defeats the rule that every focus must do something distinct — all rewritten
  with a second, different effect (equipment deliveries, flags, war support,
  army experience, different ideas).
* ideology popularity blocks: verified each sums to 100.
* date gates outside the war's span: two gates (1653.4.20 and 1653.1.1) are post-war
  settlement gates and are kept; the audit range was widened to 1642–1654 with the
  reason recorded.

## Cycle 2 — structure and syntax  ✔

`tools/validate.py` on every `.txt` and `.yml`: brace balance, province/state ids,
owners, capitals, characters, technologies, flags, bookmarks, duplicate
localisation keys. No errors at the end of the cycle; the duplicate-key check caught
two real faults during development (`IRE_rinuccini` clashing with a character key,
`kw_flintlock` clashing between the technology and the equipment).

## Cycle 3 — technology, unit and equipment cross-references  ✔

Extended the validator so that every `enable_equipments`, `enable_subunits`,
`need = { ... }` and `add_ideas` reference must resolve, and so that sub-unit
manpower must lie inside the period band (100–2,000 men). Fixed: four equipment ids
that collided with technology ids (`kw_flintlock`, `kw_culverin`, `kw_saker`,
`kw_siege_mortar` gained an `_eq` suffix) and two unit ids that collided with
technology names (`kw_cuirassiers` → `kw_horse`, `kw_dragoons` →
`kw_dragoon_regiment`).

## Cycle 4 — localisation completeness  ✔

Every idea (28) had no localisation at all; a missing idea name shows the raw key in
the political screen. Added `kernow_ideas_l_english.yml` with period names and
descriptions for all 28, plus `kernow_units_l_english.yml` for the nine sub-units and
nine equipment types and `kernow_tech_l_english.yml` for the 72 technologies and
their folders.

## Cycle 5 — historical accuracy of the starting orders of battle  ✔ (first pass)

Cross-checked against Edgehill orders of battle (britishbattles.com, charlescordell,
worldhistory.org, british-civil-wars.co.uk): the King left Shrewsbury with 10 horse,
13 foot and 3 dragoon regiments with about 20 guns; Parliament had 12–20 foot
regiments and 60–80 troops of horse. The mod's OOBs give ENG 24, ROY 20, SCO 8,
SCT 5, IRE 8, IRL 5, ULS 5 divisions — one battalion per 1642 regiment, each mustered
in its recruiting county or city, with named colonels from the historical record.
Remaining work in this cycle is listed under Cycle 10.

## Cycle 6 — period manpower  ✔

Foot battalion 1,000 men, horse 500, gun 250–300 crew, clan levy 750 — all within the
period's regimental establishments, and the validator enforces the band. State
manpower is 18 % of population (6.93 m people → 1,247,580 manpower), so 5 % recruit-
ment gives ~62,000 men and 8 % gives ~100,000, matching the 60,000–100,000 men the
three kingdoms actually fielded between 1642 and 1651.

## Cycle 7 — focus-tree design rules  ✔

`tools/check_focus.py` on all seven trees: 292 focuses, 4 branches each, 8–15 focuses
per branch, ≥4 mutually exclusive pairs per tree, cross-branch links and merges,
no single-parent chain longer than two, every focus localised, every referenced
event defined. Report in `docs/focus_report.txt`.

## Cycle 8 — events  ✔

102 events across six namespaces; every event is `is_triggered_only`, has 2–3
options, and every title, description and option is localised (validator enforces).
Every focus that fires an event was checked against the event files.

## Cycle 9 — technology tree integrity  ✔

72 technologies in 7 files; unique ids; every `leads_to_tech`/`dependencies` target
defined; every folder and category declared in `common/technology_tags/00_technology.txt`;
every technology localised; every `start_year` a period year; every tag starts with
the 1642 baseline and three research slots.

## Cycle 10 — polish  ✔ (extended)

Additional findings and fixes this cycle:

* **No war existed at start.** The mod declared no wars anywhere, so all seven tags
  began in universal peace and the civil war never began by itself. Seven dated war
  declarations were added to `on_startup` and `on_monthly` (guarded by global flags,
  so they fire once): Covenanters on the King 1640, the Irish rebellion on England
  and on Ormond 1641, Parliament on the King, Ulster on the Confederation and Ormond
  on the Confederation 1642, the Covenanters on Montrose 1644. `tools/audit.py` now
  fails if no declaration exists and warns if any tag is never at war (14
  declarations, all seven tags covered).
* **News events** — eight news events (Marston Moor, Naseby, the King's surrender,
  the Army's seizure of the King, Preston, the execution, Cromwell in Ireland,
  Worcester) with four generated period paintings converted to `.tga` and registered
  in `gfx/interface/kernow_news.gfx`; the validator checks ids, title/desc/option
  localisation and that every `picture` sprite is defined.
* **AI weighting** — `common/ai_strategy/kernow_ai.txt` gives the seven tags a floor
  of infantry and artillery equipment factories and a preference for arms works,
  industry and infrastructure, with dockyards for the three maritime powers and
  negative weighting for air bases and anti-air (there is no air war).
* **Starting experience** — every division template now starts at 10 % (foot) or
  15 % (horse) experience with 90 % equipment and manpower, instead of arriving at
  full strength with no experience.

* **Packaging** — `descriptor.mod` had no `replace_path` entries at all, so a
  total conversion would have loaded ~1,000 vanilla states, every 1936 country and
  every vanilla focus tree and event alongside the 1642 content. Twelve paths are
  now replaced and `tools/audit.py` fails if any of the essential ones is missing.
* **No navy** — the mod had no ships anywhere, so the naval war that decided the
  fleet's loyalty in 1642 did not exist. 18 frigates are now in the starting OOBs
  with equipment variants and module ids verified against a public mod; the
  validator checks that every fleet's naval base province is held by its own tag.
* **No loading screens, no art** — three period paintings were generated, converted
  to DXT5 `.dds` and registered; four more serve as news-event pictures.

* **Duplicate naval bases** — rebuilding the map exposed `naval_base = 3 naval_base = 2`
  written twice for Edinburgh (a pre-existing generator bug), and the same pattern
  for Chester. The building writer now deduplicates by province and keeps the
  highest level.
* **A port for an inland port town** — port towns whose centre falls in an inland
  province (Dublin) silently got no naval base. The generator now falls back to a
  coastal province of the same county, which is what allowed Royalist Ireland to be
  given its squadron.
* **Doctrine technologies were dead content** — twelve drill technologies were
  written as `doctrine = yes` techs in the land doctrine folder. Since HOI4 1.14
  doctrines live in `common/doctrines/` (folders, grand doctrines, tracks,
  subdoctrines, mastery), so they would never have appeared on the doctrine tab.
  Replaced by a real implementation (Stage 6j): `common/doctrines` is now a
  `replace_path`, with 5 grand doctrines, 13 tracks and 26 subdoctrines. Removed
  rather than shipped broken; drill and discipline remain in the Foot tree, and the
  doctrine tabs are documented as empty.
* **Political cross-references** — the validator now also checks that every ruling
  party and every `set_popularities` key is a defined ideology, and that every tag in
  `common/country_tags` has both a `common/countries` definition and a history file.
* **Three invalid law ids** — the starting laws used `early_mobilisation`,
  `partial_mobilisation` and `totally_mobilised`, none of which are real HOI4 economy
  laws; they would have failed silently at load and left those countries on the
  default law. Checked against a vanilla-derived mod's `common/ideas/00 Laws.txt`
  and corrected to `low_economic_mobilisation`, `partial_economic_mobilisation` and
  `tot_economic_mobilisation`; `isolation` and `uncontrolled_exports` were added to
  the override file while there.
* **Empty trait blocks** — every general carried a `traits = { }` block; removed, so
  the character files are clean for when traits are assigned properly.
* **Starting army against the manpower pool** — `audit.py` now multiplies each
  division template by per-battalion manpower and prints the share of each tag's
  manpower pool the starting army uses. It caught nothing broken but made the three
  total mobilisations (Dublin 20 %, Montrose 36 %, Ulster 32 %) visible, which is
  correct for 1642 and worth knowing when balancing.
* **Art orientation** — Pillow writes `.tga` with a bottom-left origin, so the
  DXT5 `.dds` files converted from them rendered upside down in game. All seven
  textures were flipped and re-converted, and `docs/previews/` now holds small JPEG
  previews of the loading screens and one news picture so the orientation can be
  checked without opening the game.

Done: war-weariness on_action (after 1644, at war and either past 1648 or below 45 %
stability, a country gains `kernow_war_weariness`); air and tank content removed by
the technology pass; the Air and doctrine tabs open empty and cannot be deleted
without shipping a replacement `interface/countrytechtreeview.gui`.

Queued (not yet written): AI strategy weighting per tag; news events; loading-screen
art and music hooks (both need binary assets — a `.dds` loading screen and `.ogg`
tracks — which cannot be generated here); a second OOB pass against troop strengths
per county rather than per regiment; naval starting fleets (needs the exact MTG
module equipment ids, which cannot be verified without the game files).

* **Doctrine system** — `common/doctrines` is replaced outright and only the `land`
  and `naval` folders are defined. Consequences worth remembering: vanilla grand
  doctrines (Mobile Warfare and the rest) no longer exist, so any vanilla file that
  tries `set_grand_doctrine` — vanilla AI strategy plans, for instance — will log an
  unknown-grand-doctrine error and do nothing. That is the price of a total
  conversion and is cheaper than leaving 1944 doctrine content in the game.
* **Mastery needs a category that units actually carry** — a track whose
  `mastery = { categories = { … } }` names a category no sub-unit declares accrues
  nothing, so a subdoctrine bought with XP would never unlock a single reward.
  `validate.py` now checks each land category against the `categories` blocks in
  `common/units/*.txt`. Naval tracks use the `screen_ship` equipment type instead,
  which is what the frigates are (`ship_hull_light_1`).
* **Fleets were only ever counted, never checked** — `audit.py` counted ships with
  `grep -c "ship = {"`, which cannot tell a working fleet from one whose ships have
  no hull, an unowned equipment line or a version name no country creates. It now
  parses every fleet: port must be a coastal province, task-force location should
  match the fleet base, each ship needs a hull definition and an equipment line owned
  by its own tag, each `version_name` must match a `create_equipment_variant` in that
  country's history, and no two ships in a fleet may share a name.
* **`common/doctrines` was not replaced** — the descriptor replaced twelve folders
  and not this one, so the doctrine screen mixed vanilla 1944 doctrines with the new
  period ones. Thirteen `replace_path` entries now, and `audit_descriptor()` fails if
  any of the essential ones goes missing.

* **The advisor role was declared and then dropped on the floor** — fourteen
  characters carried `roles=["advisor"]` in the data file, but
  `tools/build_characters.py` only ever emitted `country_leader`, `corps_commander`
  and `navy_leader` blocks. No country had a cabinet and nothing failed, because
  nothing checked. The builder now emits `advisor = { slot … idea_token … traits …
  cost }` for every advisor who is not also a country leader, `validate.py` checks
  the slots, tokens, traits and per-tag coverage, and 38 advisors with 25 period
  traits are in the game.
* **Advisor traits are the effect, the character is only the face** — an advisor
  whose `traits = { … }` names a trait that does not exist is a minister who costs
  150 political power and does nothing. Traits must be defined in
  `common/country_leader/*.txt` inside a `leader_traits = { }` block (not
  `common/ideas`), and each needs a name key and a `_desc` key.

* **Empty trait blocks were removed, and the commanders stayed blank** — Stage 2
  deleted `traits = { }` from every corps commander and admiral, which stopped the
  error log but left all 37 of them with no character at all. Nine period traits
  now live in `common/unit_leader/kernow_traits.txt` and every commander carries
  one or two. Two traps worth remembering: unit-leader traits use *leader-scope*
  modifiers (`attack`, `movement`, `max_dig_in`, `naval_hit_chance`), not the
  country-scope `army_*` modifiers used by advisors; and a `type = navy` trait on
  an army commander is silently useless, so the validator now checks the arm.

* **A ship name list can delete your ships** — the game deletes a ship if its name
  is also in the country's name list, whether it was built or spawned from the
  OOB. Twelve of the first 172 period names were already carrying starting
  frigates (*Constant Warwick*, *Warwick*, *Assurance*, *Providence*,
  *Expedition*, …). `tools/gen_ship_names.py` now filters against the OOB, and
  `audit.py` checks the clash again from the outside so a hand edit cannot
  reintroduce it.

* **A duplicate AI strategy id hides in plain sight** — `kernow_ai_dockyards` was
  appended a second time when per-tag AI weighting was added. Both blocks built
  dockyards, so the file read correctly and the game would have used whichever
  came last, with a duplicate-definition error in the log. `audit.py` now checks
  AI block ids, `enable` triggers and tag names.
* **The war ended in silence** — capitulation had no event, so a nine-year war
  simply stopped. Seven news events now fire from `on_capitulation`, one per tag,
  using the four existing news paintings.

## Cycle 11 — triage of a real `error.log`  ✔

A player pasted the tail of a HOI4 `error.log` from a running install. Every line was
traced to a cause; only one of them was ours, and it turned out to be a plausible
cause of a much worse symptom (victory points never being applied).

* **`set victory points takes 2 parameters: victory_points`** — the log repeats this
  for every state file. The cause was in our own data, not the engine: the map
  builder wrote `victory_points = { … }` *inside* the dated `1642.8.22 = { }` history
  block. Inside an effect block that syntax is not a definition at all, it is the
  script command `set_victory_points`, which takes one province and one value — so a
  two-pair block failed and, worse, no scenario victory point was ever recorded. The
  same pass found two further defects in the block: several states listed the same
  province twice (`4 2` and `4 2`, `73 6` / `73 3` / `73 1`, …) and a handful listed
  a province that belonged to a *different* state, because the province was looked
  up from the town's latitude/longitude without checking that it fell inside this
  county. `tools/build_map.py` now collects victory points into a
  `{province: value}` map (maximum value wins, provinces not in the state are
  dropped) and emits the block once, directly under `history = { }`, sorted. The
  eleven broken blocks are gone; 139 victory points remain and all of them are in
  the state that claims them.

* **The validator had the bug in its sights and did not fire** — `parse_states()`
  had an unused `vps = re.findall(…)` line and a `has_vp` flag that nothing read.
  It now walks the brace tree of every state, records the scope chain of every
  `victory_points` block, and fails the build on four things: a block that is not a
  direct child of `history`, an odd number of tokens, a duplicate province, or a
  province that is not in the state's `provinces` list. Feeding it the old blocks
  reproduces the error text verbatim, so the check is not theoretical.

* **`history/states/1-bedfordshire.txt` is not one of our files** — the log names
  the file that produced the error, and that name is neither vanilla (vanilla calls
  it `1 - Bedfordshire.txt`) nor ours (we ship four regional files, not 121). The
  same log names `338-Gloucestershire.txt` next to our own Gloucestershire. Our
  `descriptor.mod` replaces `history/states` outright, so with Kernow alone installed
  none of those files exist and vanilla's ~1,000 state files are ignored. The log
  therefore comes from an install with an older Kernow build (before the states were
  consolidated into four files) or from a second state mod loading alongside. Nothing
  to fix in the current tree; do not re-add per-county files to chase the message.

* **`Malformed token` on four- and five-digit numbers** — every one of those numbers
  is a vanilla province id (1–13413) inside a `provinces = { }` list. Our provinces
  are 1–403 and every id in our state files resolves against `map/definition.csv`,
  which `validate.py` checks both ways (no state references a missing province, no
  land province is in no state). Same conclusion: other mod's states, not ours.

* **`… Region has overlapping temperature intervals` / `temperature doesn't cover the
  whole year, ending on 11.0 instead of 30.11`** — these come from the game's own
  `common/` weather data. Kernow ships no weather or temperature file at all
  (`find . -iname '*weather*' -o -iname '*temperature*'` is empty) and none of the
  region names in the message are ours (ours are the counties, plus `Ireland`,
  `Cornwall`, …). With `descriptor.mod` replacing only the folders listed in
  `docs/STAGES.md`, vanilla weather keeps loading unchanged. Engine/vanilla noise.

* **`bel_fr_idle_001 already added`, `aus_de_*`, `ui_raid_*`, `Duplicate texture
  GER_paratrooper_*`, `incorrect checksum for DLC`** — German, Austrian, Belgian and
  Dutch voice lines, German paratrooper textures and DLC checksums. Kernow ships no
  `sound/` directory and no `.asset` file (checked), so these are the base game and
  its DLC talking to each other. Nothing to do.

The lesson worth keeping: an `error.log` names the file that failed, so always map the
name back to a real path before believing it. Three of the six items above were
another mod's or vanilla's, and only the victory points were ours — but those were
ours in the worst way, because they would have silently emptied every scenario
victory point on the map.

## Cycle 12 — every TGA in the mod was upside down  ✔

The portraits were the trigger, but the bug was older than them. Cutting 21 real
portraits out of public-domain paintings produced images that looked correct in
every preview and were stored inverted on disk:

* **Pillow writes TGA bottom-up.** Its writer sets the image-descriptor origin
  bit to "bottom left" and stores the first pixel row as the *bottom* row.
  `Image.save("*.tga")` therefore produced a file whose bytes run upwards.
* **The engine ignores that bit.** Hearts of Iron IV reads TGA top-down
  regardless of the descriptor. Everything this mod had ever written through
  Pillow — 63 portraits and 78 flags — was therefore drawn flipped in game: a
  flag with a canton in the corner had it in the wrong corner, and a portrait
  was upside down.
* **The previews hid it.** ImageMagick honours the origin bit, so the flipped
  files looked right in `docs/previews/` while being wrong in the game. The
  Stage 6d DDS fix ("textures were flipped and re-converted") was the same bug
  seen through a different converter, and it was patched at the DDS stage
  instead of at the source.

`tools/data/tga.py` now writes uncompressed BGRA rows top-down with the origin
bit set to match, and both generators (`build_characters.py` for flags and
placeholders, `make_portraits.py` for real portraits) go through it. `validate.py`
reads the 18-byte TGA header of every flag and portrait and fails the build if
the origin bit is clear, so a future `img.save("x.tga")` cannot creep back in.

