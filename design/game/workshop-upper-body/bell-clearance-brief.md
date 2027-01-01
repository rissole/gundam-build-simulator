# Bell stock and turnover verification for Astra

Run in an isolated checkout containing the candidate bell placement and BP5 rig geometry. Use Python 3, local data and headless calculations only. Write only `design/game/workshop-upper-body/bell-interference.py` and `bell-interference.md` alongside it. No edits to game files, art, tests or manifests. No Godot, Blender, screenshots, network or commit.

## Question

Can the existing hook and mobile platform serve both bells while all stock is present from the start? Verify the proposed positions independently before Integration changes the shared layout. Report any interfering pairs with a witness position and a small proposed correction. Keep the hand-authored restraints, floor limits and all earlier machines intact.

## Inputs

- Use metres, Y up, X east and Z south. `game/workshop/tools/workshop_zones.py` provides `load`, `world_box`, `units`, zones and the gap rules. Read the game layout it loads in memory. Overlay `game/workshop/tools/bell_lip_storage.py` in place of the old skid. Earlier homes and hook trips are in `bell_storage.py` and `bell_crane.py` beside it. Use the six pads, proposed turntable, both cradle bounds and platform stops from the new module.
- Take BP5's loaded and empty turnover frames from `design/game/rig-redesign/bell.py`. Check the finished right bell waiting during the second bench build and transfer. Use the registered GLB vertices from `game/workshop/assets/boosters/rest/booster-rest.json` and the listed models. Do not assume that a node's local axes are the bell's axes.
- The rider deck is supplied by `game/workshop/assets/crane-hook-platform.glb`. Resolve its collision empties as in `scripts/crane_ride.gd`, including the thinner floor, rider, hanger, attachment and boarding. Use `scripts/service_crane.gd` for the bar, magnets, ropes and the .001 m sweep margin. The top hook cable stays vertical to 23 m. Check rides in both directions before retention. The foot cradle rack remains in place after its load leaves. The bell table deploys after both engines are ready. Read the actual bed and cart footprints in `workshop.engine_bed` and `workshop.engine_cart`. Both engines stay on carts.
- Use the real tapered body, rear ramp, basket, controls and rider in `game/workshop/scripts/mobile_work_platform.gd`. Keep its drive and turn rates. Check the move from parking, both approaches and a return. The hand trolley starts at (8.15, −.58) and can be moved first. Include the occupied cart at its new position. Never remove a shelf or assume the player can pass through it.

## Deliver

Read current sources on each run. Print minima by task and obstacle, fail on penetration, and document intentional bearing contact separately. Check the earlier spine foot, chest stock, pauldron and compact backpack loads passing the new skid. Test earlier table trips at the new position. Include a seated, lifting and fully turned bell, an empty yoke return and both loaded cradles. Name gaps below .10 m, distinguish a sampled path from a guaranteed bound, and name any unsupported assumption. List the required live stage checks separately. Keep the report to one page with exact commands and no local paths.
