# Brief: the arm mast's two elbow holds

This brief is self-contained. Don't open AGENTS.md, skills, workshop state or other documents unless named here.

**You write one file,** `models/rigs/arm-mast/build_hold.py`, and by running it two models in `models/rigs/arm-mast/output/` (`elbow_hold_r`, `elbow_hold_l`), plus pictures in `models/rigs/arm-mast/work/hold/`. Change nothing else. Don't commit.

**Look at once each:** `models/rigs/arm-mast/look.jpg` (the target for finish), `models/rigs/arm-mast/output/machine-sheet.jpg` (the finished mast it bolts to), `design/game/rig-redesign/mast-elbow-hold.jpg` (plain blocks: place and motion only).

**Every box, place and limit is in `models/rigs/arm-mast/hold_spec.json`.** Print it once. Load it in your script and take the numbers from it; type only those that stand here.

## The machine
A robot's forearm weighs 1.8 t and hangs from its elbow. Before the arm's own rams work, two telescopic beams on the mast push the elbow's lower axle level, forwards and back, and so bend the arm. The player draws the beams out 1.40 m by a grip, pushes a shoe under each end of the drum until a pin snaps, and turns a hand wheel that rides beside the elbow. He stands 0.6 m away: **a fabricated, greased, oil-driven machine. Every piece bolted, welded, guided or pinned to the next; no plain boxes.**

## Coordinates
Metres, **(x, f, h)**: x right, f forward, h up; the GLB's own axes are (x, h, −f). The origin is the mast's, on the floor under the robot's shoulder. **Export parked, with the shoe open, the carrier up, the pin home.** Boxes in the JSON are on their node. `Carrier` stands where the drum's middle will be, and `Shoe` on it, so that all their numbers count from the drum's middle, with the shoe shut.

```python
import json, sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import bpy
HERE = Path(__file__).resolve().parent; sys.dont_write_bytecode = True
s = spec_from_file_location("rig_kit", HERE.parents[1]/"rig-kit/build.py"); kit = module_from_spec(s); s.loader.exec_module(kit)
kit.OUT = HERE/"output"; MAST = kit.rot((1, 0, 0), -90); at = lambda x, f, h: (x, h, -f)
SPEC = json.loads((HERE/"hold_spec.json").read_text())
def box(p, node, piece, bevel=.002):                       # a piece that is a plain plate or bar, straight from the JSON
    q = SPEC["pieces"][node][piece]; p.span(q["mat"], *zip(q["x"], q["f"], q["h"]), bevel)
def pipe(p, mat, lo, hi, hole, c=.002):                    # a square tube along f: corners (x, f, h), hole ((x, h), (x, h)), every edge cut by c
    def ring(x0, x1, h0, h1, f, c): return [(x, f, h) for x, h in ((x0+c, h0), (x1-c, h0), (x1, h0+c), (x1, h1-c), (x1-c, h1), (x0+c, h1), (x0, h1-c), (x0, h0+c))]
    (x0, f0, h0), (x1, f1, h1) = lo, hi; (a0, b0), (a1, b1) = hole; o = lambda f, e=0: ring(x0+e, x1-e, h0+e, h1-e, f, c); n = lambda f, e=0: ring(a0-e, a1+e, b0-e, b1+e, f, .0005)
    p.loft([o(f0, c), o(f0+c), o(f1-c), o(f1, c), n(f1, c), n(f1-c), n(f0+c), n(f0, c)], mat, closed=True)
def build(left):
    p = kit.Part()
    with p.frame(MAST): box(p, "Hold", "front foot")        # inside the frame you write (x, f, h) and axis names 'x', 'y' = f, 'z' = h
    hold = kit.obj("Hold", p, at=(0, 0, 0))
    # a moving part: kit.obj("Stage1", part, at=at(0, -1.30, 1.32), parent=hold); an empty: kit.obj("Hand", at=at(…), parent=shoe)
for name, left in (("elbow_hold_r", False), ("elbow_hold_l", True)):
    kit.reset(); build(left)
    if left:
        for o in bpy.data.objects:
            o.location.x *= -1
            if o.type == "MESH":
                for v in o.data.vertices: v.co.x *= -1
                o.data.flip_normals()
    kit.export(name)
```

Calls on a Part: `span(mat, lo, hi, bevel)`, `box(mat, centre, size, bevel)`; `prism(mat, outline, axis, lo, hi, bevel)` with the outline as (h, f) for `'x'`, (x, h) for `'y'`, (x, f) for `'z'`; `rod(mat, a, b, r, n)`; from here on `axis` is a vector: `lathe(mat, base, axis, [(t, r), …], n)`, r never 0; `ring_solid(mat, base, axis, [(t, r), …], inner_r, n)`, a round piece with a hole; `sweep(mat, path, r, n)` with `kit.fillet(points, radius, 4)`; `bolt(base, axis, r, h)`; `hexa(mat, base, axis, r, h)`. Read `models/rig-kit/build.py` lines 126–300 only if a call is unclear.

## Nodes and motion
No mesh node is turned or scaled in the file. Places are (x, f, h) on the parent.

| Node | Hangs on | Place | What the game does with it (GLB axes) |
| --- | --- | --- | --- |
| `Hold` | – | 0 | Stands |
| `Stage1`, `Stage2` | `Hold`, `Stage1` | (0, -1.3, 1.32), (0, .034, 0) | Slide out along −z, 0 to 0.74 and 0 to 0.6596, in step; the hard stop comes 5 mm later |
| `Carrier` | `Stage2` | (0, .42, .0764) | Down along −y, 0 to 0.1464 |
| `Shoe` | `Carrier` | (.17, 0, 0) | In along −x on the right, +x on the left, 0 to 0.170 |
| `Pin` | `Carrier` | (.76, -.2835, -.006) | Up, 0 to 0.020, while the shoe slides; home in both end places |
| `Reel` | `Hold` | (.77, -1.355, 1.155) | Turns about x, −1 rad for 0.062 of way out |
| `Hose` | `Hold` | (.77, -1.355, 1.217) | Stretches: scale z 1 to 10.4. So a plain rod of radius .008, nothing on it |
| `Spring` | `Stage2` | (.76, .097, -.062) | Stretches: scale y 1 to 2.47. A coil along h, radius .009, wire .0014 four-sided, nine or ten turns |
| `Mount_Wheel`, `Mount_Lamp` | `Carrier` | (.8, -.04, -.04), (.8005, -.32, .085) | Empties for the kit's `hand_wheel` and `wall_lamp`: `m=kit.rot((0, 1, 0), 90)`; on the left hold the lamp's is −90 |
| `Mount_Grip` | `Shoe` | (.5835, .2955, -.15) | Empty for the kit's `grab_handle`: `m=kit.rot((0, 1, 0), 180) @ kit.rot((0, 0, 1), 90)` |
| `Hand` | `Shoe` | (.8875, -.2725, -.14) | Empty in the middle of the pull handle, not turned |

**The left hold** comes from the same function through the mirror lines. It leaves out every node and piece marked `right` in the JSON: `Mount_Wheel`, `Mount_Grip`, wheel arm, valve block, oil tube with its foot and gland.

## The pieces that are more than a plate
Everything not named here is a plate, bar or block: `box()` with a bevel of 1–4 mm.

- **`Hold`.** `sleeve`: `pipe`, hole x .713….805, h 1.257…1.383. `mouth frame`: the same hole, a heavy frame round its mouth. `mouth pads`: four bronze strips on the hole's walls that leave x .7215….7985, h 1.2595…1.3805 free. Each foot lies on the upright's face with **four bolts,** two over and two under the sleeve, heads outward; its rib stands between the lower two and carries the sleeve. The two glands on the end plate are the first ram's rod end (lower) and the second ram's oil tube (upper): a round collar radius .017, then a smaller nut. The oil pipe, radius .005, leaves the lower gland, bends under the sleeve at x .790, h 1.2425 and runs forward through three clips to the reel. `reel cheeks`: two plates 7 mm thick that hang from the sleeve and narrow towards the axle, radius .008. Two grease nipples on the outer face.
- **`Stage1`.** `beam`: `pipe`, wall 6 mm. `collar`: a frame round its nose with the same hole x .728….792, h ±.054. `collar pads`: four bronze strips that leave x .7295….7905, h ±.0525 free. One nipple outside.
- **`Stage2`.** `beam` closed. `nose`: a stepped or ribbed casting inside its box, four bolt heads on its rear face above and below the beam. `ram's pin`: a round head on top, radius .013. `tongue`: runs in the carrier's slot and carries **four rollers,** two each side, axes along x at f .097, h ±.045, radius .013, 15 mm wide, on hidden axles. `hose block`: the hose ends in its rear face. `tube gland`: `ring_solid` round x .806, f .035, outer radius .013, hole .0068.
- **`Carrier`.** A channel open to the rear: web, two walls, two return lips, floor, roof. The rollers run between web and lips, the tongue through the slot between them. A window in the outer wall shows the spring. `key`: a bronze dovetail along x, 60 mm high at the web and 80 at its face, outline (h, f) (−.130, −.2975), (−.070, −.2975), (−.060, −.277), (−.140, −.277). `pin's guide`: `ring_solid`, upright round x .76, f −.2835, outer radius .0142, hole .0082. `oil tube`: radius .006 at x .806, f −.385; it slides through the gland and brings the wheel its oil. `wheel arm`: a welded box arm over the shoe. `valve block`: the steering valve behind the wheel, with two plugs below. One nipple on the outer wall at f −.321, h −.030.
- **`Shoe`.** Welded: sole, front cheek, aft cheek. The two slide bars on the aft cheek's back leave a dovetail groove for the key: `lower slide bar` outline (−.250, −.295), (−.1322, −.295), (−.1422, −.2745), (−.250, −.2745); `upper slide bar` starts (−.0678, −.295), (−.0578, −.2745) and reaches h .012. **Two notches for the pin** in its top edge, x .580….600 and .750….770, floor h −.012. A steel stop closes each end of the groove. Three bronze linings face the drum at .2505 from its middle. A steel lip stands on each cheek and catches the drum's face. Two gussets, 10 mm thick, in each inner corner, triangles with legs of 60 mm. `pull handle`: a round loop, bar radius .0125, centre line f −.2725, h −.2075…−.0725, x to .8875. Weld seams of 2–3 mm only on the outboard side, x .622, where the cheeks stand on the sole.
- **`Pin`.** Radius .0075, rounded end; knob radius .012, knurled or grooved.
- **`Reel`.** Two flanges radius .070 with **five bolts** on the outer one, which show it turning; the wound hose between them, grooved, radius .053. All of them `ring_solid` with a hole of radius .0095 for the axle.

`details` in the JSON gives the room beside the pieces for heads, nipples and seams, `bolts` where heads are counted. Nothing may stand anywhere else. **Build every piece in the JSON as its own closed solid or solids,** within 0.9 mm of its box and reaching each of its faces within 1.6 mm; don't join two pieces into one mesh island.

## Rules
- **Materials by name:** as the JSON says. No others, no textures, no lettering. The kit's own lamp, wheel and grip never go into these files.
- Triangles and KB: `limits` in the JSON. Round pieces 12–24 sides. Any edge 60 mm or longer between two faces both wider than 25 mm needs a bevel of 2–4 mm.
- Each solid is closed, faces outward, and touches or enters another solid of its node. Faces of different colour never lie in one plane: keep them 1 mm apart.

## Check and pictures
`blender -b --factory-startup --python-exit-code 1 --python models/rigs/arm-mast/build_hold.py`, then
`blender -b --factory-startup --python-exit-code 1 --python models/rigs/arm-mast/check_hold.py` must print `ALL PASS`: it measures every piece, moves both holds through the whole job in 2 mm, 10 mm and half-degree steps, and drives the mast's carriage past. It takes some minutes. Run it; don't read or change it.

Then render one sheet, `work/hold/sheet.jpg`, 1800 × 1200, plain grey floor, one sun and a soft sky, with the kit's `hand_wheel`, `wall_lamp` and `grab_handle` (`models/rig-kit/output/*.glb`) on their mounts and `output/mast_tower.glb` at the origin: 1 both holds parked, from the front right, eye 1.60 high; 2 the right one drawn out 1.3996 with the shoe shut, from (1.55, .36, 1.60); 3 its shoe and carrier close, open; 4 the same from behind and outside, with rollers, spring and hose; 5 the feet and end plate; 6 the left shoe close, shut.

## Ways of working
Run Blender in the foreground with a long yield, build and check in one command, output through `| tail -30`. No whole files printed but the JSON. At most two rounds of render, look and correct after the first `ALL PASS`: compare with `look.jpg` for weight, seams and bolts that hold something. Then stop. End with ten lines at most: triangles and KB per model, what you left out and why.
