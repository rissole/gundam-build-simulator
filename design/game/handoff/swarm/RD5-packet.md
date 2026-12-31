# RD5: every armour part of the chest can be fetched on foot

**Goal.** A player can walk up to every number on the chest's armour racks and take it, by hand or with the floor hoist. `SHUT_IN` in `tests/chest_racks_test.gd` is empty.

## What is wrong (found by RD4, drawn out on the floor plan)

- `armour_webs` (hall x -12.82 to -11.67, z 27.6 to 35.8) faces west into a 24 cm slot before the engines' hand rack at the wall. Moving that hand rack doesn't help: the wall column at z 28 to 28.65 leaves 33 cm.
- The whole pocket behind it (x -12 to -5, z 34.2 to 38.8, with the backpack's stand) is shut in on foot: racks A and `armour_webs` north and west, the wall south, `armour_roof` east.
- `armour_roof` (x -5.0 to -3.28, z 34.2 to 38.83) faces east, straight into the back of `armour_backs` (x -3.26 to -2.11). All its 11 numbers are the floor hoist's, which has no ground there. CH-938 (trolley) is shut in the same way behind `armour_covers` (west wall, z 1.4 to 4.4).

**What makes it easier:** `armour_backs` and the shut-in web plates are all carried in the hands. Only CH-901, 903 and 905 on `armour_webs` are the crane's. So slot racks move, and no crane trip or its pickup has to. Leave the crane's and the hoist's loads where they are: another lane is routing those trips now.

**A likely answer, yours to improve:** take `armour_backs` away from before the roof, which opens a 3 m aisle for the hoist, and stand the hand-carried web plates and the backs together in one slot rack with a real walkway before it, against a wall or bolted to a rack that is there. Parts of one build step lie together.

## Bounds

- Limits: `tests/kit/layout_limits.gd`, 62 islands and 8 narrow gaps, all used. A rack against a wall or bolted to another is no new island. A walkway is 0.75 m or more; the floor hoist needs its own ground (`scripts/floor_hoist.gd`, `tests/chest_lift_ground_test.gd`).
- The robot's roller door and its way out stay free. Nothing new under a crane rider or in a platform's place at pickup or landing.
- Accepted machines, the parts trolley, the arm's bench and the engines' cart stay where they are. The engines' hand rack too.
- The racks look like the ones there: same steel, slots and tags (`scripts/chest_racks.gd`). No new signs.
- Files: `tools/chest_racks.py` first, then whatever draws or tests it. Generators in this order: `author_chest_build.py`, `author_workshop_blockout.py`, `author_leg_prototype.py`.

## Checks

- `export GODOT_BIN=~/.cache/gundam-tools/Godot-4.7.2/Godot.app/Contents/MacOS/Godot`. Headless only, no renders, no windows. One Godot at a time: three other lanes use this Mac.
- `chest_racks_test` with an empty `SHUT_IN`, and hoist ground before every hoist number as a check there (nothing checks it today). `chest_storage_test`, `chest_lift_ground_test`, `workshop_smoke_test`, `parts_hall_test`, `test_workshop_layout`, `shelf_aim_test`, and one cue walk that fetches from the moved rack (Front plates 2).
- `python3 game/workshop/tools/run_regressions.py --plan` for the rest; run only what your change touches. No full run, no `run_diagnostics.py`. Never raise a timeout or widen a tolerance.

## Handoff

`design/game/handoff/swarm/RD5-handoff.md`, short: where the racks stand now and why, checks with results, what is left. Never push. Commit messages end with `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`. No personal names, email addresses or home paths in committed files.
