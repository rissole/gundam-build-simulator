# Brief: the arm mast's two gloves and their stand

This brief is self-contained. Don't open AGENTS.md, skills, workshop state or other documents unless named here.

**You write one file,** `models/rigs/arm-mast/build_glove.py`, and by running it three models in `models/rigs/arm-mast/output/` (`mast_glove_r`, `mast_glove_l`, `mast_glove_stand`), plus pictures in `models/rigs/arm-mast/work/glove/`. Change nothing else. Don't commit.

**Look at once each:** `models/rigs/arm-mast/look.jpg` (the target for finish; a glove on its stand is at the front), `models/rigs/arm-mast/output/stands-sheet.jpg` (the finished pieces it stands beside), `design/game/rig-redesign/mast-glove-stand.jpg` (plain blocks: size and pose only).

## The machine
A player puts a hand into a heavy powered glove and a robot's hand, seven times the size, copies every finger. **The game draws no player's hand: the glove is the hand,** 0.4 to 0.8 m from the eye for minutes. It must read as worn and as a machine: a padded black gauntlet with an exoskeleton over it, not a row of boxes. It lies in a cradle on a floor stand when nobody wears it.

## Coordinates
Metres, the GLB's own axes (x, y up, z). Build the **right** glove: 0 is the wrist, **−z the fingertips, +y the thumb's side, −x the palm, +x the back of the hand.** The stand: 0 on the floor under its post, y up, **+z away from the player, −z towards him.**

```python
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import bpy
HERE = Path(__file__).resolve().parent; sys.dont_write_bytecode = True
s = spec_from_file_location("rig_kit", HERE.parents[1]/"rig-kit/build.py"); kit = module_from_spec(s); s.loader.exec_module(kit)
kit.OUT = HERE/"output"
def glove(left=False):
    p = kit.Part(); p.box("yellow", (.045, 0, -.055), (.085, .176, .095), .008)      # centre, size, bevel
    g = kit.obj("Glove", p, at=(0, 0, 0))
    # a moving part: a = kit.obj("Finger1_A", part, at=(.009, -.063, -.120), parent=g)      at: on its parent
    # an empty: kit.obj("Loom", at=(0, -.082, .225), parent=g)
    if left:
        for o in bpy.data.objects:
            o.location.x *= -1
            if o.type == "MESH":
                for v in o.data.vertices: v.co.x *= -1
                o.data.flip_normals()
```

Calls on a Part: `span(mat, lo, hi, bevel)`, `box(mat, centre, size, bevel)`; `prism(mat, outline, axis, lo, hi, bevel)` with the outline as (z, y) for `'x'`, (x, z) for `'y'`, (x, y) for `'z'`; `rod(mat, a, b, r, n)`; `lathe(mat, base, axis, [(t, r), …], n)`, axis a vector, r never 0; `ring_solid(mat, base, axis, [(t, r), …], inner_r, n)`; `torus(mat, centre, axis, R, r, nu, nv)`; `sweep(mat, path, r, n)` with `kit.fillet(points, radius, 4)`; `bolt(base, axis, r, h)`. Read `models/rig-kit/build.py` lines 126–300 only if a call is unclear. Write one finger function and use it four times. `for n, f in …: kit.reset(); f(); kit.export(n)`.

## 1. `mast_glove_r`, `mast_glove_l`: 5,000 to 11,000 triangles each, under 420 KB

Every moving node turns about **its own y axis** through its origin. At rest the hand is flat and open, no node turned.

| Node | Parent | Place on the parent | Room, lo to hi | Bends |
| --- | --- | --- | --- | --- |
| `Glove` | – | 0 | (−.095, −.095, −.133) to (.095, .100, .245) | – |
| `Finger1_A` … `Finger4_A` | `Glove` | (.009, y, −.120), y −.063, −.021, .021, .063 | (−.025, −.0195, −L−.013) to (.0235, .0195, .013), L .07332 for 1 and 4, .078 for 2 and 3 | 0 to 66° |
| `Finger1_B` … | its `_A` | (0, 0, −L) | (−.0205, −.0195, −.073) to (.0225, .0195, .013) | 0 to 90° |
| `Finger1_C` … | its `_B` | (0, 0, −.060) | (−.019, −.0195, −.0425) to (.017, .0195, .013) | 0 to 84° |
| `Thumb_A` | `Glove` | (−.006, .1095, −.030) | (−.022, −.0215, −.118) to (.022, .022, .015) | 0 to 49° |
| `Thumb_B` | `Thumb_A` | (0, 0, −.105) | (−.0195, −.0155, −.0425) to (.018, .022, .013) | 0 to −70° |
| `Lens` | `Glove` | (.090, 0, −.060) | (−.004, −.012, −.012) to (.006, .012, .012) | – |
| `Loom` (empty) | `Glove` | (0, −.082, .225) | – | – |

Positive bends close towards the palm, −x. Fill at least 70 % of each room in every direction.

- **Each finger part:** a `graphite` padded core on the palm side with quilted grooves, a `yellow` armour plate on the back, bevelled and stepped, held by two or four small `steel` screws. Between parts a `steel` knuckle: a barrel or two side discs about the y axis, radius .0128, with a visible pin head. Each part carries the barrel at its own origin; A and B also carry two side discs round the next axis, so that every part fills its room. A slim `steel` pull rod lies along the back of each part in a guide and ends short of the knuckle. Fingertips and thumb tip are `rubber` with grip ribs.
- **Room to bend:** keep the body .0165 off each knuckle's axis and slope its palm side away at 45° from there, so that the fist closes. Two parts may meet only within .0165 of the axis they share.
- **Hand** (part of `Glove`): `yellow` back plate with four raised ribs that lead to the knuckles, a `deep_slate` drive housing with the thumb's shaft at its thumb side, nothing beyond y .087 except within .0165 of the thumb's axis, `graphite` palm pad. **The palm's face stays at x −.040 or further back;** from z −.088 forward it slopes back to x −.004 at z −.105, or the fingertips strike it. A `graphite` bezel round the lens.
- **Sleeve** (part of `Glove`): from z −.012 to .240, round about z, radius .050 at the wrist, .051 at z .026, exactly .058 from .030 to .070, exactly .072 from .140 to .180, .080 at .240, straight tapers between. `rubber` bellows of three or four folds up to z .026, then a `graphite` padded cuff with two `yellow` buckled straps and a `steel` rim. The two exact stretches stay plain and round: the cradle holds it there. The cuff is open behind; close it .05 inside with a dark `rubber` lining so that nobody sees in.
- **Loom boot:** a `rubber` boot radius .012 at the empty `Loom`, pointing −y. The game draws the cable.
- **`Lens`:** a `lamp` disc radius .009, facing +x.

**The left glove** is the same model through the mirror lines above, never built twice.

## 2. `mast_glove_stand`: 1,200 to 3,000 triangles, under 140 KB
One node `Stand` and two empties on it: `Mount_Glove` (0, 1.02, −.12), `Loom_Post` (0, .62, −.055). Everything inside these rooms:

| Room | x | y | z |
| --- | --- | --- | --- |
| Foot plate, four anchors, gussets | −.12….12 | 0….065 | −.12….12 |
| Post | −.055….055 | 0….905 | −.055….055 |
| Head beam and its bracket | −.05….05 | .80….905 | −.325….055 |
| Front cradle, z −.17 | −.0925….0925 | .86…1.036 | −.19…−.15 |
| Rear cradle, z −.28 | −.0925….0925 | .86…1.036 | −.30…−.26 |
| Loom gland | −.03….03 | .59….65 | −.075…0 |

- `slate` post .09 square on a `deep_slate` foot .025 thick. On top a tapered beam reaches towards the player and carries two U-shaped `slate` cradles, lined with `rubber`. The sleeve lies in them, its axis at y 1.02 along z, radius .058 at z −.17 and .072 at z −.28. **The lining's top at x 0 is 1 to 3 mm under the sleeve,** and nothing stands in the sleeve's way when it is lifted straight up. The cradles' cheeks end in rounded `graphite` guides.
- `Loom_Post` sits in a `steel` gland with a `rubber` sleeve on the post's −z face; a conduit runs from there down to the foot.

## Rules for every model
- **Materials by name:** `yellow` moves; `slate` structure (stand only); `deep_slate` foot plates, housings; `steel` shafts, screws, rubbed faces; `graphite` pads and grips; `rubber`, `bronze`, `lamp`. No textures: the game adds grain.
- Small round pieces 12–20 sides, the sleeve 40–48. Any edge 60 mm or longer between two faces both wider than 25 mm needs a bevel of 2–8 mm. **Soft shapes on the glove:** pads bulge, plates have rounded corners.
- Each solid is closed, faces outward, and touches or enters another solid of its node. Faces of different colour never lie in one plane: keep them 1 mm apart. No lettering.

## Check and pictures
`blender -b --factory-startup --python-exit-code 1 --python models/rigs/arm-mast/build_glove.py`, then
`blender -b --factory-startup --python-exit-code 1 --python models/rigs/arm-mast/check_glove.py` must print `ALL PASS`: it closes the finished fingers 2° at a time, with and without the bar, swings the thumb, and lifts the glove out of its cradle. Run it; don't read or change it. Then render one sheet, `work/glove/sheet.jpg`, 1800 × 1200, plain grey floor, one sun and a soft sky: the right glove open from the wearer's eye (behind, above), half shut with finger 1 leading, a fist with the thumb across, the palm side open, the glove lying in the stand's cradle, the stand alone. Turn the nodes by the "Bends" column for this.

## Ways of working
Run Blender in the foreground with a long yield, build and check in one command, output through `| tail -30`. No whole files printed. At most two rounds of render, look and correct after the first `ALL PASS`: compare with `look.jpg` for weight, joints and screws that hold something. Then stop. End with ten lines at most: triangles and KB per model, what of the lists you left out and why.
