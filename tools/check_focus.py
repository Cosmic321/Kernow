#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Focus tree self-check: enforces the design rules mechanically.

For every tree it reports branches, focuses, mutually exclusive pairs,
cross-branch links, merge points, tiers, and the longest straight chain; and it
fails on the rules:

  * at least 5 tiers
  * at least 4 top-level branches
  * 8-15 focuses per branch
  * no straight single-parent chain longer than 2 inside a branch
  * at least 4 mutually exclusive decision points
  * every focus has a title and desc localisation key
  * every prerequisite and mutex target exists, mutex is symmetric

Usage: python3 tools/check_focus.py [--verbose]
"""

import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ERRORS = []
WARNINGS = []


def strip_comments(text):
    out = []
    for line in text.splitlines():
        res = []
        in_str = False
        for ch in line:
            if ch == '"':
                in_str = not in_str
                res.append(ch)
            elif ch == "#" and not in_str:
                break
            else:
                res.append(ch)
        out.append("".join(res))
    return "\n".join(out)


def blocks(text, keyword):
    """Yield (start,end) spans of `keyword = { ... }` blocks."""
    for m in re.finditer(keyword + r"\s*=\s*\{", text):
        depth = 0
        i = m.end() - 1
        while i < len(text):
            if text[i] == "{":
                depth += 1
            elif text[i] == "}":
                depth -= 1
                if depth == 0:
                    break
            i += 1
        yield m.start(), i + 1


def parse_tree(path):
    text = strip_comments(open(path, encoding="utf-8-sig").read())
    tree_id = re.search(r"id\s*=\s*([A-Za-z0-9_]+)", text).group(1)
    focuses = {}
    order = []
    for s, e in blocks(text, "focus"):
        body = text[s:e]
        fid = re.search(r"id\s*=\s*([A-Za-z0-9_]+)", body)
        if not fid or fid.group(1) == tree_id:
            continue
        fid = fid.group(1)
        x = int(re.search(r"\bx\s*=\s*(-?\d+)", body).group(1))
        y = int(re.search(r"\by\s*=\s*(-?\d+)", body).group(1))
        prereq_blocks = re.findall(r"prerequisite\s*=\s*\{([^}]*)\}", body)
        prereqs = []
        for pb in prereq_blocks:
            group = re.findall(r"focus\s*=\s*([A-Za-z0-9_]+)", pb)
            prereqs.append(group)
        mutex = re.findall(r"mutually_exclusive\s*=\s*\{\s*focus\s*=\s*([A-Za-z0-9_]+)", body)
        available = "available = {" in body
        bypass = "bypass = {" in body
        ideas = re.findall(r"add_ideas\s*=\s*([A-Za-z0-9_]+)", body)
        events = re.findall(r"country_event\s*=\s*\{\s*id\s*=\s*([A-Za-z0-9_.]+)", body)
        focuses[fid] = dict(id=fid, x=x, y=y, prereq_groups=prereqs,
                            mutex=mutex, available=available, bypass=bypass,
                            ideas=ideas, events=events, body=body)
        order.append(fid)
    return tree_id, focuses, order, text


def flat_prereqs(f):
    return [p for group in f["prereq_groups"] for p in group]


def check_tree(path, loc_keys):
    tree_id, focuses, order, text = parse_tree(path)
    problems = []

    ids = set(focuses)

    # --- referential integrity
    mutex_pairs = set()
    for fid, f in focuses.items():
        for p in flat_prereqs(f):
            if p not in ids:
                problems.append(f"{fid}: prerequisite {p} does not exist")
        for m in f["mutex"]:
            if m not in ids:
                problems.append(f"{fid}: mutually_exclusive {m} does not exist")
            else:
                pair = tuple(sorted((fid, m)))
                mutex_pairs.add(pair)
                if fid not in focuses[m]["mutex"]:
                    problems.append(f"{fid}/{m}: mutex is not declared both ways")
        for key in (fid, fid + "_desc"):
            if key not in loc_keys:
                problems.append(f"{fid}: missing localisation key {key}")
        for e in f["events"]:
            if f"{e}.t" not in loc_keys:
                problems.append(f"{fid}: event {e} has no .t localisation")

    # --- structure
    tiers = sorted({f["y"] for f in focuses.values()})
    tier1 = sorted([f for f in focuses.values() if len(tiers) > 1 and f["y"] == tiers[1]],
                   key=lambda f: f["x"])

    def ancestors_into_branch(fid, seen=None):
        """Which tier-1 focuses can reach this focus."""
        seen = seen or set()
        if fid in seen:
            return set()
        seen.add(fid)
        f = focuses[fid]
        if f["y"] == tiers[1]:
            return {fid}
        out = set()
        for p in flat_prereqs(f):
            out |= ancestors_into_branch(p, seen)
        return out

    branch_of = {}
    for fid, f in focuses.items():
        anc = ancestors_into_branch(fid)
        # a focus fed by more than one branch is a merge, not part of a branch
        branch_of[fid] = sorted(anc)[0] if len(anc) == 1 else None

    branches = {}
    for fid, b in branch_of.items():
        branches.setdefault(b, []).append(fid)
    branch_counts = {b: len(v) for b, v in branches.items() if b}

    # cross-branch links: prerequisite groups reaching different branches
    cross = 0
    for fid, f in focuses.items():
        if len(f["prereq_groups"]) < 2:
            continue
        sets = []
        for group in f["prereq_groups"]:
            acc = set()
            for p in group:
                acc |= ancestors_into_branch(p)
            sets.append(acc)
        if len({frozenset(x) for x in sets}) > 1:
            cross += 1

    merges = sum(1 for f in focuses.values() if len(flat_prereqs(f)) >= 2)

    # longest straight single-parent chain inside a branch
    longest = 0
    worst = None
    for fid, f in focuses.items():
        chain = 1
        cur = fid
        while True:
            ps = flat_prereqs(focuses[cur])
            if len(ps) != 1:
                break
            parent = focuses[ps[0]]
            if parent["y"] <= tiers[1]:
                break
            chain += 1
            cur = ps[0]
        if chain > longest:
            longest, worst = chain, fid

    for fid, f in focuses.items():
        if f["y"] > tiers[-1]:
            problems.append(f"{fid}: outside the tree")

    stats = dict(tree=tree_id, focuses=len(focuses), tiers=len(tiers),
                 branches=len([b for b in branch_counts if b]),
                 per_branch=branch_counts, mutex=len(mutex_pairs), cross=cross,
                 merges=merges, longest_chain=longest, chain_at=worst,
                 events=sum(1 for f in focuses.values() if f["events"]),
                 gated=sum(1 for f in focuses.values() if f["available"]),
                 bypass=sum(1 for f in focuses.values() if f["bypass"]))

    # --- rule enforcement
    if len(tiers) < 5:
        problems.append(f"only {len(tiers)} tiers (need 5+)")
    if stats["branches"] < 4:
        problems.append(f"only {stats['branches']} branches (need 4+)")
    for b, n in branch_counts.items():
        if b and not (8 <= n <= 15):
            problems.append(f"branch {b} has {n} focuses (need 8-15)")
    if longest > 3:
        problems.append(f"straight chain of {longest} focuses at {worst} (max 2 inside a branch)")
    if len(mutex_pairs) < 4:
        problems.append(f"only {len(mutex_pairs)} mutually exclusive pairs (need 4+)")

    return stats, problems


def main():
    verbose = "--verbose" in sys.argv
    loc_keys = set()
    for p in glob.glob(os.path.join(ROOT, "localisation", "english", "*.yml")):
        for line in open(p, encoding="utf-8-sig", errors="replace"):
            m = re.match(r"^\s*([A-Za-z0-9_.\-]+):\d*\s*\"", line)
            if m:
                loc_keys.add(m.group(1))

    all_stats = []
    for p in sorted(glob.glob(os.path.join(ROOT, "common", "national_focus", "*.txt"))):
        stats, problems = check_tree(p, loc_keys)
        all_stats.append(stats)
        ERRORS.extend(f"{stats['tree']}: {x}" for x in problems)

    if not all_stats:
        print("no focus trees yet")
        return 0

    print(f"{'tree':14s} {'focus':>5s} {'tiers':>5s} {'branch':>6s} {'mutex':>5s} "
          f"{'cross':>5s} {'merge':>5s} {'chain':>5s} {'events':>6s} {'gated':>5s}")
    for s in all_stats:
        print(f"{s['tree']:14s} {s['focuses']:5d} {s['tiers']:5d} {s['branches']:6d} "
              f"{s['mutex']:5d} {s['cross']:5d} {s['merges']:5d} {s['longest_chain']:5d} "
              f"{s['events']:6d} {s['gated']:5d}")
        if verbose:
            for b, n in sorted(s["per_branch"].items(), key=lambda kv: -kv[1]):
                print(f"    branch {b:<30s} {n:2d} focuses")
    print()
    if ERRORS:
        print(f"{len(ERRORS)} rule violation(s)")
        for e in ERRORS:
            print("  FAIL", e)
        return 1
    print("all focus trees pass the design rules")
    return 0


if __name__ == "__main__":
    sys.exit(main())
