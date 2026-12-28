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

**Every `chamber_*` solid keeps its body and its name:** the crane excludes the pads by name. Only the drawn boxes go. Show the stand when `_shoes` is shown today: other work hangs on G and H too.

## How the stand follows the ring

`ring` is `_pose_of(id)`. Keep `arm` for each stand between calls; it starts, and restarts when a ring is hung, at `Vector3.LEFT`.

```gdscript
var up := ring.y
var side := Vector3.UP.cross(up)
if side.length()>.02:
	side = side.normalized()
	arm = side if side.dot(arm)>=0.0 else -side
	if arm.z>.35:arm = -arm  # never between the player and the ring
var x := (-arm-up*up.dot(-arm)).normalized()
arm_node.basis = Basis(Vector3.UP,atan2(arm.z,-arm.x))
yoke_node.basis = Basis(x,up,x.cross(up))
cradle_node.basis = ring
```

Level, the arm stands to the player's left and only the cradle spins. The jaws' steps carry the ring at the shoes' old height and places (y −0.147, 45°, 165°, 285°, radius 0.477 about x −0.018).

**Known:** when a tilted ring is swung so far that the arm would come in front of it, the arm changes sides in one frame. Without the `arm.z` line it goes round smoothly and passes in front.

## Checked, and how to repeat it

```sh
python3 models/workshop/chamber_check.py stand   # or bed
blender -b --factory-startup --python-exit-code 1 --python models/workshop/chamber_sheet.py -- stand   # or bed: draws output/ring_stand.jpg, chamber_bed.jpg
```

- The check fails on 44 planted faults. Both models pass, and no solid floats.
- The real screw ring, catch (pulled and home) and wedge ring, turned 401 ways by the rule above: nothing touches the base, arm or yoke, and the cradle touches the ring only at its seats.
- The foot stays on the bench pad, which stands above the red banner's place in the pictures of 29 December. Judged from those pictures, not measured in the game.

**Not proved:** anything in Godot. The `.import` files are written by hand after `bar_160.glb.import`; the first import may rewrite them. No picture of the running game yet: take `ring-bench`, `ring-knob`, `ring-level`, `ring-screws` and `ring-bed` again.

Sources: `models/workshop/ring_stand.py`, `chamber_bed.py`; briefs `design/game/workshop-look/model-briefs/WM1-ring-stand.md`, `WM1-chamber-bed.md`. After the runs one fix by hand: the arm's outer plate ends at y −0.064, below the bearing's cover.
