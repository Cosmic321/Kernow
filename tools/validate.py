#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kernow static validator.

Cannot replace loading the mod in HOI4, but it catches the errors that make a
mod fail silently: broken braces, provinces in no state or two states, states
without owners or supply areas, missing localisation, duplicate keys, bad
colour encoding, orphan province IDs and impossible manpower.

    python3 tools/validate.py            # summary
    python3 tools/validate.py --verbose  # every issue
Exit code 1 if any ERROR-level problem is found.
"""

import csv
import glob
import json
import os
import re
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ERRORS = []
WARNS = []


def err(msg):
    ERRORS.append(msg)


def warn(msg):
    WARNS.append(msg)


def path(*p):
    return os.path.join(ROOT, *p)


# ---------------------------------------------------------------- braces ----
def strip_comments(text):
    out = []
    in_str = False
    for line in text.splitlines():
        res = []
        in_str = False
        i = 0
        while i < len(line):
            ch = line[i]
            if ch == '"':
                in_str = not in_str
                res.append(ch)
            elif ch == "#" and not in_str:
                break
            else:
                res.append(ch)
            i += 1
        out.append("".join(res))
    return "\n".join(out)


def check_braces(p):
    text = strip_comments(open(p, encoding="utf-8-sig", errors="replace").read())
    depth = 0
    for n, line in enumerate(text.splitlines(), 1):
        depth += line.count("{") - line.count("}")
        if depth < 0:
            err(f"{os.path.relpath(p, ROOT)}:{n}: closing brace without opener")
            return
    if depth != 0:
        err(f"{os.path.relpath(p, ROOT)}: unbalanced braces ({depth:+d})")


# ------------------------------------------------------------- definition ---
def load_definition():
    p = path("map", "definition.csv")
    rows = {}
    with open(p, encoding="utf-8-sig") as f:
        r = csv.reader(f, delimiter=";")
        first = next(r, None)
        # The base game's definition.csv has no header line and starts at
        # province 0; a header is tolerated but never required.
        if first and first[0].strip().lower() == "province":
            pass
        elif first:
            f.seek(0)
            r = csv.reader(f, delimiter=";")
        for row in r:
            if not row or not row[0].strip():
                continue
            try:
                pid = int(row[0])
            except ValueError:
                err(f"definition.csv: non-numeric province id {row[0]!r}")
                continue
            if pid in rows:
                err(f"definition.csv: duplicate province id {pid}")
            rows[pid] = {
                "rgb": (int(row[1]), int(row[2]), int(row[3])),
                "type": row[4],
                "coastal": row[5],
                "terrain": row[6],
                "continent": row[7] if len(row) > 7 else "",
            }
    return rows


def read_tga_header(path):
    """(width, height, image descriptor) from a TGA header."""
    with open(path, "rb") as f:
        head = f.read(18)
    if len(head) < 18:
        return 0, 0, 0
    w = head[12] | (head[13] << 8)
    h = head[14] | (head[15] << 8)
    return w, h, head[17]


# ----------------------------------------------------------------- states ---
STATE_RE = re.compile(r"state\s*=\s*\{", re.I)


def parse_states():
    states = []
    for p in sorted(glob.glob(path("history", "states", "*.txt"))):
        text = strip_comments(open(p, encoding="utf-8-sig").read())
        # crude block split on top-level "state = {"
        idx = 0
        while True:
            m = STATE_RE.search(text, idx)
            if not m:
                break
            depth = 0
            start = m.end() - 1
            i = start
            while i < len(text):
                if text[i] == "{":
                    depth += 1
                elif text[i] == "}":
                    depth -= 1
                    if depth == 0:
                        break
                i += 1
            block = text[start:i + 1]
            idx = i + 1
            st = {"file": os.path.basename(p), "raw": block}
            mid = re.search(r"\bid\s*=\s*(\d+)", block)
            mname = re.search(r'\bname\s*=\s*"([^"]+)"', block)
            mman = re.search(r"\bmanpower\s*=\s*(\d+)", block)
            mprov = re.search(r"\bprovinces\s*=\s*\{([^}]*)\}", block)
            st["id"] = int(mid.group(1)) if mid else None
            st["name"] = mname.group(1) if mname else None
            st["manpower"] = int(mman.group(1)) if mman else 0
            st["provinces"] = [int(x) for x in mprov.group(1).split()] if mprov else []
            owners = re.findall(r"\bowner\s*=\s*([A-Z]{3})", block)
            st["owners"] = owners
            st["vp_sites"] = state_victory_points(block)
            st["has_vp"] = bool(st["vp_sites"])
            states.append(st)
    return states


VP_RE = re.compile(r"victory_points\s*=\s*\{")


def _block_contents(text, open_brace):
    """Return the text inside the brace block that starts at open_brace."""
    depth = 0
    for i in range(open_brace, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[open_brace + 1:i], i
    return "", len(text)


def state_victory_points(block):
    """Every victory_points block in a state, with its enclosing scope chain.

    Returns a list of dicts: {"pairs": [(prov, value), ...], "parents": [...],
    "offset": n}.  The engine treats a victory_points block nested inside a
    dated history block as the script command "set victory points", which then
    fails with "takes 2 parameters", so the scope chain matters.
    """
    sites = []
    stack = []
    for m in re.finditer(r"([A-Za-z0-9_.]+)\s*=\s*\{|[{}]", block):
        tok = m.group(0)
        if tok == "{" or m.group(1):
            key = m.group(1)
            stack.append(key)
            if key == "victory_points":
                body, end = _block_contents(block, m.end() - 1)
                pairs = []
                toks = body.split()
                for j in range(0, len(toks) - 1, 2):
                    try:
                        pairs.append((int(toks[j]), int(toks[j + 1])))
                    except ValueError:
                        pairs.append((None, None))
                sites.append({"pairs": pairs, "parents": stack[:-1],
                              "offset": m.start(), "tokens": len(toks)})
        elif tok == "}":
            if stack:
                stack.pop()
    return sites



def check_ai_templates(tags):
    """AI division templates: roles, tag coverage and sub-unit ids."""
    our_units = set()
    for p in glob.glob(path("common", "units", "*.txt")):
        text = strip_comments(open(p, encoding="utf-8-sig").read())
        for m in re.finditer(r"^\t([a-zA-Z0-9_]+)\s*=\s*\{", text, re.M):
            our_units.add(m.group(1))

    groups, templates, covered = 0, 0, []
    for fp in sorted(glob.glob(path("common", "ai_templates", "*.txt"))):
        text = strip_comments(open(fp, encoding="utf-8-sig").read())
        depth, start, name = 0, None, None
        for m in re.finditer(r"([a-zA-Z0-9_]+)\s*=\s*\{|[{}]", text):
            tok = m.group(0)
            if tok == "{":
                depth += 1
            elif m.group(1):
                if depth == 0:
                    start = m.end() - 1
                    name = m.group(1)
                depth += 1
            elif tok == "}":
                depth -= 1
                if depth == 0 and start is not None:
                    body = text[start:m.end()]
                    groups += 1
                    if "role" not in body:
                        err(f"{os.path.basename(fp)}: group {name} has no role")
                    elif not re.search(r"role\s*=\s*([a-z_]+)", body):
                        err(f"{os.path.basename(fp)}: group {name} has an empty role")
                    avail = re.search(r"available_for\s*=\s*\{([^}]*)\}", body)
                    blocked = re.search(r"blocked_for\s*=\s*\{([^}]*)\}", body)
                    avail_tags = set((avail.group(1) if avail else "").split())
                    block_tags = set((blocked.group(1) if blocked else "").split())
                    if not avail_tags and not block_tags:
                        err(f"{os.path.basename(fp)}: group {name} is available to "
                            f"every country, including vanilla tags")
                    for t in avail_tags | block_tags:
                        if t not in tags:
                            err(f"{os.path.basename(fp)}: group {name} names "
                                f"unknown tag {t}")
                    covered.append((name, avail_tags, block_tags))
                    for tm in re.finditer(r"regiments\s*=\s*\{([^}]*)\}", body):
                        templates += 1
                        for uid, count in re.findall(
                                r"([a-zA-Z0-9_]+)\s*=\s*(\d+)", tm.group(1)):
                            if uid not in our_units:
                                err(f"{os.path.basename(fp)}: group {name} asks the "
                                    f"AI to build undefined sub-unit {uid}")
                            if not 1 <= int(count) <= 5:
                                warn(f"{os.path.basename(fp)}: group {name} builds "
                                     f"{count} x {uid} per division")
                    if "target_template" not in body:
                        err(f"{os.path.basename(fp)}: group {name} has no templates")
                    start = None
    # every tag must be covered by exactly one group, or the AI gets no line
    for tag in sorted(tags):
        # available_for wins if present, otherwise the group is for everyone the
        # blocked_for list does not name
        hits = [n for n, avail, block in covered
                if (tag in avail if avail else tag not in block)]
        if not hits:
            err(f"ai templates: tag {tag} is in no AI template group")
        elif len(hits) > 1:
            err(f"ai templates: tag {tag} matches several groups "
                f"({', '.join(hits)}); the AI would double-count its line")
    return groups, templates

# ------------------------------------------------------------------- run ----

def check_technologies(loc_keys):
    """Technology tree checks: ids, folders, categories, links, localisation."""
    tags_file = path("common", "technology_tags", "00_technology.txt")
    folders, categories = set(), set()
    if os.path.exists(tags_file):
        text = strip_comments(open(tags_file, encoding="utf-8-sig").read())
        for block, store in (("technology_folders", folders), ("technology_categories", categories)):
            m = re.search(block + r"\s*=\s*\{", text)
            if not m:
                err(f"00_technology.txt: no {block} block")
                continue
            depth, i = 0, m.end() - 1
            while i < len(text):
                if text[i] == "{":
                    depth += 1
                elif text[i] == "}":
                    depth -= 1
                    if depth == 0:
                        break
                i += 1
            body = text[m.end():i]
            if block == "technology_folders":
                store.update(re.findall(r"([a-zA-Z0-9_]+)\s*=\s*\{", body))
            else:
                store.update(re.findall(r"^\s*([a-zA-Z0-9_]+)\s*$", body, re.M))

    ids = {}
    for p in sorted(glob.glob(path("common", "technologies", "*.txt"))):
        text = strip_comments(open(p, encoding="utf-8-sig").read())
        depth = 0
        current = None
        for line in text.splitlines():
            stripped = line.strip()
            if depth == 1:
                m = re.match(r"([a-zA-Z0-9_]+)\s*=\s*\{", stripped)
                if m:
                    current = m.group(1)
                    if current in ids:
                        err(f"technology {current} defined twice ({ids[current]} and {os.path.basename(p)})")
                    ids[current] = os.path.basename(p)
            for ch in line:
                if ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
    links = {}
    for p in sorted(glob.glob(path("common", "technologies", "*.txt"))):
        text = strip_comments(open(p, encoding="utf-8-sig").read())
        for m in re.finditer(r"leads_to_tech\s*=\s*([a-zA-Z0-9_]+)", text):
            links.setdefault(m.group(1), []).append(os.path.basename(p))
        for m in re.finditer(r"dependencies\s*=\s*\{([^}]*)\}", text):
            for dep in re.findall(r"([a-zA-Z0-9_]+)\s*=\s*1", m.group(1)):
                links.setdefault(dep, []).append(os.path.basename(p))
        for m in re.finditer(r"folder\s*=\s*\{\s*name\s*=\s*([a-zA-Z0-9_]+)", text):
            if folders and m.group(1) not in folders:
                err(f"{os.path.basename(p)}: technology uses undefined folder {m.group(1)}")
        for m in re.finditer(r"categories\s*=\s*\{([^}]*)\}", text):
            for cat in re.findall(r"([a-zA-Z0-9_]+)", m.group(1)):
                if categories and cat not in categories:
                    err(f"{os.path.basename(p)}: technology uses undefined category {cat}")
        for m in re.finditer(r"start_year\s*=\s*(\d+)", text):
            if int(m.group(1)) < 1640:
                err(f"{os.path.basename(p)}: start_year {m.group(1)} is not a period year")
    for target, users in links.items():
        if target not in ids:
            err(f"{users[0]}: technology link to undefined technology {target}")
    for tid in ids:
        if tid not in loc_keys:
            err(f"technology {tid} has no localisation")
    return ids


def check_units_and_equipment(loc_keys):
    """Sub-units and equipment: ids, equipment archetypes, categories, localisation."""
    equip_arch = set()
    our_equipment, our_units = set(), set()
    for p in glob.glob(path("common", "units", "equipment", "*.txt")):
        text = strip_comments(open(p, encoding="utf-8-sig").read())
        for m in re.finditer(r"^\t([a-zA-Z0-9_]+)\s*=\s*\{", text, re.M):
            our_equipment.add(m.group(1))
        for m in re.finditer(r"archetype\s*=\s*([a-zA-Z0-9_]+)", text):
            equip_arch.add(m.group(1))
    known_arch = equip_arch | {"infantry_equipment", "support_equipment",
                               "artillery_equipment", "motorized_equipment"}
    cats = set()
    for p in glob.glob(path("common", "units", "*.txt")):
        text = strip_comments(open(p, encoding="utf-8-sig").read())
        for m in re.finditer(r"^\t([a-zA-Z0-9_]+)\s*=\s*\{", text, re.M):
            our_units.add(m.group(1))
        for m in re.finditer(r"need\s*=\s*\{([^}]*)\}", text):
            for key in re.findall(r"([a-zA-Z0-9_]+)\s*=", m.group(1)):
                if key not in known_arch and key not in equip_arch:
                    warn(f"{os.path.basename(p)}: sub-unit need unknown equipment archetype {key}")
        for m in re.finditer(r"manpower\s*=\s*(\d+)", text):
            mp = int(m.group(1))
            if mp < 100 or mp > 2000:
                err(f"{os.path.basename(p)}: sub-unit manpower {mp} outside the period range")
    for p in glob.glob(path("common", "technologies", "*.txt")):
        text = strip_comments(open(p, encoding="utf-8-sig").read())
        for m in re.finditer(r"enable_equipments\s*=\s*\{([^}]*)\}", text):
            for eid in re.findall(r"([a-z_0-9]+)", m.group(1)):
                if eid not in our_equipment and eid.startswith("kw_"):
                    err(f"{os.path.basename(p)}: enables undefined equipment {eid}")
        for m in re.finditer(r"enable_subunits\s*=\s*\{([^}]*)\}", text):
            for uid in re.findall(r"([a-z_0-9]+)", m.group(1)):
                if uid not in our_units and uid.startswith("kw_"):
                    err(f"{os.path.basename(p)}: enables undefined sub-unit {uid}")

    for uid in our_units:
        if f"{uid}" not in loc_keys:
            err(f"unit {uid} has no localisation")
    for eid in our_equipment:
        if eid not in loc_keys:
            err(f"equipment {eid} has no localisation")
    return our_units, our_equipment


def brace_blocks(text):
    """Yield (key, body, level) for every `key = { ... }` block.

    ``level`` is the brace nesting of the block: 0 for a top-level entry.
    The scan is linear so that the doctrine and technology files (which nest
    five or six deep) can be read without a recursive parser.
    """
    depth = 0
    pending = None
    pending_level = 0
    opener = None
    i = 0
    while i < len(text):
        ch = text[i]
        if ch == "{":
            if pending is not None and opener == i:
                pending_level = depth
                depth += 1
                # find the matching close brace
                d = depth
                j = i + 1
                while j < len(text):
                    if text[j] == "{":
                        d += 1
                    elif text[j] == "}":
                        d -= 1
                        if d == depth - 1:
                            break
                    j += 1
                yield pending, text[i + 1:j], pending_level
                pending = None
                i = j + 1
                depth -= 1
                continue
            depth += 1
        elif ch == "}":
            depth -= 1
        elif ch == "=" and pending is None:
            m = re.search(r"([A-Za-z0-9_]+)\s*$", text[max(0, i - 80):i])
            if m:
                k = i + 1
                while k < len(text) and text[k] in " \t\r\n":
                    k += 1
                if k < len(text) and text[k] == "{":
                    pending = m.group(1)
                    opener = k
        i += 1


def count_entries(body):
    """Number of top-level `{ ... }` entries in a block body."""
    depth, n = 0, 0
    for ch in body:
        if ch == "{":
            if depth == 0:
                n += 1
            depth += 1
        elif ch == "}":
            depth -= 1
    return n


def block_body(text, key):
    """Body of the first `key = { ... }` block, braces balanced."""
    m = re.search(r"\b" + key + r"\s*=\s*\{", text)
    if not m:
        return None
    start = m.end() - 1
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[start + 1:i]
    return None


ADVISOR_SLOTS = {
    "political_advisor", "army_chief", "navy_chief", "air_chief", "theorist",
    "high_command", "second_in_command",
}


def check_cosmetic(loc_keys):
    """Cosmetic tags: defined, named, flagged, and every set_cosmetic_tag target."""
    p = path("common", "countries", "cosmetic.txt")
    defined = set()
    if os.path.exists(p):
        text = strip_comments(open(p, encoding="utf-8-sig").read())
        for key, _, level in brace_blocks(text):
            if level == 0:
                defined.add(key)
    for ctag in sorted(defined):
        for suffix in ("", "_DEF", "_ADJ"):
            if f"{ctag}{suffix}" not in loc_keys:
                err(f"cosmetic tag {ctag} missing localisation {ctag}{suffix}")
        if not os.path.exists(path("gfx", "flags", f"{ctag}.tga")):
            err(f"cosmetic tag {ctag} has no flag gfx/flags/{ctag}.tga")
    used = 0
    for folder in ("common/national_focus", "events", "common/decisions"):
        for f in glob.glob(path(folder, "*.txt")):
            text = strip_comments(open(f, encoding="utf-8-sig").read())
            for m in re.finditer(r"set_cosmetic_tag\s*=\s*([A-Za-z0-9_]+)", text):
                used += 1
                if m.group(1) not in defined:
                    err(f"{os.path.basename(f)}: set_cosmetic_tag {m.group(1)} "
                        f"is not defined in common/countries/cosmetic.txt")
    return len(defined), used


def check_leader_traits(loc_keys):
    """Commander traits: defined, localised, used, and on the right arm."""
    traits = {}
    for p in glob.glob(path("common", "unit_leader", "*.txt")):
        text = strip_comments(open(p, encoding="utf-8-sig").read())
        body = block_body(text, "leader_traits")
        if body is None:
            continue
        for key, tbody, level in brace_blocks(body):
            if level != 0:
                continue
            ttype = re.search(r"\btype\s*=\s*([a-z_]+)", tbody)
            traits[key] = ttype.group(1) if ttype else "all"
    for t, ttype in sorted(traits.items()):
        if t.startswith("kw_"):
            for suffix in ("", "_desc"):
                if f"{t}{suffix}" not in loc_keys:
                    err(f"leader trait {t} missing localisation {t}{suffix}")
            if ttype not in ("land", "navy", "air", "all"):
                err(f"leader trait {t}: unknown type {ttype}")
    used = set()
    for p in sorted(glob.glob(path("common", "characters", "*.txt"))):
        text = strip_comments(open(p, encoding="utf-8-sig").read())
        chars = block_body(text, "characters") or ""
        for cid, body, level in brace_blocks(chars):
            if level != 0:
                continue
            for block, arm in (("corps_commander", "land"), ("navy_leader", "navy")):
                bb = block_body(body, block)
                if bb is None:
                    continue
                tm = re.search(r"traits\s*=\s*\{([^}]*)\}", bb)
                if not tm:
                    warn(f"{cid}: {block} has no traits")
                    continue
                for t in re.findall(r"([A-Za-z0-9_]+)", tm.group(1)):
                    used.add(t)
                    if t in traits and traits[t] != arm and traits[t] != "all":
                        err(f"{cid}: {arm} commander carries {t} (type {traits[t]})")
                    elif t.startswith("kw_") and t not in traits:
                        err(f"{cid}: commander trait {t} is not defined")
    for t in sorted(traits):
        if t.startswith("kw_") and t not in used:
            warn(f"leader trait {t} is defined but no commander has it")
    return len(traits), len(used)


def check_advisors(loc_keys):
    """Cabinet: advisor characters, their traits and the trait definitions.

    An advisor is a character with an `advisor` block naming a slot, an
    `idea_token` and a trait.  The trait is the only thing that does anything,
    so a typo in the trait name would silently give a minister who does nothing.
    """
    traits = set()
    for p in glob.glob(path("common", "country_leader", "*.txt")):
        text = strip_comments(open(p, encoding="utf-8-sig").read())
        body = block_body(text, "leader_traits")
        if body is None:
            continue
        for key, _, level in brace_blocks(body):
            if level == 0:
                traits.add(key)
    for t in sorted(traits):
        if t.startswith("kw_"):
            for suffix in ("", "_desc"):
                if f"{t}{suffix}" not in loc_keys:
                    err(f"advisor trait {t} missing localisation {t}{suffix}")

    tokens = {}
    used = set()
    by_tag = {}
    advisor_count = 0
    for p in sorted(glob.glob(path("common", "characters", "*.txt"))):
        tag = os.path.basename(p)[:3]
        text = strip_comments(open(p, encoding="utf-8-sig").read())
        chars = block_body(text, "characters")
        if chars is None:
            err(f"{os.path.basename(p)}: no characters block")
            continue
        for cid, body, level in brace_blocks(chars):
            if level != 0:
                continue
            adv = block_body(body, "advisor")
            if adv is None:
                continue
            advisor_count += 1
            slot = re.search(r"\bslot\s*=\s*([a-z_]+)", adv)
            if not slot:
                err(f"{cid}: advisor block has no slot")
            elif slot.group(1) not in ADVISOR_SLOTS:
                err(f"{cid}: unknown advisor slot {slot.group(1)}")
            else:
                by_tag.setdefault(tag, set()).add(slot.group(1))
            token = re.search(r"idea_token\s*=\s*([A-Za-z0-9_]+)", adv)
            if not token:
                err(f"{cid}: advisor block has no idea_token")
            else:
                if token.group(1) in tokens:
                    err(f"idea_token {token.group(1)} used by {cid} and "
                        f"{tokens[token.group(1)]}")
                tokens[token.group(1)] = cid
            tm = re.search(r"traits\s*=\s*\{([^}]*)\}", adv)
            if not tm or not tm.group(1).strip():
                err(f"{cid}: advisor block has no traits")
            else:
                for t in re.findall(r"([A-Za-z0-9_]+)", tm.group(1)):
                    used.add(t)
                    if t.startswith("kw_") and t not in traits:
                        err(f"{cid}: advisor trait {t} is not defined")
            cost = re.search(r"cost\s*=\s*(\d+)", adv)
            if cost and not (25 <= int(cost.group(1)) <= 400):
                warn(f"{cid}: advisor cost {cost.group(1)} is outside the usual range")
            if "country_leader" in body:
                warn(f"{cid}: is both country leader and advisor")
    for t in sorted(traits):
        if t.startswith("kw_") and t not in used:
            warn(f"advisor trait {t} is defined but no advisor uses it")
    for tag in ("ENG", "ROY", "SCO", "SCT", "IRE", "IRL", "ULS"):
        slots = by_tag.get(tag, set())
        if "political_advisor" not in slots:
            warn(f"{tag}: no political advisor in the cabinet")
        if "army_chief" not in slots:
            warn(f"{tag}: no army chief in the cabinet")
    return advisor_count, len(traits)


def check_doctrines(loc_keys):
    """Doctrine system: folders, grand doctrines, tracks, subdoctrines, art.

    Since 1.14 these live in common/doctrines and are the only way to give a
    country a doctrine.  The check is structural: every reference has to
    resolve, every displayed string has to be localised, and every sprite the
    mod itself names has to exist in an interface file.
    """
    sprites = set()
    for p in glob.glob(path("interface", "*.gfx")) + glob.glob(
            path("gfx", "**", "*.gfx"), recursive=True):
        for m in re.finditer(r'\bname\s*=\s*"([A-Za-z0-9_]+)"',
                             open(p, encoding="utf-8-sig", errors="replace").read()):
            sprites.add(m.group(1))

    def check_sprite(name, where):
        if name.startswith("GFX_kw_") and name not in sprites:
            err(f"{where}: sprite {name} is not defined in any interface/*.gfx")

    def check_loc(key, where):
        if key and key not in loc_keys:
            err(f"{where}: missing localisation key {key}")

    counts = {"folders": 0, "grand": 0, "tracks": 0, "subdoctrines": 0, "rewards": 0}

    # 1. folders
    folders = {}
    folder_dir = path("common", "doctrines", "folders")
    for p in glob.glob(os.path.join(folder_dir, "*.txt")):
        text = strip_comments(open(p, encoding="utf-8-sig").read())
        for key, body, level in brace_blocks(text):
            if level != 0:
                continue
            folders[key] = body
            counts["folders"] += 1
            name = re.search(r'\bname\s*=\s*"([^"]+)"', body)
            if not name:
                err(f"doctrine folder {key} has no name key")
            else:
                check_loc(name.group(1), f"doctrine folder {key}")
            for field in ("ledger_gfx", "tab_gfx"):
                m = re.search(field + r"\s*=\s*([A-Za-z0-9_]+)", body)
                if m:
                    check_sprite(m.group(1), f"doctrine folder {key}")
            ledger = re.search(r"\bledger\s*=\s*([a-z]+)", body)
            if ledger and ledger.group(1) not in ("army", "navy", "air", "hidden"):
                err(f"doctrine folder {key}: unknown ledger {ledger.group(1)}")
    if not folders:
        warn("no doctrine folders defined: the doctrine tabs stay empty")

    # 2. sub-units declare the categories the land tracks track mastery in
    unit_categories = set()
    for p in glob.glob(path("common", "units", "*.txt")):
        text = strip_comments(open(p, encoding="utf-8-sig").read())
        for m in re.finditer(r"categories\s*=\s*\{([^}]*)\}", text):
            unit_categories.update(re.findall(r"([a-z_0-9]+)", m.group(1)))

    # 3. tracks
    tracks = {}
    for p in glob.glob(path("common", "doctrines", "tracks", "*.txt")):
        text = strip_comments(open(p, encoding="utf-8-sig").read())
        for key, body, level in brace_blocks(text):
            if level != 0:
                continue
            tracks[key] = body
            counts["tracks"] += 1
            name = re.search(r"\bname\s*=\s*([A-Za-z0-9_]+)", body)
            check_loc(name.group(1) if name else None, f"doctrine track {key}")
            for field in ("background", "icon"):
                m = re.search(field + r'\s*=\s*"?(GFX_[A-Za-z0-9_]+)"?', body)
                if m:
                    check_sprite(m.group(1), f"doctrine track {key}")
            mastery = block_body(body, "mastery")
            if not mastery:
                err(f"doctrine track {key} has no mastery block")
                continue
            cats = re.findall(r"(category_[a-z_0-9]+)", mastery)
            equips = re.search(r"equipment\s*=\s*\{([^}]*)\}", mastery)
            if not cats and not equips:
                err(f"doctrine track {key} earns mastery from nothing")
            for c in cats:
                if c not in unit_categories:
                    err(f"doctrine track {key}: category {c} is on no sub-unit")
                if c not in SUBUNIT_CATEGORIES:
                    err(f"doctrine track {key}: {c} is not a category the engine knows")
            for e in re.findall(r"([a-z_0-9]+)", equips.group(1)) if equips else []:
                if e not in ("screen_ship", "capital_ship", "carrier", "submarine",
                             "transport_ship", "transport"):
                    err(f"doctrine track {key}: unknown equipment type {e}")

    # 4. grand doctrines and subdoctrines
    track_slots = {}
    reward_keys = set()
    for kind, subdir in (("grand", ("grand_doctrines",)),
                         ("sub", ("subdoctrines",))):
        for p in glob.glob(path("common", "doctrines", *subdir, "*.txt")):
            text = strip_comments(open(p, encoding="utf-8-sig").read())
            for key, body, level in brace_blocks(text):
                if level != 0:
                    continue
                if kind == "grand":
                    counts["grand"] += 1
                # category_* = { } blocks (activation effects and rewards) may only
                # carry the sub-unit modifiers the engine accepts there
                for cm in re.finditer(r"\b(category_[a-z_0-9]+)\s*=\s*\{", body):
                    if cm.group(1) not in SUBUNIT_CATEGORIES:
                        err(f"{'grand doctrine' if kind == 'grand' else 'subdoctrine'} "
                            f"{key}: {cm.group(1)} is not a category the engine knows")
                    inner, _ = _block_contents(body, cm.end() - 1)
                    for km in re.finditer(r"([a-z_0-9]+)\s*=", inner):
                        if km.group(1) not in CATEGORY_BLOCK_KEYS:
                            err(f"{'grand doctrine' if kind == 'grand' else 'subdoctrine'} "
                                f"{key}: '{km.group(1)}' is not a sub-unit modifier "
                                f"(use soft_attack/hard_attack/defense)")
                if kind == "grand":
                    folder = re.search(r"\bfolder\s*=\s*([a-z_]+)", body)
                    if not folder:
                        err(f"grand doctrine {key} has no folder")
                    elif folder.group(1) not in folders:
                        err(f"grand doctrine {key}: folder {folder.group(1)} is not defined")
                    xp_type = re.search(r"xp_type\s*=\s*([a-z]+)", body)
                    if xp_type and xp_type.group(1) not in ("army", "navy", "air"):
                        err(f"grand doctrine {key}: bad xp_type {xp_type.group(1)}")
                    if "xp_cost" not in body:
                        warn(f"grand doctrine {key} has no xp_cost")
                    refs = re.findall(r"^\s*([a-z_0-9]+)\s*$", body, re.M)
                    track_block = block_body(body, "tracks")
                    if not track_block:
                        err(f"grand doctrine {key} has no tracks")
                        continue
                    listed = re.findall(r"([a-z_0-9]+)", track_block)
                    for t in listed:
                        if t not in tracks:
                            err(f"grand doctrine {key}: track {t} is not defined")
                        track_slots.setdefault(t, 0)
                        track_slots[t] += 1
                    # the engine pairs milestone[i] with track[i] and refuses the
                    # whole doctrine on a length mismatch: 'Grand doctrine X has
                    # mismatched number of tracks and milestones'
                    mbody = block_body(body, "milestones")
                    n_milestones = count_entries(mbody) if mbody else 0
                    if n_milestones != len(listed):
                        err(f"grand doctrine {key}: {len(listed)} tracks but "
                            f"{n_milestones} milestones")
                    cols = re.search(r"max_track_columns\s*=\s*(\d+)", body)
                    if cols and int(cols.group(1)) != len(listed):
                        warn(f"grand doctrine {key}: max_track_columns {cols.group(1)} "
                             f"but {len(listed)} tracks")
                    if not tracks:
                        continue
                else:
                    counts["subdoctrines"] += 1
                    track_block = block_body(body, "track")
                    if not track_block:
                        err(f"subdoctrine {key} names no track")
                        continue
                    for t in re.findall(r"([a-z_0-9]+)", track_block):
                        if t not in tracks:
                            err(f"subdoctrine {key}: track {t} is not defined")
                    xp_type = re.search(r"xp_type\s*=\s*([a-z]+)", body)
                    if xp_type and xp_type.group(1) not in ("army", "navy", "air"):
                        err(f"subdoctrine {key}: bad xp_type {xp_type.group(1)}")
                    rbody = block_body(body, "rewards")
                    if rbody is None:
                        warn(f"subdoctrine {key} has no rewards")
                    else:
                        for rkey, _, rlevel in brace_blocks(rbody):
                            if rlevel != 0:
                                continue
                            counts["rewards"] += 1
                            if rkey in reward_keys:
                                err(f"reward {rkey} is defined twice")
                            reward_keys.add(rkey)
                            check_loc(rkey, f"subdoctrine {key} reward")
                name = re.search(r"\bname\s*=\s*([A-Za-z0-9_]+)", body)
                desc = re.search(r"\bdescription\s*=\s*([A-Za-z0-9_]+)", body)
                icon = re.search(r"\bicon\s*=\s*(GFX_[A-Za-z0-9_]+)", body)
                label = "grand doctrine" if kind == "grand" else "subdoctrine"
                check_loc(name.group(1) if name else None, f"{label} {key}")
                check_loc(desc.group(1) if desc else None, f"{label} {key}")
                check_sprite(icon.group(1) if icon else "", f"{label} {key}")

    for t in tracks:
        if t not in track_slots:
            warn(f"doctrine track {t} is used by no grand doctrine")
    return counts


def check_decisions(loc_keys):
    """Decisions must be localised; their categories must exist in vanilla names."""
    count = 0
    for p in glob.glob(path("common", "decisions", "*.txt")):
        text = strip_comments(open(p, encoding="utf-8-sig").read())
        depth = 0
        for line in text.splitlines():
            stripped = line.strip()
            if depth == 1:
                m = re.match(r"([a-z_0-9]+)\s*=\s*\{", stripped)
                if m:
                    count += 1
                    if m.group(1) not in loc_keys:
                        err(f"decision {m.group(1)} has no localisation")
            for ch in line:
                if ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
    return count


def check_news_events(loc_keys):
    """News events: id, title/desc/option localisation and picture sprite."""
    sprites = set()
    for p in glob.glob(path("gfx", "**", "*.gfx"), recursive=True) + glob.glob(path("interface", "*.gfx")):
        for m in re.finditer(r'name\s*=\s*"([A-Za-z0-9_]+)"',
                             open(p, encoding="utf-8-sig", errors="replace").read()):
            sprites.add(m.group(1))
    count = 0
    for p in glob.glob(path("events", "*.txt")):
        text = strip_comments(open(p, encoding="utf-8-sig").read())
        for m in re.finditer(r"news_event\s*=\s*\{", text):
            start = m.end() - 1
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
            count += 1
            eid = re.search(r"^\s*id = ([A-Za-z0-9_.]+)", body, re.M)
            if not eid:
                err(f"{os.path.basename(p)}: news event without id")
                continue
            eid = eid.group(1)
            for key in ("title", "desc"):
                m2 = re.search(key + r" = ([A-Za-z0-9_.]+)", body)
                if m2 and m2.group(1) not in loc_keys:
                    err(f"news event {eid}: missing localisation {m2.group(1)}")
            for name in re.findall(r"name = ([A-Za-z0-9_.]+)", body):
                if name not in loc_keys:
                    err(f"news event {eid}: missing option localisation {name}")
            pic = re.search(r"picture = ([A-Za-z0-9_]+)", body)
            if pic and pic.group(1) not in sprites:
                err(f"news event {eid}: picture sprite {pic.group(1)} is not defined")
    return count


# ------------------------------------------------ 1.20 file-format guards ----
# Every item below is a mistake that reached a playtest, or that the engine's
# own error.log named by file.  They are cheap to re-check and each one breaks
# the whole file it lives in when it regresses.
SUBUNIT_CATEGORIES = {
    # Only the category names this install has *proven* the 1.20 engine knows:
    # every one below appears on a sub-unit in a run of the game whose error.log
    # did not reject it.  Sub-unit categories are declared in
    # common/unit_tags/00_categories.txt, so a name a larger mod uses may still be
    # one it declared itself - Millennium Dawn declares 73 of its own, which is
    # how category_conventional_infantry slipped through in 0.5.5.
    "category_front_line", "category_army", "category_all_infantry",
    "category_cavalry", "category_artillery", "category_mountaineers",
    "category_marines",
}
# Inner keys of a category_* = { } reward block.  The bare "attack" is not one of
# them (soft_attack and hard_attack are), and the spelling is American "defense";
# the British "defence" is only valid inside a terrain block.
CATEGORY_BLOCK_KEYS = {
    "soft_attack", "hard_attack", "defense", "breakthrough", "ap_attack",
    "air_attack", "max_organisation", "max_strength", "combat_width",
}
EQUIPMENT_ARCHETYPES = {
    # support_equipment and motorized_equipment were removed in 1.20: naming
    # them in an 'archetype =' line is a hard 'Malformed token' error.
    "infantry_equipment", "artillery_equipment",
    "anti_tank_equipment", "anti_air_equipment",
}
IDEOLOGY_RULES_ONLY = {
    # keys that belong on the ideology, not inside a types = { <type> = { } }
    "can_collaborate", "can_create_collaboration_government",
    "can_force_government", "can_send_volunteers", "can_create_factions",
    "can_declare_war_on_same_ideology", "can_puppet", "can_lower_tension",
    "can_guarantee_other_ideologies", "can_boost_other_ideologies",
    "can_only_justify_war_on_threat_country",
    "war_impact_on_world_tension", "faction_impact_on_world_tension",
}


def check_engine_format():
    """Things that make the engine reject a file outright rather than skip a key."""
    # -- country_tags: a map of tag -> path of the country file ----------------
    tags = {}
    for p in glob.glob(path("common", "country_tags", "*.txt")):
        for n, line in enumerate(open(p, encoding="utf-8-sig"), 1):
            line = line.split("#", 1)[0].strip()
            if not line:
                continue
            m = re.match(r'^([A-Z]{3})\s*=\s*"([^"]+)"$', line)
            if not m:
                err(f"{os.path.basename(p)}:{n}: not a tag -> path line: {line}")
                continue
            tags[m.group(1)] = m.group(2)
            if not os.path.exists(path("common", m.group(2))):
                err(f"{os.path.basename(p)}:{n}: {m.group(1)} points at missing common/{m.group(2)}")
    # -- every localisation file must start with a UTF-8 BOM -------------------
    for p in glob.glob(path("localisation", "**", "*.yml"), recursive=True):
        raw = open(p, "rb").read(3)
        if raw != b"\xef\xbb\xbf":
            err(f"{os.path.basename(p)}: missing UTF-8 BOM (the engine skips the whole file)")
    # -- sub-unit files must not shadow vanilla's ------------------------------
    for p in glob.glob(path("common", "units", "*.txt")):
        name = os.path.basename(p)
        if not name.startswith("kw_"):
            err(f"common/units/{name}: shadows a vanilla unit file - prefix it with kw_")
    # -- sub-unit categories and equipment archetypes -------------------------
    archetypes = set(EQUIPMENT_ARCHETYPES)
    for p in glob.glob(path("common", "units", "equipment", "*.txt")):
        text = strip_comments(open(p, encoding="utf-8-sig").read())
        for m in re.finditer(r"^\t([A-Za-z0-9_]+)\s*=\s*\{", text, re.M):
            body, _ = _block_contents(text, m.end() - 1)
            if re.search(r"\bis_archetype\s*=\s*yes", body):
                archetypes.add(m.group(1))
        for m in re.finditer(r"\barchetype\s*=\s*([A-Za-z0-9_]+)", text):
            if m.group(1) not in archetypes:
                err(f"{os.path.basename(p)}: archetype {m.group(1)} does not exist in 1.20")
    for p in glob.glob(path("common", "units", "*.txt")):
        text = strip_comments(open(p, encoding="utf-8-sig").read())
        for m in re.finditer(r"\bcategories\s*=\s*\{", text):
            body, _ = _block_contents(text, m.end() - 1)
            for cat in body.split():
                if cat.startswith("category_") and cat not in SUBUNIT_CATEGORIES:
                    err(f"{os.path.basename(p)}: unknown sub-unit category {cat}")
                elif not cat.startswith("category_"):
                    err(f"{os.path.basename(p)}: {cat} is not a category token")
    # -- ideologies: rules live on the ideology, not inside a type -------------
    for p in glob.glob(path("common", "ideologies", "*.txt")):
        text = strip_comments(open(p, encoding="utf-8-sig").read())
        for m in re.finditer(r"\btypes\s*=\s*\{", text):
            body, _ = _block_contents(text, m.end() - 1)
            for key in IDEOLOGY_RULES_ONLY | {"modifiers"}:
                if re.search(r"\b%s\s*=" % key, body):
                    err(f"{os.path.basename(p)}: '{key}' inside a types block - it belongs on the ideology")
    # -- victory points: one command per point, two parameters -----------------
    for st in parse_states():
        for site in st["vp_sites"]:
            if site["tokens"] != 2:
                err(f"{st['file']}: victory_points block with {site['tokens']} parameters "
                    f"(the engine wants exactly province and value)")
    # -- continents: list in continent.txt, index in definition.csv -----------
    ct = path("map", "continent.txt")
    if os.path.exists(ct):
        body = strip_comments(open(ct, encoding="utf-8-sig").read())
        body, _ = _block_contents(body, body.find("{"))
        names = [t for t in body.split() if t not in ("{", "}")]
        if any("=" in t for t in names):
            err("map/continent.txt is the pre-1.20 province table; 1.20 wants a bare list of continents")
        csv_p = path("map", "definition.csv")
        rows = open(csv_p, encoding="utf-8-sig").read().splitlines()[1:]
        for n, row in enumerate(rows, 2):
            cols = row.split(";")
            if len(cols) < 8:
                err(f"definition.csv:{n}: only {len(cols)} columns")
                continue
            cont = cols[7].strip()
            if not cont.isdigit():
                err(f"definition.csv:{n}: continent column is '{cont}', not an index into continent.txt")
            elif not (0 <= int(cont) <= len(names)):
                err(f"definition.csv:{n}: continent index {cont} outside 1..{len(names)}")
    # -- default.map: one unknown key and the engine drops the whole file ------
    dm = path("map", "default.map")
    if not os.path.exists(dm):
        err("map/default.map is missing")
    else:
        keys = [l.split("=")[0].strip() for l in open(dm, encoding="utf-8-sig")
                if "=" in l and not l.strip().startswith("#")]
        if "max_provinces" in keys:
            err("map/default.map has max_provinces (removed in 1.20; the engine "
                "aborts the file at the first unknown key, leaving no province table)")
        for need in ("definitions", "provinces", "positions", "terrain", "rivers",
                     "heightmap", "tree_definition", "continent", "adjacencies"):
            if need not in keys:
                err(f"map/default.map has no {need} entry")

    # -- no invented DLC triggers ----------------------------------------------
    for p in glob.glob(path("common", "**", "*.txt"), recursive=True):
        text = open(p, encoding="utf-8-sig", errors="replace").read()
        for m in re.finditer(r"\bhas_dlc_[a-z0-9]+\b", text):
            rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
            err(f"{rel}: {m.group(0)} is not a trigger (write has_dlc = \"<DLC name>\")")

    # -- map bitmaps: an indexed BMP must carry a 256-entry palette ------------
    for p in glob.glob(path("map", "*.bmp")):
        raw = open(p, "rb").read(54)
        rel = "map/" + os.path.basename(p)
        if len(raw) < 54 or raw[:2] != b"BM":
            err(f"{rel}: not a BMP file")
            continue
        off = struct.unpack("<I", raw[10:14])[0]
        w, h = struct.unpack("<ii", raw[18:26])
        bpp = struct.unpack("<H", raw[28:30])[0]
        clr = struct.unpack("<I", raw[46:50])[0]
        if bpp <= 8:
            # rivers.bmp and trees.bmp are the engine's own index maps: the
            # 256-entry colourmap must be physically there, but the header must
            # claim *no* colours, because the loader skips the palette when
            # biClrUsed is 0 and calls anything else "probably not correct"
            # (see the HOI4 wiki's rivers.bmp note; vanilla and Millennium Dawn
            # both write 0).  terrain.bmp is the opposite: vanilla declares 255
            # entries there and the engine never complains, so any non-zero
            # count is fine.
            palette_bytes = (off - 54) // 4 if off else 0
            if palette_bytes < (1 << bpp):
                err(f"{rel}: {bpp}-bit BMP carries only {palette_bytes} palette "
                    f"entries, the engine drops it "
                    f"('MAP_ERROR: Palette in ... is probably not correct')")
            elif os.path.getsize(p) < 54 + palette_bytes * 4 + w * h:
                err(f"{rel}: {bpp}-bit BMP is shorter than its palette + pixels")
            elif os.path.basename(p) in ("rivers.bmp", "trees.bmp") and clr != 0:
                err(f"{rel}: declares {clr} palette colours; rivers.bmp and "
                    f"trees.bmp must say 0 (the colourmap is skipped) or the "
                    f"engine logs 'MAP_ERROR: Palette in ... is probably not correct'")
            # other 8-bit maps (terrain, heightmap) may declare 0 or a count:
            # the base game's terrain.bmp says 255, the 0.6.1 map says 0, and
            # the engine accepts both - only rivers/trees are strict.
        elif bpp == 24 and clr:
            err(f"{rel}: 24-bit BMP should not carry a palette")

    # -- textures: the engine reads DXT1/3/5 without a DX10 header ------------
    for p in glob.glob(path("gfx", "**", "*.dds"), recursive=True):
        raw = open(p, "rb").read()
        rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
        if len(raw) < 128 or raw[:4] != b"DDS ":
            err(f"{rel}: not a DDS file")
            continue
        h, w = struct.unpack("<2I", raw[12:20])
        mips = struct.unpack("<I", raw[28:32])[0]
        fourcc = raw[84:88].decode("latin-1", "replace")
        if fourcc == "DX10":
            err(f"{rel}: DX10 header (BC7 and later) - the engine wants DXT1/DXT3/DXT5")
        elif fourcc in ("DXT1", "DXT3", "DXT5") and mips == 1:
            per = w * h // 2 if fourcc == "DXT1" else w * h
            if len(raw) != 128 + per:
                err(f"{rel}: {len(raw)} bytes for {w}x{h} {fourcc}, expected {128 + per}")
        elif fourcc not in ("DXT1", "DXT3", "DXT5"):
            warn(f"{rel}: unusual DDS format {fourcc!r}")

    # -- the launcher manifest must exist and match the folder manifest -------
    km, dm = path("kernow.mod"), path("descriptor.mod")
    if not os.path.exists(km):
        err("kernow.mod is missing: without it replace_path is never applied")
    elif os.path.exists(dm):
        def replaces(p):
            return {l.split("=", 1)[1].strip().strip('"')
                    for l in open(p, encoding="utf-8-sig")
                    if l.startswith("replace_path")}
        if replaces(km) != replaces(dm):
            err("kernow.mod and descriptor.mod disagree on replace_path")



def read_dds_header(path):
    """(width, height, fourcc) from a DDS file; DXT1 only."""
    with open(path, "rb") as fh:
        head = fh.read(128)
    if len(head) < 128 or head[:4] != b"DDS ":
        raise ValueError("not a DDS file")
    height, width = struct.unpack("<II", head[12:20])
    return width, height, head[84:88].decode("ascii", "replace")


def check_retired_names():
    """Names the 0.5.9 log showed the 1.20 engine rejects, so they cannot return.

    Each of these was a genuine parse error in a playtest log, not a style
    preference: the engine drops the whole trigger block or effect.
    """
    bad = [
        (r"\bis_at_war\b", "is_at_war is not a trigger; use has_war"),
        (r"\bplanning_effect\b", "planning_effect is not a modifier; use max_planning"),
        (r"\btype\s*=\s*annex\b", "the wargoal type is annex_everything, not annex"),
        (r"\bhas_global_flag\s*=\s*[A-Za-z0-9_]+\s*=\s*(?:yes|no)\b",
         "two '=' in one trigger; use NOT = { has_global_flag = x }"),
        (r"^\s*research_slots\s*=",
         "research_slots is not an effect; use set_research_slots"),
        (r"(?<![A-Za-z0-9_])navy_morale_factor\b",
         "navy_morale_factor is not a modifier; use naval_morale_factor"),
        (r"(?<![A-Za-z0-9_])navy_coordination_factor\b",
         "navy_coordination_factor is not a modifier; use naval_coordination"),
        (r"(?<![A-Za-z0-9_])defence_factor\b",
         "there is no bare defence_factor; use army_defence_factor or "
         "naval_defence_factor"),
        (r"(?<![A-Za-z0-9_])military_experience_gain_factor\b",
         "use experience_gain_army_factor"),
        (r"(?<![A-Za-z0-9_])construction_speed_factor\b",
         "use production_speed_buildings_factor"),
        # round-six log: "Unknown trigger-type: stability" / bare comparisons
        (r"(?<![A-Za-z0-9_.])stability\s*[<>]",
         "stability is not a trigger; use has_stability"),
        (r"(?<![A-Za-z0-9_.])war_support\s*[<>]",
         "war_support is not a trigger; use has_war_support"),
        (r"(?<![A-Za-z0-9_.])manpower\s*[<>]",
         "manpower is not a trigger; use has_manpower"),
        # round-six log: 'invalid database object for effect/trigger: naval_equipment'
        (r"type\s*=\s*naval_equipment\b",
         "add_equipment_to_stockpile takes an equipment or archetype name "
         "(ship_hull_light_1, infantry_equipment), not the technology category"),
    ]
    hits = 0
    for pat in ("common/**/*.txt", "events/*.txt", "history/**/*.txt"):
        for p in glob.glob(path(*pat.split("/")), recursive=True):
            text = strip_comments(open(p, encoding="utf-8", errors="replace").read())
            for rx, why in bad:
                for m in re.finditer(rx, text, re.M):
                    err(f"{os.path.relpath(p, ROOT)}:{text[:m.start()].count(chr(10)) + 1}: {why}")
                    hits += 1
    for p in glob.glob(path("common", "national_focus", "*.txt")):
        text = strip_comments(open(p, encoding="utf-8", errors="replace").read())
        for m in re.finditer(r"^\s*(title|desc)\s*=", text, re.M):
            err(f"{os.path.relpath(p, ROOT)}:{text[:m.start()].count(chr(10)) + 1}: "
                f"focuses have no '{m.group(1)}' key; localisation is <id> and <id>_desc")
            hits += 1
    for p in glob.glob(path("history", "countries", "*.txt")):
        text = strip_comments(open(p, encoding="utf-8", errors="replace").read())
        m = re.match(r"\s*([A-Z]{3})\s*=\s*\{", text)
        if m:
            err(f"{os.path.relpath(p, ROOT)}: country history is a bare body "
                f"- remove the '{m.group(1)} = {{ }}' wrapper")
            hits += 1
    return hits


def check_boms():
    """The engine's .txt parser chokes on a UTF-8 BOM; localisation needs one.

    This is not cosmetic: a BOM at the top of a ``common/ideas`` file made the
    engine reject the whole file in the 0.5.9 playtest log ("Unexpected token:
    \ufeffideas"), so every national spirit silently vanished.  The reverse is
    true of ``.yml``: Hearts of Iron IV reads localisation only when the file
    starts with a BOM.
    """
    game_files = []
    for pat in ("common/**/*.txt", "events/*.txt", "history/**/*.txt",
                "interface/*.gfx", "interface/*.gui", "gfx/**/*.gfx",
                "gfx/**/*.gui", "map/*.txt", "map/*.csv", "localisation/**/*.yml"):
        game_files += glob.glob(path(*pat.split("/")), recursive=True)
    for p in game_files:
        with open(p, "rb") as fh:
            bom = fh.read(3) == b"\xef\xbb\xbf"
        rel = os.path.relpath(p, ROOT)
        if p.endswith(".yml"):
            if not bom:
                err(f"{rel}: localisation file has no UTF-8 BOM, the engine "
                    f"will not read it")
        elif bom:
            err(f"{rel}: UTF-8 BOM at the start of a game file - the parser "
                f"rejects the first token (run tools/strip_bom.py)")


def check_replaces():
    """Every replace_path must point at a folder this mod actually ships.

    A replace_path with no folder behind it is how a total conversion silently
    loads the base game's 1936 content next to its own: the round-five log shows
    what that costs - six hundred lines from vanilla ideas, decisions, portraits,
    naval AI goals and MIOs, all keyed to tags the mod removes.
    """
    mod = path("descriptor.mod")
    if not os.path.exists(mod):
        return 0
    text = open(mod, encoding="utf-8-sig", errors="replace").read()
    paths = re.findall(r'replace_path="([^"]+)"', text)
    # A replace_path with no folder behind it is the "delete the vanilla folder"
    # form: the engine loads an empty folder, which is how history/provinces,
    # common/units/names and the other 1936 content we ship nothing for is
    # removed.  Only the folders we claim to populate are checked by name.
    populated = {
        "common/decisions": "kernow_decisions.txt",
        "common/decisions/categories": "kw_decision_categories.txt",
        "common/country_leader": "00_kernow_advisor_traits.txt",
        "common/characters": "ENG.txt",
        "gfx/loadingscreens": "kernow_load_0.dds",
    }
    for rel, must in populated.items():
        if rel not in paths:
            err(f'descriptor.mod does not replace "{rel}"')
        elif not os.path.exists(path(*rel.split("/"), must)):
            err(f'{rel} is replaced but {rel}/{must} is missing - the folder '
                f'would load with none of the mod\'s content')
    for rel in paths:
        full = path(*rel.split("/"))
        if not os.path.isdir(full):
            err(f'descriptor.mod replaces "{rel}" but the mod has no such folder: '
                f'a replacement needs a folder to replace the vanilla one with')
        elif not glob.glob(os.path.join(full, "*")):
            err(f"{rel}/ is empty: remove the folder or give it content")
    return len(paths)


def check_map_geometry():
    """The three map properties the engine logs about, checked statically.

    A playtest is the only way to see the engine's own map messages, so these
    mirror them exactly:

    * "Province N has TOO LARGE BOX" - any province whose bounding box is wider
      or taller than 256 px.  The 0.5.9 map tripped it on all sixteen sea zones,
      because one Voronoi cell covered the whole Atlantic; the sea is now cut
      into ~140 compact zones by ``tools/build_map.py``.
    * "Map invalid X crossing. Please fix pixels at coords: x,y" - a 2x2 pixel
      block whose provinces meet only at the corner.
    * a province that is not one contiguous blob (the engine tolerates it but
      the AI and the frontline code do not), and a sea province outside the
      naval strategic regions.
    """
    try:
        import numpy as np
        from PIL import Image
    except ImportError:
        warn("numpy/Pillow not installed - province geometry not checked")
        return 0
    fp = path("map", "provinces.bmp")
    if not os.path.exists(fp):
        err("map/provinces.bmp missing")
        return 0
    a = np.asarray(Image.open(fp).convert("RGB"))
    code = (a[..., 0].astype(np.int64) + a[..., 1].astype(np.int64) * 256
            + a[..., 2].astype(np.int64) * 65536)
    provs = {}
    for row in csv.reader(open(path("map", "definition.csv"), encoding="utf-8-sig"),
                          delimiter=";"):
        if len(row) < 5 or row[0] == "province" or not row[0].strip().isdigit():
            continue
        provs[int(row[0])] = row[4].strip()
    # colour -> province id.  The base game does not encode the id in the colour
    # (nor does the 0.6.1 map), so the grid has to be looked up, not computed.
    colour_of = {}
    for row in csv.reader(open(path("map", "definition.csv"), encoding="utf-8-sig"),
                          delimiter=";"):
        if len(row) < 5 or row[0] == "province" or not row[0].strip().isdigit():
            continue
        colour_of[int(row[1]) + int(row[2]) * 256 + int(row[3]) * 65536] = int(row[0])
    uniq, inv = np.unique(code.ravel(), return_inverse=True)
    lut = np.array([colour_of.get(int(u), -1) for u in uniq], dtype=np.int64)
    g = lut[inv].reshape(code.shape)
    stray = int((g < 0).sum())
    if stray:
        err(f"map/provinces.bmp has {stray} pixels whose colour is in no "
            f"definition.csv row")
    # province 0 is the filler for pixels no province owns; the base game gives
    # it no pixels at all, so it is exempt from every geometry rule below
    land = [p for p, t in provs.items() if t == "land" and p != 0]
    sea = [p for p, t in provs.items() if t == "sea" and p != 0]

    H, W = g.shape
    for pid in sorted(provs):
        if pid == 0:
            continue
        ys, xs = np.nonzero(g == pid)
        if len(ys) == 0:
            err(f"province {pid} is in definition.csv but not in provinces.bmp")
            continue
        if ys.max() - ys.min() + 1 > 256 or xs.max() - xs.min() + 1 > 256:
            err(f"province {pid} has a {xs.max() - xs.min() + 1}x"
                f"{ys.max() - ys.min() + 1} bounding box - the engine logs "
                f"'TOO LARGE BOX' above 256")
        if len(ys) < 8:
            err(f"province {pid} has {len(ys)} pixels; the engine wants at least 8")
        # contiguity (4-connected)
        seen = np.zeros_like(g, dtype=bool)
        stack = [(int(xs[0]), int(ys[0]))]
        seen[stack[0][1], stack[0][0]] = True
        n = 0
        while stack:
            x, y = stack.pop()
            n += 1
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= nx < W and 0 <= ny < H and g[ny, nx] == pid and not seen[ny, nx]:
                    seen[ny, nx] = True
                    stack.append((nx, ny))
        if n != len(ys):
            err(f"province {pid} is not contiguous ({n} of {len(ys)} pixels "
                f"connected to the first one)")

    A = g[:-1, :-1]
    B = g[:-1, 1:]
    C = g[1:, :-1]
    D = g[1:, 1:]
    all_diff = (A != B) & (A != C) & (A != D) & (B != C) & (B != D) & (C != D)
    chequer = (A == D) & (B == C) & (A != B)
    bad = np.argwhere(all_diff | chequer)
    for y, x in bad[:10]:
        err(f"ambiguous province corner at {x},{y} - the engine logs "
            f"'Map invalid X crossing' (run tools/build_map.py)")

    # sea provinces belong to exactly one naval strategic region.  Since 1.20 the
    # engine reads map/strategicregions/*.txt, one file per region; the old
    # single map/strategicregions.txt is ignored by it.
    cover = {}
    region_files = sorted(glob.glob(path("map", "strategicregions", "*.txt")))
    if not region_files:
        err("map/strategicregions/ is missing: the engine reads one file per "
            "region (a single strategicregions.txt is ignored)")
    for fp in region_files:
        regs = open(fp, encoding="utf-8-sig", errors="replace").read()
        for blob in re.findall(r"strategic_region\s*=\s*\{(.*?)\n\}", regs, re.S):
            if "naval_terrain" not in blob:
                continue
            inner = re.search(r"provinces\s*=\s*\{([^}]*)\}", blob)
            if not inner:
                continue
            for tok in inner.group(1).split():
                cover[int(tok)] = cover.get(int(tok), 0) + 1
    for pid in sea:
        if cover.get(pid, 0) != 1:
            err(f"sea province {pid} is in {cover.get(pid, 0)} naval strategic "
                f"regions, expected 1")
    for pid in land:
        if cover.get(pid):
            err(f"land province {pid} is inside a naval strategic region")
    return len(provs)


def check_map_plumbing():
    """The files around the map, which is where the 0.6.1 file exception came from.

    The engine holds every path in ``map/default.map`` as a fixed string: a key
    that the file leaves out is an *empty* path, and the loader's response is the
    dialog

        File exception!  Exception in: , line: 524.
        Description: Could not open file: .   Reason: not found

    (``virtualfilesystem.cpp``:524, the empty name between "file:" and the
    period).  The base game and Millennium Dawn both declare the same thirteen
    keys, so a default.map with nine of them is a build that cannot start.

    The other two tables are checked for the messages the exe emits per missing
    row: one ``supply_node`` per land province and one ``air_base`` per state in
    ``map/buildings.txt`` ("no supply node / no air base site defined for
    state"), and a positions entry per province.
    """
    fp = path("map", "default.map")
    if not os.path.exists(fp):
        err("map/default.map is missing")
    else:
        keys = {}
        for line in open(fp, encoding="utf-8-sig", errors="replace"):
            m = re.match(r'\s*([a-z_]+)\s*=\s*"([^"]*)"', line)
            if m:
                keys[m.group(1)] = m.group(2)
        for key in ("definitions", "provinces", "positions", "terrain", "rivers",
                    "heightmap", "tree_definition", "continent", "adjacency_rules",
                    "adjacencies", "ambient_object", "seasons"):
            if key not in keys:
                err(f"map/default.map has no {key} key - the engine opens an "
                    f"empty path and shows the 'Could not open file: .' dialog")
        if "tree = {" not in open(fp, encoding="utf-8-sig").read():
            warn("map/default.map has no tree = { ... } palette list")

    # bitmaps: official sizes are provinces.bmp and its companions at full size,
    # trees.bmp at 75/256 of them in each direction (the wiki and vanilla agree:
    # 5632x2048 provinces -> 1650x600 trees, ours 2048x2048 -> 600x600)
    sizes = {}
    for name in ("provinces.bmp", "heightmap.bmp", "rivers.bmp", "terrain.bmp",
                 "trees.bmp", "world_normal.bmp"):
        f = path("map", name)
        if not os.path.exists(f):
            err(f"map/{name} is missing")
            continue
        raw = open(f, "rb").read(30)
        w, h = struct.unpack("<ii", raw[18:26])
        sizes[name] = (w, abs(h))
    pw, ph = sizes.get("provinces.bmp", (0, 0))
    for name, (w, h) in sizes.items():
        if name == "trees.bmp":
            want = (pw * 75 // 256, ph * 75 // 256)
            if (w, h) != want:
                err(f"map/trees.bmp is {w}x{h}, the engine scales it at 75/256 "
                    f"of provinces.bmp, so it must be {want[0]}x{want[1]}")
        elif (w, h) != (pw, ph):
            err(f"map/{name} is {w}x{h}; it must match provinces.bmp ({pw}x{ph})")

    definition = load_definition()
    land = [p for p, v in definition.items() if v["type"] == "land" and p != 0]
    n_states = len(parse_states())

    bf = path("map", "buildings.txt")
    if not os.path.exists(bf):
        err("map/buildings.txt is missing (the engine crashes on an empty one)")
    else:
        rows = [l.split(";") for l in open(bf, encoding="utf-8-sig",
                                           errors="replace").read().splitlines()
                if l.strip() and l[0].isdigit()]
        supply = sum(1 for r in rows if len(r) > 1 and r[1] == "supply_node")
        air = sum(1 for r in rows if len(r) > 1 and r[1] == "air_base")
        if not rows:
            err("map/buildings.txt is empty - the engine crashes on that")
        if supply < len(land):
            err(f"map/buildings.txt has {supply} supply_node rows for {len(land)} "
                f"land provinces - the exe logs 'no supply node' for each gap")
        if air < n_states:
            err(f"map/buildings.txt has {air} air_base rows for {n_states} states "
                f"- the exe logs 'no air base site defined for state'")

    pf = path("map", "positions.txt")
    if os.path.exists(pf):
        have = {int(m) for m in re.findall(r"^(\d+)=",
                                           open(pf, encoding="utf-8-sig").read(), re.M)}
        missing = [p for p in definition if p != 0 and p not in have]
        if missing:
            err(f"map/positions.txt has no entry for {len(missing)} provinces "
                f"({missing[:5]})")
    return len(definition)


def check_backgrounds():
    """Loading screens, main-menu art and the picker database must agree.

    The frontend rotates every .dds in gfx/loadingscreens, so the folder is in
    replace_path and holds only Kernow art; the picker lists a background per
    file and reads its tile from GFX_<name>_small.  Missing any of the three
    (art, entry, sprite) makes the game fall back to vanilla art.
    """
    screen_dir = path("gfx", "loadingscreens")
    if not os.path.isdir(screen_dir):
        err("gfx/loadingscreens is missing")
        return 0
    db = path("common", "frontend", "backgrounds", "base_backgrounds.txt")
    gfx = path("interface", "small_background.gfx")
    db_text = open(db, encoding="utf-8").read() if os.path.exists(db) else ""
    gfx_text = open(gfx, encoding="utf-8").read() if os.path.exists(gfx) else ""
    if not db_text:
        err("common/frontend/backgrounds/base_backgrounds.txt missing")
    if not gfx_text:
        err("interface/small_background.gfx missing")

    names = sorted(n[:-4] for n in os.listdir(screen_dir) if n.endswith(".dds")
                   and not n.endswith("_small.dds"))
    for f in os.listdir(screen_dir):
        if not f.endswith(".dds"):
            err(f"gfx/loadingscreens/{f} is not a DDS (only images belong here)")

    for name in names:
        for suffix, size in (("", (1920, 1440)), ("_small", (192, 144))):
            fp = os.path.join(screen_dir, name + suffix + ".dds")
            if not os.path.exists(fp):
                err(f"gfx/loadingscreens/{name}{suffix}.dds missing")
                continue
            w, h, fourcc = read_dds_header(fp)
            if (w, h) != size:
                err(f"{name}{suffix}.dds is {w}x{h}, expected {size[0]}x{size[1]}")
            if fourcc != "DXT1":
                err(f"{name}{suffix}.dds is {fourcc}, expected DXT1")
        if f"{name} = " not in db_text:
            err(f"{name} is not declared in base_backgrounds.txt")
        if f"GFX_{name}_small" not in gfx_text:
            err(f"{name} has no GFX_{name}_small picker tile")

    for f in ("main_menu.dds", "main_menu_small.dds"):
        fp = path("gfx", "main_menu", f)
        if not os.path.exists(fp):
            err(f"gfx/main_menu/{f} missing")
            continue
        w, h, fourcc = read_dds_header(fp)
        want = (1920, 1440) if "_small" not in f else (192, 144)
        if (w, h) != want or fourcc != "DXT1":
            err(f"gfx/main_menu/{f} is {w}x{h} {fourcc}, "
                f"expected {want[0]}x{want[1]} DXT1")

    mod = open(path("descriptor.mod"), encoding="utf-8-sig",
               errors="replace").read()
    if 'replace_path="gfx/loadingscreens"' not in mod:
        err('descriptor.mod does not replace gfx/loadingscreens - the vanilla '
            'screens would keep rotating')
    return len(names)


def main():
    verbose = "--verbose" in sys.argv

    # 1. brace balance everywhere
    for pat in ("common/**/*.txt", "events/*.txt", "history/**/*.txt", "map/*.txt"):
        for p in glob.glob(path(*pat.split("/")), recursive=True):
            check_braces(p)

    # 1b. formats the engine rejects rather than skips
    check_engine_format()

    # 1b2. byte-order marks: fatal in .txt, required in .yml
    check_boms()

    # 1c. frontend art: loading screens, main menu, picker database
    screens = check_backgrounds()

    # 1d. names the engine rejects (regressions of the 0.5.9 fixes)
    check_retired_names()

    # 1e. province boxes, corners, contiguity, naval coverage
    check_map_geometry()

    # 1f. every replaced folder exists in the mod
    check_replaces()

    # 1g. default.map's keys, the map bitmaps' sizes, buildings.txt, positions
    check_map_plumbing()

    definition = load_definition()
    land = {pid for pid, v in definition.items() if v["type"] == "land"}
    sea = {pid for pid, v in definition.items() if v["type"] == "sea"}
    if not definition:
        err("definition.csv is empty")
        return report(verbose)

    # 2. colours must be unique (the engine maps province pixels by colour; the
    #    base game does not encode the id in the colour, and the 0.6.1 map -
    #    generated outside this repo - uses arbitrary ones)
    colour_of = {}
    for pid, v in definition.items():
        other = colour_of.get(v["rgb"])
        if other is not None:
            err(f"definition.csv: provinces {other} and {pid} share the colour {v['rgb']}")
        colour_of[v["rgb"]] = pid
    if 0 in definition and definition[0]["type"] != "sea":
        err("definition.csv: province 0 must be sea (it is the filler for pixels "
            "no province owns; as land it is a land province with no state)")

    # 3. states
    states = parse_states()
    seen_states = set()
    prov_owner = {}
    for st in states:
        if st["id"] is None:
            err(f"{st['file']}: state without id")
            continue
        if st["id"] in seen_states:
            err(f"duplicate state id {st['id']}")
        seen_states.add(st["id"])
        if not st["name"]:
            err(f"state {st['id']} has no name key")
        if not st["provinces"]:
            err(f"state {st['id']} ({st['name']}) has no provinces")
        if not st["owners"]:
            err(f"state {st['id']} ({st['name']}) has no owner")
        for pr in st["provinces"]:
            if pr not in definition:
                err(f"state {st['id']} references province {pr} not in definition.csv")
            elif pr in sea:
                err(f"state {st['id']} contains sea province {pr}")
            if pr in prov_owner:
                err(f"province {pr} in two states: {prov_owner[pr]} and {st['id']}")
            prov_owner[pr] = st["id"]
        if st["manpower"] < 100:
            err(f"state {st['id']} has implausible manpower {st['manpower']}")
        for site in st["vp_sites"]:
            where = f"state {st['id']} ({st['name']})"
            chain = [p for p in site["parents"] if p]
            if chain[-1:] != ["history"]:
                err(f"{where}: victory_points must sit directly in history = {{ }}, "
                    f"not in {' > '.join(chain) or 'the state root'} "
                    f"(nested blocks parse as 'set victory points takes 2 parameters')")
            if site["tokens"] % 2:
                err(f"{where}: victory_points has an odd number of values")
            seen_vp = set()
            for prov, value in site["pairs"]:
                if prov is None:
                    err(f"{where}: victory_points has a non-numeric entry")
                    continue
                if prov not in st["provinces"]:
                    err(f"{where}: victory point province {prov} is not in the state")
                if prov in seen_vp:
                    err(f"{where}: duplicate victory point province {prov}")
                seen_vp.add(prov)
                if not 1 <= value <= 10:
                    warn(f"{where}: victory point province {prov} has value {value} "
                         f"(vanilla uses 1-10)")

    for pr in sorted(land):
        if pr == 0:
            continue  # province 0 is the filler for unowned pixels
        if pr not in prov_owner:
            err(f"land province {pr} belongs to no state")

    # 4. strategic regions.  Since 1.20 the engine reads one file per region from
    #    map/strategicregions/, so the old single strategicregions.txt is gone.
    #    Supply areas are legacy too (the exe has no path string for them): supply
    #    in 1.20 comes from the supply_node rows in map/buildings.txt, which
    #    check_map_plumbing() counts.
    region_files = sorted(glob.glob(path("map", "strategicregions", "*.txt")))
    if not region_files:
        err("map/strategicregions/ is empty or missing")
    regions = []
    reg_provs = set()
    region_of = {}
    for fp in region_files:
        reg_text = strip_comments(open(fp, encoding="utf-8-sig",
                                       errors="replace").read())
        regions += [int(x) for x in re.findall(r"\bid\s*=\s*(\d+)", reg_text)]
        for block in reg_text.split("strategic_region")[1:]:
            m = re.search(r"provinces\s*=\s*\{([^}]*)\}", block)
            if not m:
                err(f"{os.path.basename(fp)}: strategic region without provinces")
                continue
            rid = re.search(r"\bid\s*=\s*(\d+)", block)
            rid = int(rid.group(1)) if rid else -1
            for tok in m.group(1).split():
                pr = int(tok)
                if pr in reg_provs:
                    err(f"province {pr} in more than one strategic region")
                reg_provs.add(pr)
                region_of[pr] = rid
    if len(regions) != len(set(regions)):
        err("map/strategicregions/: duplicate region ids")
    covered = (land | sea) - {0}
    missing = covered - reg_provs
    if missing:
        err(f"{len(missing)} provinces in no strategic region, e.g. {sorted(missing)[:10]}")
    extra = reg_provs - covered
    if extra:
        err(f"strategic regions reference unknown provinces {sorted(extra)[:10]}")

    # Every state has to sit inside ONE strategic region.  The engine reports
    # "MAP_ERROR: State <name> has provinces belonging to different strategic
    # areas" for each one that does not, and a build with 121 of those aborts map
    # initialisation - which is the 0.6.2 crash: the vanilla regions were still
    # loading alongside ours, because map/strategicregions was not replaced.
    split = []
    for st in states:
        rids = {region_of.get(pr) for pr in st["provinces"] if pr in region_of}
        rids.discard(None)
        if len(rids) > 1:
            split.append((st["id"], st["name"], sorted(rids)))
    if split:
        err(f"{len(split)} states straddle more than one strategic region, e.g. "
            + ", ".join(f"{s[1]} ({s[0]}: regions {s[2]})" for s in split[:3])
            + " - the engine logs a MAP_ERROR for each")

    # 5. localisation
    loc_keys = {}
    for p in glob.glob(path("localisation", "english", "*.yml")):
        for line in open(p, encoding="utf-8-sig", errors="replace"):
            m = re.match(r"^\s*([A-Za-z0-9_.\-]+):\d*\s*\"", line)
            if m:
                k = m.group(1)
                if k in loc_keys and not os.path.basename(p).startswith("kernow_overrides_"):
                    err(f"duplicate localisation key {k} in {loc_keys[k]} and {os.path.basename(p)}")
                elif k in loc_keys:
                    pass
                loc_keys[k] = os.path.basename(p)
    for st in states:
        if st["name"] and st["name"] not in loc_keys:
            err(f"missing localisation for {st['name']}")
    for pr in sorted(land):
        if f"PROV{pr}" not in loc_keys:
            warn(f"missing province localisation PROV{pr}")

    # 6. map files present.  map/terrain.txt is deliberately absent: it is the
    #    legacy colour->category table, the base game's copy classifies the
    #    graphical terrains, and neither Millennium Dawn nor the 0.6.1 map ships
    #    one (provincial terrain comes from definition.csv's terrain column).
    for f in ("provinces.bmp", "heightmap.bmp", "terrain.bmp", "rivers.bmp",
              "trees.bmp", "world_normal.bmp", "default.map", "positions.txt",
              "continent.txt", "adjacencies.csv", "buildings.txt"):
        if not os.path.exists(path("map", f)):
            err(f"missing map/{f}")
    if os.path.exists(path("descriptor.mod")):
        check_braces(path("descriptor.mod"))
    else:
        err("missing descriptor.mod")

    # 7. manpower sanity
    total = sum(st["manpower"] for st in states)
    if total > 2_500_000:
        warn(f"total state manpower {total:,} looks high for 1642")
    if total < 400_000:
        warn(f"total state manpower {total:,} looks low for 1642")

    # 7b. cross-file references -------------------------------------------
    tags = set()
    for p in glob.glob(path("common", "country_tags", "*.txt")):
        for m in re.finditer(r"^\s*([A-Z]{3})\s*=", strip_comments(open(p).read()), re.M):
            tags.add(m.group(1))
    for st in states:
        for o in st["owners"]:
            if o not in tags:
                err(f"state {st['id']} owner {o} is not a defined country tag")

    # characters
    chars = {}
    for p in glob.glob(path("common", "characters", "*.txt")):
        tag_of_file = os.path.basename(p)[:3]
        text = strip_comments(open(p).read())
        for m in re.finditer(r"^\t([A-Za-z0-9_]+) = \{", text, re.M):
            chars[m.group(1)] = tag_of_file
        for m in re.finditer(r"ideology = ([a-z_]+)", text):
            ideol = m.group(1)
            if ideol not in open(path("common", "ideologies",
                                      "00_kernow_ideologies.txt")).read():
                err(f"{os.path.basename(p)}: unknown ideology {ideol}")
    sprite_files = " ".join(open(p).read() for p in
                            glob.glob(path("interface", "*.gfx")))
    portrait_tex = dict(re.findall(
        r'name = "GFX_portrait_(\w+)"\s*\n\s*texturefile = "([^"]+)"', sprite_files))
    for cid in chars:
        if f"GFX_portrait_{cid}" not in sprite_files:
            err(f"character {cid} has no portrait sprite")
            continue
        tex = portrait_tex.get(cid)
        if not tex:
            err(f"character {cid}: portrait sprite has no texturefile")
            continue
        fp = os.path.join(ROOT, tex.replace("\\", "/"))
        if not os.path.exists(fp):
            err(f"character {cid}: missing portrait texture {tex}")
            continue
        w, h, desc = read_tga_header(fp)
        if (w, h) != (156, 210):
            err(f"character {cid}: portrait is {w}x{h}, expected 156x210")
        elif not desc & 0x20:
            err(f"character {cid}: portrait {os.path.basename(fp)} is stored "
                f"bottom-up (TGA origin bit clear) and will render upside down")

    for p in glob.glob(path("history", "countries", "*.txt")):
        text = strip_comments(open(p).read())
        # Country history files are a bare body; the tag is the file name,
        # not a TAG = { } wrapper (that wrapper makes every top-level effect
        # parse as invalid in game).
        tag = os.path.basename(p)[:3]
        for m in re.finditer(r"recruit_character = ([A-Za-z0-9_]+)", text):
            cid = m.group(1)
            if cid not in chars:
                err(f"{tag}: recruit_character {cid} is not defined")
            elif chars[cid] != tag:
                err(f"{tag}: recruit_character {cid} is defined under {chars[cid]}")
        for m in re.finditer(r'oob = "([^"]+)"', text):
            oob = m.group(1)
            fp = path("history", "units", f"{tag}_1642.txt")
            if not os.path.exists(fp) or oob not in open(fp).read():
                err(f"{tag}: oob {oob} not found in history/units")
        for m in re.finditer(r"capital = (\d+)", text):
            cap = int(m.group(1))
            owner = [st for st in states if cap in st["provinces"]]
            if not owner:
                err(f"{tag}: capital province {cap} is in no state")
            elif tag not in owner[0]["owners"]:
                err(f"{tag}: capital province {cap} is not owned by {tag}")

    # orders of battle: locations must be in territory the tag holds at 1642
    state_of_prov = {pr: st for st in states for pr in st["provinces"]}
    start_owners = {}
    for st in states:
        raw = st["raw"]
        m = re.search(r"1642\.8\.22\s*=\s*\{([^}]*owner = [A-Z]{3})", raw)
        start_owners[st["id"]] = re.findall(r"owner = ([A-Z]{3})", raw)[-1] if st["owners"] else None
    for p in glob.glob(path("history", "units", "*.txt")):
        tag = os.path.basename(p)[:3]
        text = strip_comments(open(p).read())
        divs = re.findall(r'division = \{\s*name = "([^"]+)"\s*location = (\d+)', text)
        for name, loc in divs:
            st = state_of_prov.get(int(loc))
            if st is None:
                err(f"{tag} OOB: {name} location {loc} is in no state")
                continue
            owner = st["owners"][-1] if st["owners"] else None
            if owner != tag:
                err(f"{tag} OOB: {name} musters in {st['name']} which belongs to {owner}")
        if len(divs) < 4:
            warn(f"{tag} starts with only {len(divs)} divisions")

    # events
    for p in glob.glob(path("events", "*.txt")):
        text = strip_comments(open(p).read())
        for m in re.finditer(r"id = ([a-z_]+)\.(\d+)", text):
            eid = f"{m.group(1)}.{m.group(2)}"
            for suffix in ("t", "d"):
                if f"{eid}.{suffix}" not in loc_keys:
                    err(f"event {eid} missing localisation key {eid}.{suffix}")
        for m in re.finditer(r"name = ([a-z_]+\.[0-9]+\.[a-z_]+)", text):
            if m.group(1) not in loc_keys:
                err(f"event option localisation missing: {m.group(1)}")
        for m in re.finditer(r"target = ([A-Z]{3})", text):
            if m.group(1) not in tags:
                err(f"{os.path.basename(p)}: unknown target tag {m.group(1)}")

    # flags
    for t in sorted(tags):
        if not os.path.exists(path("gfx", "flags", f"{t}.tga")):
            err(f"missing flag gfx/flags/{t}.tga")
    # every TGA must declare a top-left origin: the engine ignores the flag and
    # reads top-down, so a bottom-up file shows up flipped in game
    for fp in sorted(glob.glob(path("gfx", "flags", "*.tga")) +
                     glob.glob(path("gfx", "leaders", "**", "*.tga"), recursive=True)):
        w, h, desc = read_tga_header(fp)
        if not desc & 0x20:
            err(f"{os.path.relpath(fp, ROOT)}: TGA stored bottom-up; "
                f"the engine will draw it upside down")

    # bookmarks
    bm = strip_comments(open(path("common", "bookmarks", "00_kernow_bookmarks.txt")).read())
    for m in re.finditer(r"name = \"([^\"]+)\"", bm):
        if m.group(1) not in loc_keys:
            err(f"bookmark localisation missing: {m.group(1)}")
    for m in re.finditer(r'default_country = "([A-Z]{3})"', bm):
        if m.group(1) not in tags:
            err(f"bookmark default_country {m.group(1)} is not a tag")

    # 7b. technology tree
    techs = check_technologies(loc_keys)

    doctrines = check_doctrines(loc_keys)

    advisors, traits = check_advisors(loc_keys)

    ltraits, lused = check_leader_traits(loc_keys)

    cosmetics, cos_used = check_cosmetic(loc_keys)

    units, equipment = check_units_and_equipment(loc_keys)

    ai_groups, ai_templates = check_ai_templates(tags)

    decisions = check_decisions(loc_keys)

    news = check_news_events(loc_keys)

    # 7d. fleets must be based in a port the tag actually holds
    for p in glob.glob(path("history", "units", "*.txt")):
        tag = os.path.basename(p)[:3]
        text = strip_comments(open(p, encoding="utf-8-sig").read())
        for m in re.finditer(r"naval_base = (\d+)", text):
            st = state_of_prov.get(int(m.group(1)))
            if st is None:
                err(f"{tag} fleet: naval base {m.group(1)} is in no state")
            elif st["owners"] and st["owners"][-1] != tag:
                err(f"{tag} fleet: naval base {m.group(1)} is in {st['name']} which belongs to {st['owners'][-1]}")
        for m in re.finditer(r"definition = ([a-z_0-9]+)", text):
            if not m.group(1).startswith("ship_hull"):
                err(f"{tag} fleet: unexpected ship definition {m.group(1)}")

    # 7e. political definitions
    ideols = set(re.findall(r"^\t([a-z_0-9]+) = \{", open(path("common", "ideologies",
                                                             "00_kernow_ideologies.txt")).read(), re.M))
    for p in glob.glob(path("history", "countries", "*.txt")):
        text = strip_comments(open(p, encoding="utf-8-sig").read())
        tag = os.path.basename(p)[:3]
        m = re.search(r"ruling_party = ([a-z_0-9]+)", text)
        if not m:
            err(f"{tag}: no ruling party")
        elif m.group(1) not in ideols:
            err(f"{tag}: ruling party {m.group(1)} is not a defined ideology")
        m = re.search(r"set_popularities\s*=\s*\{([^}]*)\}", text)
        if m:
            for ideol in re.findall(r"([a-z_0-9]+)\s*=", m.group(1)):
                if ideol not in ideols:
                    err(f"{tag}: popularity for undefined ideology {ideol}")
        if not os.path.exists(path("common", "countries", f"{tag}.txt")):
            err(f"{tag}: no common/countries definition")

    # 8. summary json consistency
    jp = path("tools", "build", "state_summary.json")
    if os.path.exists(jp):
        summary = json.load(open(jp))
        if len(summary["states"]) != len(states):
            err(f"state_summary.json has {len(summary['states'])} states, files have {len(states)}")

    print(f"provinces: {len(definition)} ({len(land)} land, {len(sea)} sea)")
    print(f"states:    {len(states)}")
    print(f"manpower:  {total:,} across all states")
    print(f"technologies: {len(techs)}")
    print(f"sub-units: {len(units)}   equipment: {len(equipment)}   decisions: {decisions}   news events: {news}")
    print(f"advisors: {advisors} in {traits} period traits")
    print(f"commander traits: {ltraits} defined, {lused} in use")
    print(f"cosmetic tags: {cosmetics} defined, {cos_used} set by focus")
    print(f"ai templates: {ai_groups} groups, {ai_templates} division templates")
    print(f"loading screens: {screens} at 1920x1440 + main menu + picker tiles")
    print(f"doctrines: {doctrines['grand']} grand, {doctrines['tracks']} tracks, "
          f"{doctrines['subdoctrines']} subdoctrines, {doctrines['rewards']} rewards")
    return report(verbose)


def report(verbose):
    print()
    if WARNS:
        print(f"{len(WARNS)} warning(s)")
        for w in WARNS[:200 if verbose else 12]:
            print("  WARN ", w)
        if not verbose and len(WARNS) > 12:
            print(f"  ... {len(WARNS) - 12} more (--verbose)")
    if ERRORS:
        print(f"{len(ERRORS)} error(s)")
        for e in ERRORS[:400 if verbose else 40]:
            print("  ERROR", e)
        return 1
    print("OK - no errors")
    return 0


if __name__ == "__main__":
    sys.exit(main())
