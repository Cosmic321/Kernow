# Running the game in a loop, unattended

The last seven rounds went: launch, read the log, patch, launch again — with the
reading and patching done by an agent that cannot launch the game, and the
launching done by hand. `tools/autotest.py` closes that loop on the machine the
game is installed on. It is the answer to "can something sit here and keep
trying until it runs".

## What it actually does

Each iteration:

1. runs the mod's own checks (`validate.py`, `audit.py`, `check_focus.py`) and
   refuses to launch if they fail — a fix built on a broken base is worthless;
2. writes `Documents\Paradox Interactive\Hearts of Iron IV\mod\kernow_autotest.mod`
   whose `path=` is an absolute path to this repository, so the loop never depends
   on which playset the launcher has selected;
3. launches `hoi4.exe -debug -crash_data_log -mod=<that .mod>`;
4. waits. If the process is **still alive after 150 s** it reached the menu — done
   (confirm on screen that it is the 1642 menu, not vanilla). If it dies, the newest
   `crashes\hoi4_*\` directory and `logs\error.log` are copied to `runs\NNN\`, and
   `meta.yml` is read for three things: `Mods:` (the only proof the mod was
   actually loaded — if it does not list Kernow the loop stops with exit 4 rather
   than spend twenty launches testing vanilla), `LastRead:` (the file the engine
   was reading when it died, thanks to `-crash_data_log`) and `LaunchArguments:`;
5. classifies the log into stable signatures and compares them with every previous
   run, so only *new* errors are acted on;
6. applies the one fix that is mechanically decidable — a base-game file inside a
   folder the mod already replaces gets a same-name stub, which is exactly what
   `tools/stub_from_log.py` does — re-runs the checks, and commits. A stub cannot
   beat a *DLC's* copy of a file (the DLC is mounted after the mod), which is what
   `--disable-dlcs` is for;
7. stops when there is nothing mechanical left: two consecutive runs with the same
   errors and no available fix.

It never edits the mod's own script. An error inside a Kernow file is *reported*
(`runs\NNN\summary.md`), not guessed at, because a wrong guess costs a 90-second
relaunch and can quietly break something that was working.

## Running it

Asked for once, from the repository root, with the game closed:

```
python tools\autotest.py
```

or double-click `tools\autotest.bat`. Flags that matter:

| flag | why |
|---|---|
| `--game "D:\...\hoi4.exe"` | if Steam is not in a default location and auto-detect misses it |
| `--userdir "..."` | non-standard `Documents`; `OneDrive\Documents` is tried automatically, anything stranger needs the flag |
| `--install PATH` | the mod lives somewhere other than this repository |
| `--max-runs N` | default 20, about 10 minutes of failing runs |
| `--success-after S` | how long "alive" has to mean "reached the menu" (default 150 s) |
| `--no-fix` | classify and report only, change nothing |
| `--disable-dlcs` | write `dlc_load.json` with every DLC disabled (backed up once). A 1642 total conversion has no use for 1936 DLC content, and DLC content cannot be stubbed out |
| `--classify some\error.log` | offline: no game, just show what the loop would do with a log |

Exit codes: `0` it reached the menu, `2` the mod's own checks fail (nothing was
launched), `3` nothing mechanical left — hand over, `4` the run did not load the
mod.

Every change is a commit, and the loop prints the commit it started from, so
`git reset --hard <that>` undoes the whole session. `runs\` is ignored by git; the
artifacts are for reading, not for shipping.

## What it can solve, and what it cannot

**Can:** base-game files inside replaced folders, and it can keep doing so at ~90 s
per iteration. It cannot remove DLC content — twenty runs of writing stubs proved
that, because a DLC mounts after the mod — so `--disable-dlcs` is the tool for that.

**Cannot:** an access violation with no error line, a broken map invariant, a
missing localisation key, or anything that needs to know *why*. Those are what the
last seven rounds actually consisted of — reading 39,000 lines and finding that
`replace_path` does not reach a DLC's copy, that `manpower` is not a trigger, that
vanilla's strategic regions were still loading. No unsupervised loop gets there by
itself; that part needs a model that can read and reason.

Which is why the loop is built to *stop and hand over*, not to flail: when two runs
in a row produce the same errors and nothing mechanical is left, it exits with code
3, having written everything needed for the next step.

## Adding the AI back in

The pair that works:

1. `python tools\autotest.py --max-runs 10` — grinds out every mechanical fix in
   fifteen minutes;
2. when it exits 3, point a **local** coding agent (Claude Code, Codex CLI, Cursor,
   or any agent that can run shell commands on that machine) at this repository and
   at `AGENT.md`, and tell it to continue from `runs\`. It can launch the game
   itself with the same loop, read the summaries, and make the judgement calls the
   loop refuses to make.

`AGENT.md` is the instruction file for that agent: the invariants it must not
break, the rules that were learned the hard way (stubs, `replace_path`, the
`MAP_ERROR` invariants), and the shape of a good iteration. Keep it next to the
repository and it will be picked up automatically by most agents.
