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

## Cycle 13 — the mod on 1.20  ✔

A second `error.log` arrived, this time from **1.20.1 "Operation Postern"**
(`0fd124c53`, 25 November 2026) — four minor versions newer than the 1.16 the mod
was written for. The crash itself (`EXCEPTION_ACCESS_VIOLATION` on the loading
thread, `system.log` ending on a content-parse line) is what a game does when the
country layer is missing rather than what it does when a texture is bad, and the
first item below is why the country layer was missing.

The log named sixteen files of ours, in 117 error lines, and every one of them
resolved to a real defect this time — no vanilla noise in this batch, though the
log still carried its usual 7,800 untargeted `Malformed token` lines, 1,000
`names_divisions` reports, the China/`TODO` countrytag lines and the
`bel_fr_idle_*` voice warnings. The method was the same as Cycle 11: normalise the
messages into shapes, count them, then match the `in file:` path of each shape
against `git ls-files` before believing it is ours.

* **`common/country_tags/00_kernow_tags.txt` — `unexpected token … ( 214 )`,
  `… ( 32 )`.** Those two numbers are the first values of the first two colour
  blocks. 1.20's tag file is a map of tag to *country-file path*; colours live in
  `common/countries/<TAG>.txt`. Because the file was rejected, **no tag existed**:
  the bookmark named `default_country = ROY`, all seven `history/countries` files
  and the orders of battle addressed countries that had never been created. This is
  the first thing to fix in any total conversion, and it explains a crash that
  looks like a parse failure in `system.log`.
* **`common/ideologies/00_kernow_ideologies.txt` — 40 errors, 8 shapes.** The
  `can_*` rules, `war_impact_on_world_tension`, `faction_impact_on_world_tension`
  and the `modifiers = { }` wrapper are keys of the *ideology*, not of a party
  type. 1.20 wants `rules = { }` on the ideology, the party types listed under
  `types = { }`, and the colour/tension/modifier keys beside them. All five
  ideologies were one block too deep.
* **`common/units/*.txt` — 9 `Invalid subunit category`, and a much larger
  consequence.** Two faults in one place. The categories: 1.20 renamed
  `category_infantry` to `category_conventional_infantry` and deleted
  `category_mobile_infantry` and `category_support` outright (MD's 1.20 unit files
  were the reference). The structural fault: the files were called
  `infantry.txt`, `cavalry.txt` and `artillery.txt`, so they *replaced* vanilla's
  sub-unit files instead of adding to them — vanilla's own `infantry`, `cavalry`
  and `artillery` sub-units stopped existing while support companies and
  `common/raids/land_infiltration_custom.txt` still referred to them. Renamed to
  `kw_units_*.txt`.
* **`common/units/equipment/kernow_equipment.txt` — `Malformed token:
  support_equipment`, `… motorized_equipment`.** Both archetypes were removed in
  1.20. Pikes and sword-and-pistol troops are now `infantry_equipment` (the same
  line as matchlocks, which is what a pike-and-shot army actually draws from), the
  subunits' `need` blocks fold their support share into `infantry_equipment`, and
  the wagon is gone rather than left buildable and unusable. Note the same keys in
  a `need = { }` block produce *no* error — the block is free-form, so a dead
  archetype there is silent, which is why the equipment file was the only place the
  removal showed up.
* **Doctrines — 26 errors of four shapes.** `navy_morale_factor` and
  `navy_coordination_factor` are `naval_morale_factor` and `naval_coordination`;
  `category_infantry` is `category_conventional_infantry`; and inside a
  `category_* = { }` reward the sub-unit modifier is spelled `defense`. The British
  `defence` is correct only inside a *terrain* block (`urban = { defence = 0.1 }`),
  which is exactly the kind of detail that is invisible until the engine says so.
  All four lived in `gen_doctrines.py`'s vocabulary, so validation of doctrines now
  starts at the generator.
* **`history/states/*` — 21 × `set victory points takes 2 parameters`.** The Cycle
  11 fix taught the builder to put the block directly under `history` and to
  de-duplicate provinces, but still wrote one block holding several
  `province value` pairs. In 1.20 the block is a history *command* with exactly two
  parameters, so only the first pair of each block survived. `build_map.py` now
  emits one command per victory point; 139 points, unchanged.
* **Five × `Grand doctrine … has mismatched number of tracks and milestones`.**
  `kw_war_of_posts`, `kw_war_of_motion`, `kw_new_model`, `kw_narrow_seas` and
  `kw_letters_of_marque` — all five grand doctrines, and *none of them loaded*.
  This class was missed in the first pass for a mechanical reason worth recording:
  the message carries no `in file:` path, only a doctrine id, so the pass that
  matched paths against `git ls-files` skipped it, and the shape histogram buried
  five lines under 12,663. A crash dump later surfaced `kw_letters_of_marque`
  (truncated as `…f_marque`), which is what sent us back to the log.

  The cause is our own data, not a version change: a milestone is the reward for
  *completing* a track and the engine pairs `milestone[i]` with `track[i]`, so a
  doctrine with N tracks must list exactly N milestones in the same order — the
  1.20 doctrine documentation in Millennium Dawn says so in one line ("milestones
  are in the same order as the tracks"). Ours were written as a schedule of four
  (land) and three (naval) rewards for three- and two-track doctrines, so every
  one was one milestone too long. They are now one-per-track, matched to the arm
  each track covers, with the effects that had to go folded into the doctrine's
  activation bonus. `gen_doctrines.py` refuses a mismatch and `validate.py` counts
  both lists in the emitted files.

* **`map/continent.txt` — 387 × `prov N has no continent`.** The file is no longer
  a province→continent table; 1.20 lists the continents by name and each province
  names one by 1-based index in the eighth column of `definition.csv`. Good example
  of a silent regression: the old file parsed without complaint, and only the
  per-province warnings gave it away.
* **`kernow_end_l_english.yml`, `kernow_traits_l_english.yml` — "should be
  utf-8-bom".** Both had been appended to with a shell heredoc in the previous two
  stages, and a heredoc writes bytes, not a byte-order mark. `fix_localisation.py`
  repaired them; the release checklist already told us to run it.

**What was *not* ours, and must not be "fixed".** The 7,831 bare `Malformed token`
lines with no file reference, the 1,149 state-id conflicts (`Both
"Worcestershire"(ours) and "South Tyrol"(history/states/39-…)`), the 1,000+
`names_divisions` `division_types has unknown token: infantry`, the 64
`Unknown countrytag for ROY owner-change in TODO` lines and the temperature,
`bel_fr_idle_*`, `aus_de_*` and DLC-checksum noise are all *symptoms of the missing
`replace_path` list*, not independent bugs. The launcher reads `mod/*.mod` and the
repository only shipped `descriptor.mod` inside the folder, so the folder was
loaded as an ordinary mod: vanilla's 1936 states, countries and division names all
loaded on top of ours. `kernow.mod` now ships with the same sixteen
`replace_path` lines (adding `common/units/names_divisions`, which we deliberately
do not ship), and both install guides say plainly that copying the folder alone is
not an install. Re-running with the `.mod` file in place should delete that entire
class of message — if it does not, the install is still wrong, not the tree.

**Two suspects that were investigated and cleared.** A crash dump named
`gfx/loadingscreens/kernow_load_0.dds` and `kernow_load_2.dds`, and badly formed
DDS files are a classic cause of exactly this access violation, so all 21 textures
were checked byte by byte: every one is a DDS, none carries a DX10 header (BC7 and
later), and the five 1280×720 DXT1 loading screens are 460,928 bytes each — 128
bytes of header plus 1280×720÷2, precisely what their dimensions imply. The format
is not the cause, and `validate.py` now enforces it. Likewise `mods_registry.json`
at 0 bytes in the dump is the *launcher's* file in `Documents/…/Hearts of Iron
IV/mod/`, not something this repository ships or can repair; deleting it lets the
launcher rebuild it.

The lesson this time is narrower than Cycle 11's and worth writing down: *a total
conversion's worst enemy is a folder copy.* Every symptom that looked like a map
bug — merged states, vanilla country tags, division names for countries that do not
exist — was one missing file outside the mod folder.

## Cycle 14 — second 1.20 log: the mod starts loading  ✔

The first log of the 1.20 era was 12,664 lines and the mod never got past content
parsing. The second one is **1,622 lines**, and the eleven message classes of Cycle
13 are all absent from it: no country-tag parse failure, no ideology rules, no
`category_infantry`, no dead equipment archetypes, no continent warnings, no
victory-point commands, no vanilla state-id conflicts, no `names_divisions`. That
is the whole point of the exercise — with `kernow.mod` present, vanilla's 1936
content stops loading beside ours and the log becomes about us again.

What survived was five classes, 21 lines, and four of the five were mistakes
introduced *by* the previous fix:

* **`category_conventional_infantry`** (13 lines across units and doctrines). I took
  the name from Millennium Dawn's 1.20 files. MD ships
  `common/unit_tags/00_categories.txt`, declaring 73 categories itself, so its
  vocabulary is not the engine's vocabulary. The lesson is exact: *a category name
  is only proven by a run that did not reject it.* The proven list is now
  `category_front_line`, `category_army`, `category_all_infantry`,
  `category_cavalry`, `category_artillery`, `category_mountaineers`,
  `category_marines`, and `validate.py` refuses anything else.
* **`attack` inside a `category_* = { }` block** (4 lines). The block takes
  `soft_attack` / `hard_attack`; a bare `attack` is rejected. The generator's
  vocabulary said otherwise.
* **`map/default.map`, `Unexpected token: max_provinces, near line: 1`** — one
  line, and the most interesting one. 1.20 removed the key, and the engine does not
  skip an unknown key in this file: it abandons the file. No province table, no
  heightmap, no rivers, no terrain. The crash is now sixteen seconds after `Done
  creating device`, which is where the map mesh and its textures are built, so a
  discarded `default.map` is the leading explanation for this dump. Not proven —
  the next log decides — but the file was wrong in any case, and it is now written
  in vanilla's key order with no `max_provinces`.
* **90 lines of vanilla name lists** (`Invalid country tag: blocked_for`,
  `expecting country tag or (generic) keyword`): vanilla's
  `common/units/names/*_names.txt` are keyed by the 1936 tags we remove, so every
  entry is invalid. Replaced folder, 17th.

Two more vanilla folders still complain for the same reason and are left alone
deliberately: `common/ai_navy/goals/goals_<TAG>.txt` (65 lines of "Expected
'default', a continent name or a country tag") and
`common/military_industrial_organization` (60 lines of "Invalid trigger 'PRC'",
"… is not in the tag list"). Both are AI/MIO configuration for countries that do
not exist in 1642; the generic files in them are also the only naval AI this mod
has, so replacing the folders would trade 125 harmless lines for dumber AI. If a
later stage writes its own `ai_navy` goals, replace both then.

## Cycle 15 — the only map error in the log  ✔

`error-2.log` has one `MAP_ERROR` and it is ours:

```
MAP_ERROR: Palette in rivers.bmp is probably not correct
```

Both `rivers.bmp` and `trees.bmp` came out of `Image.fromarray(np.zeros(...),
"P").save(...)`. A Pillow `P` image with no palette attached is written as an
8-bit BMP **with no colour table**: `biClrUsed` = 0, five hundred thousand index
bytes, nothing to index into. `heightmap.bmp` and `terrain.bmp` escaped only
because they pass through `putpalette()` on the way. That is a malformed file
reported by the engine at exactly the stage this crash dies in — sixteen seconds
after `Done creating device`, while the map is built — so it is the leading
suspect, and it was wrong regardless.

Both are now written with a proper 256-entry palette (rivers: index 0 land, 1–255 a
dark-to-light blue ramp; trees: greens on indices 3, 4, 7 and 10, which is what
`default.map`'s `tree = { }` line names). `validate.py` now checks every bitmap in
`map/`: an indexed BMP must declare all 256 entries and be at least palette +
pixels long, a 24-bit one must carry no palette.

Two related items from the same review, recorded so they are not re-litigated:

* **`Province 388–403 has TOO LARGE BOX`** is a box-*size* warning, not evidence
  of stray pixels. Measured on `provinces.bmp`: those sixteen provinces are the sea
  zones, each 40,000–650,000 pixels with a fill ratio of 0.28–0.83, i.e. solid
  shapes. The warning means the bounding box is big — a 2048² map with sixteen sea
  zones gives each one a third of the sea. Land provinces top out at 60×60 and
  never warn. The fix, if wanted, is a finer sea grid (vanilla has hundreds of sea
  provinces where this map has sixteen), which changes province ids and needs
  names; it is a map job, not a bug fix.
* **`max_provinces`** was removed from `map/default.map` in 0.5.6. Worth noting
  that the engine logged `Unexpected token: max_provinces, near line: 1` and then
  went on to read the rest of the file — it used our `provinces.bmp`, our
  `rivers.bmp` (hence the palette message) and our province ids — so the file was
  not discarded whole, and that message is not the crash.

## Cycle 16 — third log: the crash has not moved, so read the timing  ✔

The 0.5.6 build produced a log of the same length (1,626 lines) as the 0.5.5 one,
with `max_provinces`, the thirteen `category_conventional_infantry` errors and the
four bare `attack` errors gone — those fixes held — and the same
`MAP_ERROR: Palette in rivers.bmp` still present, because 0.5.7 (which fixes it) had
not been installed yet. The crash is byte-for-byte the same: same address, same
loader thread, same write.

The useful new fact is the *timing*. The error log runs from 04:03:36 to 04:03:53,
and its last lines are vanilla `common/technology_sharing/*` tag complaints — the
engine streams those at the end of content loading. The crash is stamped 04:03:53,
i.e. the instant loading finished and before the world came up. So this is not a
parser dying mid-file; it is the transition from parsed content to constructed
world, which is the map mesh, the province textures and the first UI frame.

Nine errors *in our own technology files* also surfaced in this run, all generator
bugs of the same shape — a modifier name the engine does not know, or a modifier
with no value at all:

* `military_experience_gain_factor` ×9 → `experience_gain_army_factor`;
* `construction_speed_factor` ×3 → `production_speed_buildings_factor`;
* one `"naval_speed_factor"` with no value in the marine tree, which made the parser
  take the following line as its value (`Malformed token: planning_speed`,
  `Unknown modifier: =`);
* `has_dlc_nsb` / `has_dlc_bba` used as triggers — vanilla's technology-folder gating
  copied verbatim; neither is a trigger name in 1.20, and a 1642 tech folder should
  not be gated on No Step Back in any case.

`gen_tech.py` now refuses to emit a technology effect that is not
`<modifier> = <number>` with a modifier from a known list, so this class cannot come
back. Note that none of these four would *crash* the game — an unknown modifier is
dropped with an error line — so they are log hygiene, not the fault; they are fixed
because a total conversion should have no error lines of its own.

With every message in the log now either vanilla's or fixed, the next move is the
bisect ladder in `docs/INSTALL.md` ("Bisecting a load crash"), starting with
`map` → `map_off`. That single launch answers the only question that matters: map or
content.

## Cycle 17 — fourth log, `map` off: the map is cleared, the content is not  ✔

The fourth run renames `map` away, which is the only launch that can answer "map or
content": every folder is in `replace_path`, so an absent folder means the engine
loads nothing of that kind at all. The game still crashed — 04:10:45, `C0000005` in
the loader thread, a different code address than the earlier rounds
(`0x…BECD03BD` now, `0x…BF48FA20` before) but the same `PHYSFS_swapULE64` stack, the
same 25 seconds after `Done creating device`. The log closes on vanilla's map
complaining that our 121 states claim provinces 1–403, which is exactly the signature
`docs/INSTALL.md` predicts for a run with the map folder removed, so the folder
really was off, and the crash is not the map.

**Stop looking at the map.** `Province N has TOO LARGE BOX`, the `rivers.bmp`
palette message, the 9,819 `land province N has no state` lines in this log — all of
them are consequences of the map being absent or imperfect, not causes. The 0.5.7
palette work was still worth doing (a palette-less BMP is fatal on its own), but it
is not where the crash lives.

What the run did give us is the clearest picture yet of our own error mass, because
with no map the world built far enough to reach files the parsers had never opened:

| File | Errors | Cause | Fix |
|---|---|---|---|
| 7 × `common/national_focus/*.txt` | 584 | `title =` / `desc =` on every focus; localisation reads `<id>` and `<id>_desc` | lines removed |
| `common/on_actions/00_kernow_on_actions.txt` | 30 blocks | `has_global_flag = kw_x = no` — two `=` in one trigger | `NOT = { has_global_flag = kw_x }` |
| same file | 14 | `declare_war_on = { type = annex }` | `annex_everything` (Millennium Dawn's 19 uses, zero plain `annex`) |
| `common/decisions/*.txt`, `common/ai_strategy`, `on_actions` | 19 | `is_at_war` is not a 1.20 trigger | `has_war` |
| `common/ideas/00_kernow_spirits.txt` | 2 | `planning_effect` | `max_planning` |
| 7 × `history/countries/*.txt` | 5 each | files wrapped in `TAG = { … }`; the tag comes from the file name, so `capital`, `oob` and `research_slots` all parsed as invalid effects | wrapper removed, `set_research_slots` |
| `common/unit_leader/kernow_traits.txt` | 2 | `movement` / `attack` are not modifiers | `army_speed_factor` / `army_attack_factor` |

The `history/countries` rewrite then broke `validate.py` in a way worth recording: it
read the country tag by splitting the file text on `=`, which only ever worked
because of the invalid wrapper, and went on to report forty errors against a country
called `set_politics` (the first effect block in the file). It takes the tag from the
file name now, like the focus, state and unit checks always have. A checker that
depends on a bug in the thing it checks is worse than no checker. All seven classes
are build errors now — `check_retired_names()` in `tools/validate.py` prints the file,
the line and the replacement — so a later edit cannot reintroduce one.

Two other classes in this log are **not** ours and can be ignored: the
`has_completed_focus` trigger-validation spam from vanilla's `common/decisions`
(`SPR.txt`, `GER.txt`, `SOV.txt` …, 747/297/225/211/205/186 lines — vanilla files,
keyed to vanilla focuses this total conversion does not have) and the 7,022 parse
errors in `common/raids/*`, `common/ai_navy/goals/*` and `technology_sharing/*`, the
same folders the earlier cycles already listed.

### The frontend art

Separately from the crash: the player still saw 1936 loading screens. Nothing
replaces them, because the frontend rotates every `.dds` found in
`gfx/loadingscreens` and our `loadingscreen_settings.txt` was a file the engine never
read — a plausible-looking invention from an earlier stage, now deleted. The folder
is in `replace_path`, all five screens are rebuilt from their paintings at vanilla's
1920 × 1440 (the old 1280 × 720 art was being stretched), and the main menu and the
background picker are declared through generated files. `tools/make_backgrounds.py
--check` and `tools/validate.py` now fail the build if a DDS, its 192 × 144 tile, its
picker entry or its `GFX_<name>_small` sprite is missing — verified by deleting a
thumbnail and the `replace_path` line in a scratch copy.

### Next

`map` is off the list. Take `gfx` → `gfx_off` next (it carries the loading screens,
the portraits and the flags — if the game loads cleanly there, the fault is a
texture, and the DDS headers are then the place to look), then `interface` →
`interface_off` for the sprite definitions. Both are single-folder renames per
`docs/INSTALL.md`.

## Cycle 18 — fifth log: every remaining line is base-game content  ✔

The 0.5.9 build produced 2,118 lines. Exactly **one** of them names a file this
mod ships:

```
[04:20:44] Error: "Unexpected token: \ufeffideas, near line: 1" in file: "common/ideas/00_kernow_spirits.txt" near line: 187
```

That is a UTF-8 byte order mark at the top of the file. The engine's `.txt` parser
does not strip it - it reads it as a token, rejects the `ideas = {` key and drops
the whole file, so the mod had been running with **no national spirits at all**
since 0.5.9 introduced the BOM during an edit. It is the cheapest possible bug and
the most damaging one in this cycle. `validate.py` now checks byte order marks in
both directions (never in `.txt`/`.gfx`/`.gui`/`.csv`, always in `.yml`) and
`tools/strip_bom.py` fixes an accidental one.

Everything else is base-game. Classified by the file the engine blames:

| Lines | File (vanilla) | What it is |
|---|---|---|
| 544 | `sound/ww_vo.asset`, `sound/gui/*.asset` | the base game and a voice-over DLC define the same sounds; `Sound with name X already added`, `Could not load sound file`, `SoundEffect ... already has category` |
| 296 | *(no file named)* | `TAG - is not in the tag list`, emitted while `portraits` and `common/ideas` are parsed - both now replaced |
| 196 + 281 | `common/ideas/*`, `common/factions/goals/*` | `Unknown trigger-type` / `Invalid trigger` from 1936 ideology and tag triggers |
| 168 | `common/ideas/*` | **kept on purpose** - the vanilla laws live in this folder and the mod's history sets them by name (`volunteer_only`, `civilian_economy`, `free_trade`); replacing it would delete conscription, economy and trade from every country |
| 171 + 38 | `common/ai_navy/goals/*`, `gfx/.../graphic_db/*` | `Expected 'default', a continent name or a country tag` |
| 129 | `portraits/*.txt` | vanilla character portraits for characters that do not exist here, plus 26 `Unexpected token: continent` |
| 91 + 55 | `common/ai_navy/goals/*` | `Invalid country tag: blocked_for` / `available_for` - 1936 tags again |
| 48 + 11 | `common/military_industrial_organization/*` | MIOs keyed to 1936 tags, one of them a `PHI_vicente_lava` "trigger" |
| 47 | `gfx/interface/equipmentdesigner/graphic_db/*` | vanilla tank/plane/ship icon databases |
| 21 + 21 + 15 + 13 + 11 + 7 + 2 + 1 | `common/technology_sharing`, `common/factions`, `common/raids`, `common/units/codenames_operatives`, `common/units/names_railway_guns`, `common/country_leader/00_traits.txt`, `common/ai_faction_theaters`, `common/scorers` | 1936 systems a 1642 conversion does not use |
| 16 | *(no file named)* | `SPA has no original tag...` - Spanish Civil War tags in vanilla AI data |
| 16 | `map/provinces.bmp` | `Province N has TOO LARGE BOX` |
| 7 | `map/provinces.bmp` | `Map invalid X crossing` |
| 6 | `gfx/models/units/*` | duplicated paratrooper textures in the base game |
| 1 | - | `incorrect checksum for DLC` |

### What was actually ours

* **The BOM** (above).
* **`navy_morale_factor`, `navy_coordination_factor`, bare `defence_factor`** in
  `common/ideas/00_kernow_spirits.txt` - flagged by the *fourth* log and still
  present. The 1.20 names are `naval_morale_factor` (Millennium Dawn uses it),
  `naval_coordination` (this mod's doctrines use it and parse cleanly) and
  `army_defence_factor` (the neighbouring spirits use it and parse cleanly).
* **`MAP_ERROR: Palette in rivers.bmp is probably not correct`**, still there
  after 0.5.7, and this time we can say exactly why. The wiki's rivers.bmp note:
  the colourmap must be physically present but the DIB header must declare
  **0 colours**, because the engine then skips the palette; declaring 256 is what
  it calls "probably not correct". Kaiserreich's map has `biClrUsed = 0` for
  rivers and trees and 255 for terrain - and our 0.5.7 fix asserted 256, i.e. it
  changed the file in the wrong direction. Both files now declare 0.
* **Sixteen `TOO LARGE BOX`** - one per sea zone, because a Voronoi cell covered
  the whole Atlantic (850 × 925 px). EarthToHoI4 pins the threshold at 256 px
  ("vanilla's largest 173 x 280"). The sea is now 139 compact zones, every box
  under 248 px, every zone one contiguous piece, slivers merged, and the naval
  strategic regions rebuilt to cover all of them exactly once.
* **Seven `Map invalid X crossing`** - a 2 × 2 block with four different
  provinces at one corner. A scan of the old `provinces.bmp` finds exactly seven
  such blocks, at the seven coordinates in the log. `build_map.py` now clears
  them, checks that no province was torn in two, and repairs the one
  (pre-existing) disconnected province the map shipped.

### Files that changed shape

`tools/validate.py` gained five permanent guards so this cycle cannot repeat:
BOMs, the five retired modifier/trigger names, province boxes, contiguous
provinces and unambiguous corners, the palette-header rule, and a check that
every `replace_path` folder the mod claims to populate really has its file in it.

### Next

The crash is unchanged (same `0x...BF48FA20`, 17 s after `Done creating device`)
and now has no error of ours left to blame. The bisect ladder stands at `gfx` →
`gfx_off`, then `interface` → `interface_off`.

## Cycle 19 — the regenerated map and the file exception  ✔

The map folder was regenerated outside the repository and the game now answers
with a dialog instead of a silent crash:

```
File exception!   Exception in: , line: 524.
Description: Could not open file: .    Reason: not found
```

`virtualfilesystem.cpp:524` with an empty name. Cause: `map/default.map` had been
cut from thirteen keys to nine, dropping `adjacency_rules`, `ambient_object`,
`seasons` and `tree = { 3 4 7 10 }`. The exe resolves those three as fixed paths;
a missing key leaves the path empty, and the empty path is the dot. Restored to the
base game's / Millennium Dawn's shape, and `validate.py` now refuses a default.map
without them.

The regenerated map itself is a keeper - checked independently of the generator:
517 provinces, 0 duplicate colours, 0 pixels outside definition.csv, 0 provinces
without pixels (bar the filler id 0), 0 non-contiguous provinces, 0 ambiguous
corners, no bounding box above 256 px, 12 land + 4 naval regions covering all 517
exactly once, all 387 state provinces still land, all 7 naval bases land and
coastal.

Three things around it were missing and are now written by
`tools/repair_map.py`: province 0 (land/unknown -> sea/ocean), `map/buildings.txt`
(1 row -> 387 supply nodes + 121 air bases), and nine sea localisation keys for
provinces that no longer exist. The legacy `strategicregions.txt` /
`supplyareas.txt` / `terrain.txt` stay deleted - the engine reads the folder for
regions, has no path string for supply areas in 1.20, and takes provincial terrain
from definition.csv.

`trees.bmp` is 600x600, which looks wrong and is right: the engine scales the tree
map at 75/256 of the province map (vanilla: 5632x2048 -> 1650x600). Our own
builder wrote it at 2048x2048, i.e. 3.4x too large, and that rule is now checked.

Checkers: `validate.py` OK (518 provinces, 387 land, 131 sea incl. province 0),
`check_focus.py` OK, `audit.py` OK, `repair_map.py --check` clean, each new guard
fault-injected.

## Cycle 20 — round six: five of ours, 39,166 of theirs  ✗ still crashes

39,171 lines, and exactly five name a Kernow file:

| Line | Error | Fix |
|---|---|---|
| `ai_templates/kernow_templates.txt:62` | `Unknown trigger-type: manpower` | the term was `manpower > 0.5` inside `upgrade_prio`; removed (the proven `has_war = yes` carries it) |
| `on_actions/00_kernow_on_actions.txt:128` | `Unknown trigger-type: stability` | `has_stability < 0.45` |
| `focus/eng_parliament.txt:71,317,738`, `events/kernow_parliament_events.txt:107` | `invalid database object for effect/trigger: naval_equipment` | `add_equipment_to_stockpile` takes an equipment, not the technology category: `ship_hull_light_1` |

Everything else came from base-game and DLC folders. The important discovery of
this cycle is *why* the earlier replacements did not silence them:
**`replace_path` does not reach a folder mounted from a DLC.** The proof is in
the log - `common/ai_navy/goals/goals_FRA.txt` parsed although
`replace_path="common/ai_navy"` was in place, and the MIO folder's contents
included `RAJ_GOE_organization .txt`, a Graveyard of Empires file. The mod is
mounted last, so a same-named file in the mod wins: 202 such files are now stubs.

Eight more folders are replaced outright (scripted_localisation 1,675 lines,
ai_strategy 1,467, scripted_effects 1,086, on_actions 567, scripted_triggers 175,
ai_strategy_plans 121, unit_leader 109, dynamic_modifiers 43), and every folder
in the replace list now exists as a folder in the mod.

The crash itself did not move: `C0000005` at `0x…BECD03BD`, 19 s after device
creation, at "initialising game", with the log ending inside base-game
`scripted_effects` / `on_actions` / `ai_strategy` content. The next test carries
`-crash_data_log`, whose `meta.yml` ends with `LastRead: <file>` - the file the
engine was reading when it died - and a DLC-off run, which separates
DLC-mounted content from the base game's.

Checkers: `validate.py` OK (518 provinces, 40 replaced folders, all present),
`check_focus.py` OK, `audit.py` OK, three new retired-name rules fault-injected.

## Cycle 21 — round seven: the strategic-region crash  ✔ cause found

9,963 lines (from 39,171) and **zero** naming a Kernow file. But 168 `MAP_ERROR`
lines, 121 of them

```
MAP_ERROR: State "County Kildare"(#101) has provinces (#305, #306, #307)
  belonging to different strategic areas: "Transvolga" (#40), "Belarus" (#131),
  "Trans-Urals" (#14)
```

- vanilla 1936 regions. `map/strategicregions/` was never in `replace_path`, so
the base game's ~80 regions loaded alongside the map's 16 and claimed the same
provinces; every state straddled two regions. The engine aborts map
initialisation on that: the crash at `0x…BECD03BD`, the same address round four
died at with the same 121 lines.

Fixed with `replace_path="map/strategicregions"` and
`replace_path="map/supplyareas"` (the pair EaW uses), plus one supply area over
the 121 states so vanilla's - which names vanilla states - cannot load.

Reducing the rest of the log: 29 more DLC stubs, and eight more replaced folders
(unit_medals 104, factions/templates 68, focus_inlay_windows 32, ai_equipment 26,
collections 10, peace_conference/ai_peace 29) plus an empty `common/achievements.txt`
override (115). Left deliberately: `common/ideas` (567 - the laws live there),
`music` (47 - the soundtrack), `graphic_db` (47 - the ship designer's icons) and
`peace_conference/cost_modifiers` (41 - the peace system's own maths).

New permanent guard: **every state's provinces must sit in exactly one strategic
region**, i.e. the engine's own MAP_ERROR, checked before the game ever runs. It
was fault-injected (one province moved to another region -> one error).

Next log expected at roughly 700 lines, 567 of them the deliberate `common/ideas`
ones. If the crash survives that, `-crash_data_log` will name the file.
