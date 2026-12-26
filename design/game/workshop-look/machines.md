# Workshop machines

Read [workshop state](../workshop-state.md) for current gameplay, [kit](kit.md) for dimensions and [paintings](paintings/) for the approved forms.
The player chose blue steel, the lettering and the crane pad. The accepted wall colour is the darker **slate** revision.
Storage, signs, rails and deck edges passed review. Preserve the revised shutter, struts, hoist pivot and hip grip.
A model sheet establishes form. Use the in-game views for visibility and the [playtest checklist](../robot-workshop-playtest-checklist.md) for player findings.

## What a finish may change

* Keep the working parent, axes, origins, travel, stops, gaps, routes, control centres, reach and collision shapes. Reuse the entire moving transform.
* Preserve sight lines from working positions to parts, pins, ghosts and cues through the full movement. Check both legs and the hip.
* Replace the old drawing completely. Key by equipment ID and size across stages. Keep a separate mesh for each independently lit or moving member.
* Use `rig_kit.gd`, `rig_builder.gd`, `platform_kit.gd` and `rig_finish.gdshader`. Fold palette colours into one surface and share the mesh by kind.
* Frame slate is `#5D6A78`. Use yellow for moving or warning edges, amber only for cues and the teleporter. Add no shadow-casting lights.
* At a detail switch test both silhouette and colour, including fittings. Keep full-size fasteners visible. Check either side of the switch in the same light.
* Follow AGENTS.md for text. Use physical plates, no floating signs, one fact per place. Preserve accepted wording and short actionable refusals.

## Machine index

Game paths start at `game/workshop/`. Scripts below live in `scripts/`. Model names without extensions are GLBs in `assets/rig-kit/`.
Workshop Blender files live in `models/workshop/`. Triangle counts for GLBs are source totals before instancing, separate from the scene limits below.
Test names in the index take the suffix `_test`.

### Lettering, drawers and parts hall

* `hud.gd`, `manual_panel.gd`, `action_bar.gd` and `screen_icons.gd` use B612 at 12, 15, 20 and 26, two weights, drawn icons, deep slate and cream selection.
  Keep the part beside STEP n OF m, one goal, wrapping procedure buttons and any row or caption that adds a number or quantity. Run `manual_panel` and `workshop_smoke`.
* `primitives.gd` and `card_sheet.gdshader` use Saira Condensed for engraved plates and cards, Saira Stencil One for worn paint.
  Whole aisle numbers, 8.4 m HIP and 20.6 m ROPE ACCESS. After import run `python3 game/workshop/tools/author_lettering.py`, then repeat with `--check`.
  Keep 445 cards on 12 sheets, range 14 m, names at 20 mm, smallest bank numbers only. Check numbers from 1.5 m. Keep lamps clear of lettering.
* `part_storage.gd` uses `storage.py` (S1 uprights, bay_shell, end_panel_60, bank_body, cabinet_*, front_*, deck_*, clip_200) and
  `holders.py` (S2 divider_166, bar_*, rack_arm, rack_strip and stands). Common sizes and checks live in `workshop.py`.
  Slate fronts with rubber pulls, cream cards and strip lights. Budget about 100–150k triangles per aisle. Keep 25 mm drawer proxies for aim, glow and outline.
* Keep all 167 bay addresses, neighbours, counts, first-rail notches and PV offsets. Author layout through `tools/author_workshop_blockout.py` and verify with `--check`.
  Limit storage layout adjustments to 200 mm. First aim at every card must work. Check direct part picks in every aisle against main.
  Cull only enclosed stock with all sight rays through a real back. Transform the local offset as `shell * (Vector3.FORWARD * .30)`.
  Run `parts_hall`, `core_storage` (including distant_colours), `manual_pickup_cue` and `parts_trolley_floor`.

### Gantry, lifts and access

* `gantry_dressing.gd`, `gantry_mesh.gd`, `gantry_mast.gd` generate the screw drives, cable runs, feet, bolted joints, rolled knees, hinges and rails.
  Keep generated access steel below 30k triangles. `gantry_finish.gdshader` finish 5 has chip-free tread and a fine grid fading to dark at distance.
  Keep 40% nosing, full-distance anchors, clear wing ends and the 361-angle guard sweep. `workshop_access.gd` retains the mushroom station
  (`models/gantry-button/build.py`, `assets/gantry-button.glb`, 2,792 triangles). Run `gantry_layout`, `gantry_dressing` and `workshop_surfaces`.
* `grip_finish.gd` fits `hip_grip.py`'s 14 grip_* meshes (7,264 triangles) to 39 members. Slate arms, steel journals, yellow jaws, graphite pads.
  Right bosses, fingers and closed keepers turn 180°. Keep the 32 mm keeper bore on the pin axis. The four ribbed handles release locking pins.
  Preserve separate silver dowels and moving cues. Check open, moving and closed with `gantry_grip` and both hands in gantry-jaw.
* `lift_finish.gd`, `lift_distance.gd`, `work_access_lift.gd` and `lift_shelf.gd` use `lifts.py`'s 13 lift_* models (exclude lift_buttons).
  Fixed guides, cars, carriages, side and rear gates, shelf, upright and pad. Slate tread and channel, steel track, yellow rails and sill.
  Under 39k triangles per lift including links. At 12 m simplify wire, rack and chain. Update moving links only. Keep controls in `control_finish.gd`.
  Run `lift_landings`, `access_lift`, `wide_elevators`, `gantry_layout` and `gantry_dressing`, including cargo without a shape as its first child.
* **Open landings, accepted.** Both ground stops hold. All four vacant upper stops allow a fall of about 1.02 m in 52 ticks.
  All six calls work. At 8.4 m left the rail masks the centre, so retain edge targeting within the existing cone and reach.
  **No landing gates (user, 2026-12-26).** The landings stay open: don't propose or build gates.
* `hoist_finish.gd` fits `hoist.py`'s 12 hoist_* models (6,040 triangles) to piers, davits, rear booms, clips, reel hangers and recalls.
  Ochre flanges over slate webs, steel roller and bearing faces. Preserve the shared 650 mm fork section. Reels simplify at 12 m.
  `rope_access.gd` owns line, gate and hook. Keep the original clip centres and input. Run `rope_access` and `keeper_rope_input`.

### Crane, platforms and stores

* `crane_teleporter.gd` uses `crane_teleporter.py` → crane_teleporter (15,868 of 16k). Keep amber glass, waist rail, single button, duct and landing.
  Keep the pad at (7.4, 23.6), yaw 195°, and shared landing marking. Run `crane_teleporter` and `crane_teleport_input`.
* `crane_finish.gd` generates girder, trolley, cables and hook block. `control_finish.gd` shares key caps, wheels, pods and brackets by shape.
  Keep steel and yellow, arrow silhouettes, tilt, travel and hook/load clearances. Use the hall and crane budget below.
  `crane_ride.gd` loads `assets/crane-hook-platform.glb` (2,632) from `models/crane-hook-platform/build.py`. Keep controls beside the rider.
  Run `crane_controls`, `crane_gantry`, `crane_ride_clearance` and `crane_pickup`.
* `mobile_work_platform.gd` loads `assets/mobile-platform.glb` (14,936) from `models/mobile-platform/build.py`. Keep graphite chassis, yellow arches and boarding gaps.
  `parts_trolley.gd` uses parts_trolley (13,952) from `models/parts-trolley/build.py`. Preserve slate decks, handles, wheel axes and load space.
  Run `mobile_platform`, `parts_trolley_look`, `parts_trolley_input` and `parts_trolley_machines`.
* `workshop_world.gd` fits `assets/fabrication-bench.glb` from `tools/author_fabrication_bench.py` (22,448 each). Preserve steel, orange collars,
  rubber grips, all 175 holes, clamp locations and 16 m profile. Check `workshop_surfaces` and `workshop_paint`.
* `low_stand.gd` uses S2 stand_foot, stand_post, stand_head, stand_tilt and stand_cup. Keep 18 posts, welded knees, flat baseplate seat and rubber pads.
  The five source shapes total 1,232 triangles before reuse and generated knees. `empty_stands.gd` stows seven skids with their 4 mm ties. Keep the 12 m profile, W7 placement and the welded `hip_rig_look.gd` waist rack.
  `workshop.gd` and `workshop_world.gd` share matt primer `#777978` only on head, pauldron, bearing and yaw placeholders. Detailed models keep their paint.
  Run `empty_stands` and `hangar_shell_clear`. Review thigh and LG-512 supports separately. Store jaw intersections remain a separate issue.

### Shared rig controls

* `rig_controls.gd`, `rig_clatter_bar.gd`, `foot_carrier.gd`, `rig_ram.gd` and `knee_ram.gd` use the kit from `models/rig-kit/build.py`.
  Source counts are brace_slide 1,212, clatter_bar 1,000, hand_wheel 1,492, palm_button 1,000, lift_buttons 1,416, ram_davit 1,072 and swing_ram 1,444.
  Preserve steel pins, yellow arms, rubber grips, lens centres, hand targets and independent cap motion. Run `foot_rig`, `leg_rig_controls` and `knee_ram_input`.
* `models/rigs/core/build.py` makes core_clamps (7,392), core_yoke and core_bridge. Keep steel covers and yellow arms on their pivot axes.
  `tools/author_core_parts.py` copies the three exports together. Run with `--check` after syncing, then run `core_parts` and `workshop_paint`.

### Hall and view budgets

`hangar_shell.gd`, `hangar_dressing.gd` and `hangar_surfaces.gd` generate rib returns, cable trays, truss cheeks, lights and the 2.25–23.75 m roller shutter.
Keep soft blue-grey ribs, grey-white highlights and the darker steel gaps. Lit wall S 0.30–0.38, max 0.45, mean V below 0.45.
Slate measured S 0.35, max 0.41, V 0.32. Only the two hip task lamps skip the rear walk. Check rope-rear, windows and shutter.
The kit's hall and crane target is 45k triangles. Compare draw calls and triangles in affected views before and after. **Hall-front maximum 760,000.**
Reference foot-stage headless estimates after hall detailing, in calls / triangles, are hall-front 1,202 / 758,817, gantry 434 / 144,492,
gantry-deck 293 / 98,831 and roller-door 644 / 211,098. Verify presentation separately in the [camera set](../../../game/workshop/tools/look_places.json) against the [view brief](../handoff/swarm/V0-look.md).

## Rebuild and verify

From the repository root run `blender -b --factory-startup --python-exit-code 1 --python PATH` with the generator above.
Use `models/workshop/` for the workshop scripts. Copy only matching changed GLBs from the generator's adjacent `output/` into `game/workshop/assets/rig-kit/`.
Platforms, mushroom and bench generators write directly into game assets. Review any Blender scene changes separately.
Count with `pgrep -x Godot` first. At most two Godots on the Mac. Use one local worker and wait when both slots are taken.

```sh
"$GODOT_BIN" --headless --path game/workshop --import
python3 game/workshop/tools/run_regressions.py --jobs 1 --only workshop_paint_test workshop_surfaces_test
```

Run the relevant cases above with the same runner. Full tests and the every-stage check run on GitHub.

### Shared-face checks

`workshop_paint_test` checks same-facing triangles of different paint within 0.5 mm sharing over 1 cm², including generated distant meshes.
Recess the lesser face 1–3 mm. Preserve the working face, mounts, pivots and travel.
Both rig generators accept model names after `--` to limit exports, for example `-- core_clamps`.
Reimport and run `workshop_paint` (zero shared faces, no exceptions).

Hall colours (user, 2026-12-26): the dark slate walls are accepted, don't change them; the floor stays darker than the walls (`PAINT.floor` in `hangar_dressing.gd`, lamp streaks in `hangar_floor.gdshader`).
