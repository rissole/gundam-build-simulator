# Run chamber_frames: two turning frames for the crane, a guide pad and two paint marks

This brief is self-contained: open no AGENTS.md, skills, workshop state or other documents. Work from the repository root. You write one script, `models/rigs/chamber-frames/build.py`; it makes five GLBs in `models/rigs/chamber-frames/output/`. **Change no other file**, commit nothing, start no Godot. About 50 steps, at most 2 rounds of render, compare, fix.

A crane fetches a rocket engine's combustion chamber (320 kg, a trumpet of steel and copper 1 m across, standing on its wide end), lifts it, turns it upside down in the air and sets it on six small pads. A second frame does the same with a pair of bolted rings (124 kg, 1 m across). The player rides a platform 2.4 m away, holds a button and watches; before and after that they stand within a metre of the frames. **At a glance they must see where the frame grips, that it is shut, and which way it will turn.**

**View once each:** `models/workshop/output/ring_stand.jpg` (the stand beside these frames: same make, same paint, same weight), `design/game/rig-redesign/concepts/t1-style.jpg` (approved by the user: thick plate, gussets, real bolts, chamfers, worn paint). Sizes only from here.

## Frame and nodes

Metres, +Y up. **Every node's origin is (0, 0, 0) of its own model, unturned, no parents, no empties;** the game places and moves them. Angles `b` are bearings.

| File | Nodes | Origin |
| --- | --- | --- |
| `frame_hanger.glb` | `Bridge`, `Yoke`, `Index` | the middle of the turning axis. X lies along the axis |
| `frame_rim.glb` | `Collar` | the same point |
| | `Upper`, `Lower` | the finger's own hinge pin. +X points away from the chamber, the pin lies along Z |
| `frame_ring.glb` | `Collar` | the middle of the turning axis |
| | `Hook`, `Tooth` | on the middle of the hook's shaft, level with its heel. +X points away from the rings |
| `guide_pad.glb` | `Pad` | on the bed's top, under the pad's middle. +X points away from the engine's axis |
| `flare_marks.glb` | `Mark_1`, `Mark_2` | on the flare's axis, level with its wide end |

The same hanger carries either collar. The game uses four `Upper`, four `Lower`, four `Hook` and `Tooth`, six `Pad` for each flare.

Paints: `slate` `deep_slate` `yellow` `steel` `bronze` `rubber` `graphite` `worn` (dull bare steel) `marking` (dull worn yellow) `stripe` (hazard black). `slate` is the frame, `yellow` what grips or moves, `steel` pins and rubbed faces, `bronze` bushes. No lettering, no numbers, no lamps.

## Sizes

All boxes are limits, 0.5 mm allowed; reach every side of them.

**`frame_hanger`.** The magnets hold the bridge from above; the yoke hangs under it and can turn about Y; the collar turns between the yoke's arms about X.

- **`Bridge`**: x ±.300, z ±.150, y .865 to .900. Four round `steel` lands, radius .066, true at y .900, middles (±.220, ±.090): the magnets' faces. Nothing over y .900. A turned slewing ring on its underside, radius about .13.
- **`Yoke`**: x ±.640, z ±.090, y −.075 to .870. A beam across the top, y .785 to .870, and two arms down to round hubs on the axis. **Nothing inside |x| < .590 below y .785:** the load turns there. Arm plates x .590 to .615; hub, ribs and bearing cap out to .640. The hub's bore takes a pin of radius .025: bush inside radius .026 to .034, open through the inner plate from x .590 to .612, capped outside.
- **`Index`**: the lock pin through the +X arm at y .105, z 0. `steel` pin radius .009 from x .560 to .600, then a `yellow` pull body and T-head out to x .660, all within y .085 to .125, z ±.020. Pushed in as drawn it locks; the game pulls it .026 out along +X. Then 26 mm of `marking` and `stripe` rings on its neck, hidden in the arm's sleeve while it is in, come into sight. The arm has a hole of radius at least .012 for the pin and a sleeve round it.

**`frame_rim`**, for the chamber. The chamber, radius .500 at most, passes up and down through the collar.

- **`Collar`** stays between radius .524 and .586 about the Y axis, y −.455 to .135, and within .760 of the X axis.
  - Hoop: a rolled channel or box, radius .524 to .556, y −.425 to −.355, all round.
  - Two cheeks at ±X, thick bent plate from the hoop up to the axis: about .32 wide at the hoop, tapering to a disc of radius .130 round the axis, its outer face at |x| .584 or .586. A `steel` trunnion pin, radius .025, from the cheek out to |x| .612.
  - The +X disc has two bronze-bushed holes, .105 from the axis, inner radius .0095, open right through from x .560 to .586: one straight up (y .105, z 0), one straight down. The index pin enters them.
  - Four pairs of hinge lugs, b = 56.25, 146.25, 236.25, 326.25: middle (r cos b, y, −r sin b), r .545, with pins along the tangent at **y −.340** (upper finger) and **y −.440** (lower finger). Lugs stand at each side of the fingers, .024 to .036 from the middle for the upper, .032 to .044 for the lower. The hoop is notched between them so that the fingers can fold: nothing of the collar inside ±.023 (upper) or ±.031 (lower) of the lug's middle at radius over .528 within .020 of the pins, but the pins themselves, radius .009.
  - Four `rubber` feet under the hoop, radius .530 to .556, down to y −.455, at b = 30, 150, 210, 330: it stands on them when it isn't in use.
- **`Upper`**: x −.069 to .016, y −.035 to .016, z ±.022; over y 0 only within .016 of the pin. Its sole is flat at y −.035 over at least x −.069 to −.051, z ±.010. Hinge eye round the pin, bore radius .0095.
- **`Lower`**: x −.120 to .016, y −.016 to .056, z ±.030; below y .003 only within .016 of the pin. Its sole is flat at **y .035** over x −.100 to −.045 at z .016 to .028 on both sides. Two tines at its end, x −.120 to −.100, rise to y .056 at z ±(.016 to .030); **between them, z ±.0155, nothing over y .0352:** they stand either side of a steel spoke. Eye as above.

**`frame_ring`**, for the two rings. Their axis is at x 0, **z .040**; bearings here are (x = r sin b, z = .040 + r cos b).

- **`Collar`** stays between radius .554 and .600 about that axis, y −.215 to .150, within .760 of the X axis, and |x| .586 but for the pins.
  - Hoop: radius .554 to .580, y −.050 to .020, from b 151 round through 0 to 119. **Between b 119 and 151 nothing below y .085:** another machine's arm stands there. An arch bridges the gap, y .085 to .150, radius .556 to .600, with stout knees at both ends.
  - Two discs of radius .130 on the X axis (z 0, not .040), outer face at |x| .584 or .586, gusseted to the hoop; the same trunnion pins; on the +X disc two holes like the ones above at .105: one straight up, the other at **81.15° below the +Z side** (y −.1037, z +.0162).
  - Four guide sleeves for the hooks' shafts at b = 85, 175, 265, 355, radius .542: bore .0125, outside at most radius .012 more on the outer half only; nothing inside radius .554 but the sleeve's `bronze` lining, which stays outside radius .5285.
  - Four feet with `rubber` soles, radius .556 to .580, down to y −.215, at b = 20, 108, 200, 290.
- **`Hook`**: x −.104 to .012, y −.036 to .350, z ±.012. A round shaft, radius .012, all the way up. A foot from it to x −.104, y −.036 to 0, with a true `steel` heel at y 0 over x −.065 to −.055, z ±.010. At its end a blade, x −.104 to −.083, up to y .145, with a slot through it for the tooth, x −.111 to −.083, y .110 to .150: the tooth fills it, and the blade may close over it up to y .145.
- **`Tooth`**: a `steel` block x −.090 to −.063, y .110 to .150, z ±.010, drawn out as it holds; the game draws it in by .020 along −X.

**`Pad`**: foot x −.040 to .022, z ±.032, up to y .020 with its bolts; over that x and z ±.016 to a flat `rubber` face of at least radius .006 at **y .140**. A small brother of the yellow stools in the ring-stand picture's make: bolted foot, waisted `yellow` post, `steel` cup, `rubber` tip.

**`Mark_1`, `Mark_2`**: paint on the flare's rim, `marking`, a skin .0003 proud, never thicker than .0006. The rim's edge is a cylinder of radius .478, y 0 to .015; its upper face is y .015, inwards to radius .458. Each bar runs up the edge, from y .001, and over the upper face, straight-sided. `Mark_1`: one bar .036 wide at bearing −11.25°. `Mark_2`: two bars .014 wide, .010 between them, at bearing 191.25°. Bearings as in `frame_rim`: (r cos b, y, −r sin b). Slightly broken ends, as brushed through a stencil.

## Form

- **It must read as lifting gear that can hold a third of a tonne upside down:** rolled hoop, bent plate, forged fingers, turned pins with cotters or snap rings, castellated nuts. No plain boxes. Look at the ring stand's arm: that is the level.
- **Yoke:** arms of thick plate with two flanges and a lightening slot, widening into the hub; bent shoulders with gussets into the beam; beam as two plates with spacers, or a box with flanged edges. Hub cap with six bolts on +X and −X.
- **Collar of the chamber:** the cheeks carry everything, so they are the thickest plate, ribbed on the outside, with a big lightening hole each side of the rib. Weld beads where hoop and cheek meet.
- **Which way it turns:** on each cheek's or disc's outer face, clear of the yoke's arm, a curved arrow of raised `marking` plate about .030 wide, concentric with the axis, with one bold head; and three flat `marking` chevrons on the outside of the hoop where the rider sees it. *Chamber collar:* the +Z side goes **up**: chevrons point up, at b 270 (z +.556). *Ring collar:* the upper side goes **towards +Z**: its hoop is too low for chevrons, so put them on the discs' rims instead. The arrows stay within the radius limits and |x| .588.
- **Fingers:** drop-forged, `yellow`, with a rib along the back, a round eye and a thick root; sole and tines bare `worn` or `steel`. Shut, an upper and a lower finger bite the rim like a beak. **On the face that shows only when a finger stands open (its sole's side near the eye) put a `stripe` band.**
- **Hook:** forged, `yellow`, shaft `steel` above y .02 with a turned collar and nut at the top; the foot swells into the shaft. A `stripe` ring on the shaft that hides in the sleeve when the hook is up.
- Chamfers 2 to 5 mm on plate edges, 24 to 48 sides on hoops, 16 on pins, hex bolts on washers. Parts overlap about 1 mm where they join; every solid is closed; nothing floats; two paints never share a plane (keep them 1 mm apart).

**At most:** Bridge 1,200 triangles, Yoke 4,500, Index 350, chamber Collar 5,500, Upper 1,000, Lower 1,400, ring Collar 6,000, Hook 1,500, Tooth 250, Pad 500, Mark_1 80, Mark_2 160.

## Tools

```python
import importlib.util, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("rig_kit", HERE.parents[1]/"rig-kit"/"build.py")
kit = importlib.util.module_from_spec(spec); spec.loader.exec_module(kit)
Part, obj, V, rot, move = kit.Part, kit.obj, kit.V, kit.rot, kit.move
kit.OUT = HERE/"output"
kit.PALETTE["slate"] = ("5d6a78",) + kit.PALETTE["slate"][1:]
kit.PALETTE.update(worn=("6f777d", .8, .45, 0), marking=("9c701d", .05, .5, 0), stripe=("222526", .05, .5, 0))
```

`Part` methods: `span(paint, low, high, bevel=0)` box between corners; `prism(paint, outline, axis, lo, hi, bevel=0)` extrudes an outline, axis `'x'` takes (z, y), `'y'` takes (x, z), `'z'` takes (x, y), concave outlines work; `lathe(paint, base, axis, [(along, radius), …], n)`, radius never 0; `ring_solid(paint, base, axis, [(along, radius), …], inner_radius, n)` turned with a hole; `loft(rings, paint, smooth=False, closed=False, bevel=0)` skin over rings of equally many points; `sweep(paint, path, r, n)`; `rod(paint, a, b, r, n)`; `bolt(base, axis, r, h)`; `hexa(paint, base, axis, r, h)`; `with p.frame(move(x, y, z) @ rot((0, 1, 0), degrees)):`. `obj(name, part)` makes the node. For each file: `kit.reset()`, build, `kit.bpy.context.view_layer.update()`, `kit.export("frame_rim")`.

Run in the foreground with a long yield, one chained command (set `BLENDER` to the wrapper named in the launch message):

```sh
$BLENDER -b --factory-startup --python-exit-code 1 --python models/rigs/chamber-frames/build.py > /tmp/chamber_frames.log 2>&1; tail -3 /tmp/chamber_frames.log
python3 -B models/rigs/chamber-frames/check.py
$BLENDER -b --factory-startup --python-exit-code 1 --python models/rigs/chamber-frames/sheet.py > /tmp/chamber_frames_sheet.log 2>&1; tail -2 /tmp/chamber_frames_sheet.log
```

`check.py` prints PASS or each fault with its place. `sheet.py` draws `output/chamber_frames.jpg`: the real chamber in its frame, shut, half turned and open; the rings in theirs; a finger, a hook, a pad and the marks from close by. Don't edit either. Don't poll, don't re-read your own script, trim every output, view the sheet once a round.

## Done when

The check says PASS, and on the sheet the frames stand beside `ring_stand.jpg` as the same maker's work: grip, lock and turning direction clear without a word. Then stop. Report in ten lines: triangles for each node, what the check said, anything you couldn't do.
