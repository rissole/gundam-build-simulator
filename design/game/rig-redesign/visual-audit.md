# Rig visual audit: what the jigs, rigs and platforms look like today

2026-12-23. Covers every jig, rig and work platform from the foot build to the legs docked in the hip. The accepted gantry and the robot are left out.

## Conclusion

- **The rigs are untouched blockout.** Every jig, rig, panel and walkway is built from plain unbevelled boxes (12 triangles each): 41 for the foot jig, 141 for the leg rig, 30 for the hip rig. They use no models and no bevels, just 4–5 flat paint colours under one shared mottled texture. Only the mobile platform (the approved Blender model, 19k triangles) and the lifts (bevelled gantry-style mesh) look like designed equipment.
- **"Floating cubes" is literally true, and it is measured.** The probe found **64 visible pieces on the six main rigs with nothing holding them up**: 40 single pieces and 24 in unsupported groups. On top of that, the 46-piece kit cart floats too. The worst: the **hip rig's walkways have no legs**, the **leg rig's stair handrails have no posts**, the **FOOT RIG and HEAVY MODULE RIG signs float 0.55 m and 0.25 m above their panels**, the **foot jig's clamp frame isn't attached to its roll head**, and **the hip rig's controls are bare yellow cubes hanging in the air** (slide lever, jig clamp, jig wheel).
- **One item is missing outright:** the cylinder jig's barrel rack is never drawn, so its six barrels lie on the floor.
- **The panels don't look attached.** Their buttons are dark slabs that hover 2.3 cm in front of the face, their signs hover above the box, and nothing has a pedestal, hood, conduit or base plate. The hip rig's controls have no housing at all.
- **Structure doesn't carry load.** Decks sit on solid blocks or on nothing. Stairs are stacked boxes or a slab with planks pushed through it. Posts pass straight through beams. The headstock is a cube on a column.

Counts per rig (unique pieces with no support, across the five stages):

| Rig | Boxes | Floating pieces | Floating groups | Pieces sticking in¹ | Worst defect |
| --- | --- | --- | --- | --- | --- |
| Foot jig (+ pit, kit table) | 41 | 17 | 1 (clamp frame, 3 pieces) | 4 | Clamp frame detached; 8 buttons, 2 lamps and the sign hover |
| Foot rig | 16 | 6 | 0 | 1 | FOOT RIG sign 0.55 m above its panel |
| Sole pallets | 22 | 0 | 0 | 0 | Blocky (30 cm cubes as rest pads), but supported |
| Leg rig | 141 | 8 | 3 (idle clamp heads, 5 cm) | 43 (mostly joints) | Stair handrails with no posts; treads through the ramp |
| Hip rig (+ cylinder jig, kit cart) | 30 + 46 shelving | 8 | 1 (kit cart, 46 pieces) | 0 | Walkways with no legs; controls are cubes in the air; barrel rack missing |
| Module supports | 41 | 1 | 2 (hip jaws, 2 cm) | 16 | Sign 0.25 m above its panel |
| Mobile platform | 24 (GLB) | 0 | 0 | 0² | Fine (approved model) |
| Work stands | 110 | 0 | 4 (orientation-room bench only) | 0² | Fine on the hangar benches |
| Lifts | 104 | 2 | 3 (CALL stubs) | 0² | Minor; accepted equipment |

¹ Overlaps deeper than 2 cm with 3–90% of the smaller piece inside. ² The probe's overlaps for non-box meshes come from their bounding boxes, so they're ignored.

## Top 15 visual defects

Crops are in `images/crops/`, with the circles numbered to match this list. The full marked frames are in `images/marked/`.

| # | Rig | Defect (measured) | Crop | Also seen in |
| --- | --- | --- | --- | --- |
| 1 | Hip rig | **Both walkways are bare 0.9 × 2.6 m slabs at 1.1–1.2 m with no legs.** The right one has no stair; the left one sits 7 cm above a stair made of six stacked boxes. | `defect_01_hip_walkways_float.png` | `close_hip_right_walkway_no_legs.png`, `module_supports_1_panel.png` |
| 2 | Foot rig | **FOOT RIG sign** (1.6 × 0.5 m) floats **0.55 m** above its 1.2 m panel | `defect_02_foot_rig_sign_floats.png` | `foot_rig_1_panel.png` |
| 3 | Leg rig | **Walkway stair handrails** (2.3 m, both lanes) have no posts, sit 0.63 m from anything, and overhang the stair foot by 0.7 m | `defect_03_leg_stair_handrails_float.png` | `leg_rig_7_clamp_switch.png`, `leg_rig_8_right_lane_from_east.png` |
| 4 | Foot jig | **Clamp beams and toe carriage** (a 1.6 × 4.45 m frame) don't touch the roll head (0.15 m gap) or its plate. The 6 yellow jaws hover 2 cm above the beams (foot stage). | `defect_04_foot_jig_beams_detached.png` | `close_foot_jig_beams_detached.png` |
| 5 | Module supports | **HEAVY MODULE RIG sign** floats **0.25 m** above its panel | `defect_05_heavy_module_sign_floats.png` | `module_supports_3_with_hip.png` |
| 6 | Hip rig (cylinder jig) | **The clamp bar** (a 1.3 m yellow bar) floats 0.25 m above the bed. **The jig "wheel"** is a 40 cm square plate 7 cm off the end of the bed. | `defect_06_cyl_jig_clamp_and_wheel_float.png` | `cyl_jig_1_from_west.png` |
| 7 | Hip rig (cylinder jig) | **The barrel rack is never drawn.** The six barrels lie on the floor, 3 cm into it; their homes are 0.99 m up, on the rack that doesn't exist. | `defect_07_barrel_rack_missing.png` | `cyl_jig_2_barrels_on_floor.png` |
| 8 | Hip rig | **The keel-slide lever** is a bare 10 × 24 × 10 cm yellow cube in mid-air, 0.77 m from anything | `defect_08_hip_slide_lever_floats.png` | `hip_rig_4_socket_stands_slide_lever.png` |
| 9 | Hip rig | **The keel-slide carriage** (a 0.6 m plate) is 0.33 m from any rig part and has no rail or track; only the hip keel rests on it | `defect_09_keel_slide_floats.png` | `hip_rig_3_on_left_walkway.png` |
| 10 | Hip rig (cylinder jig) | **The kit cart** is parts-hall shelving with no base and no wheels; it hangs 14 cm above the floor | `defect_10_kit_cart_floats.png` | `cyl_jig_3_kit_cart.png` |
| 11 | Leg rig | **The hip clamp (headstock) grip** floats 0.2 m in front of its column | `defect_11_headstock_grip_floats.png` | `leg_rig_5_cart_box_headstock.png` |
| 12 | Leg rig | **The TURNOVER and LEG CART signs** float 9 cm above their boxes | `defect_12_turnover_sign_floats.png` | `leg_rig_5_cart_box_headstock.png` |
| 13 | Foot jig, foot rig | **13 buttons hover 2.3 cm** in front of their panels, the lamps 3 cm, and the FOOT JIG sign 5.5 cm above its panel. The ↻/↺ arrows render as a stray glyph in close-up. | `defect_13_foot_jig_buttons_hover.png` | `foot_jig_3_panel_face.png`, `foot_jig_4_panel_from_behind.png` |
| 14 | Leg rig | **The walkway stairs are a solid sloped slab with 8 plank treads pushed 14 cm through it** | `defect_14_stair_treads_through_ramp.png` | `leg_rig_3_stairs_and_walkway.png` |
| 15 | Leg rig | **The LEG CLAMPS switch post runs through the leg cart and the cradle beam** (25 cm in) | `defect_15_clamp_switch_post_through_cart.png` | `leg_rig_7_clamp_switch.png` |

## Rig by rig

### Foot jig, kit table and pit (stage `foot`)
Images: `foot_jig_1_through_portal.png`, `foot_jig_2_from_kit_table.png`, `foot_jig_3_panel_face.png`, `foot_jig_4_panel_from_behind.png`, `close_foot_jig_beams_detached.png`, `close_foot_jig_buttons_hover.png`, `bay_foot_wide.png`, `maps/map_foot.png`.
- **Wrong:**
  - The clamp frame (two beams and the toe carriage) has no connection to the roll head (#4).
  - The six yellow jaws hover 2 cm above the beams.
  - The 8 buttons and 2 lamps hover off the panel face, and the sign hovers above it (#13).
  - From the next stage on, the beams fold into the pit and sink 8.5 cm into the pit floor (not visible).
  - The core prop is a 2 m column standing in the pit.
- **Reads as blockout:**
  - The roll head is a 1.2 × 1.5 × 0.5 m dark box, and its "disc" is a square plate.
  - The panel is a 1.9 m dark slab with 8 identical button slabs in two rows. Six of them are jog buttons (ROLL, PROP and TOE, each ±).
  - The kit table is a solid 1 × 0.8 × 3.2 m box with no legs.
  - The colours are amber 17, dark slate 9, button grey 8 and steel 4.

### Foot rig: sole support, guides and panel (stages `foot`, `left_leg_build`)
Images: `foot_rig_1_panel.png`, `foot_rig_2_guides_to_leg_rig.png`, `foot_rig_3_foot_on_sole_support.png`.
- **Wrong:**
  - The FOOT RIG sign floats 0.55 m up (#2).
  - The 5 buttons hover 2.3 cm off the panel.
  - The sole crossbar sits 11 cm into the bogie, with 75% of it inside.
- **Reads as blockout:**
  - The bogie is a 1.5 × 0.28 × 1.4 m box and the mast is a 16 cm stick.
  - The panel is a plain box with NEXT, STOP, BACK, SOLE UP and SOLE DOWN slabs. Of the 5 controls, only the 2 SOLE buttons are hold controls.

### Sole pallets: right-foot store and pallet rest (stage `foot`)
Images: `sole_pallets_1_right_foot_store.png`, `sole_pallets_2_pallet_rest.png`.
- **Wrong:** nothing floats.
- **Reads as blockout:**
  - The pallet rest is four 30 cm amber cubes on the floor.
  - The store is four 12 cm sticks with pads.
  - The pallets are 18 amber boxes. The foot on top is the real FA-02 model, which shows up the contrast.

### Leg rig: portal, walkways, towers, clamps, leg cart and table (stages `left_leg_build`, `right_leg_build`)
Images:
- Rig views: `leg_rig_1_portal_from_foot_end.png`, `leg_rig_2_turnover_box.png`, `leg_rig_2b_transfer_stick.png`, `leg_rig_3_stairs_and_walkway.png`, `leg_rig_4_on_left_walkway.png`, `leg_rig_5_cart_box_headstock.png`, `leg_rig_6_bay_towers.png`, `leg_rig_7_clamp_switch.png`, `leg_rig_8_right_lane_from_east.png`, `leg_rig_9_right_tower.png`
- Close-ups: `close_leg_headstock_grip.png`, `close_leg_strongback_head.png`
- Overviews: `bay_leg_wide.png`, `maps/map_leg.png`

- **Wrong:**
  - The stair handrails float (#3).
  - The walkway foot-rail stubs (30 cm long, 2 m up) float 0.2–0.26 m from anything.
  - The headstock grip floats 0.2 m from its column (#11), and the tailstock grip floats 4 cm from its leg.
  - The TURNOVER and LEG CART signs float 9 cm above their boxes (#12).
  - The treads are pushed through the stair slab (#14).
  - The LEG CLAMPS post runs through the leg cart and beam (#15).
  - The walkway support towers are solid 0.4 m blocks that sit 40 cm into the deck.
  - The idle clamp's head, strut and nose hover 5 cm off the cradle beam. That is measured, but not visible at play distance.
  - Two places have coplanar faces that will flicker: the headstock arm against its cup (0.16 m²) and the walkway deck against its towers (0.08 m²).
- **Reads as blockout:**
  - The portal legs and crosshead are plain boxes.
  - The bay towers are plain 1 m square columns, 7.4 m tall.
  - The headstock is an amber 1.1 m cube on a box column.
  - The leg cart's wheels are amber blocks, 75% buried in the bogie.
  - The transfer table is a 1 cm plate.
  - The yellow guard rails are the most finished part.
  - The transfer stick (a gate with detents) is the best control design here, but it is still boxes.
  - The colours are steel 45, amber 28, guard yellow 22, dark slate 15 and light steel 11.
  - It has 17 controls: 11 key buttons, 3 sticks, 2 grips and 1 switch. 13 of them are hold controls.

### Hip rig: walkways, socket stands, keel slide, heavy-part rack and couplings (stage `hip_frame`)
Images: `hip_rig_1_stair_and_left_walkway.png`, `hip_rig_2_right_walkway_from_east.png`, `hip_rig_3_on_left_walkway.png`, `hip_rig_4_socket_stands_slide_lever.png`, `hip_rig_5_heavy_part_rack.png`, `close_hip_left_walkway_and_stair.png`, `close_hip_right_walkway_no_legs.png`, `close_hip_slide_lever.png`, `close_hip_keel_slide.png`, `bay_hip_wide.png`, `maps/map_hip.png`.
- **Wrong:**
  - The walkways have no legs (#1).
  - The slide lever is a floating cube (#8), and the keel-slide carriage floats (#9).
  - The socket-stand "wheels" are 30 cm yellow squares that hover 4 cm off their posts.
- **Reads as blockout. This is the crudest rig.**
  - It has 30 boxes in total.
  - The stair is six stacked solid boxes, with no treads and no handrail.
  - The socket stands are two posts and a plate.
  - The heavy-part rack is three plain dark blocks of different heights.
  - Its 5 controls are unlabelled yellow cubes with no housing, and none of them is a hold control.
  - It uses an uncoated steel colour (`526970`) that differs from every other rig.
  - The three coupling handles are 8 cm yellow cubes. They do sit on the hip, not in the air, but they are still bare cubes.

### Cylinder jig, kit cart and barrel rack (stage `hip_frame`)
Images: `cyl_jig_1_from_west.png`, `cyl_jig_2_barrels_on_floor.png`, `cyl_jig_3_kit_cart.png`, `close_cyl_jig_clamp_and_wheel.png`, `close_cyl_barrels_on_floor.png`, `close_cyl_kit_cart_gap.png`.
- **Wrong:**
  - The clamp bar and the wheel float (#6).
  - The barrel rack is missing (#7).
  - The kit cart floats 14 cm off the floor (#10).
- **Reads as blockout:**
  - The bed is a solid 3.3 × 0.8 × 1.6 m box with six small blocks as stations.
  - The kit cart is plain shelving, not a cart.

### Module supports: heavy module fixture and panel (stages `hip_frame`, `pelvis`)
Images: `module_supports_1_panel.png`, `module_supports_2_fixture.png`, `module_supports_3_with_hip.png`.
- **Wrong:**
  - The sign floats 0.25 m above the panel (#5).
  - The screw jacks sit 16 cm into the crossbeam.
  - The hip jaws hover 2 cm from their frame (borderline).
- **Reads as blockout:**
  - The fixture is 27 boxes: feet, screws, risers, links and amber pads.
  - The panel is a plain slab with ↑ UP, STOP, ↓ DOWN and INSERT buttons.

### Mobile work platform, work stands and lifts
Images: `mobile_platform_1.png`, `work_stands_1_prep_benches.png`, `lifts_1_left_call_post.png`, `lifts_2_right_lift.png`.
- **Mobile platform:** the approved GLB, with nothing wrong. It is the benchmark for the rest.
- **Work stands:** fine on the hangar's orange benches. The two stands on the orientation-room bench measure 14 cm above that bench; they are off the foot-to-hip route and weren't checked in images.
- **Lifts:** these are accepted equipment, built from bevelled gantry-style meshes. Two gate panels sit 4 cm off the deck, and three CALL-button stubs are 6–17 cm off their posts. Both were measured only, not checked in images.

## What the redesign should fix first (from the evidence)
1. **The hip rig:** walkways with legs and a proper stair; controls on real pedestals instead of cubes; a barrel rack; a kit cart with wheels.
2. **Every panel:** sign plates mounted to the panel, buttons set into the face, and a pedestal or base on each panel.
3. **Leg-rig access:** handrail posts, real stringer stairs, and decks on framed supports instead of solid blocks.
4. **The foot jig:** a visible link from the clamp frame to the roll head, and jaws seated on the beams.

## Method and caveats
- **Probe:** `probe/dump_probe.gd`, a headless Godot script that boots each stage (`foot`, `left_leg_build`, `right_leg_build`, `hip_frame`, `pelvis`). For every visible mesh it dumps a world box (OBB), and it also dumps colours, collision shapes, labels and controls. `probe/analyse.py` then finds:
  - pieces with nothing within 2 cm;
  - groups with no ground;
  - controls, lamps and signs with no non-control mount;
  - overlaps;
  - coplanar faces.

  `probe/report.py` merges the stages into `floating.json`, which holds 283 raw findings, the curated `top15` and `notes`.
- **Visibility score:** size × gap × eye-height band × closeness to a walkway or floor. It is in `floating.json` for every item.
- **Robot contact:** robot parts count as "touching", not as support. That is why the hip couplings aren't listed as floating.
- **Ghosts:** they and the HUD were hidden in all images.
- **Capture:** `probe/capture.gd` renders 1280 × 720 from a SubViewport camera at 1.63 m eye height, or at deck height plus 1.63 m. Wide views are elevated, and `images/maps/` are top-down orthographic views.
