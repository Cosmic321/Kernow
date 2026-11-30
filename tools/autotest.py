#!/usr/bin/env python3
"""Unattended launch / read-log / fix / relaunch loop for Kernow.

The bottleneck stopped being reasoning and became the round trip: launch the
game, read the log, patch, launch again.  This script does that loop on the PC
where the game is installed, and it applies every fix that is *mechanically*
decidable - the ones the recent rounds were made of:

  * a file that a DLC mounts inside a folder the mod already replaces
    (`replace_path` hides the base game's copy but not a DLC's)  -> same-name
    stub, the job `tools/stub_from_log.py` already does;
  * a build error in the mod's own script                        -> recorded and
    left alone: those need judgement, and a guess costs a 90-second relaunch.

Everything else - an access violation with no error line, a broken map
invariant, a missing localisation key - is *reported*, not guessed at:

    runs/NNN/summary.md   what the run produced, and what the loop could not fix
    runs/NNN/error.log    the log, kept per run so the next run can be diffed
    runs/NNN/meta.yml     the crash metadata (-crash_data_log), with LastRead

Usage (Windows, from the repository root, game closed):

    python tools/autotest.py

It finds the game through Steam's library folders and the Paradox user
directory through Documents; override anything with the flags below.
`python tools/autotest.py --help` lists them.

The loop stops when
  * the game is still alive after --success-after seconds (it reached the menu),
  * the mod's own validators fail (a fix would be built on a broken base),
  * two runs in a row produce the same errors (nothing mechanical is left),
  * or --max-runs is reached.

Every automatic change is a git commit, so `git log` is the ledger and
`git reset --hard autotest/before` (printed at start) undoes the whole session.
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")
sys.path.insert(0, TOOLS)

import stub_from_log as stubs  # noqa: E402  (needs TOOLS on sys.path)

GAME_CANDIDATES = [
    r"C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV\hoi4.exe",
    r"C:\Program Files\Steam\steamapps\common\Hearts of Iron IV\hoi4.exe",
    r"C:\Games\Steam\steamapps\common\Hearts of Iron IV\hoi4.exe",
    r"D:\Steam\steamapps\common\Hearts of Iron IV\hoi4.exe",
    r"D:\SteamLibrary\steamapps\common\Hearts of Iron IV\hoi4.exe",
    r"E:\SteamLibrary\steamapps\common\Hearts of Iron IV\hoi4.exe",
]

# error.log lines worth classifying.  Each entry is (kind, regex); the first
# group is always the item, the second (when present) the file it was found in.
PATTERNS = [
    ("unknown_trigger", r"Unknown trigger-type:\s*([^,\"]+),.*?in file:\s*\"([^\"]+)\""),
    ("unknown_effect", r"Unknown effect-type:\s*([^,\"]+),.*?in file:\s*\"([^\"]+)\""),
    ("invalid_trigger", r"Invalid trigger '([^']+)' in ([^ ]+) line"),
    ("invalid_effect", r"Invalid effect '([^']+)' in ([^ ]+) line"),
    ("missing_item", r"Unable to find item with id:\s*([^:,\"]+).*?in file:\s*\"([^\"]+)\""),
    ("generic", r"Error:\s*\"([^\"]{0,90})\".*?in file:\s*\"([^\"]+)\""),
]


def log(text):
    print(text, flush=True)


# --------------------------------------------------------------------------- #
# locating things
# --------------------------------------------------------------------------- #
def steam_libraries():
    roots = [
        os.path.join(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"),
                     "Steam", "steamapps", "libraryfolders.vdf"),
        os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"),
                     "Steam", "steamapps", "libraryfolders.vdf"),
    ]
    out = []
    for vdf in roots:
        if not os.path.exists(vdf):
            continue
        text = open(vdf, encoding="utf-8-sig", errors="replace").read()
        for m in re.finditer(r'"path"\s+"([^"]+)"', text):
            p = m.group(1).replace("\\\\", "\\")
            exe = os.path.join(p, "steamapps", "common", "Hearts of Iron IV", "hoi4.exe")
            if os.path.exists(exe):
                out.append(exe)
    return out


def find_game(explicit):
    if explicit:
        return explicit
    env = os.environ.get("HOI4_EXE")
    if env:
        return env
    for cand in GAME_CANDIDATES + steam_libraries():
        if os.path.exists(cand):
            return cand
    sys.exit("hoi4.exe not found.  Pass --game \"C:\\...\\Hearts of Iron IV\\hoi4.exe\"")


def find_userdir(explicit):
    if explicit:
        return explicit
    env = os.environ.get("HOI4_USERDIR")
    if env:
        return env
    home = os.path.expanduser("~")
    for base in (os.path.join(home, "Documents"),
                 os.path.join(home, "OneDrive", "Documents"),
                 os.path.join(home, "OneDrive", "Dokumente"),
                 os.path.join(home, "Documents", "My Games")):
        docs = os.path.join(base, "Paradox Interactive", "Hearts of Iron IV")
        if os.path.isdir(docs):
            return docs
    sys.exit("Paradox user directory not found.  Pass --userdir "
             "\"%USERPROFILE%\\Documents\\Paradox Interactive\\Hearts of Iron IV\"")


def write_mod_file(userdir, mod_root, name="kernow_autotest"):
    """A .mod with an absolute path, so the loop never depends on a playset."""
    src = open(os.path.join(ROOT, "kernow.mod"), encoding="utf-8-sig").read()
    body = re.sub(r'^path\s*=\s*"[^"]*"', 'path="%s"' % mod_root.replace("\\", "/"),
                  src, count=1, flags=re.M)
    body = re.sub(r'^name\s*=\s*"[^"]*"', 'name="Kernow (autotest)"',
                  body, count=1, flags=re.M)
    os.makedirs(os.path.join(userdir, "mod"), exist_ok=True)
    dest = os.path.join(userdir, "mod", name + ".mod")
    with open(dest, "w", encoding="utf-8", newline="\n") as f:
        f.write(body)
    return dest


# --------------------------------------------------------------------------- #
# reading what the run produced
# --------------------------------------------------------------------------- #
def newest(paths):
    paths = [p for p in paths if p]
    return max(paths, key=os.path.getmtime) if paths else None


def crash_dir(userdir, since):
    """Newest crash folder touched by this run.

    The directory's own mtime is not enough: if the engine (or a test) reuses a
    folder, only the files inside are rewritten.
    """
    best, best_t = None, 0
    for d in glob.glob(os.path.join(userdir, "crashes", "hoi4_*")):
        stamps = [os.path.getmtime(d)]
        for name in ("meta.yml", "exception.txt"):
            f = os.path.join(d, name)
            if os.path.exists(f):
                stamps.append(os.path.getmtime(f))
        t = max(stamps)
        if t > best_t:
            best, best_t = d, t
    return best if best and best_t >= since - 5 else None


SESSION = "session_persistence"


def clear_session(userdir, keep_backup=True):
    """Move (or delete) the user directory's session_persistence folder.

    That folder is state the game carries between launches - equipment designs,
    and whatever else the UI offers to save.  A crash whose meta.yml ends

        LastRead: session_persistence/equipment_designs/equipment_designs.txt (9)

    says the engine died reading exactly that state, which is worth one launch
    with it gone: designs from a vanilla or older-mod session can reference
    equipment this conversion does not have.  The folder is regenerated.
    """
    src = os.path.join(userdir, SESSION)
    if not os.path.isdir(src):
        return None
    if keep_backup:
        dst = f"{src}.bak-{time.strftime('%Y%m%d_%H%M%S')}"
        shutil.move(src, dst)
        return dst
    shutil.rmtree(src, ignore_errors=True)
    return "(deleted)"


def dlc_files(game_exe):
    """Every .dlc the game knows about, as dlc_load.json wants them."""
    game_dir = os.path.dirname(game_exe)
    out = []
    for base, _dirs, files in os.walk(os.path.join(game_dir, "dlc")):
        for f in files:
            if f.endswith(".dlc"):
                rel = os.path.relpath(os.path.join(base, f), game_dir)
                out.append(rel.replace(os.sep, "/"))
    return sorted(out)


def read_dlc_load(userdir):
    path = os.path.join(userdir, "dlc_load.json")
    try:
        with open(path, encoding="utf-8-sig") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def disable_dlcs(userdir, game_exe, mod_name):
    """Write dlc_load.json with every DLC disabled, keeping a one-time backup.

    A DLC mounts its folders after the mod, so a same-name stub in the mod does
    *not* remove DLC content - that is why twenty runs produced the same 7,504
    lines after the stubs were written.  Only disabling the DLC removes it, and
    a 1642 total conversion has no use for 1936 DLC content.
    """
    path = os.path.join(userdir, "dlc_load.json")
    if os.path.exists(path) and not os.path.exists(path + ".kernow-bak"):
        shutil.copy2(path, path + ".kernow-bak")
    data = read_dlc_load(userdir)
    # Exactly one mod.  Keeping both the launcher's entry and ours loaded the same
    # folder twice - the crash meta listed "Kernow (autotest) Kernow: The Wars of
    # the Three Kingdoms" - i.e. every country, state and idea defined twice.
    data["enabled_mods"] = [f"mod/{mod_name}.mod"]
    data["disabled_dlcs"] = dlc_files(game_exe)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=2)
    return data["disabled_dlcs"]


def parse_meta(meta):
    """Crash metadata is the only place that states which mods were loaded.

    HasMods / Mods / LaunchArguments / LastRead - the last one only when the game
    was started with -crash_data_log, which this loop always passes.
    """
    info = {}
    for line in meta.splitlines():
        if ":" in line and not line.lstrip().startswith("#"):
            key, _, value = line.partition(":")
            info[key.strip()] = value.strip()
    return info


def classify(text):
    """signature -> example line.  A signature is stable across runs."""
    sigs = {}
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if "MAP_ERROR" in line:
            kind = line.split("MAP_ERROR:", 1)[1].strip()
            kind = re.sub(r"#\d+", "#N", kind)
            kind = re.sub(r"\"[^\"]*\"", '"X"', kind)
            sigs.setdefault(("map_error", kind[:110]), line)
            continue
        matched = False
        for kind, pattern in PATTERNS:
            m = re.search(pattern, line)
            if m:
                item, path = m.group(1).strip(), m.group(2).strip()
                sigs.setdefault((kind, path, item), line)
                matched = True
                break
        if not matched:
            m = re.search(r'(?:in file|file):\s*"([^"]+)"', line)
            if m:
                sigs.setdefault(("file_error", m.group(1)), line)
    return sigs


STUB_MARK = "Kernow: stub that overrides"


def is_stub(path):
    try:
        return STUB_MARK in open(os.path.join(ROOT, path), encoding="utf-8-sig",
                                 errors="replace").read(600)
    except OSError:
        return False


def our_files(sigs):
    """(errors in our own script, errors on a file we already stubbed).

    A stub that still produces errors means the override lost the mount race,
    which is a different problem from a real script error and is reported apart.
    """
    ours, stuck = [], []
    for sig, line in sigs.items():
        for part in sig[1:]:
            if not isinstance(part, str) or part.count("/") < 1:
                continue
            if not os.path.exists(os.path.join(ROOT, part)):
                continue
            if is_stub(part):
                if not part.endswith("zz_kernow_replaced.txt"):
                    stuck.append(line[:160])
            else:
                ours.append(line[:160])
            break
    return ours, stuck


# --------------------------------------------------------------------------- #
# the one automatic fix: same-name stubs for files inside replaced folders
# --------------------------------------------------------------------------- #
def autofix(sigs, dry_run=False):
    replaced = stubs.replaced_folders()
    written = []
    for sig, line in sigs.items():
        if len(sig) < 2 or not isinstance(sig[1], str):
            continue
        path = sig[1]
        if not any(path.startswith(f + "/") for f in replaced):
            continue
        target = os.path.join(ROOT, path)
        if os.path.exists(target):
            continue
        if dry_run:
            written.append(path)
            continue
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "w", encoding="utf-8", newline="\n") as f:
            f.write(stubs.STUB)
        written.append(path)
    return sorted(set(written))


# --------------------------------------------------------------------------- #
# process helpers
# --------------------------------------------------------------------------- #
def git_available():
    try:
        return subprocess.run(["git", "--version"], capture_output=True,
                              text=True).returncode == 0
    except (FileNotFoundError, OSError):
        return False


HAVE_GIT = git_available()


def git(*args, check=False):
    """git, or a stand-in that reports failure when git is not installed.

    The loop must work on a PC that only has Python and a copy of the repository
    (a downloaded ZIP, say).  Versioning is then replaced by writing the list of
    files each run touched into runs/NNN/stubs.txt.
    """
    if not HAVE_GIT:
        class _Missing:
            returncode = 127
            stdout = ""
            stderr = "git not installed"
        return _Missing()
    return subprocess.run(["git", "-C", ROOT] + list(args), capture_output=True,
                          text=True, check=check)


def run_validators():
    """Exit code is the contract: all three tools exit non-zero on any error."""
    failures = []
    for tool in ("validate.py", "audit.py", "check_focus.py"):
        p = subprocess.run([sys.executable, os.path.join(TOOLS, tool)],
                           capture_output=True, text=True)
        if p.returncode != 0:
            lines = (p.stdout or p.stderr).strip().splitlines()
            detail = [l for l in lines if "error" in l.lower()][:3] or lines[-3:]
            failures.append(f"{tool} (exit {p.returncode}): " + " | ".join(detail))
        else:
            log(f"  checks: {tool} ok")
    return failures


def launch(exe, args, timeout, success_after):
    log("  launching...")
    started = time.time()
    proc = subprocess.Popen([exe] + args, cwd=os.path.dirname(exe))
    while True:
        time.sleep(2)
        elapsed = time.time() - started
        if proc.poll() is not None:
            return "exited", proc.returncode, elapsed
        if elapsed >= success_after:
            proc.terminate()
            try:
                proc.wait(timeout=30)
            except subprocess.TimeoutExpired:
                proc.kill()
            return "alive", None, elapsed
        if elapsed >= timeout:
            proc.kill()
            return "hung", None, elapsed



# --------------------------------------------------------------------------- #
# bisect: which piece of our own content kills it
# --------------------------------------------------------------------------- #
BISECT_GROUPS = [
    ("characters", ["common/characters"]),
    ("focus-trees", ["common/national_focus"]),
    ("decisions-events", ["common/decisions", "events"]),
    ("interface-gfx", ["gfx/interface", "interface"]),
    ("armies", ["history/units", "common/units"]),
    ("tech-doctrine", ["common/technologies", "common/doctrines"]),
    ("ai-scripting", ["common/ai_strategy", "common/ai_strategy_plans",
                      "common/on_actions", "common/scripted_effects"]),
    ("spirits", ["common/ideas/00_kernow_spirits.txt"]),
    ("bookmarks", ["common/bookmarks"]),
    ("country-history", ["history/countries"]),
    ("localisation", ["localisation"]),
]


def bisect(exe, launch_args, userdir, args):
    """One launch per content group with that group taken out of the mod.

    By the time this is worth running, the log says nothing: every run is
    identical and no line names a Kernow file, so the crash is inside the mod's
    own content and elimination is the only honest method.  Each group is moved
    to .bisect/ and put back, whatever the run does, so the repository is left
    exactly as it was found.
    """
    hold = os.path.join(ROOT, ".bisect")
    results = []
    for name, paths in BISECT_GROUPS:
        missing = [p for p in paths if not os.path.exists(os.path.join(ROOT, p))]
        if missing:
            log(f"\n--- {name}: skipped, not present: {', '.join(missing)}")
            continue
        log(f"\n--- {name}: taking out {', '.join(paths)}")
        stash = os.path.join(hold, name)
        os.makedirs(stash, exist_ok=True)
        moved = []
        try:
            for rel in paths:
                src = os.path.join(ROOT, rel)
                dst = os.path.join(stash, rel.replace("/", os.sep))
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.move(src, dst)
                moved.append((rel, dst))
            started = time.time()
            outcome, code, elapsed = launch(exe, launch_args, args.timeout,
                                            args.success_after)
            text = ""
            err = os.path.join(userdir, "logs", "error.log")
            if os.path.exists(err):
                text = open(err, encoding="utf-8-sig", errors="replace").read()
            cdir = crash_dir(userdir, started)
            address = ""
            if cdir and os.path.exists(os.path.join(cdir, "exception.txt")):
                m = re.search(r"at address (0x[0-9A-Fa-f]+)",
                              open(os.path.join(cdir, "exception.txt"),
                                   encoding="utf-8-sig", errors="replace").read())
                address = m.group(1) if m else ""
            results.append((name, outcome, elapsed, len(text.splitlines()), address))
            log(f"    {outcome} after {elapsed:.0f}s, {len(text.splitlines())} lines"
                + (f", address {address}" if address else ""))
        finally:
            for rel, dst in moved:
                src = os.path.join(ROOT, rel)
                os.makedirs(os.path.dirname(src) or ROOT, exist_ok=True)
                if os.path.exists(src):
                    shutil.rmtree(src) if os.path.isdir(src) else os.remove(src)
                shutil.move(dst, src)
            shutil.rmtree(stash, ignore_errors=True)
        if results and results[-1][1] == "alive":
            log(f"\n*** WITHOUT {name} the game survives - that is the culprit. ***")
            break

    log("\n=== bisect summary ===")
    for name, outcome, elapsed, lines, address in results:
        log(f"  without {name:<18} {outcome:<7} {elapsed:3.0f}s {lines:5d} lines  {address}")
    if results and all(r[1] != "alive" for r in results):
        log("\nNo group alone fixes it: either it is outside these groups (map, states,")
        log("localisation, country history) or two things interact.  Send this table.")
    return 0



def write_mod_subset(modfile, keep):
    """Rewrite the generated .mod with only the replace_path lines in `keep`."""
    src = open(os.path.join(ROOT, "kernow.mod"), encoding="utf-8-sig").read()
    body = re.sub(r'^path\s*=\s*"[^"]*"', 'path="%s"' % ROOT.replace("\\", "/"),
                  src, count=1, flags=re.M)
    body = re.sub(r'^name\s*=\s*"[^"]*"', 'name="Kernow (autotest)"',
                  body, count=1, flags=re.M)
    lines = []
    for line in body.splitlines(True):
        m = re.match(r'replace_path="([^"]+)"', line)
        if m and m.group(1) not in keep:
            continue
        lines.append(line)
    with open(modfile, "w", encoding="utf-8", newline="\n") as f:
        f.write("".join(lines))


def launch_once(exe, mod_arg, userdir, args, label):
    """One launch with a given -mod= value; returns (outcome, seconds, lines, address)."""
    launch_args = ["-debug", "-crash_data_log", f"-mod={mod_arg}"]
    launch_args += [a for a in args.extra_args.split() if a]
    started = time.time()
    outcome, code, elapsed = launch(exe, launch_args, args.timeout, args.success_after)
    text = ""
    err = os.path.join(userdir, "logs", "error.log")
    if os.path.exists(err):
        text = open(err, encoding="utf-8-sig", errors="replace").read()
    cdir = crash_dir(userdir, started)
    address = ""
    if cdir and os.path.exists(os.path.join(cdir, "exception.txt")):
        m = re.search(r"at address (0x[0-9A-Fa-f]+)",
                      open(os.path.join(cdir, "exception.txt"),
                           encoding="utf-8-sig", errors="replace").read())
        address = m.group(1) if m else ""
    log(f"    {label}: {outcome} after {elapsed:.0f}s, {len(text.splitlines())} lines"
        + (f", {address}" if address else ""))
    return outcome, elapsed, len(text.splitlines()), address


def bisect_replaces(exe, userdir, args, modfile):
    """Binary search the replace_path list, comparing crash fingerprints.

    Every subset crashes - with 54 replacements at 0x...EBCD03BD and 6,235 log
    lines, with none at 0x...ECD2304 and 24,098 - so "it crashed" is not evidence
    of anything.  What matters is whether a subset reproduces *this* crash, so a
    subset counts as positive only when it dies at the same address.
    """
    all_paths = sorted(stubs.replaced_folders())
    log(f"{len(all_paths)} replace_path entries")
    mod_arg = "mod/" + os.path.basename(modfile)

    write_mod_subset(modfile, set(all_paths))
    outcome, seconds, lines, address = launch_once(exe, mod_arg, userdir, args,
                                                   "all replaced")
    if outcome == "alive":
        log("the mod launches with every folder replaced - nothing to bisect")
        return 0
    target = address or f"~{lines} lines"
    log(f"target crash: {target}, {lines} lines")

    write_mod_subset(modfile, set())
    outcome, seconds, lines_none, address_none = launch_once(
        exe, mod_arg, userdir, args, "none replaced")
    if outcome != "alive" and (address_none or "") == (address or ""):
        log("\nRemoving every replacement reproduces the same crash: the")
        log("replace_path list is not the cause.  Next suspects: map/, history/states,")
        log("country_tags + countries, bookmarks.")
        write_mod_subset(modfile, set(all_paths))
        return 0

    def same_crash(res):
        return res[0] != "alive" and (res[3] or "") == (address or "")

    keep = set(all_paths)
    while len(keep) > 1:
        half = sorted(keep)[: len(keep) // 2]
        write_mod_subset(modfile, set(half))
        res = launch_once(exe, mod_arg, userdir, args,
                          f"{len(half)} of {len(keep)} replaced")
        if same_crash(res):
            keep = set(half)
            log(f"    same crash; the culprit is in these {len(keep)}")
        else:
            keep = keep - set(half)
            log(f"    crash changed or vanished; {len(keep)} still in play")
    write_mod_subset(modfile, set(all_paths))
    if len(keep) == 1:
        log(f"\n*** replacing only {sorted(keep)[0]} reproduces the crash ***")
        log("    It is either that folder's absence or something inside it.")
    return 0


# --------------------------------------------------------------------------- #
def main(argv=None):
    ap = argparse.ArgumentParser(description="Launch Kernow, read the log, fix, relaunch.")
    ap.add_argument("--game", help="path to hoi4.exe")
    ap.add_argument("--userdir", help="Paradox user directory (holds logs/ and mod/)")
    ap.add_argument("--install", help="where the mod lives (default: this repository)")
    ap.add_argument("--mod-arg", help="override what is passed to -mod=")
    ap.add_argument("--extra-args", default="", help="extra launch options")
    ap.add_argument("--max-runs", type=int, default=20)
    ap.add_argument("--timeout", type=int, default=420,
                    help="kill the game after this many seconds (default 420)")
    ap.add_argument("--success-after", type=int, default=150,
                    help="alive this long means it reached the menu (default 150)")
    ap.add_argument("--no-fix", action="store_true", help="classify only, change nothing")
    ap.add_argument("--disable-dlcs", action="store_true",
                    help="write dlc_load.json with every DLC disabled (backed up once); "
                         "DLC content is mounted after the mod and cannot be stubbed out")
    ap.add_argument("--last-address", default="", help=argparse.SUPPRESS)
    ap.add_argument("--no-mod", action="store_true",
                    help="control run: launch with no mod at all, to see whether the "
                         "game itself reaches the menu on this machine")
    ap.add_argument("--bisect-replaces", action="store_true",
                    help="binary-search the replace_path list: content is exonerated, "
                         "the folder replacements are not")
    ap.add_argument("--keep-session", action="store_true",
                    help="do not clear session_persistence before each launch")
    ap.add_argument("--dry-run", action="store_true", help="one run, report, no commits")
    ap.add_argument("--bisect", action="store_true",
                    help="take one content group out of the mod per launch, then put "
                         "it back; names the culprit by elimination")
    ap.add_argument("--classify", metavar="ERROR_LOG",
                    help="offline: classify an existing error.log and show what the "
                         "loop would stub, then exit (no game, no launch)")
    args = ap.parse_args(argv)

    if args.classify:
        text = open(args.classify, encoding="utf-8-sig", errors="replace").read()
        sigs = classify(text)
        new = autofix(sigs, dry_run=True)
        ours, stuck = our_files(sigs)
        log(f"{len(text.splitlines())} lines, {len(sigs)} distinct errors")
        log(f"{len(ours)} in our own script, {len(stuck)} on a file already stubbed")
        for line in ours[:10]:
            log(f"  ours: {line}")
        for line in stuck[:5]:
            log(f"  stub lost the race: {line}")
        log(f"{len(new)} DLC-mounted file(s) inside a replaced folder would be stubbed")
        for path in new[:15]:
            log(f"  stub: {path}")
        kinds = {}
        for sig in sigs:
            kinds[sig[0]] = kinds.get(sig[0], 0) + 1
        log("by class: " + ", ".join(f"{k} {v}" for k, v in
                                     sorted(kinds.items(), key=lambda kv: -kv[1])))
        return 0

    exe = find_game(args.game)
    userdir = find_userdir(args.userdir)
    mod_root = os.path.abspath(args.install or ROOT)
    log(f"game     {exe}\nuser dir {userdir}\nmod      {mod_root}")

    failures = run_validators()
    if failures:
        log("refusing to launch: the mod does not pass its own checks\n  "
            + "\n  ".join(failures))
        return 2

    if HAVE_GIT:
        base = git("rev-parse", "HEAD").stdout.strip()
        log(f"HEAD before the loop: {base}  (git reset --hard {base} undoes everything)")
    else:
        base = ""
        log("git is not installed: the loop will still launch and fix, but without")
        log("commits, so copy the folder first if you want a way back.  Installing")
        log("Git for Windows (winget install Git.Git) enables one-commit-per-fix.")

    modfile = write_mod_file(userdir, mod_root)
    if args.no_mod:
        data = read_dlc_load(userdir)
        data["enabled_mods"] = []
        with open(os.path.join(userdir, "dlc_load.json"), "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        log("control run: no mods enabled at all (vanilla)")

    if args.disable_dlcs:
        names = disable_dlcs(userdir, exe, "kernow_autotest")
        log(f"dlcs disabled: {len(names)} (dlc_load.json backed up as "
            f"dlc_load.json.kernow-bak)")
        if not names:
            log("  no .dlc files found next to the game - nothing to disable")
    else:
        state = read_dlc_load(userdir)
        off = state.get("disabled_dlcs", [])
        log(f"dlcs disabled: {len(off)} (dlc_load.json)")
        if not off:
            log("  note: with DLCs enabled their copy of a replaced folder still")
            log("  loads - the mod is mounted before them, so a same-name stub loses.")
            log("  That is why twenty runs in a row produced the same 7,504 lines.")
            log("  Add --disable-dlcs for a clean run.")
    # The engine splits -mod= on whitespace: a full path with "Paradox Interactive"
    # in it arrived as -mod="" (Run 20 meta: LaunchArguments: ... --mod=""), so the
    # relative form is used, which has no spaces and is relative to the user dir.
    mod_arg = "mod/" + os.path.basename(modfile)
    if args.mod_arg:
        mod_arg = args.mod_arg
    launch_args = ["-debug", "-crash_data_log"]
    if not args.no_mod:
        launch_args.append(f"-mod={mod_arg}")
    launch_args += [a for a in args.extra_args.split() if a]

    if args.bisect:
        return bisect(exe, launch_args, userdir, args)
    if args.bisect_replaces:
        return bisect_replaces(exe, userdir, args, modfile)

    runs = os.path.join(ROOT, "RUN")
    os.makedirs(runs, exist_ok=True)
    previous = set()
    stall = 0

    backed_up = False
    prev_lastread = ""
    prev_hash = ""
    for n in range(1, args.max_runs + 1):
        started = time.time()
        log(f"\n=== run {n} ===")
        if args.disable_dlcs:
            disable_dlcs(userdir, exe, "kernow_autotest")
        session_fix = False
        if not args.keep_session:
            moved = clear_session(userdir, keep_backup=not backed_up)
            if moved:
                backed_up = True
                log(f"  stale session state moved aside: {os.path.basename(moved)}")
                session_fix = SESSION in prev_lastread
        outcome, code, elapsed = launch(exe, launch_args, args.timeout, args.success_after)
        rd = os.path.join(runs, f"{n:03d}")
        os.makedirs(rd, exist_ok=True)

        err_src = os.path.join(userdir, "logs", "error.log")
        text = ""
        for lname in ("error.log", "system.log", "game.log"):
            lsrc = os.path.join(userdir, "logs", lname)
            if os.path.exists(lsrc):
                shutil.copy2(lsrc, os.path.join(rd, lname))
        if os.path.exists(err_src):
            text = open(err_src, encoding="utf-8-sig", errors="replace").read()

        cdir = crash_dir(userdir, started)
        meta = ""
        address = ""
        if cdir:
            for name in ("meta.yml", "exception.txt", "dump.bin"):
                src = os.path.join(cdir, name)
                if os.path.exists(src):
                    shutil.copy2(src, os.path.join(rd, name))
            if os.path.exists(os.path.join(cdir, "meta.yml")):
                meta = open(os.path.join(cdir, "meta.yml"), encoding="utf-8-sig",
                            errors="replace").read()
            exc = os.path.join(cdir, "exception.txt")
            if os.path.exists(exc):
                m = re.search(r"at address (0x[0-9A-Fa-f]+)",
                              open(exc, encoding="utf-8-sig", errors="replace").read())
                address = m.group(1) if m else ""

        if outcome == "alive":
            log(f"  still running after {elapsed:.0f}s - it reached the menu.  Done.")
            log("  Confirm it is Kernow on screen (1642 bookmarks, England / "
                "Scotland / Ireland), not the vanilla 1936 menu.")
            write_summary(rd, f"## Run {n}: SUCCESS\n\nAlive after {elapsed:.0f} s, "
                              f"no crash directory.\n\nConfirm on screen that the "
                              f"menu is Kernow's 1642 one, not vanilla.\n")
            return 0

        if meta:
            info = parse_meta(meta)
            loaded = info.get("Mods", "") + " " + info.get("HasMods", "")
            log(f"  meta: HasMods={info.get('HasMods', '?')} "
                f"Mods={info.get('Mods', '?')}")
            prev_lastread = info.get("LastRead", "")
            if info.get("LastRead"):
                log(f"  meta: LastRead={info['LastRead']}")
                if SESSION in info["LastRead"]:
                    log("  the engine died reading session state, not content - "
                        "it is cleared before the next launch")
            if "kernow" not in loaded.lower():
                log("  STOPPING: the crash metadata does not list the mod, so this")
                log("  run tested vanilla, not Kernow.  Enable the mod in the launcher")
                log("  playset or fix --game / --install, then run again.")
                return 4

        log(f"  {outcome} after {elapsed:.0f}s"
            + (f", return code {code}" if code is not None else "")
            + (", crash directory copied" if cdir else ", no crash directory"))

        sigs = classify(text)
        new = {k: v for k, v in sigs.items() if k not in previous}
        ours, stuck = our_files(sigs)
        log(f"  {len(text.splitlines())} log lines, {len(sigs)} distinct errors, "
            f"{len(new)} new, {len(ours)} in our own script, {len(stuck)} on a file "
            f"we already stubbed")

        fixes = [] if args.no_fix else autofix(new, dry_run=args.dry_run)
        if fixes:
            log(f"  stubbed {len(fixes)} DLC-mounted file(s): {', '.join(fixes[:4])}"
                + (" ..." if len(fixes) > 4 else ""))
        for line in ours[:8]:
            log(f"    ours: {line}")
        for line in stuck[:4]:
            log(f"    stub lost the mount race: {line}")

        write_summary(rd, summary(n, outcome, elapsed, text, sigs, new, ours, stuck, meta))

        text_hash = hashlib.sha1(text.encode("utf-8", "replace")).hexdigest()
        same_log = text_hash == prev_hash
        prev_hash = text_hash
        previous |= set(sigs)
        # An identical log after a fix means the fix did nothing - that is a stall
        # whatever was attempted.  Twenty identical runs is what this replaces.
        if same_log and not session_fix:
            stall += 1
        elif not fixes and not session_fix:
            stall += 1
        else:
            stall = 0
        if address:
            log(f"  crash address: {address}"
                + ("" if not args.last_address else
                   ("  (unchanged)" if address == args.last_address else
                    f"  (was {args.last_address} - the crash MOVED)")))
            args.last_address = address
        if stuck and not args.disable_dlcs and not read_dlc_load(userdir).get("disabled_dlcs"):
            log("  the stub was written and the error is still there: DLC content is")
            log("  mounted after the mod.  Re-run with --disable-dlcs to take it out.")
        if stall >= 2:
            log("\nnothing mechanical left: two runs with the same errors and no fix")
            log("available.  RUN/ is on disk for an agent or a human - upload it; see")
            log("docs/AUTOTEST.md for what it should look at first.")
            return 3

        if fixes and not args.dry_run:
            failures = run_validators()
            if failures:
                log("  the stubs broke a check, not committing:\n  " + "\n  ".join(failures))
                return 2
            with open(os.path.join(rd, "stubs.txt"), "w", encoding="utf-8",
                      newline="\n") as f:
                f.write("\n".join(fixes) + "\n")
            if HAVE_GIT:
                git("add", "-A")
                git("commit", "-m", f"autotest {n}: stub {len(fixes)} DLC-mounted file(s)")
                log(f"  committed: {git('rev-parse', '--short', 'HEAD').stdout.strip()}")
            else:
                log(f"  wrote {len(fixes)} stub file(s); list in runs/{n:03d}/stubs.txt")
        if args.dry_run:
            log("\n--dry-run: stopping after one launch.")
            return 0

    log(f"\n--max-runs ({args.max_runs}) reached without success.")
    return 3


def summary(n, outcome, elapsed, text, sigs, new, ours, stuck, meta):
    lines = [f"## Run {n}", "",
             f"* outcome: **{outcome}** after {elapsed:.0f} s",
             f"* {len(text.splitlines())} log lines, {len(sigs)} distinct errors, "
             f"{len(new)} new this run",
             f"* {len(ours)} error(s) naming a Kernow file", ""]
    if "LastRead:" in meta:
        lines += ["last file the engine read before dying:", "",
                  "    " + [l for l in meta.splitlines() if "LastRead:" in l][0].strip(), ""]
    if ours:
        lines += ["errors in our own script (not auto-fixable mechanically):", ""]
        lines += [f"    {l}" for l in ours[:20]] + [""]
    if stuck:
        lines += ["errors on a file we already stubbed - the stub lost the mount "
                  "race, so a same-name override is not enough here:", ""]
        lines += [f"    {l}" for l in stuck[:10]] + [""]
    if new:
        lines += ["new this run:", ""]
        lines += [f"    {v[:150]}" for v in list(new.values())[:20]] + [""]
    if not new:
        lines += ["no new error signatures: the crash is not a script error the log "
                  "reports - compare runs/ between runs and check meta.yml above.", ""]
    return "\n".join(lines)


def write_summary(rd, body):
    with open(os.path.join(rd, "summary.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(body)


if __name__ == "__main__":
    sys.exit(main())
