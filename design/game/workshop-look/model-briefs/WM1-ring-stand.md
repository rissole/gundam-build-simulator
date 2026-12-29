# Run WM1-a: the chamber ring's stand

This brief is self-contained: open no AGENTS.md skills, workshop state, README or other documents. Work from the repository root. Your script is `models/workshop/ring_stand.py`; your outputs are `models/workshop/output/ring_stand.glb` and `ring_stand.jpg`. **Change no other file**, commit nothing, start no Godot. Another run may be building `chamber_bed.py` beside you: leave it alone. About 45 steps, at most 2 rounds of render, compare, fix.

A bench positioner for a heavy steel ring 1 m across. The player turns the ring any way with the mouse, and the machine follows: a round table on the bench swings a yellow arm, the arm tilts a yoke, the yoke spins a three-jaw cradle that holds the ring by its lower edge. Today the ring floats over a blue block. Now a stranger must see at one look what holds it and where each joint turns. Two identical stands sit on a workbench in a dark blue hangar, seen from 0.8 to 1.6 m away.

View once: `design/game/rig-redesign/concepts/t1-style.jpg`, approved by the user: thick plate, base plates, gussets, real bolts with washers, chamfered edges, clevis and carriage joints. Match that weight and finish. **Sizes only from here.**

## Frame and nodes

Metres, +Y up, the player on +Z looking to −Z, so −X is on their left. **Origin: the point the ring turns about**, 0.600 over the bench pad. Every node has its origin there, unturned; the game turns each about it. One file with exactly these four meshes, no parents, no empties:

| Node | Moves | What | Main paint |
| --- | --- | --- | --- |
| `Base` | never | foot plate bolted to the bench pad, lower half of the slewing ring | `deep_slate`, `steel` |
| `Arm` | swings about Y | round table, curved arm, tilt bearing housing at its top | `yellow` |
| `Yoke` | with the arm, and tilts about the arm's X axis | shaft and upright, beam under the ring, cradle bearing | `slate` |
| `Cradle` | with the yoke, and spins about the yoke's Y | hub, three arms, three jaws | `deep_slate`, `steel` |

At rest the ring is level and the arm stands to the left (−X).

Paints allowed: `slate` `deep_slate` `yellow` `steel` `bronze` `rubber` `graphite` `worn` (dull bare steel) `marking` (dull worn yellow) `stripe` (hazard black).

## The room each part has

r is the distance from the Y axis. The check sweeps every joint through its whole turn, so these hold at any angle:

- **The ring's ball.** `Base` and `Arm` keep 0.545 or more from the origin. Under the middle that leaves only y −0.600 to −0.545 for foot plate, slewing ring and table.
- **`Base`:** stands at y −0.600, inside x ±0.240, z ±0.150.
- **Slewing ring:** `Arm` and `Base` meet only inside r 0.150 and above y −0.592. `Arm` is nowhere lower than that. Outside r 0.150 keep 9 mm between anything of the arm's and anything of the base's at the same r, bolt heads included.
- **Reach:** nothing past r 0.645 (the neighbouring stand's arm is as long) or above y +0.075.
- **`Arm` and `Yoke` thickness:** z ±0.090, but ±0.150 within r 0.150 of the Y axis.
- **Tilt bearing,** on the X axis from x −0.645 to −0.555: `Arm` and `Yoke` meet only where x ≤ −0.572 and within 0.092 of that axis. The housing can be at most 0.072 in radius and end at x −0.640: reach and height allow no more. Elsewhere the yoke turned right round the X axis stays 9 mm off the arm. With the yoke's lowest edge at y −0.275, the arm passes outside x −0.587 and below y −0.298.
- **`Yoke`:** above y −0.205 keep r 0.548 or more: the ring spins inside. Lowest y −0.280.
- **Cradle bearing:** `Cradle` and `Yoke` meet only inside r 0.106 and below y −0.194. Elsewhere 9 mm apart all round.
- **`Cradle`:** the ring's own axis is x **−0.018**, z 0, not the origin; its lower edge is a flat land from radius 0.465 to 0.490 about that axis, at y **−0.147**. The hub turns about the origin; the jaws stand round the ring's axis at 45°, 165° and 285°, counted from +X towards −Z: a point is (−0.018 + ρ cos a, y, −ρ sin a).
  - Each jaw's step carries the land: true and at y −0.147 from ρ 0.466 to 0.489. The step is at least 30 mm wide. Outer end, screw head and all, no further than ρ 0.495.
  - **The cradle's ball: all of `Cradle` stays within 0.540 of the origin**, or it hits the arm when the ring tilts. At the 165° jaw that means the outer end tapers inwards below y −0.165.
  - Each jaw's nose stands up inside the bore, ρ 0.437 to 0.4635, no higher than y **−0.124**, within 5° to each side: the ring's catch pin stands in the bore just above it at 45°. Its face bears on the ring's wall (ρ 0.4648), like an inside chuck.
  - Nothing else rises over y −0.147. Between y −0.160 and −0.147 only within 11° of a jaw. The bore above stays empty: a crane's feet come down through it.

An outline for the arm that fits, x and y in the plane z = 0. Inner edge: (−0.03, −0.549) (−0.096, −0.542) (−0.188, −0.517) (−0.275, −0.476) (−0.354, −0.421) (−0.421, −0.354) (−0.490, −0.298) (−0.587, −0.298) (−0.587, 0.055). Outer edge back: (−0.642, 0.055) (−0.642, −0.270) (−0.560, −0.350) (−0.450, −0.425) (−0.340, −0.510) (−0.220, −0.560) (−0.030, −0.574).

A stack that fits in the middle: foot plate −0.600 to −0.586, fixed race to −0.575, table to −0.556.

## Form

- **Base:** thick plate with clipped corners and chamfered edges, four hex bolts on washers near the corners, a turned race with its own ring of small screws. Keep the front edge plain: the bench pad's letter is just below it.
- **Arm:** a box girder, not a flat cut-out: two side webs with a flange along the inner and the outer edge standing proud of them, or a deep channel with ribs, thickest at the table and at the knee below the bearing. A bolted joint where it meets the table (4 to 6 bolts, a toe plate, two gussets) and a real bearing housing on top: a round boss with a bolted cover ring on the outside. Corners along the arm rounded or in several facets; no kinks like bent card.
- **Yoke:** one heavy L. The upright is a plate with a turned hub and a brake disc on the tilt axis; the beam below is deep at the corner and tapers to the bearing, with ribs or a web and flanges. The corner is the thickest place. The cradle bearing: a turned housing with a visible gap line and small screws.
- **Cradle:** a turned hub with three tapered arms, each a rib-backed casting that comes up to its jaw. Each jaw is a separate block in a guide, with a screw through it whose hex head shows at the outer end, a `bronze` step that carries the ring and a low nose with a `rubber` face. The jaws are the thing the player checks: make them read from 1 m.
- **Paint and wear:** chamfers 2 to 4 mm on all plate edges. Bare metal (`worn`) on a few edges where the ring and hands knock: broken lengths of chamfer on the arm's knee and the yoke's corner, the jaws' upper edges. Two short `stripe` bars on the arm by the tilt bearing are enough of a warning. No lettering, no lamps, no hoses, no handle.
- Bolts are hex heads on washers, 6 sides, washers 10 to 12. Turned parts 24 to 32 sides, shaded smooth with sharp shoulders. Parts seat on each other by overlapping about 1 mm; every solid closed; nothing floats.

**At most 7,000 triangles in all**; about 5,500 is right.

## Tools

Begin like this, then build with `Part`:

```python
import importlib.util, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("rig_kit", HERE.parent/"rig-kit"/"build.py")
kit = importlib.util.module_from_spec(spec); spec.loader.exec_module(kit)
Part, obj, V, rot, move = kit.Part, kit.obj, kit.V, kit.rot, kit.move
kit.OUT = HERE/"output"
kit.PALETTE["slate"] = ("5d6a78",) + kit.PALETTE["slate"][1:]
kit.PALETTE.update(worn=("6f777d", .8, .45, 0), marking=("9c701d", .05, .5, 0), stripe=("222526", .05, .5, 0))
```

`Part` methods, all in the frame above: `span(paint, low, high, bevel=0)` box between corners; `prism(paint, outline, axis, lo, hi, bevel=0)` extrudes an outline, axis `'x'` takes (z, y), `'y'` takes (x, z), `'z'` takes (x, y); `lathe(paint, base, axis, [(along, radius), …], n)`; `ring_solid(paint, base, axis, [(along, radius), …], inner_radius, n)` turned with a hole; `loft(rings, paint, smooth=False, closed=False, bevel=0)`; `rod(paint, a, b, r, n)`; `bolt(base, axis, r, h)` hex head; `hexa(paint, base, axis, r, h)`; `with p.frame(move(x, y, z) @ rot((0, 1, 0), degrees)):`. A concave outline works in `prism`, flat caps and all. `obj(name, part)` makes the node. End with `kit.reset()` before building, then `kit.bpy.context.view_layer.update()` and `kit.export("ring_stand")`.

Run, in the foreground with a long yield, one chained command:

```sh
blender -b --factory-startup --python-exit-code 1 --python models/workshop/ring_stand.py > /tmp/ring_stand.log 2>&1; tail -3 /tmp/ring_stand.log
python3 models/workshop/chamber_check.py stand
blender -b --factory-startup --python-exit-code 1 --python models/workshop/chamber_sheet.py -- stand > /tmp/ring_stand_sheet.log 2>&1; tail -2 /tmp/ring_stand_sheet.log
```

The check prints PASS, or each fault with its place. Don't edit the check or the sheet. The sheet shows the stand with the real rings: level from the player's eye, tilted to the player, on edge, with the upper ring on, bare, and from below.

Don't poll, don't re-read your own script, trim every output, view the sheet once a round.

## Done when

The check says PASS, and on the sheet the four parts read as one machine beside `t1-style.jpg`: no flat boxes, no bent card, the arm's curve clean, the jaws plain to see. Then stop. Report in ten lines: triangles for each node, what the check said, anything you couldn't do.
