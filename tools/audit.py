#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Content audit for the 1642 mod.

`tools/validate.py` checks that the files are structurally legal;
`tools/check_focus.py` checks focus-tree design rules. This tool checks content:
empty or duplicated rewards, event option counts, period dates, focus-tree width,
ideology totals and starting army sizes. Run it as part of every review cycle.
"""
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
    needed = ["history/states", "history/countries", "history/units",
              "history/provinces", "common/technologies", "common/national_focus",
              "common/characters", "common/countries", "common/country_tags", "events"]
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


def main():
    verbose = "--verbose" in sys.argv
    ids = audit_focus()
    events = audit_events()
    audit_countries()
    wars = audit_wars()
    replaces = audit_descriptor()
    divisions = audit_oob()
    print(f"focuses: {len(ids)}   events: {len(events)}   starting divisions: {divisions}   war declarations: {wars}   replaced folders: {replaces}")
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
