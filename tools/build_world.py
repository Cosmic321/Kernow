#!/usr/bin/env python3
"""
ECW 1642 -- stage 1 world builder.

Turns tools/cache/world.json + tools/ecw_counties.py into the game data:

    history/states/*.txt                      one state per 1642 county
    map/strategicregions/00_ecw_strategic_regions.txt
    map/weatherpositions.txt  unitstacks.txt  buildings.txt
    map/supply_nodes.txt  railways.txt  adjacencies.csv  adjacency_rules.txt
    localisation/english/*.yml
    common/country_tags, common/countries, history/countries   (stage-2 stubs)
    common/bookmarks/00_ecw_bookmarks.txt
    docs/STAGE1_DATA.md                       auditable county table

Manpower model (see docs/STAGE1_MAP.md):
    adult males aged 16-60  ~= 26% of total population
    state manpower          = round(adult males, -2)
A pike-and-shot regiment of c.1,000 men then costs 1,000 manpower, and the
conscription laws added in stage 5 turn that pool into a few percent of the
population actually under arms, which is the historical order of magnitude.
"""
import json
import math
import os
import sys
from collections import defaultdict, deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ecw_counties as data  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "tools", "cache")

ADULT_MALE_SHARE = 0.26
VP_CAP = 20

# strategic regions: (name, [county keys])
LAND_REGIONS = [
    ("Northern England", ["northumberland", "durham", "cumberland", "westmorland", "yorkshire",
                          "lancashire", "cheshire", "derbyshire", "nottinghamshire"]),
    ("The Midlands", ["shropshire", "staffordshire", "warwickshire", "worcestershire",
                      "herefordshire", "leicestershire", "rutland", "northamptonshire",
                      "lincolnshire"]),
    ("East Anglia and the Fens", ["norfolk", "suffolk", "cambridgeshire", "huntingdonshire",
                                  "bedfordshire", "hertfordshire", "essex"]),
    ("London and the Home Counties", ["middlesex", "surrey", "kent", "sussex", "berkshire",
                                      "buckinghamshire", "oxfordshire"]),
    ("Wessex and the West", ["hampshire", "wiltshire", "dorset", "somerset", "devon",
                             "cornwall", "gloucestershire", "monmouthshire"]),
    ("Wales", ["anglesey", "brecknockshire", "caernarvonshire", "cardiganshire",
               "carmarthenshire", "denbighshire", "flintshire", "glamorgan",
               "merionethshire", "montgomeryshire", "pembrokeshire", "radnorshire"]),
    ("The Scottish Lowlands", ["edinburghshire", "haddingtonshire", "linlithgowshire",
                               "berwickshire", "roxburghshire", "selkirkshire", "peeblesshire",
                               "lanarkshire", "renfrewshire", "ayrshire", "dumfriesshire",
                               "kirkcudbrightshire", "wigtownshire", "stirlingshire",
                               "clackmannanshire", "kinross-shire", "fifeshire", "angus",
                               "perthshire", "dumbartonshire", "buteshire"]),
    ("The Scottish Highlands", ["inverness-shire", "ross-shire", "sutherland", "caithness",
                                "argyllshire", "aberdeenshire", "banffshire", "elginshire",
                                "nairnshire", "kincardineshire", "orkney", "shetland"]),
    ("Ulster", ["antrim", "down", "armagh", "londonderry", "tyrone", "fermanagh", "donegal",
                "cavan", "monaghan"]),
    ("Connacht", ["galway", "mayo", "roscommon", "leitrim", "sligo"]),
    ("Leinster", ["dublin", "kildare", "wicklow", "wexford", "carlow", "kilkenny",
                  "queens-county", "kings-county", "meath", "louth", "westmeath", "longford"]),
    ("Munster", ["cork", "kerry", "limerick", "tipperary", "waterford", "clare"]),
]

NAVAL_REGIONS = [
    ("The North Sea", 1.0, 55.5),
    ("The English Channel", -2.5, 50.2),
    ("The Irish Sea", -5.0, 53.6),
    ("The Western Ocean", -9.5, 56.0),
]

COUNTRIES = [
    # tag, name, adjective, colour, capital county, capital town
    ("ROY", "Royalist England", "Royalist", (150, 30, 40), "oxfordshire", "Oxford"),
    ("PAR", "Parliamentarian England", "Parliamentarian", (222, 150, 30), "middlesex", "Westminster"),
    ("SCO", "The Covenanting Kingdom", "Covenanter", (40, 90, 160), "edinburghshire", "Edinburgh"),
    ("CFE", "Confederate Ireland", "Confederate", (30, 120, 70), "kilkenny", "Kilkenny"),
    ("ULS", "The Ulster Protestants", "Ulster", (200, 90, 40), "antrim", "Carrickfergus"),
    ("ORM", "The King's Lord Lieutenant", "Ormondist", (120, 60, 140), "dublin", "Dublin"),
]

WEATHER_TEMPLATE = [
    # (day, month, temp_low, temp_high, no_phenomenon, rain_light, rain_heavy, snow, mud)
    (0, 0, 1, 7, 0.40, 0.42, 0.18, 0.10, 1.60),
    (0, 1, 1, 8, 0.44, 0.38, 0.14, 0.08, 1.55),
    (0, 2, 2, 10, 0.50, 0.36, 0.10, 0.04, 1.30),
    (0, 3, 4, 13, 0.55, 0.34, 0.08, 0.01, 1.00),
    (0, 4, 7, 16, 0.55, 0.34, 0.08, 0.00, 0.85),
    (0, 5, 10, 19, 0.56, 0.32, 0.08, 0.00, 0.70),
    (0, 6, 12, 21, 0.58, 0.30, 0.08, 0.00, 0.65),
    (0, 7, 12, 21, 0.56, 0.32, 0.09, 0.00, 0.70),
    (0, 8, 10, 18, 0.52, 0.36, 0.10, 0.00, 0.95),
    (0, 9, 7, 14, 0.46, 0.40, 0.13, 0.00, 1.35),
    (0, 10, 3, 10, 0.42, 0.40, 0.16, 0.03, 1.55),
    (0, 11, 2, 8, 0.38, 0.40, 0.18, 0.08, 1.65),
]


# --------------------------------------------------------------------------- helpers
def load():
    world = json.load(open(os.path.join(CACHE, "world.json")))
    provinces = world["provinces"]
    return provinces


def by_county(provinces):
    states = defaultdict(list)
    for p in provinces:
        if p["region"] != "sea":
            states[p["county"]].append(p)
    return states


def fmt_num(v):
    return str(int(v))


# --------------------------------------------------------------------------- states
def build_states(provinces):
    counties = {c["key"]: c for c in data.COUNTIES}
    grouped = by_county(provinces)
    order = [c["key"] for c in data.COUNTIES]

    states = []
    for sid, key in enumerate(order, start=1):
        c = counties[key]
        provs = sorted(grouped.get(key, []), key=lambda p: p["id"])
        if not provs:
            print(f"  !! state {key} has no provinces")
            continue
        manpower = int(round(c["pop"] * ADULT_MALE_SHARE, -2))
        vps = [(p["id"], min(p["vp"], VP_CAP)) for p in provs if p["vp"] > 0]
        vps.sort(key=lambda t: -t[1])
        supplies = c["supplies"]
        if supplies is None:
            supplies = round(min(1.0, 0.25 + c["pop"] / 400000.0), 2)
        states.append(dict(id=sid, key=key, name=c["name"], region=c["region"],
                           owner=c["owner"], category=c["category"], infra=c["infra"],
                           pop=c["pop"], manpower=manpower, provinces=[p["id"] for p in provs],
                           vps=vps, res=c["res"], supplies=supplies,
                           towns=[(p["id"], p["name"], p["vp"], p["coastal"]) for p in provs]))
    return states


def write_states(states):
    outdir = os.path.join(ROOT, "history", "states")
    os.makedirs(outdir, exist_ok=True)
    for old in os.listdir(outdir):
        os.remove(os.path.join(outdir, old))
    for s in states:
        lines = ["state = {",
                 f"\tid = {s['id']}",
                 f'\tname = "STATE_{s["id"]}"',
                 "",
                 "\tprovinces = {",
                 "\t\t" + " ".join(str(p) for p in s["provinces"]) + " ",
                 "\t}",
                 "",
                 f"\tmanpower = {s['manpower']}",
                 "",
                 f"\tstate_category = {s['category']}",
                 "",
                 f"\tlocal_supplies = {s['supplies']:.2f}",
                 ""]
        if s["res"]:
            lines.append("\tresources = {")
            for k, v in s["res"].items():
                lines.append(f"\t\t{k} = {v}")
            lines.append("\t}")
            lines.append("")
        lines += ["\thistory = {", f"\t\towner = {s['owner']}"]
        if s["vps"]:
            lines += ["\t\tvictory_points = {"]
            for pid, vp in s["vps"]:
                lines.append(f"\t\t\t{pid} {vp}")
            lines += ["\t\t}"]
        lines += ["\t\tbuildings = {", f"\t\t\tinfrastructure = {s['infra']}"]
        for pid, town, vp, coastal in s["towns"]:
            if coastal and vp >= 2:
                level = 3 if vp >= 8 else (2 if vp >= 4 else 1)
                lines += [f"\t\t\t{pid} = {{", f"\t\t\t\tnaval_base = {level}", "\t\t\t}"]
        lines += ["\t\t}", "\t}", "}", ""]
        fn = f"{s['id']}-{s['key']}.txt"
        with open(os.path.join(outdir, fn), "w") as fh:
            fh.write("\r\n".join(lines))


# ----------------------------------------------------------------- strategic regions
def build_strategic_regions(provinces, states):
    by_state = {s["key"]: s for s in states}
    prov_by_id = {p["id"]: p for p in provinces}

    regions = []
    for idx, (name, keys) in enumerate(LAND_REGIONS, start=1):
        provs = []
        for k in keys:
            if k in by_state:
                provs += by_state[k]["provinces"]
        regions.append(dict(id=idx, name=name, kind="land", provinces=sorted(provs),
                            lat=float(sum(prov_by_id[p]["z"] for p in provs)) / max(1, len(provs))))
    # naval regions: nearest centre point
    sea = [p for p in provinces if p["region"] == "sea"]
    sea_by = {i: [] for i in range(len(NAVAL_REGIONS))}
    for p in sea:
        lon, lat = px_to_lonlat(p["x"], p["z"])
        best = min(range(len(NAVAL_REGIONS)),
                   key=lambda i: (NAVAL_REGIONS[i][1] - lon) ** 2 + (NAVAL_REGIONS[i][2] - lat) ** 2)
        sea_by[best].append(p["id"])
    for i, (name, lon, lat) in enumerate(NAVAL_REGIONS):
        regions.append(dict(id=len(LAND_REGIONS) + 1 + i, name=name, kind="sea",
                            provinces=sorted(sea_by[i]), lat=55.0))
    return regions


def px_to_lonlat(x, z):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import build_map as bm
    return (bm.LON_C + (x - bm.W / 2) / bm.PX_PER_DEG_LON,
            bm.LAT_C - (z - bm.H / 2) / bm.PX_PER_DEG_LAT)


def write_strategic_regions(regions, provinces):
    outdir = os.path.join(ROOT, "map", "strategicregions")
    os.makedirs(outdir, exist_ok=True)
    for old in os.listdir(outdir):
        os.remove(os.path.join(outdir, old))
    prov_by_id = {p["id"]: p for p in provinces}
    lines = []
    for r in regions:
        lines += ["strategic_region = {", f"\tid = {r['id']}", f'\tname = "STRATEGICREGION_{r["id"]}"', ""]
        if r["kind"] == "sea":
            lines.append("\tnaval_terrain = water_shallow_sea" if "North" in r["name"]
                         or "Channel" in r["name"] or "Irish" in r["name"]
                         else "\tnaval_terrain = water_deep_ocean")
        lines.append("\tprovinces = {")
        chunk = []
        for pid in r["provinces"]:
            chunk.append(str(pid))
            if len(chunk) == 14:
                lines.append("\t\t" + " ".join(chunk) + " ")
                chunk = []
        if chunk:
            lines.append("\t\t" + " ".join(chunk) + " ")
        lines += ["\t}", "", "\tweather = {"]
        for day, month, lo, hi, no_phen, rain_l, rain_h, snow, mud in WEATHER_TEMPLATE:
            shift = 1 if r["lat"] is None else 0
            lines += ["\t\tperiod = {",
                      f"\t\t\tbetween = {{ {day}.0 {month}.0 }}",
                      f"\t\t\ttemperature = {{ {lo - shift} {hi - shift} }}",
                      f"\t\t\tno_phenomenon = {no_phen:.2f}",
                      f"\t\t\train_light = {rain_l:.2f}",
                      f"\t\t\train_heavy = {rain_h:.2f}",
                      f"\t\t\tsnow = {snow:.2f}",
                      "\t\t\tblizzard = 0.00",
                      "\t\t\tarctic_water = 0.00",
                      f"\t\t\tmud = {mud:.2f}",
                      "\t\t\tsandstorm = 0.00",
                      "\t\t\tmin_snow_level = 0.00",
                      "\t\t}"]
        lines += ["\t}", "}", ""]
    with open(os.path.join(outdir, "00_ecw_strategic_regions.txt"), "w") as fh:
        fh.write("\n".join(lines))


# ---------------------------------------------------------------- map helper files
def write_weatherpositions(regions, provinces):
    prov_by_id = {p["id"]: p for p in provinces}
    rows = []
    for r in regions:
        if not r["provinces"]:
            continue
        xs = [prov_by_id[p]["x"] for p in r["provinces"]]
        zs = [prov_by_id[p]["z"] for p in r["provinces"]]
        cx, cz = sum(xs) / len(xs), sum(zs) / len(zs)
        rows.append(f"{r['id']};{cx:.2f};9.90;{cz:.2f};small")
        rows.append(f"{r['id']};{cx + 40:.2f};10.50;{cz + 40:.2f};large")
    with open(os.path.join(ROOT, "map", "weatherpositions.txt"), "w") as fh:
        fh.write("\r\n".join(rows) + "\r\n")


def write_unitstacks(provinces):
    rows = []
    for p in provinces:
        y = 10.0 + min(6.0, p["px"] / 3000.0)
        rot = 0.0
        rows.append(f"{p['id']};0;{p['x']:.2f};{y:.2f};{p['z']:.2f};{rot:.2f};0.00")
        if p.get("vp", 0) > 0:
            rows.append(f"{p['id']};38;{p['x']:.2f};{y + 0.30:.2f};{p['z']:.2f};{rot:.2f};0.00")
    with open(os.path.join(ROOT, "map", "unitstacks.txt"), "w") as fh:
        fh.write("\r\n".join(rows) + "\r\n")


def write_buildings(states, provinces):
    prov_by_id = {p["id"]: p for p in provinces}
    rows = []
    for s in states:
        for pid, town, vp, coastal in s["towns"]:
            if not (coastal and vp >= 2):
                continue
            p = prov_by_id[pid]
            sea = [n for n in p["adj"] if prov_by_id[n]["region"] == "sea"]
            if not sea:
                continue
            level = 3 if vp >= 8 else (2 if vp >= 4 else 1)
            del level
            rows.append(f"{s['id']};naval_base;{p['x']:.2f};10.00;{p['z']:.2f};0.00;{sea[0]}")
    if not rows:                       # never ship an empty buildings.txt
        p = provinces[0]
        rows.append(f"1;naval_base;{p['x']:.2f};10.00;{p['z']:.2f};0.00;0")
    with open(os.path.join(ROOT, "map", "buildings.txt"), "w") as fh:
        fh.write("\r\n".join(rows) + "\r\n")


def write_supply_and_roads(states, provinces):
    prov_by_id = {p["id"]: p for p in provinces}
    nodes = []
    for s in states:
        target = s["vps"][0][0] if s["vps"] else s["provinces"][0]
        nodes.append(f"1 {target} ")
    with open(os.path.join(ROOT, "map", "supply_nodes.txt"), "w") as fh:
        fh.write("\r\n".join(nodes) + "\r\n")

    # "railways" are post-roads in this period: level 1 tracks, level 2 trunk roads
    graph = {p["id"]: [n for n in p["adj"] if prov_by_id[n]["region"] != "sea"] for p in provinces}
    name_index = defaultdict(list)
    for p in provinces:
        if p["region"] != "sea":
            name_index[p["name"].lower()].append(p["id"])

    def find(town, county):
        s = STATE_BY_KEY.get(county)
        if not s:
            return None
        for pid in s["provinces"]:
            if prov_by_id[pid]["name"].lower() == town.lower():
                return pid
        return None

    def path(a, b):
        prev = {a: None}
        q = deque([a])
        while q:
            cur = q.popleft()
            if cur == b:
                break
            for n in graph.get(cur, []):
                if n not in prev:
                    prev[n] = cur
                    q.append(n)
        if b not in prev:
            return None
        out, cur = [], b
        while cur is not None:
            out.append(cur)
            cur = prev[cur]
        return out[::-1]

    routes = [
        (2, ("London", "middlesex"), ("York", "yorkshire")),
        (2, ("London", "middlesex"), ("Oxford", "oxfordshire")),
        (2, ("London", "middlesex"), ("Bristol", "gloucestershire")),
        (2, ("London", "middlesex"), ("Exeter", "devon")),
        (2, ("London", "middlesex"), ("Dover", "kent")),
        (1, ("London", "middlesex"), ("Norwich", "norfolk")),
        (1, ("London", "middlesex"), ("Chester", "cheshire")),
        (2, ("York", "yorkshire"), ("Newcastle", "northumberland")),
        (2, ("York", "yorkshire"), ("Berwick-upon-Tweed", "northumberland")),
        (2, ("Edinburgh", "edinburghshire"), ("Berwick-upon-Tweed", "northumberland")),
        (1, ("Edinburgh", "edinburghshire"), ("Glasgow", "lanarkshire")),
        (1, ("Edinburgh", "edinburghshire"), ("Aberdeen", "aberdeenshire")),
        (1, ("Edinburgh", "edinburghshire"), ("Dumfries", "dumfriesshire")),
        (1, ("Chester", "cheshire"), ("Shrewsbury", "shropshire")),
        (1, ("Shrewsbury", "shropshire"), ("Worcester", "worcestershire")),
        (1, ("Worcester", "worcestershire"), ("Bristol", "gloucestershire")),
        (1, ("Dublin", "dublin"), ("Dundalk", "louth")),
        (1, ("Dublin", "dublin"), ("Kilkenny", "kilkenny")),
        (1, ("Kilkenny", "kilkenny"), ("Cork", "cork")),
        (1, ("Kilkenny", "kilkenny"), ("Limerick", "limerick")),
        (1, ("Dublin", "dublin"), ("Athlone", "westmeath")),
        (1, ("Athlone", "westmeath"), ("Galway", "galway")),
        (1, ("Belfast", "antrim"), ("Derry", "londonderry")),
    ]
    rows, used = [], set()
    for level, a, b in routes:
        pa, pb = find(*a), find(*b)
        if pa is None or pb is None:
            print(f"    !! road endpoint missing: {a} or {b}")
            continue
        p = path(pa, pb)
        if not p:
            print(f"    !! no road path {a} -> {b}")
            continue
        key = (level, tuple(p))
        if key in used:
            continue
        used.add(key)
        rows.append(f"{level} {len(p)} " + " ".join(str(x) for x in p) + " ")
    with open(os.path.join(ROOT, "map", "railways.txt"), "w") as fh:
        fh.write("\r\n".join(rows) + "\r\n" if rows else "")
    print(f"    {len(rows)} road routes")


# Narrow-water crossings that a 17th-century army could actually use: ferries,
# fords and bridging points.  Everything else needs a naval invasion.
STRAITS = [
    (("hampshire", "Portsmouth"), ("hampshire", "Newport (Wight)"), "Solent ferry"),
    (("caernarvonshire", "Caernarvon"), ("anglesey", "Beaumaris"), "Menai Strait"),
    (("renfrewshire", "Greenock"), ("buteshire", "Rothesay"), "Firth of Clyde ferry"),
    (("ross-shire", "Cromarty"), ("ross-shire", "Dingwall"), "Cromarty Firth"),
    (("yorkshire", "Hull"), ("lincolnshire", "Grimsby"), "Humber ferry"),
    (("kent", "Deal"), ("kent", "Dover"), "Deal roads"),
    (("lancashire", "Liverpool"), ("cheshire", "Chester"), "Mersey ford"),
]


def write_adjacencies(provinces, states):
    prov_by_id = {p["id"]: p for p in provinces}
    lookup = {}
    for s in states:
        for pid in s["provinces"]:
            lookup[(s["key"], prov_by_id[pid]["name"].lower())] = pid

    rows = ["From;To;Type;Through;start_x;start_y;stop_x;stop_y;adjacency_rule_name;Comment"]
    for (ca, ta_), (cb, tb), label in STRAITS:
        a = lookup.get((ca, ta_.lower()))
        b = lookup.get((cb, tb.lower()))
        if a is None or b is None:
            print(f"    !! strait endpoint missing: {ca}/{ta_} or {cb}/{tb}")
            continue
        shared = [n for n in prov_by_id[a]["adj"]
                  if prov_by_id[n]["region"] == "sea" and n in prov_by_id[b]["adj"]]
        if not shared:
            cand = [n for n in prov_by_id[a]["adj"] if prov_by_id[n]["region"] == "sea"]
            if not cand:
                print(f"    !! no sea route for {label}")
                continue
            shared = [min(cand, key=lambda n: (prov_by_id[n]["x"] - prov_by_id[b]["x"]) ** 2
                          + (prov_by_id[n]["z"] - prov_by_id[b]["z"]) ** 2)]
        rows.append(f"{min(a, b)};{max(a, b)};sea;{shared[0]};-1;-1;-1;-1;;{label}")
    rows.append("-1;-1;;-1;-1;-1;-1;-1;-1")
    with open(os.path.join(ROOT, "map", "adjacencies.csv"), "w", newline="") as fh:
        fh.write("\r\n".join(rows) + "\r\n")
    with open(os.path.join(ROOT, "map", "adjacency_rules.txt"), "w") as fh:
        fh.write("# No special adjacency rules in stage 1.\n")
    print(f"    {len(rows) - 2} strait crossings")


# ---------------------------------------------------------------- localisation etc
def write_localisation(states, provinces):
    outdir = os.path.join(ROOT, "localisation", "english")
    os.makedirs(outdir, exist_ok=True)

    def w(name, lines):
        with open(os.path.join(outdir, name), "w", encoding="utf-8-sig") as fh:
            fh.write("l_english:\n")
            for k, v in lines:
                fh.write(f' {k}:0 "{v}"\n')

    w("ecw_states_l_english.yml",
      [(f"STATE_{s['id']}", s["name"]) for s in states] +
      [(f"STRATEGICREGION_{i}", n) for i, n in enumerate(
          [r[0] for r in LAND_REGIONS] + [r[0] for r in NAVAL_REGIONS], start=1)])

    prov_lines, vp_lines = [], []
    for p in provinces:
        if p["region"] == "sea":
            prov_lines.append((f"PROV_{p['id']}", p["name"]))
        else:
            prov_lines.append((f"PROV_{p['id']}", p["name"]))
            if p.get("vp", 0) > 0:
                vp_lines.append((f"VICTORY_POINTS_{p['id']}", p["name"]))
    w("ecw_provinces_l_english.yml", prov_lines)
    w("ecw_victory_points_l_english.yml", vp_lines)

    w("ecw_stage1_stubs_l_english.yml", [
        (tag, name) for tag, name, adj, col, cap, town in COUNTRIES
    ] + [
        ("ECW_BOOKMARK_NAME", "The English Civil Wars"),
        ("ECW_BOOKMARK_DESC",
         "August 1642. Charles I raises his standard at Nottingham and the kingdoms of England, "
         "Scotland and Ireland fall into a war over religion, taxation and who holds sovereignty."),
        ("ECW_BOOKMARK_1640_NAME", "The Long Parliament"),
        ("ECW_BOOKMARK_1640_DESC",
         "November 1640. Strafford is attainted, the Bishops' Wars are lost, and the Long Parliament "
         "meets with the king's authority in ruins."),
    ] + [(f"{tag}_ADJ", adj) for tag, name, adj, col, cap, town in COUNTRIES])


def write_country_stubs(states):
    tags = os.path.join(ROOT, "common", "country_tags")
    os.makedirs(tags, exist_ok=True)
    with open(os.path.join(tags, "00_ecw_countries.txt"), "w") as fh:
        fh.write("# Stage 1 stubs -- stage 2 replaces these with full country definitions\n")
        for tag, name, adj, col, cap, town in COUNTRIES:
            fh.write(f'{tag} = "countries/{tag} - {name}.txt"\n')

    cdir = os.path.join(ROOT, "common", "countries")
    os.makedirs(cdir, exist_ok=True)
    for old in os.listdir(cdir):
        os.remove(os.path.join(cdir, old))
    for tag, name, adj, col, cap, town in COUNTRIES:
        with open(os.path.join(cdir, f"{tag} - {name}.txt"), "w") as fh:
            fh.write("graphical_culture = western_european_2d\n")
            fh.write(f"graphical_culture_2d = western_european_2d\n")

    colours = os.path.join(ROOT, "common", "countries", "colors.txt")
    with open(colours, "w") as fh:
        fh.write("colors = {\n")
        for tag, name, adj, col, cap, town in COUNTRIES:
            fh.write(f"\t{tag} = {{\n\t\tcolor = rgb {{ {col[0]} {col[1]} {col[2]} }}\n"
                     f"\t\tcountry_color = rgb {{ {col[0]} {col[1]} {col[2]} }}\n\t}}\n")
        fh.write("}\n")

    hdir = os.path.join(ROOT, "history", "countries")
    os.makedirs(hdir, exist_ok=True)
    for old in os.listdir(hdir):
        os.remove(os.path.join(hdir, old))
    capital = {}
    for s in states:
        capital.setdefault(s["owner"], s)
    for tag, name, adj, col, cap, town in COUNTRIES:
        s = next((x for x in states if x["owner"] == tag and x["key"] == cap), None)
        if s is None:
            s = next((x for x in states if x["owner"] == tag), None)
        if s is None:
            continue
        prov = s["vps"][0][0] if s["vps"] else s["provinces"][0]
        with open(os.path.join(hdir, f"{tag} - {name}.txt"), "w") as fh:
            fh.write("# stage 1 stub -- replaced in stage 2\n")
            fh.write(f"capital = {prov}\n")
            fh.write("set_politics = {\n\truling_party = neutrality\n\telections_allowed = no\n}\n")
            fh.write("research_slots = 0\n")
            fh.write("set_technology = { }\n")


def write_bookmarks():
    d = os.path.join(ROOT, "common", "bookmarks")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "00_ecw_bookmarks.txt"), "w") as fh:
        fh.write('''bookmarks = {
	bookmark = {
		name = "ECW_BOOKMARK_NAME"
		desc = "ECW_BOOKMARK_DESC"
		date = 1642.8.22.12
		picture = "GFX_select_date_1936"
		default_country = "ROY"
		default = yes

		"ROY" = { history = "ROY_BOOKMARK_DESC" }
		"PAR" = { history = "PAR_BOOKMARK_DESC" }
		"SCO" = { history = "SCO_BOOKMARK_DESC" }
		"CFE" = { history = "CFE_BOOKMARK_DESC" }
	}

	bookmark = {
		name = "ECW_BOOKMARK_1640_NAME"
		desc = "ECW_BOOKMARK_1640_DESC"
		date = 1640.11.3.12
		picture = "GFX_select_date_1939"
		default_country = "PAR"

		"PAR" = { history = "PAR_BOOKMARK_DESC" }
		"ROY" = { history = "ROY_BOOKMARK_DESC" }
	}
}
''')


# ------------------------------------------------------------------------ docs
def write_docs(states):
    lines = ["# Stage 1 data table",
             "",
             "Generated by `tools/build_world.py` from `tools/ecw_counties.py`. Do not edit by hand.",
             "",
             "`Adult males` is `population x 0.26` (men aged roughly 16-60 in a pre-industrial",
             "age structure) and `manpower` is that figure rounded to the nearest hundred. HOI4",
             "multiplies the state pool by the conscription law, so a wartime law of ~10% yields",
             "the historical order of magnitude: about 120,000 men under arms in England and Wales",
             "at the 1644-45 peak, out of a pool of about 1.25 million.",
             "",
             "| State | County | Nation | Population c.1642 | Adult males | Manpower | Prov. | Owner |",
             "|---|---|---|---|---|---|---|---|"]
    for s in states:
        lines.append(f"| {s['id']} | {s['name']} | {s['region']} | {s['pop']:,} | "
                     f"{int(s['pop'] * ADULT_MALE_SHARE):,} | {s['manpower']:,} | "
                     f"{len(s['provinces'])} | {s['owner']} |")
    tot_pop = sum(s["pop"] for s in states)
    tot_mp = sum(s["manpower"] for s in states)
    lines += ["", f"**Totals:** population {tot_pop:,}, manpower pool {tot_mp:,}, "
                  f"{len(states)} states, {sum(len(s['provinces']) for s in states)} land provinces."]
    os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
    with open(os.path.join(ROOT, "docs", "STAGE1_DATA.md"), "w") as fh:
        fh.write("\n".join(lines) + "\n")


STATE_BY_KEY = {}


def main():
    provinces = load()
    states = build_states(provinces)
    STATE_BY_KEY.update({s["key"]: s for s in states})
    print(f"  {len(states)} states, {sum(len(s['provinces']) for s in states)} land provinces")
    write_states(states)
    regions = build_strategic_regions(provinces, states)
    write_strategic_regions(regions, provinces)
    write_weatherpositions(regions, provinces)
    write_unitstacks(provinces)
    write_buildings(states, provinces)
    write_supply_and_roads(states, provinces)
    write_adjacencies(provinces, states)
    write_localisation(states, provinces)
    write_country_stubs(states)
    write_bookmarks()
    write_docs(states)

    # sanity: every land province in exactly one state, every province in one SR
    seen = defaultdict(int)
    for s in states:
        for p in s["provinces"]:
            seen[p] += 1
    dup = [p for p, n in seen.items() if n > 1]
    missing = [p["id"] for p in provinces if p["region"] != "sea" and p["id"] not in seen]
    in_sr = defaultdict(int)
    for r in regions:
        for p in r["provinces"]:
            in_sr[p] += 1
    print(f"  duplicate state membership: {dup[:8]}{'...' if len(dup) > 8 else ''}")
    print(f"  land provinces in no state: {missing[:8]}{'...' if len(missing) > 8 else ''}")
    print(f"  provinces not in a strategic region: "
          f"{[p['id'] for p in provinces if p['id'] not in in_sr][:8]}")


if __name__ == "__main__":
    main()
