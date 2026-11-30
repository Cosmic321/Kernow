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
  contiguous. 16 sea zones.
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

Done except advisors.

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

## Stage 4 — Technology — design locked, build starting

Approach (see `docs/tech_gui_anchors.txt`): the mod reuses vanilla root technology
ids and folder ids so the existing technology screen draws the new trees, and
overrides `common/technology_tags/00_technology.txt` so only period categories and
folders exist. Vanilla tank and aircraft technology files are replaced with empty
`technologies = { }` blocks, and no tank/aircraft equipment is defined.

Planned trees: Foot (pike & shot, firelocks), Horse (cavaliers, cuirassiers,
dragoons), Ordnance (culverins, sakers, siege mortars), Fortification and
siegecraft, Engineers and entrenchment, Logistics and baggage, Signals and
intelligence, Manufactures and magazines, Natural philosophy, Naval (frigates,
great ships, naval ordnance), plus drill/discipline doctrines that replace the
1944 doctrine trees.

## Stage 5 — Units and warfare

Not started.

## Stage 6 — Polish

Not started.
