# Brief: the arm mast's hoist arm, button post, low step and turning bar

This brief is self-contained. Don't open AGENTS.md, skills, workshop state or other documents unless named here.

**You write one file,** `models/rigs/arm-mast/build_stands.py`, and by running it four models in `models/rigs/arm-mast/output/`, plus pictures in `models/rigs/arm-mast/work/stands/`. Change nothing else. Don't commit.

**Look at once each:** `models/rigs/arm-mast/look.jpg` (the target for finish), `models/rigs/arm-mast/work/tower/sheet.jpg` (the finished tower they bolt to), `models/rig-kit/output/renders/contact-sheet.jpg` (the controls they carry, and the handrail style).

## The machine
An 8.9 m mast lifts a robot's arm. The player hauls a hand chain that hangs from a wheel on a bracket beside it, presses two oil buttons on a post, climbs a low step to work behind the arm, and pushes a ring round with a loose steel bar. All four pieces are seen from within a metre: **fabricated steel with plates, gussets and bolts, not boxes.**

## Coordinates
Metres, **(x, f, h)**: x right, f forward, h up from the floor. The robot's shoulder hangs over (0, 0). `±` means mirrored in x. The kit writes `(x, y up, z)`, so give the kit's points through the frame in the snippet: inside it you write (x, f, h) and axis names `'x'`, `'y'` = f, `'z'` = h. Node positions go through `at()`.

```python
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.dont_write_bytecode = True
s = spec_from_file_location("rig_kit", HERE.parents[1]/"rig-kit/build.py"); kit = module_from_spec(s); s.loader.exec_module(kit)
kit.OUT = HERE/"output"; MAST = kit.rot((1, 0, 0), -90); at = lambda x, f, h: (x, h, -f)
def step():
    p = kit.Part()
    with p.frame(MAST):
        p.span("deck", (-1.66, -1.80, .50), (-.84, -.65, .51), .002)   # (x, f, h) both corners, bevel
    top = kit.obj("Step", p, at=(0, 0, 0))
    # an empty node: kit.obj("Mount_Wheel", at=at(1.30, -1.54, 2.52), m=kit.rot((0, 1, 0), 180), parent=top)
    # Mount_Buttons: m=kit.rot((1, 0, 0), -25) @ kit.rot((0, 1, 0), 180)
MODELS = {"mast_step": step}
names = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else list(MODELS)
for n in names: kit.reset(); MODELS[n](); kit.export(n)
```

Calls on a Part: `span(mat, lo, hi, bevel)`, `box(mat, centre, size, bevel)`; `prism(mat, outline, axis, lo, hi, bevel)` with the outline as (h, f) for `'x'`, (x, h) for `'y'`, (x, f) for `'z'`; `rod(mat, a, b, r, n)`; from here on `axis` is a vector, (0, 0, 1) for up: `lathe(mat, base, axis, [(t, r), …], n)`, r never 0; `ring_solid(mat, base, axis, [(t, r), …], inner_r, n)`; `torus(mat, centre, axis, R, r, nu, nv)`; `sweep(mat, path, r, n)` with `kit.fillet(points, radius, 4)`; `bolt(base, axis, r, h)`, a hexagon head standing on `base`; `hexa(mat, base, axis, r, h)`. Read `models/rig-kit/build.py` lines 126–300 only if a call is unclear. Write small helpers of your own (bolted end plate, gusset, anchor with washer) and use them everywhere.

## 1. `mast_hoist`: node `Hoist` at the origin; 2,500 to 4,500 triangles, under 220 KB

| Room | x | f | h |
| --- | --- | --- | --- |
| Wall plate | .70….735 | −1.78…−1.42 | 1.90…2.68 |
| Arm, knee brace | .70…1.46 | −1.75…−1.555 | 1.88…2.61 |
| Gear box | 1.14…1.46 | −1.77…−1.54 | 2.36…2.69 |

- **Wall plate** `slate`, 25 mm, against the mast's right upright (its face is x .70), ten bolts. **Arm:** a tapered box or two channels with stiffeners, h 2.42…2.60, and a brace .10 × .10 at f −1.65 from a foot on the wall plate at h 1.97 to a bolted pad under the gear box at x 1.24, h 2.36; both its ends cut flat, a gusset at each.
- **Gear box** `deep_slate`: a cast housing with a bolted cover, ribs, a sight glass (`steel` ring, `graphite` disc), a drain, a round `steel` flange seat .22 across on its front whose face is exactly f −1.54. Inside the arm a shaft goes to the mast: show it as a bolted flange ring where the arm enters the box.
- Empty nodes: `Mount_Wheel` (1.30, −1.54, 2.52), turned 180° about the upright axis so that its own z points forward; `Mount_Lamp` (.93, −1.555, 2.51), turned the same, on a flat spot .10 × .15 of the arm's front.

## 2. `mast_buttons`: node `Buttons_Post` at the origin; 700 to 1,500 triangles, under 70 KB
Room x 1.54…1.96, f −1.36…−.94, h .02….99. A `slate` square post .10, middle at (1.80, −1.15), on a foot x 1.55…1.95, f −1.30…−1.00, .025 thick, with four anchors and four small gussets. On top a wedge head whose flat upper face, .24 (x) × .46 along the slope, passes through (1.80, −1.15, .885) and faces up and forward, 25° from level. A conduit up its back with clips and a gland. On its left side two `steel` forks with yellow lining, middles at h .36 and .64 and at most .06 high, hold a loose bar Ø.06 upright with its axis at (1.60, −1.15). They are open to the front, .062 wide inside. Under the bar's end, at h .065, a cup on the foot, its front rim at most h .095. The player lifts the bar 40 mm out of the cup and draws it forward, so keep free: radius .046 round the axis at h .22….32, radius .05 at h .74….99, and x 1.57…1.63 in front of the axis above h .10. Empty node `Mount_Buttons` at that point: own y along the face's outward direction, own z down the slope to the player in front.

## 3. `mast_step`: node `Step` at the origin; 3,000 to 5,500 triangles, under 260 KB

| Room | x | f | h |
| --- | --- | --- | --- |
| Deck and frame | −1.66…−.84 | −1.80…−.62 | .40….52 |
| Legs, braces | −1.66…−.84 | −1.80…−.62 | .02….45 |
| Treads, stringers | −1.66…−.84 | −.70….08 | .02….45 |
| Handrail, outer toe board | −1.66…−1.58 | −1.80…−.62 | .40…1.635 |
| Rear toe board | −1.66…−.84 | −1.80…−1.775 | .50….61 |

- **Deck:** `deck` plate, top exactly h .51, on an .08 channel frame; a `yellow` nosing along the front edge, f −.67…−.62; a `slate` toe board .10 high outside and behind.
- **Two treads** with `yellow` nosings, tops h .34 (f −.63…−.31) and h .17 (f −.27….05), on two plate stringers that stand on the floor plate (h .02).
- **Legs:** outside at x −1.58, f −1.72 and −.72, inside at x −.92, f −1.20 and −.72, with foot plates .16 square and anchors, braced. The mast's foot fills x −.98…−.28, f −2.06…−1.30 up to h .12, and two ribs at f −1.70 and −1.50 slope from x −.95 there up to x −.70 at h .80: keep out of it, and let the deck reach over it.
- **Handrail** `ochre` tube radius .018, three posts at x −1.62, f −1.76, −1.21 and −.66, rails at h 1.06 and 1.61, returned down at the front end, black clamps as in the kit.
- Keep empty: x −.835….., all heights (the machine moves there), and the space over the deck and treads except the rail and toe boards.

## 4. `capstan_bar`: node `Bar`; 250 to 900 triangles, under 30 KB
Origin: the inner end; it runs along +x to 1.10. `steel` shaft radius .030 exactly to x .70, its end chamfered 4 mm, and a shallow groove at x .17, then a collar radius .040 at x .195….215; grip from x .70: `graphite` sleeve radius .042 with four rings of grooves, `steel` end cap. Empty node `Hand` at (.90, 0, 0). Room radius .045 round its axis.

## Rules for every model
- Every point inside the listed room (1.5 mm allowed); every line of the room gets something in it.
- **Materials by name:** `yellow` moves, and edges to step on; `slate` structure; `deep_slate` foot plates, boxes; `deck` walked-on plate; `ochre` handrails; `steel` shafts, bolts, rubbed faces; `graphite` grips; `rubber`, `bronze`. No textures: the game adds paint grain.
- Plates over 25 mm get bevels of 2–4 mm, castings 8–12 mm. Round pieces have 32–48 sides when wider than .3, 24 above .1, 12–16 below, 8 for screws. No bolts under M12. **No square outer edges:** any edge 60 mm or longer between two faces both wider than 25 mm needs its bevel; the checker counts the square ones.
- Each solid is closed, faces outward, and touches or enters another solid of its node. Faces of different colour never lie in the same plane: keep them 1 mm apart. No lettering.

## Check and pictures
`blender -b --factory-startup --python-exit-code 1 --python models/rigs/arm-mast/build_stands.py [-- model]`, then
`blender -b --factory-startup --python-exit-code 1 --python models/rigs/arm-mast/check.py -- mast_hoist mast_buttons mast_step capstan_bar motion` must print `ALL PASS`, then
`blender -b --factory-startup --python models/rigs/arm-mast/render.py -- stands` writes `work/stands/sheet.jpg`. Run them; don't read or change them.

## Ways of working
Run Blender in the foreground with a long yield, build and check in one command, output through `| tail -30`. No whole files printed. At most two rounds of render, look and correct after the first `ALL PASS`: compare the sheet with `look.jpg` for weight, joints, bolts that sit where they hold something. Then stop. End with ten lines at most: triangles and KB per model, what of the lists you left out and why.
