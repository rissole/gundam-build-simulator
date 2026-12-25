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

## Clashes
All steel that stands out from a wall is solid, so crane sweeps meet it. `hangar_shell_clear_test` (routine, foot stage) checks solids, drawn
meshes, 44 crane trips, both lifts' and the leg rig's travel, and headroom; `hangar_shell_stages_test` (diagnostic) does all 25 stages.
- **Engine cradle ride:** the ride's deck met the lacing of the west column at z -7. The lacing is .4 m wide now, as the runway column is.
- **The wreck's `Panel B`** lay in the west column's foot at z 19. It lies .19 m further in, between the column's plate and the crane base.
- **Not covered:** the foot rig's and the hip rig's travel. Carts and platforms the player pushes stop at the solids.

`layout_limits.json`: 74 islands and 21 narrow gaps; main has 80 and 25.

## Fails on main too
- `review`: four "drive cog" reach checks and the arm service harness ones, left and right, fail the same way on main.
- `models/orientation-room/verify.py` stops in `design/game/orientation-room/study.py` line 15: the crane's tasks and `routes.json` differ.

## Glow
The gantry button's ring is lit by `workshop_access.gd`, not `primitives.gd`: both glow at .75 now. Held green and the bench pads' edges, drawn
beside main in run 51795211761, are not too bright.

## Next
The user looks, then the coordinator launches the reviewer. Frame time is not measured. Pictures: `look_shots.py photograph --out DIR
--only PLACES` (`--alone` leaves out main, `--browser` draws the browser's renderer).
