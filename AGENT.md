# Working on Kernow from this machine (agent instructions)

You are continuing a total conversion for Hearts of Iron IV 1.20.1 — England,
Scotland and Ireland in 1642 — that does not yet reach the main menu. The game is
installed on this machine, so you can do what previous sessions could not: launch
it.

Read `docs/AUTOTEST.md` first, then `docs/BUGCHECK.md` (the full error history) and
`docs/STAGES.md` (how the content was generated). Everything below is the distilled
version.

## The loop

```
python tools/autotest.py --max-runs 10      # grind out the mechanical fixes
python tools/validate.py                    # must print "OK - no errors"
git log --oneline -5                        # the loop commits each fix
```

If the loop exits 3 it has run out of mechanical fixes: read the newest
`runs/NNN/summary.md`, and if it names a file of ours, fix it, validate, launch
again. Never leave `validate.py` failing — the loop refuses to launch on it, and so
should you.

One iteration is ~90 seconds: launch, crash, read. Do not batch fixes across an
unvalidated change; one hypothesis per launch is faster than three guesses per
launch.

## Invariants you must not break

* **`validate.py`, `audit.py`, `check_focus.py` must pass** before every launch.
* **Every state's provinces must sit in one strategic region** (`validate.py`
  checks it). The engine logs `MAP_ERROR: State … has provinces belonging to
  different strategic areas` and then aborts map initialisation — that was the
  0.6.2 crash, 121 of them.
* **Every folder named by `replace_path` must exist in the mod.** A replaced folder
  that is absent silently loses its marker file and the engine starts mixing
  vanilla 1936 content into a 1642 conversion.
* **`common/ideas` is replaced, and the laws live in `common/ideas/00_kernow_laws.txt`.**
  The history files set `volunteer_only`, `civilian_economy`, `free_trade` by name,
  so every id they use must be defined there (both spellings where the vanilla ids
  differ between versions). Leaving the vanilla ideas in place - the old approach -
  meant 580 error lines and vanilla ideas calling scripted triggers this mod deletes.
* **Never edit the map geometry** (`provinces.bmp`, `definition.csv`, `states`) to
  chase a log line without saying so first; `tools/repair_map.py` and
  `tools/build_map.py` exist for that and are reversible.

## Rules learned the hard way

1. **`replace_path` hides the base game's copy of a folder, not a DLC's** — and a
   DLC's copy is mounted *after* the mod, so a same-name stub does **not** override
   it either. Twenty identical runs proved that: stubs written in run 1 were still
   being ignored in run 20. Stubs only beat base-game content. To remove DLC
   content, disable the DLC (`python tools\autotest.py --disable-dlcs`, which writes
   `dlc_load.json`), because a 1642 conversion has no use for 1936 DLC content.
2. **`replace_path` also works on `map/` subfolders** — `map/strategicregions` and
   `map/supplyareas` are replaced for that reason.
3. **Triggers are `has_stability`, `has_war_support`, `has_manpower`.** `stability`,
   `war_support` and `manpower` alone are 1936-era names the parser rejects.
4. **`add_equipment_to_stockpile` takes an equipment name** (`ship_hull_light_1`,
   `infantry_equipment`), never a technology category (`naval_equipment`).
5. **Trust exact-file greps only.** A log is 40,000 lines of other people's content;
   the claim "our file is clean" needs `grep 'in file: "events/kernow'`, not a
   reading.
6. **Read `meta.yml` when a crash has no error line.** With `-crash_data_log` it
   ends with `LastRead: <file>` — the file the engine was reading when it died.

## What "success" looks like

The process staying alive past the loading screen and into the main menu (vanilla
reaches it in 20 s on this machine, so anything less means the mod), then a new game
starting in 1642 with England, Scotland, Ireland, the Royalists and the
four other tags on the map. The loop treats alive-after-150-seconds as success;
confirm by actually starting a campaign and checking:
states own the right provinces, the seven countries have their focus trees, no
`MAP_ERROR` in `logs/error.log`, and the date starts at 1642.

Report back with: the run number, the last error signatures that remain, and the
`LastRead` line if there is a crash directory.
