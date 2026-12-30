# Branch review process

Every branch gets one fresh reviewer before the lead merges it. The checks
that code can do run as one command (under a minute for a script or equipment
change; a content-data change reaches most of the routine suite, about 3
minutes on a busy machine); the reviewer
spends their own time on look, wording and design intent (user, 2026-12-23:
"relies more on testing in-game than walking through every movement
correctly; uses code/mathematical verification not launching the whole game").

## Direction first

**Every objective has an obvious target in the world, proved by running the game's code** (user, 2026-12-19, and again 2026-12-25 after
foot STEP 3 shipped with nothing lit). The rules are section 1 of [the reviewer's blueprint](../../.claude/agents/swarm-reviewer.md): what to
fetch glows, where it goes glows and turns green, the control glows and shows its target, through every state of the step. The review
includes the table of objectives; a missing cue is must-fix, always. No table, no verdict.

The proof is the cue walk: a routine case per stage (`cue_<stage>`) goes through every page in the manual's order and fails when nothing is
lit, the lit thing can't be reached or refuses, or a save loaded there lights something else ([how it works](../../game/workshop/tests/TESTING.md#cue-walks)).
`run_review.py` runs the walks of the changed pages, lists each page with its walk's result, and names an affected stage's walks it left to
GitHub: read those there. "NO WALK" beside a page is must-fix. The page rule in part (a) only reads the data and proves no cue.

The walk doesn't judge whether the cue is easy to see, and it skips the free flight of a ridden crane trip: a new or moved trip also needs a
`crane_ride_*` case that flies it.

## Pictures for anything that changes how the game looks

A branch that changes how anything looks isn't reviewed without pictures of the running game (2026-12-25). GitHub draws them, so no
window opens on the user's Mac. With the branch pushed, from its worktree, in the background:

```sh
python3 game/workshop/tools/look_shots.py photograph --out <scratch>/shots                         # the quick set: 8 views, beside main
python3 game/workshop/tools/look_shots.py photograph --out <scratch>/shots --only spawn foot-rig   # the places this branch changes, beside main
```

- One command does both jobs: it photographs the branch and main from the same places, waits, and downloads into its own folder,
  `<scratch>/shots/<branch>-<run>/`. Branches never share a run or a folder. `--alone` leaves main out. The quick set takes two
  runners and about 10 minutes. `--only all` draws every place on 12 of GitHub's 20 runners (6 once main's are kept),
  which every branch's tests share: ask for it once, at the end of a branch that changes the whole hall.
- "Main" is main as it is now, so merge main into the branch first, or its changes look like the branch's own.
- Read `index.md` first: file, place, where the player's eye is, draw calls and triangles beside main's. `compare-*.jpg` has main on the
  left and the branch on the right. Judge from the full-size pictures; main's are in `main/`. GitHub keeps them 3 days.
- **New equipment brings its own places:** add them to `game/workshop/tools/look_places.json` (where the player's feet are and what they
  look at), one from 2 m and one from working distance. `look_shots.py check <id>` says, with no window, whether a player fits there. A place partway
  through a stage names its manual `page`: the tool does the work up to there first, about 40 s for fifty pages.
- What a picture can't show is in [TESTING.md](../../game/workshop/tests/TESTING.md#look-pictures).

## Reviewer brief (the lead pastes this)

```
Review branch <branch> in <worktree> against main. Follow design/game/review-process.md.

1. From the worktree, with the branch checked out:
   python3 game/workshop/tools/run_review.py
   (main...HEAD; headless; usually under a minute). Keep its summary.
   If the branch was pushed, read its GitHub run instead:
   game/workshop/tools/ci_result.sh <commit>
2. Read the diff (git diff main...HEAD) and the author's report.
   First the direction table: every objective of every new or changed page,
   by running the live guidance (see "Direction first").
3. Judge look from the look run's pictures ("Pictures for anything that
   changes how the game looks"; no pictures, no look verdict), and every new or changed player
   string run_review lists against AGENTS.md "Player-facing text". Propose
   rewordings; the author applies them. Strings don't go to the user.
4. Only if a doubt remains that only play can settle, run at most the tier-3
   checks run_review lists (one per changed page), nothing wider.
5. Report in the format in review-process.md.

Don't play whole stages, run the full routine suite, rerun what run_review
ran, or run stage_sequence_test or any other diagnostic: the lead runs
stage_sequence_test once per merge batch.
```

## Report format

```
Verdict: merge | merge after fixes | don't merge | not finished: <one line why>
Direction: <table: step · fetch cue · place or control cue · turns green · words · ran or read>
Automated: (a) rules PASS/FAIL · (b) regressions PASS/FAIL, N cases · (c) geometry PASS/FAIL/SKIP · <total s>
  <each failure: what, repro command>
Blocking: 1. <file:line> <what is wrong> → <fix>
Wording: "<string>": keep | cut | reword → "<proposal, for the author to apply>"
Look: <judgement from screenshots, with paths> | not shown
Tier 3: <check run and result> | none needed
Non-blocking: <short list>
For a person: <what only play or the user can decide>
```

## What run_review checks

`python3 game/workshop/tools/run_review.py [RANGE] [--broad] [--no-regressions] [--no-geometry]`

- **(a) Data and text rules** (`tools/review_rules.py`, about 1 s, no Godot):
  every manual page has a goal and an objective (whether anything lights is
  not checked here),
  and names existing slots, parts, assemblies, machines and commands; stages,
  chapters, `build_stages.gd` and staged fixtures name existing things; the
  player-text rules (axis words, "jig", machine-shop jargon, fore/aft, "it" or
  "this" with nothing named, instructions without a verb, internal ids; an error
  of more than five words is a `WARN` line, for the reviewer to judge against
  [error-words.md](error-words.md); developer diagnostics are skipped: save validation and model
  invariants (`validate`, `integrity_errors` and kin in `tools/player_text.py`
  `DEV_FUNCS`), `assert` and `push_*` messages and the stage runner; a question
  counts as asking for a choice); the zone check; and the ratchets: layout limits, the clearance
  ratchet, `workshop_zones.KNOWN` and the text exceptions may not grow. The
  generators whose inputs the diff touches run `--check` beside (b).
- **(b) Regressions**: the routine cases that read a changed file (the res://
  and class_name closure of each suite, its staged-save fixture, the tools a
  Python suite imports), through `run_regressions.py --only`. Cases that read
  it only through the workshop boot are listed, not run (the author's routine
  run covers them); `--broad` runs them too, which can take minutes. When more
  than 15 Godot cases read the diff (a shared script), it runs the changed
  suites, the suites that name a touched file, class or function, the cases
  staged at the stages (c) chose, and the startup smoke, up to 15; the rest
  are listed for `--broad`. `equipment_clearance_test` always runs when a
  changed script builds solids or the layout changes (a merged lever post once
  stood 6 cm too near the rolling foot and only the full suite saw it).
- **(c) Geometry**: `tools/geometry_review.py --stage NAME [--pages ...]` for
  each affected stage (changed pages, pages that work a changed machine; shared
  code and layout add the foot stage as a canary; `--broad`, every demo stage,
  foot to right_leg_dock). About 10–20 s per stage when the stage
  changed, a fraction of a second when it did not (cached); see
  [TESTING.md](../../game/workshop/tests/TESTING.md#geometry-review-tier-2).
- **(d) Tier 3**: one recommended real-input check per changed page or changed
  machine: listed, never run. "None scripted" means a person plays that page.

It covers none of: how things look, how controls feel, whether wording reads
well, whether the design matches intent. Those are the reviewer's and the
user's.

## Ratchets and exceptions

The text rules are heuristics. Their reviewed hits live in
`game/workshop/tests/player_text_exceptions.json`, each with the owner of the
fix; it only shrinks (`test_review_rules` fails on a new hit and on an entry
no longer hit). A false positive goes in with the lead's yes; a true hit is
reworded (rule-following rewording needs no approval sheet; record old → new
in the playtest checklist). `python3 game/workshop/tools/review_rules.py`
runs the rules alone; `--all-hits` lists every hit.

## Joining a reviewed branch

From a clean branch at the repository root, with Pillow and the project's Godot available, run
`python3 game/workshop/tools/join_branch.py BRANCH`. Use only with a trusted branch. The join runs the merged generators.
If files need judgment, resolve and stage them, then run `python3 game/workshop/tools/join_branch.py --continue`.
Git retains the merge state. Use `git merge --abort` to abandon the merge.

The tool checks which whole assets the generators compare, combines compatible additions to the registries and checklist,
rebuilds the assets, imports them headlessly and checks the result before committing. A manual chapter conflict needs
review because several generators patch sections of the same authored document. The reported overlap is the intersection
of directly selected routine cases for each side since the merge base, excluding the common startup smoke.
Run the affected tests separately.

## Trip clearance

The routine `trips_<first stage>` cases each load one picker save and complete their stages in order.
For example, run `python3 game/workshop/tools/run_regressions.py --only trips_chest_ribs`.
Put each stage with new trips in one group in `TRIP_GROUPS` in `tools/test_inventory.py`.
Keep groups in picker order and disjoint. The runner checks coverage against the manual and supplies intervening work.

For a single report in picker order after importing the project, run
`./play.command --headless --fixed-fps 60 --script tests/kit/trip_clearance.gd`.
The crane checks the waiting footprint, pickup glide, first loaded lift up to the handoff to free flight or
the first guided waypoint, landing and seat glides, and both loaded segments into the seat.
The teleporter pad keeps its headroom throughout. The load may touch its own supports during pickup and its
receiver during the final seat stroke. The earlier approach still checks open jaws. The ride's existing mating
allowance applies to the receiving part where the approach ends close to the seat.

The hoist tests both the loaded approach and the empty exit. Each FREE line lists clear headings in degrees
from straight out, rotating around the front axle in one-degree steps up to ten degrees either way.
The probe checks the pivot and 1.5 m roll. An empty list fails, as does a blocked common insertion or return stroke.
Depth is the largest sampled contact distance per obstacle. A swept hit may have no sampled penetration.
Free flight, driving across the hall and following a detour by input still need their own checks.
