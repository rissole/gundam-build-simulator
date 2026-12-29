# WM1: the chamber ring's stand and the low bed, for the chamber lead

Three GLBs in `game/workshop/assets/rig-kit/`, copied from `models/workshop/output/`. Load them with `rig_kit.gd` (`RigKit.mesh(model, node)`, one surface each). All nodes: origin 0, unturned, no parents. Metres, +Y up. Give them **no collision** and turn their shadows on (`RigKit.add` turns them off).

| GLB | Node | Triangles | Where it goes | Boxes it replaces (looks only) |
| --- | --- | --- | --- | --- |
| `ring_stand` 295 KB | `Base` | 784 | a Node3D at the stand's `station.position`, turned as the bench: `prep9` (21.25, 1.45, 1.75), `prep10` (22.55, 1.45, 1.75) | all eight boxes of `ring_catch.gd _shoes()` |
| | `Arm` | 2,112 | the same place; swings about Y | |
| | `Yoke` | 1,628 | the same place; tilts | |
| | `Cradle` | 2,080 | the same place; turns with the ring | |
| `chamber_bed` 259 KB | `Bed` | 4,956 | (2.425, 0, 2.05), unturned | `chamber_base`, `chamber_web_0` to `_4`, `chamber_bed` |
| | `Tie` | 520 | the same place | `chamber_tie` |
| `bed_stool` 28 KB | `Stool` | 500 | six: `chamber_stop_i_j`'s x and z, y **0.300**, `Basis(Vector3.UP, deg_to_rad(a))`, a = 45, 165, 285 for j = 1, 2, 3 | `chamber_stop_i_j` with `chamber_pad_i_j` |

**Every `chamber_*` solid keeps its body and its name:** the crane excludes the pads by name. Only the drawn boxes go: set the solids' own `"hidden"` flag (`workshop_blockout.gd`) where they are made, `tools/chamber_storage.py bed()`, and generate the layout again. Show the stand when `_shoes` is shown today: other work hangs on G and H too.

## How the stand follows the ring

Hang all four nodes on the **bench's frame** (the station's parent), not on the station as `_shoes` does: the station turns with the ring.

`ring` is `_pose_of(id)`. Keep two angles for each stand, `goal` and `shown`: 0 is behind the ring, `-PI/2` the player's left. Both start at `-PI/2` when a ring is hung. Every frame the stand shows:

```gdscript
var up := ring.y
var side := Vector3.UP.cross(up)
if side.length()>.02:
	side = side.normalized()
	if side.dot(Vector3(sin(goal),0,-cos(goal)))<0.0:side = -side
	if side.z>.35:side = -side  # never between the player and the ring
	goal = atan2(side.x,-side.z)
shown = move_toward(shown,goal,12.0*delta)
arm_node.basis = Basis(Vector3.UP,-shown-PI/2)
var x := -Vector3(sin(goal),0,-cos(goal))
x = (x-up*x.dot(up)).normalized()
yoke_node.basis = Basis(x,up,x.cross(up))
cradle_node.basis = ring
```

A ring that only spins level leaves the arm at the player's left. When the ring is caught level, set `goal = -PI/2` to bring it back there. The jaws' steps carry the ring at the shoes' old height and places (y −0.147, 45°, 165°, 285°, radius 0.477 about x −0.018).

**Known:** the way the arm must point can change by up to 180° at once: when the ring leaves level, or when the arm would come in front of it. `shown` swings the arm round behind the ring in at most 0.3 s; for that time the arm's bearing stands apart from the yoke's hub. Simulated over 300 hard random drags: at most 11.5° a frame, never in front. Judge it in the running game.

## Checked, and how to repeat it

```sh
python3 models/workshop/chamber_check.py stand   # or bed
blender -b --factory-startup --python-exit-code 1 --python models/workshop/chamber_sheet.py -- stand   # or bed: draws output/ring_stand.jpg, chamber_bed.jpg
```

- `chamber_check.py` also finds two paints in one plane, as `workshop_paint_test` does in the game. It found five such faces after the first hand-over (hazard stripes, tie plates, jaw rails); they are mended.
- The check failed on all 44 faults planted in a rough model (that script is not kept). Both models pass, and no solid floats.
- The real screw ring, catch (pulled and home) and wedge ring, turned 401 ways with the arm at its goal (`chamber_turn.py`): nothing touches the base, arm or yoke, and the cradle touches the ring only at its seats.
- The foot stays on the bench pad and covers its 2 mm ribs; the pad's letter stays clear. In the pictures of 29 December the pad is above the red banner's place, but for `ring-screws`, seen from closest, where the banner would cover the pad and the foot on it. Nothing there is pressed or read. Not measured in the game.

**Not proved:** anything in Godot. The `.import` files are written by hand after `bar_160.glb.import`; the first import may rewrite them. No picture of the running game yet: take `ring-bench`, `ring-knob`, `ring-level`, `ring-screws` and `ring-bed` again.

Sources: `models/workshop/ring_stand.py`, `chamber_bed.py`; briefs `design/game/workshop-look/model-briefs/WM1-ring-stand.md`, `WM1-chamber-bed.md`. After the runs one fix by hand: the arm's outer plate ends at y −0.064, below the bearing's cover.

Reviewer's minors left as they are: the arm's back is one large plain plate with a square top, seen from the player's left.
