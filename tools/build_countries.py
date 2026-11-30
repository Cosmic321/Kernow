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
    # a 1642 regiment of foot mustered about 1,000 men; a troop of horse 60-100,
    # a regiment of horse 300-500. One battalion per regiment keeps the starting
    # armies at the size the sources give (Edgehill: ~10,000 foot, ~3,000 horse).
    "Regiment of Foot": regiments("kw_pike_and_shot"),
    "Trained Band": regiments("kw_pike_and_shot", "kw_pike_and_shot"),
    "Regiment of Horse": regiments("kw_horse"),
    "Dragoon Regiment": regiments("kw_dragoon_regiment"),
    "Artillery Train": regiments("kw_ordnance"),
    "Army of the Covenant": regiments("kw_pike_and_shot", "kw_pike_and_shot"),
}

# tag -> list of (unit name, template, state); names and muster grounds from the
# 1642 campaigns (Edgehill order of battle, the Shrewsbury and Northampton musters)
ORDERS_OF_BATTLE = {
    "ROY": [
        # the King's army, mustered at Shrewsbury and Nottingham
        ("Fielding's Regiment of Foot", "Regiment of Foot", "Shropshire"),
        ("Lunsford's Regiment of Foot", "Regiment of Foot", "Shropshire"),
        ("Fitton's Regiment of Foot", "Regiment of Foot", "Cheshire"),
        ("Stradling's Regiment of Foot", "Regiment of Foot", "Glamorganshire"),
        ("Bolle's Regiment of Foot", "Regiment of Foot", "Staffordshire"),
        ("Byron's Regiment of Foot", "Regiment of Foot", "Lancashire"),
        ("Gerard's Regiment of Foot", "Regiment of Foot", "Shropshire"),
        ("Wentworth's Regiment of Foot", "Regiment of Foot", "North Riding of Yorkshire"),
        ("Belasyse's Regiment of Foot", "Regiment of Foot", "North Riding of Yorkshire"),
        ("Prince Rupert's Regiment of Horse", "Regiment of Horse", "Shropshire"),
        ("Wilmot's Regiment of Horse", "Regiment of Horse", "Worcestershire"),
        ("Digby's Regiment of Horse", "Regiment of Horse", "Oxfordshire"),
        ("Grandison's Regiment of Horse", "Regiment of Horse", "Oxfordshire"),
        ("Maurice's Regiment of Horse", "Regiment of Horse", "Worcestershire"),
        ("Goring's Regiment of Horse", "Regiment of Horse", "Nottinghamshire"),
        ("Newcastle's Northern Army", "Army of the Covenant", "North Riding of Yorkshire"),
        ("Hopton's Cornish Army", "Army of the Covenant", "Cornwall"),
        ("The King's Artillery Train", "Artillery Train", "Shropshire"),
        ("Oxford Garrison", "Trained Band", "Oxfordshire"),
        ("Newark Garrison", "Trained Band", "Nottinghamshire"),
        ("The King's Lifeguard of Foot", "Regiment of Foot", "Oxfordshire"),
        ("Lord Molyneux's Regiment of Foot", "Regiment of Foot", "Lancashire"),
        ("Colonel Thomas Tyldesley's Regiment of Foot", "Regiment of Foot", "Lancashire"),
        ("Sir Thomas Aston's Regiment of Foot", "Regiment of Foot", "Cheshire"),
        ("Sir Marmaduke Langdale's Regiment of Horse", "Regiment of Horse", "North Riding of Yorkshire"),
        ("Lord Loughborough's Regiment of Horse", "Regiment of Horse", "Staffordshire"),
        ("Colonel Henry Washington's Dragoons", "Dragoon Regiment", "Shropshire"),
    ],
    "ENG": [
        # Essex's army, the twelve regiments of foot at Edgehill
        ("Earl of Essex's Regiment of Foot", "Regiment of Foot", "Middlesex"),
        ("Lord Brooke's Regiment of Foot", "Regiment of Foot", "Warwickshire"),
        ("Denzil Holles's Regiment of Foot", "Regiment of Foot", "Middlesex"),
        ("Ballard's Regiment of Foot", "Regiment of Foot", "Buckinghamshire"),
        ("Meldrum's Regiment of Foot", "Regiment of Foot", "Northamptonshire"),
        ("Constable's Regiment of Foot", "Regiment of Foot", "East Riding of Yorkshire"),
        ("Robartes's Regiment of Foot", "Regiment of Foot", "Essex"),
        ("Lord Saye and Sele's Regiment of Foot", "Regiment of Foot", "Buckinghamshire"),
        ("Charles Essex's Regiment of Foot", "Regiment of Foot", "Northamptonshire"),
        ("Cholmeley's Regiment of Foot", "Regiment of Foot", "Middlesex"),
        ("Mandeville's Regiment of Foot", "Regiment of Foot", "Huntingdonshire"),
        ("Wharton's Regiment of Foot", "Regiment of Foot", "West Riding of Yorkshire"),
        ("Stapleton's Regiment of Horse", "Regiment of Horse", "Middlesex"),
        ("Balfour's Regiment of Horse", "Regiment of Horse", "Middlesex"),
        ("Fielding's Regiment of Horse", "Regiment of Horse", "Kent"),
        ("Harley's Regiment of Horse", "Regiment of Horse", "Gloucestershire"),
        ("Browne's Dragoons", "Dragoon Regiment", "Middlesex"),
        ("London Trained Bands", "Trained Band", "Middlesex"),
        ("Lord Fairfax's Northern Army", "Army of the Covenant", "West Riding of Yorkshire"),
        ("Waller's Southern Association", "Regiment of Foot", "Hampshire"),
        ("Eastern Association", "Army of the Covenant", "Norfolk"),
        ("Portsmouth Garrison", "Trained Band", "Hampshire"),
        ("Hull Garrison", "Trained Band", "East Riding of Yorkshire"),
        ("Essex Artillery Train", "Artillery Train", "Middlesex"),
        ("Sir Thomas Fairfax's Regiment of Horse", "Regiment of Horse", "West Riding of Yorkshire"),
        ("Lord Grey of Warke's Regiment of Horse", "Regiment of Horse", "Derbyshire"),
        ("John Hampden's Regiment of Foot", "Regiment of Foot", "Buckinghamshire"),
    ],
    "SCO": [
        ("Leven's Regiment of Foot", "Regiment of Foot", "Edinburghshire"),
        ("Baillie's Regiment of Foot", "Regiment of Foot", "Lanarkshire"),
        ("Loudoun's Regiment of Foot", "Regiment of Foot", "Ayrshire"),
        ("Lindsay's Regiment of Foot", "Regiment of Foot", "Fifeshire"),
        ("Army of the Covenant", "Army of the Covenant", "Edinburghshire"),
        ("Leslie's Regiment of Horse", "Regiment of Horse", "Haddingtonshire"),
        ("Argyll's Highlanders", "Regiment of Foot", "Argyllshire"),
        ("Edinburgh Castle Garrison", "Trained Band", "Edinburghshire"),
    ],
    "SCT": [
        ("Montrose's Regiment of Foot", "Regiment of Foot", "Aberdeenshire"),
        ("Mac Colla's Irish Brigade", "Regiment of Foot", "Aberdeenshire"),
        ("Gordon Levies", "Regiment of Foot", "Aberdeenshire"),
        ("Huntly's Horse", "Regiment of Horse", "Banffshire"),
        ("Atholl Highlanders", "Trained Band", "Banffshire"),
    ],
    "IRE": [
        ("Owen Roe O'Neill's Regiment", "Regiment of Foot", "County Cavan"),
        ("Preston's Leinster Regiment", "Regiment of Foot", "County Kilkenny"),
        ("Netterville's Regiment", "Regiment of Foot", "County Westmeath"),
        ("Cork Munster Regiment", "Regiment of Foot", "County Cork"),
        ("Connacht Levies", "Regiment of Foot", "County Galway"),
        ("Ulster Regiment", "Regiment of Foot", "County Tyrone"),
        ("Confederate Horse", "Regiment of Horse", "County Kilkenny"),
        ("Kilkenny Guard", "Trained Band", "County Kilkenny"),
    ],
    "IRL": [
        ("Ormond's Regiment of Foot", "Regiment of Foot", "County Dublin"),
        ("Dublin Garrison", "Trained Band", "County Dublin"),
        ("Inchiquin's Regiment of Horse", "Regiment of Horse", "County Kildare"),
        ("Trim Garrison", "Trained Band", "County Meath"),
        ("Drogheda Garrison", "Trained Band", "County Louth"),
    ],
    "ULS": [
        ("Laggan Regiment", "Regiment of Foot", "County Londonderry"),
        ("Derry Garrison", "Trained Band", "County Londonderry"),
        ("Enniskillen Garrison", "Trained Band", "County Down"),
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


# Starting fleets: (naval base province, ship names). Only light hulls are used,
# because their module ids are the ones that can be verified against a public mod.
FLEET_NAMES = {
    "ENG": "The Fleet for the Parliament",
    "ROY": "The King's Ships",
    "SCO": "The Scottish Squadron",
    "IRE": "The Confederate Squadron",
    "ULS": "The Ulster Squadron",
    "SCT": "The Aberdeen Squadron",
    "IRL": "The Dublin Squadron",
}
FLEET_SQUADRON = {
    "ENG": "The Narrow Seas Squadron",
    "ROY": "The Western Squadron",
    "SCO": "The Forth Squadron",
    "IRE": "The Galway Squadron",
    "ULS": "The Antrim Squadron",
    "SCT": "The Aberdeen Frigates",
    "IRL": "The Dublin Frigates",
}
FLEETS = {
    "ENG": (44, ["Constant Warwick", "Assurance", "Parliament Frigate", "Warwick", "Providence", "Expedition"]),
    "ROY": (26, ["Assurance Royal", "Charles", "Antelope"]),
    "SCO": (206, ["Unicorn", "Covenant", "Leith Frigate"]),
    "IRE": (298, ["St Patrick", "Galway Frigate"]),
    "ULS": (260, ["Carrickfergus", "Belfast Frigate"]),
    "SCT": (175, ["Aberdeen", "Gordon"]),
    "IRL": (291, ["Dublin Frigate", "St Lawrence"]),
}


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
        exp = 0.15 if "Horse" in tmpl or "Dragoon" in tmpl else 0.10
        lines.append(f"\t\tstart_experience_factor = {exp}")
        lines.append("\t\tstart_equipment_factor = 0.9")
        lines.append("\t\tstart_manpower_factor = 0.9")
        lines.append("\t}")
    lines.append("\tunits = {")
    if tag in FLEETS:
        port, ships = FLEETS[tag]
        lines.append("\t\tfleet = {")
        lines.append(f'\t\t\tname = "{FLEET_NAMES[tag]}"')
        lines.append(f"\t\t\tnaval_base = {port}")
        lines.append("\t\t\ttask_force = {")
        lines.append(f'\t\t\t\tname = "{FLEET_SQUADRON[tag]}"')
        lines.append(f"\t\t\t\tlocation = {port}")
        for ship in ships:
            lines.append("\t\t\t\tship = {")
            lines.append(f'\t\t\t\t\tname = "{ship}"')
            lines.append("\t\t\t\t\tdefinition = ship_hull_light_1")
            lines.append("\t\t\t\t\tstart_experience_factor = 0.2")
            lines.append("\t\t\t\t\tequipment = {")
            lines.append(f"\t\t\t\t\t\tship_hull_light_1 = {{ amount = 1 owner = {tag} version_name = \"Frigate\" }}")
            lines.append("\t\t\t\t\t}")
            lines.append("\t\t\t\t}")
        lines.append("\t\t\t}")
        lines.append("\t\t}")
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
    lines.append(f"\tresearch_slots = 3")
    techs = ["infantry_weapons", "support_weapons", "tech_support", "motorised_infantry",
             "basic_train", "gw_artillery", "gwtank", "radio",
             "electronic_mechanical_engineering", "construction1", "basic_machine_tools",
             "fuel_silos", "early_ship_hull_light", "early_ship_hull_cruiser",
             "basic_battery", "mtg_transport"]
    techs += {"SCO": ["tech_mountaineers", "kw_clan_levy"],
              "SCT": ["tech_mountaineers", "kw_clan_levy"],
              "ENG": ["marines"],
              "IRE": ["tech_mountaineers"],
              "ULS": ["tech_mountaineers"]}.get(tag, [])
    lines.append("\tset_technology = {")
    for t in techs:
        lines.append(f"\t\t{t} = 1")
    lines.append("\t}")
    if tag in FLEETS:
        lines.append("\tcreate_equipment_variant = {")
        lines.append('\t\tname = "Frigate"')
        lines.append("\t\ttype = ship_hull_light_1")
        lines.append("\t\tmodules = {")
        lines.append("\t\t\tfixed_ship_battery_slot = ship_light_battery_1")
        lines.append("\t\t\tfixed_ship_engine_slot = light_ship_engine_1")
        lines.append("\t\t}")
        lines.append("\t}")
    laws = {
        "ENG": ["limited_conscription", "low_economic_mobilisation", "limited_exports"],
        "ROY": ["volunteer_only", "civilian_economy", "free_trade"],
        "SCO": ["limited_conscription", "early_mobilisation", "export_focus"],
        "SCT": ["volunteer_only", "undisturbed_isolation", "free_trade"],
        "IRE": ["extensive_conscription", "partial_economic_mobilisation", "closed_economy"],
        "IRL": ["volunteer_only", "civilian_economy", "limited_exports"],
        "ULS": ["limited_conscription", "civilian_economy", "export_focus"],
    }[tag]
    lines.append("\tadd_ideas = {")
    for law in laws:
        lines.append(f"\t\t{law}")
    lines.append("\t}")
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
