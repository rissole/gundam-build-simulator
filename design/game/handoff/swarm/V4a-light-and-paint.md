# V4a handoff: the blue steel hall

Branch `swarm/V4a`. Push only this branch.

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
   Within two metres of the player's feet the streaks spread out and fade.
8. **Yellow on the floor** is worn, `marking` in `platform_kit.gd` ROLES, so the amber cue outshines it. Bay lines and the hall's aisle strips are
   `floor_line()` on the floor's layer: on layer 1 they took the equipment's window light too. The foot pit's edge and the rigs' floor bands are
   in their rig's one mesh, so only their paint changed. Safety yellow lying flat bleaches in the browser: it adds the key after the colour curve.
9. **Kerb** (`KERB`, .5 m): ribs come down to it on every wall. What hangs at eye level has a flat plate behind it (`_plate`).
10. **Bolts**: six sides, in blocks, drawn within 16 m. The dressing was 94.3k triangles, 51.9k of them bolts; it is 61.9k and 19.5k.

## Clashes
All steel that stands out from a wall is solid, so crane sweeps meet it. `hangar_shell_clear_test` (routine, foot stage, 3 s after boot) checks
solids, drawn meshes, 44 crane trips with their ridden platform every .1 m (the game's own sweep and shapes), both lifts' and the leg rig's
travel, and headroom; `hangar_shell_stages_test` (diagnostic) does all 25 stages.
- **Found, not from this branch: a rider can't fetch the right arm.** On `right_arm_store` the deck hangs 3.95 m east of the hook, so at the
  pickup (hook x 23.4) it is at x 27.4, outside the east wall (25.85): "The crane hits the wall. Send it back." Same with the wall steel off.
  Its `side` in `workshop-layout.json` needs to look west. The test names it in `THROUGH_WALL`; `crane_ride_clearance_test` misses it.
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
Reviewed 2026-12-26 ("merge after fixes"); the fixes are in. Frame time is not measured. Pictures: `look_shots.py photograph --out DIR
--only PLACES` (`--alone` leaves out main, `--browser` draws the browser's renderer).
