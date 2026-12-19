# Orientation room build — pick up here

Agreed with the user on 2026-12-19: [plan](../../orientation-room-plan.md),
[picked concepts](../../orientation-room/concepts/README.md), approved
[spatial study](../../orientation-room/spatial-study.md) (H = 5.04 m). Delete this brief
once the work is merged and its facts are folded into the plan, workshop state and
playtest checklist.

Read first: repository `AGENTS.md` (player-facing text, routine verification), the
[workshop state](../../workshop-state.md), the plan, the spatial study and its
`study.py` (the proposal's numbers live there as data).

## Who builds what

Two agents work at once in the worktree `/Users/blakeyboy/gbs-orientation-room`
(branch `orientation-room-plan`). Neither commits; the parent reviews and commits.

| Work | Agent | Writes only |
| --- | --- | --- |
| Models: annex shell, bulkhead door, lock housing, props, balcony + stair, drive-cog part sources | Astra (Codex) | `models/orientation-room/`, `game/workshop/assets/orientation-*.glb`, `game/workshop/assets/orientation-cog-sources.json` |
| Game side: content, manual ownership, book pickups, door machine, stage, saves, hiding, layout data, ramps, tray cut, tests | Opus (Claude) | everything else under `game/workshop/` and the docs |

Until the GLBs land and are imported, the game side uses plain boxes from the layout
data for the same nodes, named exactly as below, so swapping in the models changes
loading only. GLBs need a Godot import: the parent asks the user to run
`./play.command --headless --editor --import --quit`. Don't run it yourselves.

## Contract

World metres, X east, Y up, Z south. All GLBs are authored **in world coordinates**:
the game instantiates them at the identity transform. Collision never comes from a
GLB; the game builds it from layout boxes and the two hidden stair ramps.

### Placement (from the spatial study)

- Annex clear box X −36.15…−14.15, Z 0.20…6.20, floor Y 5.04, ceiling Y 9.54.
- Start (−34.65, 5.04, 3.20) facing +X.
- Lectern at X,Z (−31.80, 1.85), book rest top Y 5.04 + 1.10.
- Drawer + shelf columns at (−26, 5.90), each 0.80 × 0.60 × 2.10, facing north.
  Game side reuses the parts hall modules from `part_storage.gd`.
- Bench at (−21, 1.05), 2.60 × 0.80, top Y 5.84, facing south; stand centres
  X −21.65 and −20.35, Y 6.49, Z 1.05. Game side reuses `fabrication-bench.glb` and
  the stand code.
- Lock housing X −14.48…−14.15, Z 4.75…6.10, Y 5.69…6.99. Shaft tip
  (−14.58, 6.52, 5.80), pin tip (−14.64, 6.14, 5.10), lever tip (−14.78, 5.88, 5.65).
- Door opening X −14.15…−13.85, Z 1.70…4.70, Y 5.04…8.54. Leaf 0.16 thick, rises
  3.50 m into a pocket to Y 12.04.
- Balcony deck X −13.85…−10.95, Z 1.45…5.00, extending to Z 6.30 west of X −11.8;
  top Y 5.04; guards 1.10 high, continuous except at the stair and wall. Wall brackets
  at Z 1.70 and 4.75 reach 1.00 down.
- Robot manual table 0.55 × 0.65 × 0.90 at (−13.52, 5.20) against the wall.
- Stair X −13.65…−11.85 (1.64 clear inside 0.08 rails), descending +Z. Flight 1
  (Z,Y) (6.30, 5.04) → (10.08, 2.52); mid landing to Z 12.08; flight 2
  (12.08, 2.52) → (15.86, 0); floor runout to Z 17.86. 14 risers of 0.18 with a 0.27
  going per flight. Posts 0.14 square at X −13.56 and −11.94, Z 10.20 and 11.96.
- The decorative west-wall tray (`hangar_dressing.gd`, Y 4.55–4.65) is recessed flush
  over Z 1.45–16.00. Game side does this.

### GLB files and node names

Node names are the contract. Keep origins as stated; the game animates these nodes.

| File | Nodes | Notes |
| --- | --- | --- |
| `orientation-annex.glb` | `Shell` (floor, walls, ceiling, beams, skirting), `Lights` (emissive strips), `FlickerStrip` (one strip, separate mesh, own material), `Numeral` (painted "00") | Room A, clinical: pale panels with fine seams, blue-grey beams and skirting. East wall has the door opening cut out. |
| `orientation-door.glb` | `Frame`, `Leaf`, `Lamp` | `Leaf` origin at its closed pose; the game moves it +Y 3.50. `Lamp` is one mesh with its own material; the game sets red/green emission. |
| `orientation-lock.glb` | `Housing`, `Glass`, `Rack`, `Idler1`, `Idler2`, `Shaft`, `CogSeat` (empty), `Pin`, `PinAxis` (empty), `Lever`, `LeverPivot` (empty) | Per `door-lock.jpg`. Idler origins on their axes (rotate about local X, pointing into the room). `CogSeat` is the seated drive cog's frame: origin on the shaft axis at the seated flange face, local +X out of the wall toward the room. `Pin` slides along `PinAxis` −X by 0.06 when inserted. `Lever` origin at `LeverPivot`, pulled down 70° about local Z. `Rack` translates −Y as the door rises (any ratio, the game drives it). |
| `orientation-props.glb` | `Lectern`, `OrientationManual`, `RobotManualTable`, `RobotManual` | Books are separate nodes at their resting poses; the game hides them on pickup. Per `books.jpg` and `robot-manual-table.jpg`. Robot manual about 0.45 × 0.35 × 0.12. |
| `orientation-balcony.glb` | `Deck`, `Rails`, `Brackets`, `Flight1`, `Landing`, `Flight2`, `Posts` | Open grated treads and deck, golden-yellow tubular rails, blue-grey steel, per `stair.jpg`. |

### Drive cog part sources

`orientation-cog-sources.json` holds part sources in the format of
`robot-content.json` → `sources` (primitives only: `box`, `sphere`, `hemisphere_shell`,
`tube`, `ring_plate`, `plate`; see `scripts/leg_source_geometry.gd`). Frame: the
assembled cog's frame, origin on the axis at the hub flange's back face, +X along the
axis toward the cell (out of the wall when seated). Chunky cog A from `drive-cog-a.jpg`.

| Source id | Family | Part |
| --- | --- | --- |
| `OR-100__001` | `OR-100` | Cog hub: keyed axle with a flange, two bolt holes in the flange |
| `OR-110__001` | `OR-110` | Gear ring: chunky teeth (boxes), bore with a key slot, slides over the hub |
| `H-12030__OR1`, `H-12030__OR2` | `H-12030` | Bolt seats through the flange from the back (−X side); the game reuses the existing H-12030 mesh, so only the pose matters |
| `OR-120__001` | `OR-120` | Power cell: short cylinder in the hub's front bore; the game gives it cyan emission when fitted |

The assembled cog must fit a 0.55 m sphere about its centre (stand limit), about
0.35 m across. Its teeth must mesh with `Idler1`/`Idler2` when the cog sits at
`CogSeat`: match tooth size and pitch circle to the idlers.

## Game side: scope

From the plan's "Engineering changes": manual ownership (`none` → `orientation` →
`robot`), book pickups, the orientation content (OR parts, cog build at a stand,
door lock as a fixed parent with a `seat` slot, pin and lever as controls, the
`Orientation` chapter: 2 steps), the door machine (closed / open / locked, closes when
the player is clear of the doorway on the balcony side, never reopens), the
`orientation` stage first in `build-stages.json` (other stages: orientation done, door
locked, robot manual owned, hangar spawn), saves (no migrations), hiding (hangar while
the door is closed; annex for good once locked), balcony/stair layout boxes and
ramps, the tray cut, and an isolated `orientation_test` classified in
`tools/test_inventory.py`. Verify with `python3 game/workshop/tools/run_regressions.py`.
Apply `.agents/skills/gundam-assembly-review/SKILL.md` to the cog build and the lock.
Player text exactly as in the plan's table; record the user-approved
"How to Build a Big Mecha Robot" in the playtest checklist.
