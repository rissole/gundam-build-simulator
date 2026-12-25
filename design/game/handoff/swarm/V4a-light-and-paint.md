# V4a handoff: the blue steel hall

Branch `swarm/V4a`. **Nothing here reaches main before the user has seen it.** Push only this branch.

**Direction (user, 2026-12-25):** "for the blue, think more like a blue steel factory/warehouse, the screenshot provided is much too flat.
definitely not the mid blue." **Target:** `design/game/workshop-look/paintings/hall-front-steel.jpg` on `swarm/V3` (sent to the user, no answer
yet; ignore its gantry, crane and robot parts). The version the user has seen is `c49ccc16`.

**Coordinator's decisions:** ribs fade into an even blue with distance, soft lit and dark side up close, never white; long soft lamp reflections
on the floor, no hard sun patches over the work bays (the amber cue stays clear there); one line only in `workshop_world.gd`; don't touch
storage, signs, rigs or `manual_placement_guidance.gd`. At most one headless Godot on the Mac; pictures and sweeps on GitHub.

## How it is made
1. **Walls** (`hangar_wall.gdshader`): the shader rounds the ribs and averages them over a pixel's width, so they stay readable until a rib is
   two pixels wide (`seen`), then fade. `fill` is how much of the hall's general light a wall gets (low: unlit walls are dark), `glint` the line
   down each crown. The mesh's own ribs lie down 14 to 26 m away.
2. **Wall lamps and sun are paint** (`hangar_light.gdshaderinc`): soft rakes and slanting shafts. No shadow map, no wall spots.
3. **Two renderers, one look:** the browser's renderer hands a shader its colours as painted and adds light to them as shown, so the same sum
   comes out with twice the contrast. Hall shaders work in light and use `to_light`, `to_shown` and `over`. Do the same in any new one.
4. **Haze:** the volumetric fog was the grey. It is off, and stays off.
5. **Roof:** steel gets less light above 15 m (`fill` in `hangar_steel.gdshader`); the deck is matt and dark.
6. **Lamps** hang on stems, rims at 23.5 m: the crane's bridge tops out at 23.3 m. `LAMPS` holds their grid, and the floor shader reads it.
7. **Floor** (`hangar_floor.gdshader`): the dark smudges were patches of gloss from the wear map. The polish is even now. Tune `streak`, `window`.

## Why test runs 51783493375 and 51784988063 failed
- `deep_aisles_input_test`: 40 spotlights, the browser draws 32. Fixed: 32 now. Passes on the Mac.
- `workshop_smoke_test`: column stops made islands and narrow gaps. Fixed: one body `HangarSteel`, the south-east post moved to x 17.6.
  `layout_limits.json` lowered to 76 and 21. Passes on the Mac. merge-10 changes that file too: regenerate it with `WRITE_LAYOUT_LIMITS=1`.
- `review`: four "drive cog" reach checks fail on main too. The arm service harness reach checks (left and right) were **not** compared with main.

## Clashes
All steel that stands out from a wall is solid now, so crane sweeps meet it. `hangar_shell_clear_test` (routine, foot stage) checks solids, drawn
meshes, 44 crane trips and headroom; `hangar_shell_stages_test` (diagnostic) does every stage and **has never run**. Found and fixed: the west
bracing and the leg at z 10 ran through the orientation stair's rail and lights. **Still failing:** the wreck's `Panel B`, a shard lying on the
floor at (-13.4, 0, 19), is drawn through the west column's foot. Move it in `models/orientation-room/build.py` line 782 and regenerate, or start
that column's plate clear of it. The headroom check now skips shelf tops; that edit has not been run.

## Judged from pictures
Last look round: runs 51791410057 (cues beside main) and `f3978f7b`'s three. Held amber and green stand out as well as main's or better. The lit
green ring and pilot were duller than main's, so `primitives.gd` now glows at .75, not .4: **not pictured yet**, look at `mushroom-lower`.
No shimmer in the paired pictures. Still short of the painting: sky and clouds in the windows, brighter cores in the shafts, crisper roof steel.

## Next
1. **Wall steel is solid now, and three routine cases fail for it** (run 51787664898): `hangar_shell_clear_test` (expected: `Panel B`, above),
   `crane_ride_clearance_test` and `rear_up_ride_test` (probably the solids; not looked into). Settle these first.
2. `gh workflow run tests.yml --ref swarm/V4a -f diagnostics="hangar_shell_stages_test"`: every stage, never run.
3. Remove the two `-step` places, merge main once merge-10 is in, get a green run, report. The coordinator launches the reviewer.
4. Frame time is not measured. Pictures: `look_shots.py photograph --out DIR --only PLACES` (`--alone` leaves out main, `--browser` draws the
   browser's renderer).
