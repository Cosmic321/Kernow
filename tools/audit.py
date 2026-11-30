#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Content audit for the 1642 mod.

`tools/validate.py` checks that the files are structurally legal;
`tools/check_focus.py` checks focus-tree design rules. This tool checks content:
empty or duplicated rewards, event option counts, period dates, focus-tree width,
ideology totals and starting army sizes. Run it as part of every review cycle.
"""
import csv
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROBLEMS = {"error": [], "warn": []}


def err(m):
    PROBLEMS["error"].append(m)


def warn(m):
    PROBLEMS["warn"].append(m)


def comment_strip(text):
    return re.sub(r"#[^\n]*", "", text)


def top_blocks(text, key, level=1):
    """Yield (name, body) for `key = { ... }` blocks at brace depth 1 only."""
    depth = 0
    i = 0
    pattern = re.compile(r"\b" + key + r"\s*=\s*\{")
    while i < len(text):
        if depth == level:
            m = pattern.match(text, i)
            if m and text[i - 1] in "\n\t ":
                start = m.end() - 1
                d = 0
                for j in range(start, len(text)):
                    if text[j] == "{":
                        d += 1
                    elif text[j] == "}":
                        d -= 1
                        if d == 0:
                            yield key, text[start + 1:j]
                            i = j + 1
                            break
                continue
        ch = text[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
        i += 1


def blocks(text, key):
    """Yield (name, body) for every `name = { ... }` at one brace level."""
    for m in re.finditer(r"([A-Za-z0-9_]+)\s*=\s*\{", text):
        start = m.end() - 1
        depth = 0
        for i in range(start, len(text)):
            if text[i] == "{":
                depth += 1
            elif text[i] == "}":
                depth -= 1
                if depth == 0:
                    yield m.group(1), text[start + 1:i]
                    break


def audit_focus():
    rewards = {}
    ids = {}
    width = {}
    dates = []
    for p in sorted(glob.glob(os.path.join(ROOT, "common", "national_focus", "*.txt"))):
        text = comment_strip(open(p, encoding="utf-8-sig").read())
        tree = os.path.basename(p)
        for name, body in top_blocks(text, "focus"):
            if not re.search(r"^\s*id = ", body, re.M):
                continue
            m_id = re.search(r"^\s*id = ([A-Za-z0-9_]+)\s*$", body, re.M)
            if not m_id:
                continue
            fid = m_id.group(1)
            if fid in ids:
                err(f"focus id {fid} defined twice ({ids[fid]}, {tree})")
            ids[fid] = tree
            m = re.search(r"completion_reward = \{(.*)", body, re.S)
            if m:
                inner = m.group(1)
                depth, end = 1, 0
                for i, ch in enumerate(inner):
                    if ch == "{":
                        depth += 1
                    elif ch == "}":
                        depth -= 1
                        if depth == 0:
                            end = i
                            break
                reward = re.sub(r"\s+", " ", inner[:end]).strip()
                if not reward:
                    err(f"{fid}: empty completion_reward")
                else:
                    rewards.setdefault(reward, []).append(fid)
            x = re.search(r"\bx = (\d+)", body)
            if x:
                width.setdefault(tree, []).append(int(x.group(1)))
        for d in re.findall(r"date > (\d{4})\.(\d+)\.(\d+)", text):
            year = int(d[0])
            if year < 1642 or year > 1654:
                dates.append((tree, ".".join(d)))
    for reward, focus_ids in rewards.items():
        if len(focus_ids) > 1 and len(reward) < 60:
            warn(f"identical short reward on {', '.join(focus_ids)}: {reward}")
    for tree, xs in width.items():
        if max(xs) < 12:
            warn(f"{tree}: focus columns only reach x={max(xs)} (screen is ~24 wide)")
    for tree, d in dates:
        warn(f"{tree}: date gate {d} is outside 1642-1654")
    return ids


def audit_events():
    seen = {}
    for p in sorted(glob.glob(os.path.join(ROOT, "events", "*.txt"))):
        text = comment_strip(open(p, encoding="utf-8-sig").read())
        ns = re.search(r"add_namespace = ([a-z_0-9]+)", text)
        ns = ns.group(1) if ns else os.path.basename(p)
        for name, body in top_blocks(text, "country_event", 0):
            if not re.search(r"^\s*id = ", body, re.M):
                continue
            eid = re.search(r"^\s*id = ([a-zA-Z0-9_.]+)\s*$", body, re.M).group(1)
            if eid in seen:
                err(f"event {eid} defined twice ({seen[eid]}, {ns})")
            seen[eid] = ns
            options = len(re.findall(r"\boption = \{", body))
            if options < 2:
                warn(f"event {eid} has {options} option(s)")
            elif options > 3:
                warn(f"event {eid} has {options} options (design rules ask for 2-3)")
            if "is_triggered_only = yes" not in body and "fire_only_once" not in body:
                warn(f"event {eid} is neither triggered-only nor fire-once")
    return seen


def audit_descriptor():
    """A total conversion must replace the vanilla content folders."""
    path = os.path.join(ROOT, "descriptor.mod")
    if not os.path.exists(path):
        err("descriptor.mod missing")
        return 0
    text = open(path, encoding="utf-8-sig", errors="replace").read()
    # common/ideas is deliberately *not* replaced: the vanilla laws live there
    # (00 Laws.txt), and this mod's history files set vanilla laws by name.
    needed = ["history/states", "history/countries", "history/units",
              "history/provinces", "common/technologies", "common/doctrines",
              "common/national_focus", "common/characters", "common/countries",
              "common/country_tags", "common/units/names_ships", "events",
              "gfx/loadingscreens", "common/decisions",
              "common/decisions/categories", "common/country_leader", "portraits"]
    missing = [n for n in needed if f'replace_path="{n}"' not in text]
    if missing:
        err("descriptor.mod does not replace: " + ", ".join(missing))
    if 'picture=' not in text:
        warn("descriptor.mod has no picture")
    return len(re.findall(r"replace_path", text))


def audit_wars():
    """Every civil-war tag must be at war with somebody at some point."""
    text = ""
    for p in glob.glob(os.path.join(ROOT, "common", "on_actions", "*.txt")):
        text += open(p, encoding="utf-8-sig", errors="replace").read()
    if "declare_war_on" not in text:
        err("no declare_war_on anywhere: the civil war would start with universal peace")
        return 0
    tags = ["ENG", "ROY", "SCO", "SCT", "IRE", "IRL", "ULS"]
    wars = re.findall(r"(\w{3}) = \{ declare_war_on = \{ target = (\w{3})", text)
    involved = {a for a, b in wars} | {b for a, b in wars}
    for t in tags:
        if t not in involved:
            warn(f"{t} is never at war with anyone")
    return len(wars)


def audit_countries():
    for p in sorted(glob.glob(os.path.join(ROOT, "history", "countries", "*.txt"))):
        text = comment_strip(open(p, encoding="utf-8-sig").read())
        tag = os.path.basename(p)[:3]
        m = re.search(r"set_popularities\s*=\s*\{([^}]*)\}", text)
        if m:
            pops = [int(v) for v in re.findall(r"=\s*(\d+)", m.group(1))]
            if pops and sum(pops) != 100:
                err(f"{tag}: ideology popularity sums to {sum(pops)} (needs 100)")
        if "set_technology" not in text:
            err(f"{tag}: no starting technologies")
        if "set_stability" not in text:
            warn(f"{tag}: no starting stability")


MANPOWER = {"kw_pike_and_shot": 1000, "kw_musketeers": 1000, "kw_highlanders": 750,
            "kw_trained_band": 1000, "kw_seaborne_raiders": 1000, "kw_horse": 500,
            "kw_dragoon_regiment": 600, "kw_ordnance": 250, "kw_siege_train": 300}


def audit_oob():
    total = 0
    for p in sorted(glob.glob(os.path.join(ROOT, "history", "units", "*.txt"))):
        tag = os.path.basename(p)[:3]
        text = comment_strip(open(p, encoding="utf-8-sig").read())
        divs = len(re.findall(r"^\s*division = \{", text, re.M))
        total += divs
        if divs == 0:
            err(f"{tag}: OOB has no divisions")
        locs = re.findall(r"division = \{\s*\n\s*name = \"[^\"]+\"\s*\n\s*location = (\d+)", text)
        if len(locs) != divs:
            warn(f"{tag}: {divs} divisions but {len(locs)} locations")
    # starting army against the manpower pool of the tag's states
    pools = {}
    jp = os.path.join(ROOT, "tools", "build", "state_summary.json")
    if os.path.exists(jp):
        for st in json.load(open(jp))["states"]:
            if st.get("owner"):
                pools[st["owner"]] = pools.get(st["owner"], 0) + st.get("manpower", 0)
    for p in sorted(glob.glob(os.path.join(ROOT, "history", "units", "*.txt"))):
        tag = os.path.basename(p)[:3]
        text = comment_strip(open(p, encoding="utf-8-sig").read())
        tmpl = {}
        for name, body in top_blocks(text.replace("\n\tdivision_template", "\n\tdivision_template"), "division_template"):
            men = sum(MANPOWER.get(b, 1000) for b in re.findall(r"(kw_[a-z_]+) = \{", body))
            tname = re.search(r'name = "([^"]+)"', body)
            if tname:
                tmpl[tname.group(1)] = men
        army = sum(tmpl.get(t, 1000) for t in re.findall(r'division_template = "([^"]+)"', text))
        pool = pools.get(tag, 0)
        if pool and army > pool:
            err(f"{tag}: starting army ({army:,} men) exceeds the manpower pool ({pool:,})")
        elif pool:
            print(f"  {tag}: starting army {army:,} men of {pool:,} manpower "
                  f"({100.0 * army / pool:.1f}%)")
    return total


def balanced_blocks(text, key):
    """Yield (name, body) for every `key = { ... }` block, braces balanced."""
    for m in re.finditer(r"\b" + key + r"\s*=\s*\{", text):
        start = m.end() - 1
        depth = 0
        for i in range(start, len(text)):
            if text[i] == "{":
                depth += 1
            elif text[i] == "}":
                depth -= 1
                if depth == 0:
                    yield text[start + 1:i]
                    break


def audit_fleets():
    """Fleets: hulls, variants, ports and duplicate ship names.

    The fleets used to be counted with a bare `grep -c "ship = {"`, which says
    nothing about whether the ships can actually be built, based or named.
    """
    coastal = {}
    with open(os.path.join(ROOT, "map", "definition.csv"), encoding="utf-8") as f:
        rows = csv.reader(f, delimiter=";")
        next(rows)
        for row in rows:
            if row and row[0].strip():
                coastal[int(row[0])] = row[5].strip().lower() == "true"
    variants = {}
    for p in glob.glob(os.path.join(ROOT, "history", "countries", "*.txt")):
        tag = os.path.basename(p)[:3]
        text = comment_strip(open(p, encoding="utf-8-sig").read())
        variants[tag] = set(re.findall(
            r"create_equipment_variant\s*=\s*\{[^}]*?name = \"([^\"]+)\"", text, re.S))
    ships = 0
    fleets = 0
    for p in sorted(glob.glob(os.path.join(ROOT, "history", "units", "*.txt"))):
        tag = os.path.basename(p)[:3]
        text = comment_strip(open(p, encoding="utf-8-sig").read())
        for body in balanced_blocks(text, "fleet"):
            fleets += 1
            fname = re.search(r'name = "([^"]+)"', body)
            label = fname.group(1) if fname else f"{tag} fleet"
            base = re.search(r"naval_base = (\d+)", body)
            if not base:
                err(f"{tag}: fleet {label} has no naval base")
                port = None
            else:
                port = int(base.group(1))
                if not coastal.get(port, False):
                    err(f"{tag}: fleet {label} is based at inland province {port}")
            for tf in balanced_blocks(body, "task_force"):
                m = re.search(r"location = (\d+)", tf)
                if m and port is not None and int(m.group(1)) != port:
                    warn(f"{tag}: fleet {label} task force sails from "
                         f"{m.group(1)} but the fleet is based at {port}")
            names = []
            for ship in balanced_blocks(body, "ship"):
                ships += 1
                sname = re.search(r'name = "([^"]+)"', ship)
                sn = sname.group(1) if sname else "(unnamed)"
                names.append(sn)
                definition = re.search(r"definition = ([a-z_0-9]+)", ship)
                if not definition:
                    err(f"{tag}: ship {sn} has no hull definition")
                elif not definition.group(1).startswith("ship_hull"):
                    err(f"{tag}: ship {sn} uses non-hull definition "
                        f"{definition.group(1)}")
                eq = re.search(r"equipment\s*=\s*\{([^}]*)\}", ship)
                if not eq:
                    err(f"{tag}: ship {sn} has no equipment")
                    continue
                owner = re.search(r"owner = ([A-Z]{3})", eq.group(1))
                if not owner or owner.group(1) != tag:
                    err(f"{tag}: ship {sn} equipment is not owned by {tag}")
                ver = re.search(r'version_name = "([^"]+)"', eq.group(1))
                if ver and ver.group(1) not in variants.get(tag, set()):
                    err(f"{tag}: ship {sn} is a \"{ver.group(1)}\" but {tag} never "
                        f"creates that equipment variant")
            dupes = {n for n in names if names.count(n) > 1}
            for d in dupes:
                err(f"{tag}: two ships named {d} in {label}")
            if not names:
                err(f"{tag}: fleet {label} has no ships")
    return fleets, ships


def audit_references():
    """Cross-references between content: ideas, events, equipment, focuses.

    Every one of these is a silent failure in game: `add_ideas = something_typo`
    adds nothing, `country_event = { id = ns.9 }` for an event that does not
    exist fires nothing, and a decision that hands out equipment which is not
    defined gives the player an empty stockpile.
    """
    ideas = set()
    for p in glob.glob(os.path.join(ROOT, "common", "ideas", "*.txt")):
        text = comment_strip(open(p, encoding="utf-8-sig").read())
        ideas |= set(re.findall(r"^\t\t([a-z_0-9]+)\s*=\s*\{", text, re.M))
    equipment = set()
    for p in glob.glob(os.path.join(ROOT, "common", "units", "equipment", "*.txt")):
        text = comment_strip(open(p, encoding="utf-8-sig").read())
        equipment |= set(re.findall(r"^\t([a-z_0-9]+)\s*=\s*\{", text, re.M))
    events = set()
    for p in glob.glob(os.path.join(ROOT, "events", "*.txt")):
        text = comment_strip(open(p, encoding="utf-8-sig").read())
        for m in re.finditer(r"^\s*id = ([a-z_0-9]+\.[0-9]+)", text, re.M):
            events.add(m.group(1))
    focuses = set()
    for p in glob.glob(os.path.join(ROOT, "common", "national_focus", "*.txt")):
        text = comment_strip(open(p, encoding="utf-8-sig").read())
        focuses |= set(re.findall(r"^\s*id = ([A-Za-z_0-9]+)", text, re.M))

    scanned = 0
    for folder in ("common/national_focus", "events", "common/decisions",
                   "common/on_actions", "common/scripted_effects",
                   "common/scripted_triggers"):
        for p in glob.glob(os.path.join(ROOT, folder, "*.txt")):
            text = comment_strip(open(p, encoding="utf-8-sig").read())
            name = os.path.basename(p)
            scanned += 1
            for m in re.finditer(r"\b(?:country_event|news_event)\s*=\s*\{\s*id = ([a-z_0-9]+\.[0-9]+)", text):
                if m.group(1) not in events:
                    err(f"{name}: fires {m.group(1)}, which is not defined in events/")
            for m in re.finditer(r"\b(?:add_ideas|add_timed_idea|has_idea|remove_ideas|remove_idea)"
                                 r"\s*=\s*\{?\s*(?:idea\s*=\s*)?([a-z_0-9]+)", text):
                idea = m.group(1)
                if idea.startswith("kernow_") and idea not in ideas:
                    err(f"{name}: refers to idea {idea}, which is not defined")
            for m in re.finditer(r"add_equipment_to_stockpile\s*=\s*\{[^}]*?type = ([a-z_0-9]+)", text):
                eq = m.group(1)
                if eq.startswith("kw_") and eq not in equipment:
                    err(f"{name}: hands out equipment {eq}, which is not defined")
            for m in re.finditer(r"\b(?:complete_national_focus|has_completed_focus)\s*=\s*([A-Za-z_0-9]+)", text):
                if m.group(1) not in focuses:
                    err(f"{name}: refers to focus {m.group(1)}, which is not defined")
    return scanned, len(ideas), len(events)


def audit_ship_names():
    """Ship name lists: coverage, duplicates and clashes with the starting fleet.

    A name that is both in a country's name list and already on one of its ships
    makes the game delete the ship — so the lists are filtered against the OOB
    and checked against it here.
    """
    loc = ""
    for p in glob.glob(os.path.join(ROOT, "localisation", "english", "*.yml")):
        loc += open(p, encoding="utf-8-sig", errors="replace").read()
    tags = []
    for p in glob.glob(os.path.join(ROOT, "history", "units", "*.txt")):
        tags.append(os.path.basename(p)[:3])
    lists = 0
    names_total = 0
    for p in sorted(glob.glob(os.path.join(ROOT, "common", "units", "names_ships", "*.txt"))):
        text = comment_strip(open(p, encoding="utf-8-sig").read())
        for m in re.finditer(r"^([A-Z]{3}_[A-Za-z_0-9]+)\s*=\s*\{", text, re.M):
            list_id = m.group(1)
            start = text.index("{", m.start())
            depth = 0
            for i in range(start, len(text)):
                if text[i] == "{":
                    depth += 1
                elif text[i] == "}":
                    depth -= 1
                    if depth == 0:
                        body = text[start + 1:i]
                        break
            lists += 1
            countries = re.findall(r"for_countries\s*=\s*\{([^}]*)\}", body)
            tag = countries[0].split()[0] if countries else None
            if not tag:
                err(f"ship name list {list_id} has no for_countries")
                continue
            theme = re.search(r"\bname = ([A-Za-z_0-9]+)", body)
            if theme and theme.group(1) not in loc:
                err(f"ship name list {list_id}: theme {theme.group(1)} is not localised")
            types = re.search(r"ship_types\s*=\s*\{([^}]*)\}", body)
            if not types or "ship_hull_light" not in types.group(1):
                err(f"ship name list {list_id} does not cover ship_hull_light")
            unique = re.search(r"unique\s*=\s*\{([^}]*)\}", body)
            names = re.findall(r'"([^"]+)"', unique.group(1)) if unique else []
            names_total += len(names)
            if len(names) < 10:
                warn(f"ship name list {list_id} has only {len(names)} names")
            dupes = {n for n in names if names.count(n) > 1}
            for d in sorted(dupes):
                err(f"ship name list {list_id}: {d} appears twice")
            oob = os.path.join(ROOT, "history", "units", f"{tag}_1642.txt")
            if os.path.exists(oob):
                taken = set(re.findall(
                    r'ship = \{\s*\n\s*name = "([^"]+)"',
                    comment_strip(open(oob, encoding="utf-8-sig").read())))
                for clash in sorted(taken & set(names)):
                    err(f"ship name list {list_id}: {clash} is already a ship of {tag} "
                        f"(the game deletes duplicate names)")
    covered = set()
    for p in glob.glob(os.path.join(ROOT, "common", "units", "names_ships", "*.txt")):
        covered |= set(re.findall(r"for_countries\s*=\s*\{ ?([A-Z]{3})", open(p).read()))
    for tag in tags:
        if tag not in covered:
            err(f"{tag}: no period ship name list")
    return lists, names_total


TAGS = ["ENG", "ROY", "SCO", "SCT", "IRE", "IRL", "ULS"]


def audit_ai():
    """AI strategy blocks: unique ids, an enable trigger and real tags.

    Two blocks with the same id is a duplicate-definition error, and the one that
    happened here was invisible: both blocks built dockyards, so the file looked
    right and did half of what it said.
    """
    seen = {}
    blocks = 0
    for p in sorted(glob.glob(os.path.join(ROOT, "common", "ai_strategy", "*.txt"))):
        text = comment_strip(open(p, encoding="utf-8-sig").read())
        for m in re.finditer(r"^([a-z_0-9]+)\s*=\s*\{", text, re.M):
            ident = m.group(1)
            start = text.index("{", m.start())
            depth = 0
            for i in range(start, len(text)):
                if text[i] == "{":
                    depth += 1
                elif text[i] == "}":
                    depth -= 1
                    if depth == 0:
                        body = text[start + 1:i]
                        break
            else:
                continue
            blocks += 1
            if ident in seen:
                err(f"ai_strategy block {ident} defined twice "
                    f"({seen[ident][0]} and {os.path.basename(p)})")
            seen[ident] = (os.path.basename(p), body)
            if "enable" not in body:
                err(f"ai_strategy block {ident} has no enable trigger")
            if "ai_strategy = {" not in body:
                warn(f"ai_strategy block {ident} has no ai_strategy entry")
            for tag in re.findall(r"\btag = ([A-Z]{3})", body):
                if tag not in TAGS:
                    err(f"ai_strategy block {ident} names unknown tag {tag}")
    return blocks


def main():
    verbose = "--verbose" in sys.argv
    ids = audit_focus()
    events = audit_events()
    audit_countries()
    wars = audit_wars()
    replaces = audit_descriptor()
    divisions = audit_oob()
    fleets, ships = audit_fleets()
    scanned, n_ideas, n_events = audit_references()
    name_lists, name_count = audit_ship_names()
    ai_blocks = audit_ai()
    print(f"focuses: {len(ids)}   events: {len(events)}   starting divisions: {divisions}   war declarations: {wars}   replaced folders: {replaces}")
    print(f"fleets: {fleets}   ships: {ships}")
    print(f"cross-references: {scanned} files scanned, {n_ideas} ideas, {n_events} events")
    print(f"ship names: {name_lists} lists, {name_count} names")
    print(f"ai strategies: {ai_blocks} blocks")
    print()
    if PROBLEMS["warn"]:
        print(f"{len(PROBLEMS['warn'])} warning(s)")
        for w in PROBLEMS["warn"][:200 if verbose else 12]:
            print("  WARN ", w)
        if not verbose and len(PROBLEMS["warn"]) > 12:
            print(f"  ... {len(PROBLEMS['warn']) - 12} more (--verbose)")
    if PROBLEMS["error"]:
        print(f"{len(PROBLEMS['error'])} error(s)")
        for e in PROBLEMS["error"][:100]:
            print("  ERROR", e)
        return 1
    print("OK - no content errors")
    return 0


if __name__ == "__main__":
    sys.exit(main())
