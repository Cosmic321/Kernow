# Installing and shipping the mod

## Player install

1. Copy the repository contents to
   `Documents/Paradox Interactive/Hearts of Iron IV/mod/kernow`
   (the `descriptor.mod` inside sets `path="mod/kernow"`).
2. Launch Hearts of Iron IV, open the launcher's mod list and enable
   **Kernow: The Wars of the Three Kingdoms**.
3. Start a new game and choose a bookmark:
   * *The Standard at Nottingham* — 22 August 1642, the war already begun.
   * *The Long Parliament* — 1 November 1640, the Bishops' Wars and the Irish
     rebellion still ahead.

The mod replaces twelve vanilla content folders outright (see `descriptor.mod`), so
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
* A `.mod` file outside the folder — the launcher generates it from
  `descriptor.mod`.

## Known limitations

| Limitation | Why | Workaround |
|---|---|---|
| The Air technology tab carries Siegecraft, not aircraft | a mod cannot remove UI tabs without shipping a replacement `interface/countrytechtreeview.gui`, so the dead Air tab is reused | none needed: there is no air war in 1642 |
| There is no air doctrine folder | `common/doctrines` is replaced outright and only the land and navy folders are defined | none needed: nothing flies, so nothing needs a doctrine about flying |
| No music | requires `.ogg` files | add tracks to `music/` and list them in a `.asset` file |
| Vanilla 1936 equipment still exists in the database | equipment archetypes cannot be deleted, only left unlocked | nothing unlocks them, so they never appear in production |
