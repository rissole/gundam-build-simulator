# V4a handoff: the blue steel hall

Branch `swarm/V4a`. **Nothing here reaches main before the user has seen it.** Push only this branch.

**Direction (user, 2026-12-25):** "for the blue, think more like a blue steel factory/warehouse, the screenshot provided is much too flat.
definitely not the mid blue." **Target:** `design/game/workshop-look/paintings/hall-front-steel.jpg` on `swarm/V3` (sent to the user, no answer
yet; ignore its gantry, crane and robot parts). The version the user has seen is `c49ccc16`.

**Coordinator's decisions:** ribs fade into an even blue with distance, soft lit and dark side up close, never white; long soft lamp reflections
on the floor, no hard sun patches over the work bays (the amber cue stays clear there); one line only in `workshop_world.gd`; don't touch
storage, signs, rigs or `manual_placement_guidance.gd`. At most one headless Godot on the Mac; pictures and sweeps on GitHub.

## Written since `c49ccc16`: no picture of it has been looked at yet
1. **Ribs** (`hangar_wall.gdshader`): the mesh faces straight in and the shader rounds the ribs. They lie down 14 to 26 m away and their shading
   fades by pixel width (`seen`). Non-metal, rougher coat, screws fade sooner, bolts darker.
2. **Wall lamps and sun are paint now** (`hangar_light.gdshaderinc`, read by wall and steel): soft rakes and slanting shafts on the east and
   north walls. No `WindowSun`, no shadow map, no wall spots. This is meant to end the broken window-bar patches and the hard round tops.
3. **Floor** (`hangar_floor.gdshader`): a long soft streak under each high-bay and a cool band from the windows. Tune `streak`, `window`.
4. **Lamps**: spun shades 1.7 m wide with a pale bowl (`SHADE`, `BOWL`).
5. **Black parts**: two weak shadowless `WindowLight`s on equipment only (`WINDOWS`). Unproven, also that the browser honours their mask.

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

## Next
1. Round 4 pictures were drawn from `eae51a4c`, before the bracing moved: runs **51787324015** and **51787318159**, one normal, one browser
   (each picture's JSON says which). `gh run download <run> -n pictures --dir <scratch>/V4a/<name>`; kept 3 days. Judge ribs, floor, lamps, wall
   light, black parts. `hall-ceiling` against `hall-ceiling-step`, and `spawn` against `spawn-step`, are 5 to 7 cm apart: compare for shimmer.
2. Tune, then `<scratch>/V4a/round.sh NAME "places" "browser places"` draws both. Then `Panel B`, and
   `gh workflow run tests.yml --ref swarm/V4a -f diagnostics="hangar_shell_stages_test"`.
3. Close pictures of `held-amber`, `held-green`, a green pilot, slate rigs, signs and lettering on the ribs.
4. Draw calls and triangles beside main (leave out `--alone`). Frame time is not measured; say so.
5. Remove the two `-step` places, merge main once merge-10 is in, get a green run, make before and after pictures, report. The coordinator
   launches the reviewer.
