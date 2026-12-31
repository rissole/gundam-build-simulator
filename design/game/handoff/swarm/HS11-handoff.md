# HS11 · Head through page 98 · hold merge
Pause here for chest and power core. Resume from this branch. No pages after 98 were added.
- 93ea18998 merged 7bb201f1d and regenerated layout, lettering and catalogue. bba83cf6c checked 139 mirrored camera seats, both screw sets, cup location and nine supports.
- 17943f719 moved the bridge jig 40 mm outboard. b30955316 kept the finder grip reachable. b038bf2e8 exposed the upper drivers and corrected pages 72–73.
- a967c5f75 seated both jaws on the folded lip. a53f1f853 added the empty return, loaded trip, delayed grip and shelf advance, save restore and driver offset.
- dd894429f, 0ef0a03e0, f7bd728cc and df0d469b4 split long rows into cases, checked coverage and pooled fixture chains.

## Evidence and remaining work in order
Pictures and logs live in `$SWARM_SCRATCH/HS11/`. Headless projections show geometry. Live shading, player judgement, free swing and individual hand clearance remain unverified.
1. `stock.jpg` shows the return, lift, turn and delivery. In [supply](../../../../game/workshop/scripts/head_motion.gd) refine the final 10% of guard entry before merge. Keep accepted steel unchanged.
   `hook.log` clears 26 hooks and 22 loads. Both HD-102 hit HD-112 near 95%. Both HD-101 touch HD-111 and HD-570 near 97–98% (`dense.log`). Resample both sides, then replay 77–78 including a mid-crossing restore. Keep the shelf still and grip unavailable until arrival.
2. `rails.jpg` keeps rails visible through carry, cropping the far camera edge at the end. `path.log` clears 225 samples from rest through mast with one grip envelope and approximate leads. Keep the 25 mm bench margin.
   `brow.jpg` shows the jaws on HD-221 through slide and first screw, released after screw two. `compare.jpg` pairs references with the bridge and page 98. Screws and trim read more faintly. Mask, face and crest are later work.
3. `review.log` failed seven first-eye references. [Review rules](../../../../game/workshop/tools/review_rules.py#L219) read only the first literal in the conditional [drive assignment](../../../../game/workshop/scripts/eye_drive.gd#L30). Both IDs are registered in [equipment](../../../../game/workshop/scripts/equipment_factory.gd#L55). Make each branch assign its literal explicitly and rerun `python3 game/workshop/tools/run_review.py --no-regressions --no-geometry origin/main...HEAD` from root. Use the serial scratch wrapper while under packet restrictions.
4. `summary.txt` records 123/124 named cases passing across serial runs. Runner contracts failed cold starts only. Worst projection 879.3 s against 780 s. Even the lower bound exceeds capacity (65,838 vs 62,400 worker seconds, `bounds.log`). Keep limits. Verify split durations on CI including older tub and brow cases. No full sequence run.

## Run, change and check
From root run `./play.command -- --stage=head_skull` (Head skull), substituting `head_second` (Second eye) or `head_bridge` (Sensor bridge). See [stages](../../../../game/workshop/assets/build-stages.json) and [chapters](../../../../game/workshop/assets/manual-chapters.json).
- Match [build rows](../../../head/parts/build.csv) to [skull](../../../../game/workshop/tools/author_skull.py), [eye](../../../../game/workshop/tools/author_eye.py) or [bridge](../../../../game/workshop/tools/author_bridge.py). Update [hoist](../../../../game/workshop/scripts/head_hoist.gd), [bridge motion](../../../../game/workshop/scripts/bridge_motion.gd) and [fixtures](../../../../game/workshop/tests/kit/stage_recipes.gd) together.
- From `game/workshop` run in order, with Godot imports in a scratch copy using scratch HOME. Sync generated files into that copy before each import.
```sh
python3 tools/author_head_parts.py
python3 tools/author_eye.py
python3 tools/author_workshop_blockout.py
"$GODOT_BIN" --headless --import
python3 tools/author_lettering.py
python3 tools/render_part_images.py --eye-only
"$GODOT_BIN" --headless --import
```
Omit `--eye-only` for a merged catalogue. Check [case names](../../../../game/workshop/tools/cases_head.py) and include every split for the changed page.
`python3 tools/run_regressions.py --jobs 1 --only head_skull_77_left_input_test head_skull_79_input_test head_bridge_95_input_test cue_head_bridge_95`
Record wording and player findings in the [checklist](../../robot-workshop-playtest-checklist.md).

## Later brief · missing stock, controls and paths
Extend [stock](../../../../game/workshop/tools/author_head_parts.py) beyond 98, [stand bays](../../../../game/workshop/assets/head/stand-bays.json), [stand](../../../../game/workshop/tools/author_head_stand.py) and [shelves](../../../../game/workshop/tools/chest_storage.py). Allocate separate bench rests and hoist pickups. Count borrowed HD-303 and HD-208 once.
- 99–101 bench coupling ring and neck plug. Reuse push-turn detent and drive controls for the stand, lamps and fan.
- 102–105 build mask cheeks and faceplate strap on separate supports. Follow [hinges](../../../head/parts/face.py) for 106–109. Hoist faceplate first, opened 95°, clear in front then onto right HD-303 pins. Bring heavier mask outside onto HD-315. Support each until retained. Fit stop rod, close faceplate by strap, then mask by left cheek to left catches.
- 110 hoist HD-206/207 roof, reach driver and quarter turns from mobile platform. 111–113 provide long rests for blade core, rear skin and yoke.

## Questions
Can integration reduce repeated cold fixture work or redistribute it across CI jobs within the existing limits?
