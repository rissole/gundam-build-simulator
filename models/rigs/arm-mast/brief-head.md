# Brief: the arm mast's carriage and head

This brief is self-contained. Don't open AGENTS.md, skills, workshop state or other documents unless named here.

**You write one file,** `models/rigs/arm-mast/build_head.py`, and by running it `models/rigs/arm-mast/output/mast_carriage.glb` and `mast_head.glb`, plus pictures in `models/rigs/arm-mast/work/head/`. Change nothing else. Don't commit.

**Look at once each:** `models/rigs/arm-mast/look.jpg` (the target for shape and finish), `design/game/rig-redesign/mast-machine.jpg` (proportions, plain blocks), `models/rigs/chest-lift/output/contact-sheet.jpg` (a finished machine of the same workshop).

## The machine
A yellow carriage climbs two rails on the front of an 8.9 m mast. Its two fork arms hold a bell on two stubs; the bell sits over the shoulder ball of a robot's arm like a cap, and two jaws close under the ball. The bell tips: mouth forward to take a ball lying on a cart, mouth down once the arm hangs. A round hydraulic turner on the left arm's end tips it. The player throws a two-handed handle on the right to shut the jaws, standing half a metre away. This is the piece of the machine looked at most: **heavy castings and welded plate, not boxes.** Two earlier machines were turned down as "scripted block models".

## Coordinates
Metres, **(x, f, h)**: x right, f forward, h up, measured from the middle of the ball, which is the origin of both models. `±` means mirrored in x. The kit writes `(x, y up, z)`, so give the kit's points through the frame in the snippet: inside it you write (x, f, h) and axis names `'x'`, `'y'` = f, `'z'` = h. Node positions go through `at()`.

```python
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.dont_write_bytecode = True
s = spec_from_file_location("rig_kit", HERE.parents[1]/"rig-kit/build.py"); kit = module_from_spec(s); s.loader.exec_module(kit)
kit.OUT = HERE/"output"; MAST = kit.rot((1, 0, 0), -90); at = lambda x, f, h: (x, h, -f)
def head():
    p = kit.Part()
    with p.frame(MAST):
        p.span("yellow", (-.24, -.62, -.10), (.24, -.36, -.06), .004)   # (x, f, h) both corners, bevel
    top = kit.obj("Head", p, at=(0, 0, 0))
    # each moving piece: a new Part drawn from its own pivot, then kit.obj("Jaw_L", q, at=at(-.16, -.50, 0), parent=top)
MODELS = {"mast_head": head}
names = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else list(MODELS)
for n in names: kit.reset(); MODELS[n](); kit.export(n)
```

Calls on a Part: `span(mat, lo, hi, bevel)`, `box(mat, centre, size, bevel)`; `prism(mat, outline, axis, lo, hi, bevel)` with the outline as (h, f) for `'x'`, (x, h) for `'y'`, (x, f) for `'z'`; `rod(mat, a, b, r, n)`; `lathe(mat, base, axis, [(t, r), …], n)`, r never 0; `ring_solid(mat, base, axis, [(t, r), …], inner_r, n)`; `torus(mat, centre, axis, R, r, nu, nv)`; `sweep(mat, path, r, n)` with `kit.fillet(points, radius, 4)`; `bolt(base, axis, r, h)`, a hexagon head standing on `base`; `hexa(mat, base, axis, r, h)`. Read `models/rig-kit/build.py` lines 126–300 only if a call is unclear. Write small helpers of your own (bolted end plate, gusset, anchor with washer) and use them everywhere.

## 1. `mast_carriage`: node `Carriage` at the origin; 6,000 to 11,000 triangles, under 480 KB

| Room | x | f | h |
| --- | --- | --- | --- |
| Plate with ribs | ±.66 | −1.32…−1.13 | −.72….58 |
| Shoes | ±.44….62 | −1.398…−1.30 | −.64…−.40 and .34….58 |
| Fork arms | ±.535….705 | −1.21….15 | −.52….37 |
| Chain lugs | ±(.072….168) | −1.35…−1.19 | .48….64 |
| Turner with its lines | −.80…−.53 | −1.25….135 | −.135….26 |
| Pin's housing | .70….81 | −.27…−.135 | −.06….06 |
| Dogs; pin | ±.385….425; .70….81 | −1.385…−1.15; −.27…−.085 | −.40…−.12; −.06….06 |

- **Plate:** 25 mm sheet at f −1.32…−1.295 with a rim, three upright and three level ribs in front of it, cut corners, bolts along the rim. Two windows x ±.36….445, h −.39…−.14 go right through for the dogs.
- **Four shoes:** they run on a `steel` T-rail whose head fills x ±.470….570, f −1.374…−1.340 and whose foot fills x ±.495….545, f −1.40…−1.374. Each shoe is a cast block on both sides of the head with `bronze` faces 1 to 2 mm off its sides and lips that reach behind it to x ±.489 and ±.551; a `steel` roller, axis along x, comes through a pocket in the plate to f −1.3385. Nothing touches the rail.
- **Fork arms:** welded boxes .16 wide, side outline, here as (f, h) while `prism` wants (h, f): (−1.20, −.50) (−.85, −.085) (−.08, −.085) (0, −.125) (.09, −.085) (.13, 0) (.10, .08) (0, .125) (−.80, .15) (−1.20, .36). Side plates set 10 mm inside the flanges, a gusset to the plate above and below, two round holes with rims. At the end a bearing for a stub Ø.16 along x through the origin: bore radius .082, `bronze` bush, bolted cap.
- **Chain lugs:** at x ∓.12 two cheeks and a `steel` pin, radius .008….016, along x at (f −1.32, h .60), room between the cheeks .064.
- **`Dog_L`, `Dog_R`,** pivots (∓.405, −1.26, −.24): cast `steel` hooks in the windows, .036 wide, hanging back and down to a nose at f −1.383, h −.33, .014 high, blunt; a sprung tail in front. They turn about x by +12° to ride over the strip, so leave the window free round them. Pivot pins belong to the carriage.
- **`Tip_Pin`,** pivot (.77, −.13, 0): `steel` pin radius .015 along f, own f from −.07 to +.04, with a yellow pull ring behind. Slides .05 back. Its housing bolts to the right fork arm.
- **Turner,** fixed on the left arm's end: `slate` round housing, axis along x through the origin, radius .125, x −.795…−.708, bore radius .047 for the shaft, a flange with ten bolts against the arm, a bolted end cover, two ports with elbows on top. Two `rubber` lines with ferrules run back on top of the arm between its flanges, clipped every .3, to a fitting on the plate.

## 2. `mast_head`: node `Head` at the origin; 9,000 to 14,000 triangles, under 640 KB

| Room | x | f | h |
| --- | --- | --- | --- |
| Bell and cap | ±.47 | ±.47 | −.115….62 |
| Stubs | ±.44….80 | ±.13 | ±.13 |
| Jaw bracket and motor | ±.25 | −.63…−.35 | −.47….16 |
| Jaws with their gears | ±.49 | −.68….49 | −.43…−.12 |
| Handle's outrigger, hoses | .10….70 | −.62….41 | −.10….78 |

- **Bell:** a cast dome like the one in `look.jpg`: outside radius .34 at h .40, .46 from h .26 down to a bolted rim at h −.11 with a facetted yellow skirt; cap radius .09 on top at h .46….54 with a lifting eye; eight shallow ribs or bolted segments so that it isn't a plain bowl. Inside, a `rubber` liner exactly on radius .340 round the origin from h 0 to h .30, `yellow` shell behind it. Below h 0 nothing of the bell comes inside radius .345.
- **Stubs:** `steel`, radius .08 along x from the bell's bosses to |x| .75. Right: a disc radius .12, x .75….79, with a slot at its back that takes the pin (slot Ø.034 along f at h 0, from f −.12 to −.085). Left: the stub goes on through the turner, a bare shaft of radius .045 from |x| .705 to .80, its end face with a keyway and one yellow stripe so that the turn is seen. Between |x| .535 and .705 only the bare stub.
- **Jaw bracket:** two plates .24 half wide, h −.10…−.06 and −.46…−.43, joined by a back plate at f −.62…−.59 (above h −.17 only two posts, x ±(.205….24), so that the gears pass) and hung on the bell's rim by two gussets; hinge pins radius .025 along h at (±.16, −.50). On the right pin above the upper plate a small `slate` hydraulic motor to h .15: round body on a bolted flange, end cap, two ports with elbows.
- **`Jaw_L`, `Jaw_R`,** pivots (∓.16, −.50, 0), shut at rest; they turn about h by +80° and −80°. Each is a cast half ring round the h axis from −60° to +90° off its outward side (so they meet in front with 1 mm between them and leave 60° open behind). Upper band `yellow`, h −.32…−.17: inner face in 10° steps with its corners on radius .2940, so its flats lie at .2929 (the ball, radius .338, touches its upper edge), outer .48, facetted outside in steps of 10° with a bolt in every second. Lower band `rubber` tongue on a yellow backing, h −.42…−.325: inner radius .1105, outer .20, tied to the upper band by ribs. An arm runs back to a hinge eye round the pin, between the bracket's plates. Round each hinge a gear sector, h −.16…−.125, pitch radius .16, tip radius under .172, coarse teeth 15° apart, only from the side facing the other hinge round to straight behind, so that the two mesh at x 0 all through 80°: with the jaws shut, on `Jaw_R` a tooth lies on the line between the hinges, on `Jaw_L` a gap; teeth at most 6.6° wide at radius .16. Hinge eye radius at most .08, and the arm no further back than .025 behind the line from the pin to the upper band's rear outer corner.
- **Outrigger:** a curved cast arm from the bell's right shoulder to a pad .18 (x) × .16 (f) × .02 whose flat underside lies at h .650, middle (.60, .30), four bolts through. Where x is over .50 keep f over .20. Empty node `Mount_Handle` at (.60, .30, .650), not turned. The kit's handle will hang from it down to h −.06 with its valve on the bell's side (x .43….52, f .23….37, h .48….60: keep free). Two `rubber` hoses with ferrules, radius .012, run from the kit's hose ends at (.46, .255) and (.46, .345), h .634, over the bell's shoulder, clipped to it, to the motor.

## Rules for both models
- Every point inside the listed room (1.5 mm allowed); every line of the room gets something in it.
- **Keep empty:** inside the ball, radius .3385; radius .1095 round the h axis below it; radius .30 round the h axis from h −.60 to −.425; the rail's head and foot, h −.72….58; the notch strip x ±.378….432, f −1.40…−1.368 except the dogs; x over .72 or under −.72 for f behind −.50 (another machine parks there; this holds with the jaws shut). With the jaws open 80° nothing of them comes nearer the h axis than .345.
- **Travel without touching:** head 0…90° (mouth forward) in the fork, jaws 0…80° at both ends, dogs, pin. Only the stubs in their bearings, the shaft in the turner and the pin in its slot enter each other.
- **Materials by name:** `yellow` moves; `slate`, `deep_slate` fittings; `steel` rods, pins, bolts, rubbed faces; `graphite`, `rubber`, `bronze`. No textures: the game adds paint grain.
- Plates over 25 mm get bevels of 2–4 mm, castings 8–12 mm. Round pieces have 32–48 sides when wider than .3, 24 above .1, 12–16 below, 8 for screws. No bolts under M12. **No square outer edges:** any edge 60 mm or longer between two faces both wider than 25 mm needs its bevel; the checker counts the square ones.
- Each solid is closed, faces outward, and touches or enters another solid of its node. Faces of different colour never lie in the same plane: keep them 1 mm apart. No lettering.

## Check and pictures
`blender -b --factory-startup --python-exit-code 1 --python models/rigs/arm-mast/build_head.py [-- model]`, then
`blender -b --factory-startup --python-exit-code 1 --python models/rigs/arm-mast/check.py -- mast_carriage mast_head motion` must print `ALL PASS`, then
`blender -b --factory-startup --python models/rigs/arm-mast/render.py -- head` writes `work/head/sheet.jpg`. Run them; don't read or change them.

## Ways of working
Run Blender in the foreground with a long yield, build and check in one command, output through `| tail -30`. No whole files printed. At most two rounds of render, look and correct after the first `ALL PASS`: compare the sheet with `look.jpg` for weight, joints, bolts that sit where they hold something. Then stop. End with ten lines at most: triangles and KB per model, what of the lists you left out and why.
