#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Period ship names.

Writes one name list per tag to ``common/units/names_ships/`` plus the theme
localisation, so that frigates built during the war are called *Constant
Warwick* and *Providence* rather than *HMS Daring*.  The descriptor replaces
``common/units/names_ships`` outright, which removes the vanilla lists for the
same tags and leaves these as the only names any ship can draw.

    python3 tools/gen_ship_names.py
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# tag -> (theme title, prefix, names)
TAGS = {
    "ENG": ("the Parliament's ships", "", [
        "Constant Reformation", "Constant Warwick", "Leopard", "Antelope",
        "Providence", "Expedition", "Assurance", "Warwick", "Lion", "Charles",
        "Swallow", "Entrance", "Foresight", "Nonsuch", "Adventure", "Garland",
        "Mary Rose", "Bonaventure", "Convertine", "Samuel", "Fellowship",
        "Recovery", "Phoenix", "Greyhound", "Roebuck", "Hart", "Katherine",
        "Star", "Crescent", "Pearl", "Increase", "Freeman", "John",
        "William and John", "John and Abigail", "Constant Elizabeth",
        "Fellowship of Dover", "Hopewell", "Diligence", "Providence of London",
    ]),
    "ROY": ("the King's ships", "", [
        "Sovereign of the Seas", "Charles", "Henrietta Maria", "Loyalty",
        "Antelope", "Leopard", "Swallow", "Fortune", "George", "Andrew",
        "Marie", "Bonaventure", "Spy", "Nightingale", "Hector", "Convertine",
        "Little George", "Culpepper", "Guinea", "Assurance", "Providence",
        "Exeter", "Dorothy", "Rainbow", "Vanguard", "Constant", "Reformation",
        "James", "Katherine", "Swiftsure",
    ]),
    "SCO": ("the Covenant's ships", "", [
        "Covenant", "Unity", "Blessing", "Grace", "Providence", "Gift of God",
        "Mary", "James", "Margaret", "Anne", "Elizabeth", "Katherine", "Rose",
        "Lily", "Dolphin", "Falcon", "Swallow", "Speedwell", "Good Fortune",
        "Bon Accord", "Leith", "Edinburgh", "Dundee", "St Andrews",
    ]),
    "SCT": ("the King's men of Aberdeen", "", [
        "Royal James", "King's Gift", "Huntly", "Gordon", "Aberdeen",
        "Bon Accord", "Marquis", "Ogilvy", "Provost", "St Nicholas",
        "Loyalty of Aberdeen", "Montrose", "Strathbogie", "Fetteresso",
        "Drum", "Crathes", "Dee", "Don", "Spey", "Findhorn",
    ]),
    "IRE": ("the Confederation's cruisers", "", [
        "Providence", "St Michael", "St Patrick", "St Anne", "Falcon", "Lily",
        "Harp", "Confederation", "Kilkenny", "Wexford", "Galway", "Waterford",
        "Cork", "St Malo Rose", "Mariana", "Sancta Maria", "Dungannon",
        "Athlone", "Drogheda", "Roscommon", "St Laurence", "Elphin",
    ]),
    "IRL": ("Ormond's ships", "", [
        "Dublin", "Mary of Dublin", "Drogheda", "Tara", "Ormond", "Kildare",
        "Wexford Frigate", "King's Pinnace", "Swan of Chester", "Pale",
        "St George", "Nymph", "Chester", "Liverpool", "Beaumaris", "Holyhead",
    ]),
    "ULS": ("the Laggan's ships", "", [
        "Loyalty of Derry", "Enniskillen", "Carrickfergus", "Londonderry",
        "Coleraine", "Belfast", "Antrim", "Donegal", "Mountjoy", "Goodwill",
        "Comfort", "Foyle", "Bann", "Lagan", "Massareene", "Toome",
        "Dungannon", "Strabane", "Raphoe", "Clogher",
    ]),
}


def starting_ship_names(tag):
    """Names already used by the tag's starting fleet.

    The game deletes a ship outright if a name list hands out a name that the
    same country already has, so the OOB names have to be filtered out of the
    pool rather than rely on luck.
    """
    path = os.path.join(ROOT, "history", "units", f"{tag}_1642.txt")
    if not os.path.exists(path):
        return set()
    import re
    text = open(path, encoding="utf-8-sig").read()
    return set(re.findall(r'ship = \{\s*\n\s*name = "([^"]+)"', text))


def write_ship_names(tag, title, prefix, names):
    lines = [f"# 1642 ship names for {tag}: {title}.",
             "# The descriptor replaces common/units/names_ships, so these are the",
             "# only names a new hull can draw for this tag.",
             ""]
    lines += [f"{tag}_KW_FRIGATE_NAMES_1 = {{",
              "\tname = KW_SHIP_NAMES_" + tag,
              f"\tfor_countries = {{ {tag} }}",
              "",
              "\ttype = ship",
              "\tship_types = { ship_hull_light }",
              ""]
    if prefix:
        lines.append(f'\tprefix = "{prefix}"')
    lines += ["", "\tunique = {"]
    row = []
    for n in names:
        row.append(f'"{n}"')
        if len(row) == 6:
            lines.append("\t\t" + " ".join(row))
            row = []
    if row:
        lines.append("\t\t" + " ".join(row))
    lines += ["\t}", "}", ""]
    path = os.path.join(ROOT, "common", "units", "names_ships",
                        f"{tag}_ship_names.txt")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main():
    loc = ["l_english:"]
    for tag, (title, prefix, names) in TAGS.items():
        taken = starting_ship_names(tag)
        names = [n for n in names if n not in taken]
        write_ship_names(tag, title, prefix, names)
        loc.append(f' KW_SHIP_NAMES_{tag}:0 "Ship names of {tag}"')
        loc.append(f' KW_SHIP_NAMES_{tag}_desc:0 "Frigates built for {title} '
                   f'are named from this list."')
    loc_path = os.path.join(ROOT, "localisation", "english",
                            "kernow_ship_names_l_english.yml")
    with open(loc_path, "w", encoding="utf-8-sig") as f:
        f.write("\n".join(loc) + "\n")
    total = sum(len(v[2]) for v in TAGS.values())
    print(f"ship names: {len(TAGS)} lists, {total} names")
    return 0


if __name__ == "__main__":
    sys.exit(main())
