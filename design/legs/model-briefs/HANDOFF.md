# Handoff: leg model briefs 4–6

Delete this file once briefs 4, 5 and 6 are accepted. Base commit: the one that adds it.

## State

- **Step list:** 114 steps, 629 objects, checker passes. Edit `gen_leg_steps.py`, never the CSVs.
- **Brief 4:** being modelled. Its cylinders stand straight while the sheet's lean outwards.
- **Brief 5:** ready to run once brief 4's `knee-drive.blend` is accepted. Both fit checks, both exports, paths, tool space and knee bend pass on the mock-up.
- **Brief 6:** not written. Only routes were tried.

## Next

**Brief 6,** then the final report. Fastener numbers start at H-12030__023, H-12040__037, W-12__061. H-24070__009–020 stay unused, so later numbers don't move. Hose ends must stand 0.10 m out of the lower engine's ports to be seen. Ask the user, through the coordinator, whether the lift chain may also raise the leg (recommend yes; see `../turnover.md`).

## Decisions

- The lower knee brackets go on at 45°, from behind and outside, after the cradle; clear from 30° to 60°. No shape, part or step-order change.
- One cylinder model fits both sides: cylinder 2 is cylinder 1 turned 180° about its axis, so keep it symmetric front to rear.
- Eye pin LG-P95280, not P95400: 400 mm would run into the knee guards.
- The rod's lock-collar arm sits outside the gland's radius (out 0.093–0.115), so the index rail stays on while the knee bends.
- Brief 6 routes that tested clear, all Ø20–26 mm: LG-501 leaves the block forwards, passes the clamp at (0.441, 0.17, 7.05), turns the rear inner corner and enters LG-500's +X end at Z 7.046/7.074. LG-503 and LG-510 go round at Z 7.82–7.87 by the clamp at (0.321, 0.03, 7.90), down behind LG-242, then by the rear clamp at Z 7.13 to the channel at Y -0.452. They used the old cylinders and lower ports, so retest.
- Ring bolts: seats raised to w 0.115 on bosses, LG-H24100 bolts, hanger rails (C05) after E05. Above w 0.115 the bosses stop the V-band closing; below 0.10 the cradle hides the heads. F22 has the comparison.
- Rigid lines come off along +X, so they must stop above the cylinder tops (now about Z 6.66).
- The cable guard goes on after V10 and V12, or it hides their joints. Not yet in the step list.
- LG-505 must stay under Z 4.529 behind Y -0.825, where the shroud is. Shin clamp holes are at the land centres, so the harness runs 30 mm to one side.
- LG-200 is at Y 0.92–0.95 in front of LG-250, so the coupled U-loop stays behind Y 0.89 below Z 8.45. Its length came out near 1.45 m against the 0.95 m in the hip notes: unresolved.

## Dead ends

- Eyes at Y -0.500, Z 6.400/4.300: only 50° of bend and a move under the crown.
- A closed band or V-band can't pass the bell.
- `fit_check.py` without `hosts` misses the drilled shin and spar.

## Scripts to reuse

In `/private/tmp/claude-501/s/291210374913/scratchpad/v2/`, run from its `repo/` folder: `knee.py` (builds the brief 4 mock-up), `run5.sh` (all its checks), `unit.py` (drop and bend), `run.py` and `r2.py` (hose routes and clearances). `k_probe.gd`, one folder up, measures reach. In `../brief4/`: `run6.sh` (every brief 4 check and export), `room.py` (wrench room, pin paths), `eyes.gd` then `sight.py` (reach and sight past the leg's own parts). In `../brief5/`, from its `repo/`: `mock.py` (both engines, raised rings), `run.sh` (every brief 5 check and export), `final.py` (sight). `brief4/eyes.json` also holds eyes at |X| < 0.8 that aren't on a walkway: leave them out. Copies of all: `~/.cache/gundam-tools/leg-mockups/`.

## Read

- This folder: `04-knee-cylinders.md`, `05-thrusters.md`, all; `03-spar.md`, the table under "Spar LG-120-L"; `01-shin-and-calf-stays.md` lines 60–80; `README.md`.
- `design/game/build-checks/gen_leg_steps.py` lines 45–150 and 220–305; `check_leg_steps.py` lines 100–190.
- `design/legs/build-audit.md` lines 130–170.
