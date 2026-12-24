# Parts hall and workbenches: redesign plan

Status: **built 2026-12-18; routine suites pass; awaiting the user's playtest.** Plan drawing,
regenerated from the built layout data: [parts-hall-layout.svg](parts-hall-layout.svg). The player finding that prompted it
is in the [playtest checklist](robot-workshop-playtest-checklist.md#parts-hall-and-workbenches--2026-12-18).

## Problem

User finding, 2026-12-18: a new player is overwhelmed and confused by where parts are picked
up and by the workbenches. Measurements before the redesign follow.

- 83 part types are stocked in two different systems. The 35 foot types sit in two cabinets on
  the back wall. The other 48 sit on a 14-column floor grid (`stock_grid`, 1.35 × 1.8 m
  pitch). That grid is filled in alphabetical order and skips cells near the stations. So hip
  bolts stand beside head panels and backpack pins, and the grid has holes.
- The three preparation stations are wire frames with their work held in mid-air at
  1.35–1.5 m. There is also a separate heel-pad table, a stock tray and a floor spot for the
  pitch actuator. Only the foot chapter uses any of them: pad_1, pad_2 and the pitch
  actuator.
- The two pauldron crane stands (X −9 and X −5, Z 1) sit in the middle of this area.

## Layout rules

1. **One aisle per body part, in build order from west to east.** The aisles are Foot, Hip &
   legs, Torso, Arms and Head, the same groups as the stage picker. The Foot aisle is the one
   nearest the Foot Bay.
2. **A part goes to the aisle its part-number prefix names:** FA → Foot, PV/LG → Hip & legs,
   CH/BP → Torso, SH/PD → Arms, HD → Head. FA-605-L/R, the foot's main input harness, keeps
   its number and stays in Foot, although it is fitted during the leg build (user decision,
   2026-12-18), so the letters always name the aisle. Generic hardware with a single user
   goes to that user's aisle: H-12040, H-24070 and H-24120 → Foot; H-36090 and W-36 → Hip &
   legs.
3. **Shared hardware goes in one Fasteners cabinet** at the front of the hall: W-12, W-24,
   H-12030 and H-12050. Each is used by two or more of the foot, pitch actuator, hip and
   legs. The game keeps one bin per part type, so a part is never split across aisles.
4. **Large parts sit at the aisle mouth; drawers sit deeper in.** Pocket hardware never
   needs turning room, but a 1.5 m part does (see measurements).
5. **Sub-group labels on each wall.** For example, the Foot aisle has *Heel pads + foot
   fitting* and *Main input harness* on its west wall and *Pitch actuator* on its back and east walls. Within a
   column, parts are sorted by part number.
6. **Wayfinding:**
   - A header in the section's colour over each aisle mouth (3.4–3.9 m since F6b, above the 3.2 m
     stock height limit, so a carried part passes under): number, name and part prefixes.
   - A coloured floor strip in each aisle.
   - A coloured edge on every drawer and shelf label.
   - The back-wall sign becomes "01 / PARTS + WORKBENCHES".

## Geometry (world metres: X east, Z south, back wall inner face Z −8.85)

| Item | Where | Size |
| --- | --- | --- |
| Hall shelving | X −11.5..8.3, Z −8.85..−4.05 | Units 0.6 m deep (dividers 1.2 m, back to back), 2.1 m tall |
| Aisle 1 Foot | X −10.9..−8.1 | 2.8 m clear |
| Aisle 2 Hip & legs | X −6.9..−3.9 | 3.0 m clear |
| Aisle 3 Torso | X −2.7..−0.7 | 2.0 m clear (pocket parts only) |
| Aisle 4 Arms | X 0.5..3.5 | 3.0 m clear |
| Aisle 5 Head | X 4.7..7.7 | 3.0 m clear |
| Fasteners end cap | X −8.1..−6.9, Z −4.05..−3.7, faces south | 2 × 2 drawers |
| Workbench 1 (stands A, B) | X −11.4..−8.8, Z −0.3..0.5 | 2.6 × 0.8 m, top 0.80 m |
| Workbench 2 (stands C, D) | X −7.8..−5.2, Z −0.3..0.5 | 2.6 × 0.8 m, top 0.80 m |
| Stands A / B / C / D (`prep`, `prep2`, `prep3`, `prep4`) | X −10.75 / −9.45 / −7.15 / −5.85, Y 1.45, Z 0.1 | Generic; each keeps a 0.55 m sphere clear |
| Starting pieces on the bench tops | pad_1 (−10.10, 0.10), pad_2 (−6.50, 0.10), pitch FA-513 motor (−5.45, 0.00) | Lying flat, picked up like any loose part |
| Pauldron stands (moved) | Left (−0.2, 0), right (4.2, 0), flanking the Arms aisle | 1.2 × 1.3 m; 1.2 m crane sweep kept clear |
| Main walkway | Z 0.65..5.0 | 4.35 m, to the Foot and Heavy Module bays |
| Player start (moved) | (−6.0, 3.4), facing the workbenches | From the old spawn (−2.6, 4.2), the moved left pauldron stand blocks the view of the hall |

Storage modules:

| Module | Width | Holds |
| --- | --- | --- |
| Drawer column | 0.8 m | 3 drawers (centres 0.6 / 1.1 / 1.6 m). Pitch matches the current 0.8 m drawer faces. |
| Shelf column | 0.8 m | 3 small parts |
| Large-part bay | 1.6 m | Up to two full-size parts on low (0.35 m) and mid (1.15 m) decks. |
| Panel rack | 1.6 m | One full-size panel on the low deck, facing the aisle and leaning back 9° against a rail. |

From the mouth inward, the east side of Arms holds PD-100-A in a rack and PD-100-B
on a low bay deck. The west side of Head has separate racks for HD-110 and HD-100.
HD-120 sits on the low deck at the east side of the Head aisle mouth.

Every part type has one place. The proposal's generator checks that all 83 are placed
exactly once, and finds no overlap with the kept hangar geometry: walls, crane columns,
Foot Bay equipment and bay pads.

## Walking measurements

All numbers are taken from the game's scripts.

**Player:**
- Capsule 0.52 m wide, 1.70 m tall.
- Eye height 1.63 m (0.93 m crouched).
- Reach 2.35 m from the eye.
- A held part floats 1.10 m ahead of the eye, plus 0.65 m for each metre of its size over
  0.8 m. Held parts are solid and slide along whatever they hit.

**Turning radius with a part in hand** (eye to the far end of the part):
- Foot parts are at most 0.43 m, so about 1.35 m. That is under the 1.4 m half-width of the
  Foot aisle, so the player can turn on the spot.
- SH-110 is the largest small part (0.79 m), so about 1.5 m. It fits the 3.0 m Arms aisle
  exactly.
- PV-200 is the longest part (1.49 m), so about 2.3 m. No aisle fits that circle. Large
  parts therefore sit in the first 1.6 m from the mouth, and the open front strip is 4.7 m
  deep, more than the 4.6 m circle.

**Clear space:**
- Behind the benches to the shelving: 3.75 m.
- Between the benches: 1.0 m.
- The worker stands in a 1.2 m strip south of each bench.
- Workbench 2 is 2.7 m from the Hip & legs mouth turning point, beyond the 2.3 m radius.
- The pauldron stands are 2.7–2.8 m from the Arms and Head turning points.

**Reading and picking:**
- From the middle of an aisle, shelf faces are 1.0–1.5 m away. The lowest drawer (0.6 m) is
  1.8 m from the eye and the top drawer is at eye height. Both are within the 2.35 m reach.
- Bin aim spheres (r 0.35) overlap between neighbouring drawers. Targeting picks the best aim
  score, so this matches the current 0.8 m drawer pitch.

## Workbenches

Two identical generic benches replace the three wire frames, the pad table and the stock
tray. The user decided (2026-12-18) that benches are not specific to any part: more
sub-assemblies will come once detailed models are complete. Any sub-assembly can go on any
free stand.

**Bench:**
- Steel frame: four 70 mm legs, aprons and a lower shelf at 0.15 m with totes.
- The player chose concept B. Both benches share the [Blender model](../../game/workshop/assets/fabrication-bench.glb)
  built by [the export script](../../game/workshop/tools/author_fabrication_bench.py).
- The 60 mm steel plate has 175 fixture holes and a continuous collision surface at
  0.80 m. Orange trestles, braces and a low rail leave open space under the drawer.
- Clamps and spanners hang from the legs. The top stays clear for the starting parts.
  Each control pod carries one stand letter. No overhead sign or rear upstand.

**Magnetic grip stand** (two per bench):
- A fixed rectangular magnetic pad (0.50 × 0.32 m, 0.05 m high) with a blue border. It
  holds the work in the air at the station point; nothing clamps or touches the part. This
  is "future magic", chosen by the user over a mechanical holder because it suits any
  component shape.
- TURN rotates the work about its own table normal. TILT tips that table about the
  bench’s fixed left–right axis, even after a quarter turn. The pad stays fixed.
- Use a cool colour for the border, not gold: gold glow is reserved for small on-rig controls.
- **Size limit:** a stand-able sub-assembly must fit a 0.55 m sphere about the station point.
  Today's largest is the pitch actuator at 0.54 m. Station height = bench top 0.80 + pad
  0.05 + 0.55 + 0.05 margin = 1.45 m. Larger work belongs on a rig.
- **Controls (user decision, 2026-12-18):** each stand has its own control pod at the
  bench's front edge, X stand ±0.18, Z 0.40..0.50, top 0.84 m. The pod holds a flat **TURN**
  dial and an upright **TILT** wheel.
  - The player aims at one control, holds the left mouse button and moves the mouse:
    drag right on TURN to move the near face right, or up on TILT to tip it up.
  - Double-clicking a control returns that axis to zero.
  - This replaces the R + mouse free tumble, and R is no longer used for stations.
  - While a control is held, the left button drives it instead of attaching.
- **Keeping the work in view** — Right-drag a visible, reachable surface of a suspended
  part to turn and tilt together. The grab stays with that stand until release, even if
  the crosshair passes over a gap. Left-click placement remains available separately.
  Both drag modes pause walking and mouse look. Neither moves the camera. If aiming at
  a control crops the part, use the direct drag or step back for a wider view.
- Station orientation is not saved today, and stays unsaved.

## Work plan (done 2026-12-18)

1. **Layout data.** In `tools/author_workshop_blockout.py`:
   - Replace `stock_grid` with `parts_hall`: sections, units, columns, per-kind
     assignments, headers, floor strips, benches and stations.
   - Regenerate `workshop-layout.json`.
   - Extend `zones.stock` to Z −8.85..0.65 and drop the STOCK bay sign.
2. **Storage build.** Rewrite `part_storage.gd` setup from `parts_hall`: drawer columns,
   shelf columns, panel racks, large-part bays with storage rotations, the fasteners end cap and the
   headers.
   - Delete the rear-wall cabinets and `leg_journey_policy.position_stock`.
   - Keep the bin contract: `game.bins[kind]`, its metadata, aim point, labels and counts.
3. **Workbenches.** Replace `_make_preparation_area` in `workshop_world.gd` with two
   generic benches and four magnetic stands built from data.
   - Remove the frames, pad table and tray.
   - Set station positions and `work_volume` from the stand spheres; add station `prep4`.
   - Move the build homes (`pitch-workshop.json`, `PAD_HOME`) onto the bench tops.
4. **Stand controls.** Give each station turn/tilt state and a pod with TURN and TILT
   controls, registered as equipment controls.
   - Left-drag drives a single control. Right-drag on the work drives both axes.
     Double-click resets an axis. The puck follows the turn.
   - Remove the R + mouse tumble (`rotate_station`, `rotation_key`, `reset_station`) and its
     HUD hint.
5. **Pauldron stands.** In `tools/author_pauldrons.py`, move the solids, the crane
   `source_pose` and the first two route points of both tasks to the new positions, then
   regenerate.
6. **Words.**
   - `build-stages.json` currently says "rear-wall cabinets" and "preparation station C";
     these become "Foot aisle" and "a workbench".
   - Update the heel-pad manual goal, the `INTRO` text and the wall sign.
7. **Tests.**
   - Update the cabinet and grid checks in `robot_workshop_test`, `pockets_workshop_test`
     and `pitch_build_test`.
   - Add an isolated `parts_hall_test`. It checks that:
     - all 83 kinds are placed once, each in its prefix's section (with the listed
       exceptions);
     - aisle widths meet the table;
     - everything stays under 3.2 m;
     - no bin or bench part lies inside a stand's 0.55 m sphere;
     - every stand-able build fits that sphere;
     - the pauldron sweep is clear.
   - Classify it in `tools/test_inventory.py`. Run `run_regressions.py`.
8. **Model work goes to Codex.** User instruction, 2026-12-18: Codex on Astra 6.3
   (`gpt-6.3-astra`) builds all in-game geometry: benches, magnetic stands, shelving, and
   drawer and large-bay meshes. Steps 2–5 that create geometry go to that agent. The parent
   writes the brief, checks on it every 180 s and re-runs the regressions itself.
9. **Human playtest.** Walk the hall as a new player, as listed in the checklist section.

No recipes or manual steps change. No new part images are needed.

## Decisions

Settled by the user, 2026-12-18:
- The benches are generic, with magnetic stands.
- Each stand has a TURN control and a TILT control, worked by left-click and drag, replacing
  R + mouse. The player must still see the work while rotating it.
- Sub-assembly starting pieces lie on the bench tops. The player still builds the pitch
  actuator: only its FA-513 motor starts loose, and 90 parts go onto it.
- The pauldron stands move to flank the Arms aisle.
- Torso keeps a full aisle.
- The start spot moves to face the workbenches.
- FA-605-L/R keeps its number and is stored in the Foot aisle. The user first asked to
  renumber it. Claude pointed out that the foot design owns it and the FA01 and LG01 model
  pipelines name it 97 times in 34 files, and the user chose the Foot aisle instead.

## Initial verification before the fabrication bench redesign (2026-12-18)

Evidence by kind. Mechanical checks are not playtest approval.
- **Mechanical, routine suites:** `python3 game/workshop/tools/run_regressions.py` →
  `REGRESSIONS PASS 58 cases`, about 23 s, no budget warning. It was run independently by
  the parent session after each Codex pass.
- **The new isolated `parts_hall_test` (82 checks) covers:**
  - one bin per stocked kind, in the aisle its part number names;
  - aisle widths and the 3.2 m height limit;
  - no shelf, bench or pod solid inside a stand's 0.55 m sphere;
  - that finished pad (0.44 m) and pitch actuator (0.46 m) builds fit that sphere;
  - starting pieces wholly on the worktops;
  - drag direction, turn and tilt axis order, the movement-gated view ease, and
    double-click reset;
  - pauldron crane sources and route clearance;
  - full-size panel props.
- **Not run:** rendered visual review, expensive diagnostics, a full loaded crane traversal
  with the moved pauldron stands, and FPS measurement.
- **Player response:** the benches were hard to recognise and the camera movement was distracting. See the checklist for the recheck.
- **Code review findings, fixed before merge:**
  - shrunk shelf samples, replaced by full-size panel racks;
  - pads overhanging the bench ends;
  - drag direction reversed relative to the controls;
  - tilt axis following the turn;
  - the view swinging on a plain click.

Built by Codex (`gpt-6.3-astra`) from the brief, reviewed by Claude.

