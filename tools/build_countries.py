#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Writes country history, orders of battle and country localisation.

Troop numbers are set from the historical record for autumn 1642:
  * Earl of Essex's army at Edgehill       ~13,000 foot, 2,500 horse
  * the King's army at Edgehill            ~9,000 foot, 2,000 horse
  * London Trained Bands (brigade)         ~6,000
  * Newcastle's northern army              ~6,000
  * Hopton's Cornish army                  ~4,000
  * Leven's Army of the Covenant           ~18,000 (crossed in Jan 1644)
Each HOI4 "regiment of foot" template is 3 battalions, so sizes are scaled;
manpower cost of every battalion comes from the unit files (Stage 5).

Run: python3 tools/build_countries.py   (after build_map.py)
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

with open(os.path.join(ROOT, "tools", "build", "state_summary.json")) as f:
    SUMMARY = json.load(f)
PROV_OF = {st["name"]: st["provinces"][0] for st in SUMMARY["states"]}


def prov(state, idx=0):
    for st in SUMMARY["states"]:
        if st["name"] == state:
            return st["provinces"][min(idx, len(st["provinces"]) - 1)]
    raise KeyError(state)


TAG_INFO = {
    "ENG": dict(name="Parliamentary England", capital="Middlesex", party="moderate_parliamentarian",
                pops={"moderate_parliamentarian": 55, "radical_parliamentarian": 25,
                      "absolutist_royalist": 15, "covenanter": 5, "catholic_confederate": 0},
                stability=0.65, war_support=0.55, research=2,
                characters=["ENG_pym", "ENG_essex", "ENG_fairfax", "ENG_cromwell",
                            "ENG_manchester", "ENG_skippon", "ENG_ireton", "ENG_fairfax_snr",
                            "ENG_waller", "ENG_warwick", "ENG_batten", "ENG_holles",
                            "ENG_vane", "ENG_lilburne"]),
    "ROY": dict(name="Royalist England", capital="Oxfordshire", party="absolutist_royalist",
                pops={"absolutist_royalist": 70, "moderate_parliamentarian": 20,
                      "radical_parliamentarian": 5, "covenanter": 5, "catholic_confederate": 0},
                stability=0.55, war_support=0.60, research=2,
                characters=["ROY_charles_i", "ROY_rupert", "ROY_maurice", "ROY_newcastle",
                            "ROY_hopton", "ROY_goring", "ROY_lindsey", "ROY_derby",
                            "ROY_pennington", "ROY_henrietta_maria", "ROY_digby", "ROY_hyde"]),
    "SCO": dict(name="Covenanter Scotland", capital="Edinburghshire", party="covenanter",
                pops={"covenanter": 80, "moderate_parliamentarian": 10, "absolutist_royalist": 8,
                      "radical_parliamentarian": 2, "catholic_confederate": 0},
                stability=0.70, war_support=0.45, research=2,
                characters=["SCO_argyll", "SCO_leven", "SCO_david_leslie", "SCO_baillie",
                            "SCO_hamilton"]),
    "SCT": dict(name="Royalist Scotland", capital="Aberdeenshire", party="absolutist_royalist",
                pops={"absolutist_royalist": 60, "covenanter": 40, "moderate_parliamentarian": 0,
                      "radical_parliamentarian": 0, "catholic_confederate": 0},
                stability=0.40, war_support=0.65, research=1,
                characters=["SCT_montrose", "SCT_macolla", "SCT_aboyne"]),
    "IRE": dict(name="Confederate Ireland", capital="County Kilkenny", party="catholic_confederate",
                pops={"catholic_confederate": 75, "absolutist_royalist": 20,
                      "moderate_parliamentarian": 5, "radical_parliamentarian": 0, "covenanter": 0},
                stability=0.50, war_support=0.60, research=2,
                characters=["IRE_bellings", "IRE_oneill", "IRE_preston", "IRE_barry",
                            "IRE_rinuccini"]),
    "IRL": dict(name="Royalist Ireland", capital="County Dublin", party="absolutist_royalist",
                pops={"absolutist_royalist": 65, "catholic_confederate": 20,
                      "moderate_parliamentarian": 15, "radical_parliamentarian": 0, "covenanter": 0},
                stability=0.45, war_support=0.50, research=2,
                characters=["ROY_ormond", "IRL_inchiquin"]),
    "ULS": dict(name="Ulster Protestants", capital="County Londonderry", party="covenanter",
                pops={"covenanter": 60, "moderate_parliamentarian": 25,
                      "absolutist_royalist": 15, "radical_parliamentarian": 0, "catholic_confederate": 0},
                stability=0.55, war_support=0.70, research=1,
                characters=["ULS_stewart_r", "ULS_stewart_w", "ULS_monro"]),
}

# province-level layout helper for OOB templates ------------------------------


def regiments(*battalions):
    """Lay battalions out on the 5-column grid, one slot each."""
    return [(b, i % 5, i // 5) for i, b in enumerate(battalions)]


TEMPLATES = {
    "Regiment of Foot": regiments("infantry", "infantry", "infantry"),
    "Trained Band": regiments("infantry", "infantry"),
    "Regiment of Horse": regiments("cavalry", "cavalry"),
    "Field Army": regiments("infantry", "infantry", "infantry", "infantry",
                            "infantry", "cavalry", "cavalry", "artillery"),
    "Army of the Covenant": regiments("infantry", "infantry", "infantry", "infantry",
                                      "cavalry", "artillery"),
}

# tag -> list of (unit name, template, state)
ORDERS_OF_BATTLE = {
    "ROY": [
        ("The King's Army", "Field Army", "Nottinghamshire"),
        ("Prince Rupert's Horse", "Regiment of Horse", "Shropshire"),
        ("Prince Maurice's Horse", "Regiment of Horse", "Worcestershire"),
        ("Newcastle's Northern Army", "Field Army", "North Riding of Yorkshire"),
        ("Hopton's Cornish Army", "Field Army", "Cornwall"),
        ("Welsh Levies", "Regiment of Foot", "Denbighshire"),
        ("Goring's Horse", "Regiment of Horse", "Kent"),
        ("Oxford Garrison", "Trained Band", "Oxfordshire"),
    ],
    "ENG": [
        ("Earl of Essex's Army", "Field Army", "Middlesex"),
        ("London Trained Bands", "Trained Band", "Middlesex"),
        ("Lord Fairfax's Northern Army", "Field Army", "West Riding of Yorkshire"),
        ("Waller's Southern Association", "Regiment of Foot", "Hampshire"),
        ("Eastern Association", "Field Army", "Norfolk"),
        ("Warwick's Regiment", "Regiment of Foot", "Essex"),
        ("Portsmouth Garrison", "Trained Band", "Hampshire"),
        ("Hull Garrison", "Trained Band", "East Riding of Yorkshire"),
    ],
    "SCO": [
        ("Army of the Covenant", "Army of the Covenant", "Edinburghshire"),
        ("Leslie's Horse", "Regiment of Horse", "Haddingtonshire"),
        ("Army of the West", "Field Army", "Lanarkshire"),
        ("Fife Regiment", "Regiment of Foot", "Fifeshire"),
        ("Argyll's Highlanders", "Regiment of Foot", "Argyllshire"),
        ("Edinburgh Castle Garrison", "Trained Band", "Edinburghshire"),
    ],
    "SCT": [
        ("Montrose's Royalists", "Field Army", "Angus"),
        ("Mac Colla's Irish Brigade", "Regiment of Foot", "Argyllshire"),
        ("Gordon Levies", "Regiment of Foot", "Aberdeenshire"),
        ("Atholl Highlanders", "Trained Band", "Perthshire"),
    ],
    "IRE": [
        ("Owen Roe O'Neill's Army", "Field Army", "County Cavan"),
        ("Preston's Leinster Army", "Field Army", "County Kilkenny"),
        ("Munster Army", "Regiment of Foot", "County Tipperary"),
        ("Connacht Levies", "Regiment of Foot", "County Galway"),
        ("Kilkenny Guard", "Trained Band", "County Kilkenny"),
    ],
    "IRL": [
        ("Ormond's Army", "Field Army", "County Dublin"),
        ("Inchiquin's Horse", "Regiment of Horse", "County Cork"),
        ("Dublin Garrison", "Trained Band", "County Dublin"),
        ("Trim Garrison", "Trained Band", "County Meath"),
    ],
    "ULS": [
        ("Laggan Army", "Field Army", "County Londonderry"),
        ("Enniskillen Garrison", "Trained Band", "County Fermanagh"),
        ("Monro's Regiment", "Regiment of Foot", "County Down"),
        ("Carrickfergus Garrison", "Trained Band", "County Antrim"),
    ],
}


def build_templates(tag):
    used = []
    for name, tmpl, state in ORDERS_OF_BATTLE[tag]:
        if tmpl not in used:
            used.append(tmpl)
    return used


def write_oob(tag):
    lines = [f"{tag}_1642 = {{"]
    for tmpl in build_templates(tag):
        lines.append("\tdivision_template = {")
        lines.append(f'\t\tname = "{tmpl}"')
        lines.append("\t\tregiments = {")
        for b, x, y in TEMPLATES[tmpl]:
            lines.append(f"\t\t\t{b} = {{ {x} {y} }}")
        lines.append("\t\t}")
        lines.append("\t\tsupport = { }")
        lines.append("\t}")
    lines.append("\tunits = {")
    for name, tmpl, state in ORDERS_OF_BATTLE[tag]:
        lines.append("\t\tdivision = {")
        lines.append(f'\t\t\tname = "{name}"')
        lines.append(f"\t\t\tlocation = {prov(state)}")
        lines.append(f'\t\t\tdivision_template = "{tmpl}"')
        lines.append("\t\t}")
    lines.append("\t}")
    lines.append("}")
    with open(os.path.join(ROOT, "history", "units", f"{tag}_1642.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")


def write_country(tag, info):
    lines = [f"{tag} = {{"]
    lines.append("\tset_politics = {")
    lines.append(f"\t\truling_party = {info['party']}")
    lines.append("\t\telections_allowed = no")
    lines.append("\t}")
    lines.append("\tset_popularities = {")
    for k, v in info["pops"].items():
        lines.append(f"\t\t{k} = {v}")
    lines.append("\t}")
    lines.append(f"\tcapital = {prov(info['capital'])}")
    lines.append(f"\tset_stability = {info['stability']}")
    lines.append(f"\tset_war_support = {info['war_support']}")
    lines.append(f"\tresearch_slots = {info['research']}")
    lines.append("\t# characters")
    for c in info["characters"]:
        lines.append(f"\trecruit_character = {c}")
    lines.append(f'\toob = "{tag}_1642"')
    lines.append("}")
    fn = f"{tag} - {info['name']}.txt"
    with open(os.path.join(ROOT, "history", "countries", fn), "w") as f:
        f.write("\n".join(lines) + "\n")


LOC = ['l_english:']

for tag, info in TAG_INFO.items():
    write_country(tag, info)
    write_oob(tag)
    LOC.append(f' {tag}:0 "{info["name"]}"')
    LOC.append(f' {tag}_DEF:0 "{info["name"]}"')
    LOC.append(f' {tag}_ADJ:0 "{info["name"]}"')

IDEOLOGIES = {
    "absolutist_royalist": ("Absolutist Royalist", "Royalists", "Royalist"),
    "moderate_parliamentarian": ("Presbyterian", "Presbyterians", "Presbyterian"),
    "radical_parliamentarian": ("Independent", "Independents", "Independent"),
    "covenanter": ("Covenanter", "Covenanters", "Covenanter"),
    "catholic_confederate": ("Catholic Confederate", "Confederates", "Confederate"),
}
for k, (disp, noun, adj) in IDEOLOGIES.items():
    LOC.append(f' {k}:0 "{disp}"')
    LOC.append(f' {k}_noun:0 "{noun}"')
    LOC.append(f' {k}_adj:0 "{adj}"')
    LOC.append(f' {k}_desc:0 "{disp} government."')

LOC += [
    ' BK_KERNOW_1642:0 "The Standard at Nottingham"',
    ' BK_KERNOW_1642_DESC:0 "22 August 1642. Charles I raises his standard at Nottingham and the kingdoms slide into civil war. Parliament holds London and the fleet; the King holds the north, Wales and the west. Ireland has been in rebellion since October 1641."',
    ' BK_KERNOW_1640:0 "The Long Parliament"',
    ' BK_KERNOW_1640_DESC:0 "1 November 1640. The Long Parliament sits at Westminster, the Bishops\' Wars lost and Strafford in the Tower. Two years of politics remain before the sword is drawn - if the King can be brought to terms, or Parliament broken."',
]

with open(os.path.join(ROOT, "localisation", "english",
                       "kernow_countries_l_english.yml"), "w", encoding="utf-8-sig") as f:
    f.write("\n".join(LOC) + "\n")

print("wrote country histories and OOBs for", ", ".join(TAG_INFO))
