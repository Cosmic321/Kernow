# Kernow: The Wars of the Three Kingdoms (1642–1651)

A total conversion for **Hearts of Iron IV 1.20.x** set in the English, Scottish and
Irish civil wars, on a map of Great Britain and Ireland: 121 county states, 398 land
provinces and 826 sea zones. The map is the game's own size (5632 × 2048), with the
islands in the middle and open sea around them.

![The map in August 1642](docs/previews/map.png)

## One core mod and four add-ons

From 0.8.0 the mod is split in five. The **core** is the map and the people. It
runs on the base game's own technologies, doctrines, units, laws and traits. Each
**add-on** is a separate mod that needs the core, and puts back one part of the
period content.

| Mod (as the launcher lists it) | Folder | What it adds |
|---|---|---|
| **Kernow: The Wars of the Three Kingdoms** | repository root | the map, 121 states, 7 countries, 45 rulers, generals and admirals, 5 creeds, 2 bookmarks |
| Kernow: Armies of 1642 | `addons/kernow_armies` | pike and shot, horse, dragoons, ordnance; 1642 equipment and technologies; the regiments and fleets of August 1642; AI templates; ship and division names |
| Kernow: Doctrines of 1642 | `addons/kernow_doctrines` | five grand doctrines, 26 subdoctrines, 13 tracks, in the base game's land and naval doctrine tabs |
| Kernow: Politics of 1642 | `addons/kernow_politics` | seven focus trees, events and news events, decisions, laws and spirits, advisors and their traits, commander traits, cosmetic names, AI plans |
| Kernow: Menu and Loading Screens | `addons/kernow_frontend` | five period paintings as loading screens and a sixth as the main menu |

Politics hands out the Armies add-on's muskets and pikes in some focuses, so use
the two together.

## Installing

The game's mod folder is `Documents/Paradox Interactive/Hearts of Iron IV/mod`.

1. **Delete any old copy first**: the `mod/kernow` folder *and* `mod/kernow.mod`.
   Files from an older version that are left in place still load, and 0.8.0 moved
   most of the mod into `addons/`.
2. Copy this whole folder to `mod/kernow`, so that `descriptor.mod` ends up at
   `mod/kernow/descriptor.mod`.
3. Copy `kernow.mod` from the folder into `mod/`.
4. Copy the four files in `addons/` that end in `.mod` into `mod/` too:
   `kernow_armies.mod`, `kernow_doctrines.mod`, `kernow_politics.mod` and
   `kernow_frontend.mod`.

`mod/` should then hold one `kernow` folder and five `.mod` files.

## First launch: core alone, then one add-on at a time

1. In the launcher, make a new playset that contains **only**
   *Kernow: The Wars of the Three Kingdoms*. Start the game and pick
   *The Standard at Nottingham* (22 August 1642) or *The Long Parliament*
   (1 November 1640).
2. If that starts, add **one** add-on, launch, and repeat in this order: Armies,
   Doctrines, Politics, Menu and Loading Screens.
3. If a launch crashes, the add-on you just added holds the fault. Send
   `exception.txt`, `meta.yml` and `error.log` from that crash, and say which mods
   were in the playset.

If the core alone crashes, send the same three files and say so: the fault is
then in the map, the states, the countries or the characters.

## Design notes

* **One state per historic county.** Yorkshire is split into its three ridings
  and Inverness-shire into north and south. The Isle of Man is a separate
  lordship.
* **Population, not fantasy manpower.** Every state carries an estimate of its
  1642 population, and state manpower is 18% of it.
* **Both English parties core every English state**, as in a vanilla civil war.
* **Ireland changes hands on 23 October 1641**, in its own dated block in the
  state history.
* **Resources are relocalised, not replaced** (steel is iron, tungsten is
  saltpetre, and so on), because resource types are fixed by the engine.

More detail: `docs/GAMEPLAY.md` (player's guide), `docs/INSTALL.md` (install and
crash reports), `CHANGELOG.md` (what changed and why).

## Known limitations

* The map is generated from the real coastline (Natural Earth), with counties
  grown from their historic centres. It is not survey-accurate, the relief is
  procedural and the rivers are flat.
* No music.
* Nothing in this repository has been run in the game from here. The checks are
  static: syntax, references and map consistency. A crash report from your
  machine is the only real test.
