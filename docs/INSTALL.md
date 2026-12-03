# Installing, and reporting a crash

## Install

The game's mod folder is `Documents/Paradox Interactive/Hearts of Iron IV/mod`.

1. Delete any old `mod/kernow` folder and `mod/kernow.mod`. Leftover files from an
   older version still load.
2. Copy the repository to `mod/kernow`, so that `mod/kernow/descriptor.mod` exists.
3. Copy `kernow.mod` into `mod/`.
4. Copy `addons/kernow_armies.mod`, `addons/kernow_doctrines.mod`,
   `addons/kernow_politics.mod` and `addons/kernow_frontend.mod` into `mod/`.

Each `.mod` file in `mod/` is what the launcher lists. Its `path=` line points at
the mod's folder, and its `replace_path` lines tell the game which base-game
folders to hide. A Kernow folder without its `.mod` file loads as a plain mod, on
top of the 1936 world, and cannot work.

| `.mod` file | `path=` |
|---|---|
| `kernow.mod` | `mod/kernow` |
| `kernow_armies.mod` | `mod/kernow/addons/kernow_armies` |
| `kernow_doctrines.mod` | `mod/kernow/addons/kernow_doctrines` |
| `kernow_politics.mod` | `mod/kernow/addons/kernow_politics` |
| `kernow_frontend.mod` | `mod/kernow/addons/kernow_frontend` |

If you put the mod in a folder with a different name, change the `path=` lines to
match.

## Which mods to enable

The core, *Kernow: The Wars of the Three Kingdoms*, is the map, the states, the
seven countries, their rulers and commanders, the five creeds and the bookmarks.
Everything else is base-game: technologies, doctrines, units, laws.

The add-ons each need the core, and the launcher loads the core first:

* **Armies of 1642** replaces the technology tree and the starting armies with
  pike and shot, horse, dragoons and ordnance, and adds the 1642 fleets.
* **Doctrines of 1642** adds five grand doctrines to the land and naval doctrine
  tabs.
* **Politics of 1642** adds the focus trees, events, decisions, laws, spirits and
  advisors. Some of its rewards are Armies equipment, so enable both.
* **Menu and Loading Screens** replaces the loading screens and the main-menu
  picture.

## Testing a new version

Enable the core alone first. If the game reaches the main menu and a bookmark
starts, add the add-ons one at a time: Armies, Doctrines, Politics, Menu and
Loading Screens. The first one that crashes holds the fault.

## Reporting a crash

Add `-debug -crash_data_log` to the game's launch options (Steam: right-click
Hearts of Iron IV, Properties, Launch Options). After a crash, send:

* `exception.txt` and `meta.yml` from the newest folder in
  `Documents/Paradox Interactive/Hearts of Iron IV/crashes/`;
* `error.log` from `Documents/Paradox Interactive/Hearts of Iron IV/logs/`;
* the list of mods in the playset.

Some `error.log` lines appear with any version and are not this mod's: duplicate
voice-over sound names from a DLC (`Sound with name '...' already added`),
`incorrect checksum for DLC`, and the equipment designer's `graphic_db` lines.
Lines that name a 1936 country such as `GER` or `SOV`, in a base-game folder the
core keeps (for example `common/ideas` or `common/technologies`), are expected:
those folders are the base game's own while the add-on that replaces them is off.
