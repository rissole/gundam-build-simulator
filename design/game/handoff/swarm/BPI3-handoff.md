# BPI3 booster chambers: handoff

Worktree `.claude/worktrees/BPI1`, branch `swarm/BPI3b`. Slice one (the chamber rings) is on main since `2a726aa8`. Slice two (the flares) is built and tested, not reviewed.

## Do this first

1. Merge main into `swarm/BPI3b`. The rings' code is the same on both. Expect conflicts in the playtest checklist (the question about the stand's arm moved to STEP 1), this page, and generated files: run their generators again, in the order under slice one.
2. Push, and read GitHub's run. The last full run, 52425792722 on `9eb4ae67`, failed only `shelf_aim_deep_test`. That is mended: H-10035's drawer hid the inlet elbow from the side, and the count now has the flare's three shelves.
3. Order the pictures: `look_shots.py photograph --out DIR --only flare-bed flare-screws flare-spokes flare-armour flare-done`. Run 52424331149 drew only `flare-bed` and `flare-done`: the other three asked for a workbench stand, and now have places in the hall.
4. Tell the coordinator the commit, for a fresh review.

## Slice one: pages c1 and c2 of both chambers

- Stage "Booster chamber rings", `./play.command -- --stage=booster_rings`. Four pages: Screw ring and Wedge ring, for ring 1 on stand G and ring 2 on stand H of Workbench 4.
- Sources: `tools/author_chamber.py`, `chamber_storage.py`, `chamber_crane.py`; then `author_workshop_blockout.py`, then `author_lettering.py`. `restraints` in `workshop-layout.json` is kept by hand.
- The catch is `scripts/ring_catch.gd`. It has a say in how the ring turns (`work_stands.gd` MACHINES), like the pump:
  - Turned within 0.3 rad of level once the catch is proved and the dowel is in, the ring catches level and holds still for the crane.
  - With the wedge ring only resting on the dowel, the pair spins and never tips, so a click brings each far screw round. Nobody walks round the bench.
  - Bolted, it turns any way.
- The wedge trips' landing lamps stand on the bench top's front corners (`landing_lamps`).
- Any build with its own workbench stand is cued where it lies (`manual_placement_guidance.gd _bench_build`), with no list of builds.

### After the review of `9c0323df`

- **Pickup marks** lie on the load, for every lift (`scripts/lift_marks.gd`): the shared cue takes the magnets' points and finds the load's own top there or close by. A point with no load near it gets no plate.
- **Wrong stand:** "Use stand G", with that stand lit, for any build with an `only_station` (`workshop.gd own_place`, `work_stands.gd send`).
- **The ring's lifting gear** is in `scripts/ring_shoes.gd`; `ring_catch.gd` is the lift's rig adapter, like the arm rig. The crane keeps two general things: the adapter calls it already had, and `level_contact` in the task data (a load that may touch its rests and its seat only straight over them).
- **Refusals light what comes next:** the pull, else the place of the ring's next piece. The wedge ring's page opened with the catch untried shows the pull, and no level place.
- **The screw ring was dark on the bench** because K.Steel mirrors the dark hall; its shelf in aisle 8 is outside the hall's reflection probe and mirrors the bright painted sky. It is K.Machined in the game now (`author_chamber.py BRIGHT`), as the calf engine's works are.
- **The stand and the low bed are WM1's models** (`WM1-handoff.md`). `scripts/ring_stand.gd` holds the ring: the yoke goes round with the arm, and the arm comes back to the player's left when the ring is level. `chamber_storage.py bed()` hides the boxes and lists the kit models in the layout's new `models`, which `workshop_blockout.gd` draws; any later stand can use it.
- **Measured in the game:** changing sides takes 0.2 s. For ten frames the arm's bearing stands off the yoke, by 0.08 m with the ring tipped 9° and 0.58 m at 69°. In 3,834 ways to hold the ring with the knob in sight, the arm never hides it; the cradle or the yoke does in 92, mostly from underneath, and turning the ring by at most 30° always shows it again. Nothing a page asks for is hidden, and the crane's lifting gear is clear of the stand.
- `render_part_images.py` now knows K.Machined, K.Milled and K.Cast. Sixteen of the calf engine's pictures would come out lighter; they are left as they are.

## The left leg's cue cases, split with slice one

- Seven cases instead of eight. `_4` to `_7` start from `left_leg_lugged`, a save made once at page 22 (`tests/kit/stage_recipes.gd`). All 58 pages are in exactly one range.
- `tests/case_seconds.json` has the times of GitHub run 52421558852. `chamber_bed_test`, `chamber_haul_test` and `cue_booster_chambers` have none yet: `python3 game/workshop/tools/ci_seconds.py <run id>` adds them after a green run.

## Slice two: pages c3 and c4 of both chambers, on `swarm/BPI3b`

- Stage "Booster chambers", `./play.command -- --stage=booster_chambers`, after the chamber rings and before the backpack. Four pages: Flare and Armour ring, chamber 1 then chamber 2.
- Same generator chain as slice one, with `render_part_images.py` before `author_lettering.py` for new pieces. That script also redraws calf engine pictures that differ from main's: put those back.
- The flares stand on the low bed from the start, on six pads each. They are parents on a support (`chamber_bed_1`, `chamber_bed_2`), as the chest base is on its lift, so hands can't lift them and the crane can take them for page c15.
- The player works from the bed's two long sides. Each flare has eight screws, spokes and armour screws all round, and the aim points of the rings lie on the rim to the east.
- Aisle 8: BP-160 and H-10035 in the west drawers (H-10035 to the right, or it hides the inlet elbow from the side), BP-161 in its own rack, BP-159 on the next shelf, BP-158 on the east side.
- The bed and its stools are WM1's models here too: six of the same stools under each flare, at radius 0.425, where its foot is flat from 0.392 to 0.475. Steel and frame pieces show K.Machined and K.Cast (`author_chamber.py BRIGHT`).
- Finished work that its bench keeps for a later step offers no "E Carry" (`targeting.gd _done_and_kept`), for every bench.
- Flares aren't stock: they are counted as `parents` of `chamber.json` in `robot_content_test`, `core_parts_test`, `parts_hall_test` and `review_rules.py`. Later parents need nothing more.
- `chamber_haul_test` walks both wide rings from aisle 8. The parts trolley parks across WB3's way at z -0.22, so the walk goes west at z 0.5.

## Next: c5, the cooling jacket

It drops between the fuel ring's teeth and turns 30° under them by hand, then two screws lock it. That needs a hand turn on a build that isn't on a workbench stand (`work_stands.gd` only turns work hung there). Read page 5 in `design/torso/backpack/parts/chamber.md` and `bayonet()` in `chamber.py`. A model that is only on `swarm/M7` is copied by path and scanned with `game/workshop/verification/paused-bpi1/swarm-check-private.py`; that branch is never merged or pushed.

## Dead ends

- Stepping round the bench for the far screws: replaced by spinning the ring.
- Letting the levelled ring spin before the wedge ring lands: the crane's route has one exact seat, so the ring holds still.
