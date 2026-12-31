# BE2: the second booster engine

Astra lead, alone, on branch `swarm/second-engine` (from the joined chest, `swarm/chest-ride`).

**Goal.** After "Booster engine covers" the player builds the second engine, or takes the finished one, and both engines stand ready for the booster frame. The first engine is playable from its axles to its closed windows.

Read, in this order: `BPI5-handoff.md` in this folder (what is shared, what names the first engine only, generators, tests to copy, traps), "The second engine" in `design/torso/backpack/parts/thrust.md`, "The second one" in `design/torso/backpack/direction.md`, `design/game/rig-redesign/engine_cart.md`, then `AGENTS.md` ("Player-facing text", "Routine verification") and `game/workshop/tests/TESTING.md`.

## Settle first, by yourself, and write down why

1. **Where the first engine goes.** One engine cart exists and the first engine stands on it at the end. Pick the answer that adds least to the hall (62 islands and 8 narrow gaps are already used up): a place that takes engine 1 off the cart by crane, or a second cart in the first one's lane. The player must see engine 1 standing finished while they build engine 2.
2. **The seals OR-080 and BP-230** overlap the faces they lie between by 2.6 mm. Seat them as compressed seals, or recess them; no change to the accepted shapes of the big pieces.

## Then build it

- Same pages as engine 1. Page 1 offers the finished engine as a Swap, as the pumps, axles and chambers already do (`finished_copy.gd`). Each star of screws goes in as one sweep. Only the chamber's wedge ring differs.
- **Pages are data.** Make the shared code take the engine as a parameter: `ENGINE`, `CHAMBER`, `AXLES`, `TRIPS`, `FIRST` in the scripts, `page(reg, 1, ...)` in `author_thrust.py`, the trips in `engine_crane.py`. Don't copy a script for engine 2.
- In slices, each committed and playable: (a) the first engine moved aside and the Swap, (b) axles to beams, (c) base, pump and chamber, (d) covers. New stages go before "Backpack delivery" (`backpack`).
- Every crane trip is judged from the lift off the pickup to the seat: load, rider and platform (`tests/kit/crane_ride_check.gd rider_faults`). Against the finished first engine too.

## Checks

- `export GODOT_BIN=~/.cache/gundam-tools/Godot-4.7.2/Godot.app/Contents/MacOS/Godot`. Headless only. **At most one Godot at once for the first 90 minutes:** the full test run of the chest uses this Mac at the same time. Then two.
- A hand movement engine 1 already proved is not tested again. New: the way the first engine leaves the cart, the Swap, the one sweep over a star of screws, and each crane trip beside the finished engine. Every new page passes the manual's own walk: `$HOME/.local/share/christmas-swarm/checkpoint-2026-12-31/bin/walks.sh OUT stage:page:page ...` with `SAVES=` a folder of saves you make for the new stages (`GUNDAM_STAGE_FIXTURE_STAGES`, `tests/kit/stage_fixtures.gd`).
- `python3 game/workshop/tools/run_regressions.py --plan`, then only the cases that touch what you changed. No full run, no `run_diagnostics.py`, no renders.
- Never loosen a check or raise a timeout.

## Rules

- Accepted machines keep their look and controls: gantry, crane, foot, leg and hip rigs, the engine cart and service bed as engine 1 uses them.
- Generated files are written by their generators only, in the order the handoff gives; after them `author_leg_prototype.py`.
- New text follows AGENTS.md and is listed in the playtest checklist in the same commit.
- Never push. Commit after every slice and keep the handoff current: the weekly quota may end in the middle. Commit messages end with `Co-Authored-By: GPT-6.3 Astra <noreply@openai.com>`. No personal names, email addresses or home paths in committed files.

## Handoff

`design/game/handoff/swarm/BE2-handoff.md`: what is playable from which stage, the two decisions and why, checks run with results, what is left, traps for the next one.
