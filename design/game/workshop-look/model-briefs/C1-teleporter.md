# Run C1: the crane teleporter

This brief is self-contained: open no AGENTS.md skills, workshop state, README or other documents. Work from the repository root. Your script is `models/workshop/crane_teleporter.py`. About 45 steps, at most 2 rounds of render, compare, fix.

A round pad on the hall's floor. The player walks on, presses one large lit button on a waist-high rail, and stands on the crane. It is the only science fiction in a hall of blue painted steel, so it must look built, from castings, glass, copper and bolts, with the amber light of the robot's power core.

View once: `design/game/workshop-look/paintings/crane-teleporter-final.jpg`, chosen by the user. Take shapes, light and mood from it; **sizes only from here.** Different on purpose: the button is 0.20 across and in the middle of the rail; the rail is bright steel, not dark; the posts stand further back, so the front is wide open.

## Frame and nodes

Metres, +Y up. Origin: the floor under the pad's middle. **The player walks on from +Z and faces −Z,** where the button is. Angles below count from the button (−Z), positive to the player's right (+X): a point at angle a and radius r is (r sin a, y, −r cos a).

One file, `models/workshop/output/crane_teleporter.glb`, with exactly these nodes:

| Node | What | Origin | Paints |
| --- | --- | --- | --- |
| `CraneTeleporter` (root) | everything that stays still and doesn't light | 0, 0, 0 | `gunmetal` `steel` `copper` `deck` `graphite` `rubber` |
| `Lamp_Floor` | the glass floor under the treads | 0, 0, 0 | `glow` |
| `Lamp_Rim` | the windows round the pad's edge | 0, 0, 0 | `glow` |
| `Lamp_Posts` | the four light tubes | 0, 0, 0 | `glow` |
| `Button` | **moves:** goes in 14 mm along its own −Y. Lights by itself | (0, 1.176, −0.462), turned 50° about +X so that its own +Y looks 40° up at the player | `glow` |
| `Hand` | empty, child of `Button` | (0, 0.022, 0) in `Button` | – |
| `Duct` | the cable run to the crane's tower, behind the pad | 0, 0, 0 | `gunmetal` `steel` `rubber` |

The game lights each lamp node by itself.

## Parts and sizes

**Room.** Everything stays inside 1.20 × 1.20 and under y 1.30; only the button's housing and the duct reach further back. The player needs the rest: above the tread nothing within radius 0.44 (0.34 from y 1.0 up), and nothing at all in front of z −0.07.

**Pad, 1.16 across, walking face at y 0.120, true and level.**
- Frame: a rolled channel ring, open to the outside. Lower flange radius 0.58, y 0.020 to 0.032; web at radius 0.50; upper flange radius 0.48 to 0.58, its top at y 0.120, its outer edge broken 8 mm. It stands on the four post feet and, at ±140°, on two low levelling feet inside radius 0.56. Lowest point of the feet at y 0.
- Rim, seen first as you walk up. The front arc from 96° round to 264° has seven bays of 24°: window, winding, **window, winding, window**, winding, window, so a winding is in the middle. Between bays a steel strap, 35 wide, 6 thick, a bolt above and below. A winding is six turns of thick copper wire, each a real ridge at least 4 deep. A window is a curved amber glass, set back 10, in a dark frame. The rest of the way round, between the posts, is winding.
- `Lamp_Floor`: one glass disc, radius 0.478, its top at y 0.110, never above 0.112.
- Treads: 37 cast steel pieces on that glass, `deck`, tops at y 0.120, edges broken 3 mm: a disc of radius 0.074, then rings of 8 (0.09 to 0.21), 12 (0.226 to 0.342) and 16 (0.358 to 0.474), staggered like brickwork. The gaps, 14 to 18 wide, are where the light comes up. Each tread is held by one flush six-sided screw, `steel`, its top at most y 0.122.

**Posts at −72°, −24°, 24° and 72° on radius 0.53.**
- Foot: a cast block 0.14 wide, 0.13 deep, from the floor through the frame up to y 0.18, one step in its outline. Beside it, 0.10 to each side on radius 0.542, an anchor with washer, nut and stud on the frame's lower flange, at y 0.032. The windings stop 14° short of each post's middle, so the nuts stand free.
- `Lamp_Posts`: a glass tube, radius 0.040, y 0.18 to 1.07.
- Cage: four steel bars, radius 5, on radius 0.055 round the tube, between a turned socket below and one above; a thin steel ring at a quarter and at three quarters. In the middle a copper winding 0.12 high, radius up to 0.065, seven turns, each a real ridge at least 4 deep, between two dark collars.

**Rail, waist-high.** `steel` tube, radius 0.034, stout as in the painting, its middle on radius 0.53 at y 1.120, from −78° to 78°, ends closed with a low dome. On each post a split clamp, `gunmetal`, at most 20 thick over the rail, two bolts through its ears.

**Button, on the middle of the rail.** Its axis runs through the rail and looks 40° up at the player's face. Distances along that axis count from `Button`'s origin, positive toward the player:
- Housing: a turned drum, radius 0.13, `gunmetal`, with a front flange, radius 0.142, whose face stands at 0.015. From −0.05 forward it is a ring round the button; behind that it is solid and tapers to a split clamp round the rail with four bolts. On the flange eight bolts, heads of radius 0.008, on radius 0.130. It may reach back to z −0.66.
- Guard: a `steel` ring, radius 0.105 to 0.116, 32 sides or more inside and out as the well behind it, whose front stands at 0.028 to 0.032, so 6 to 10 before the button: a hip can't press it. A narrow dark `graphite` lip between guard and flange.
- `Button`: radius 0.100, one thick piece of amber glass, from −0.030 to 0.022, face slightly domed, with a low raised ring at radius 0.075 where the palm lies. Behind it a stem, radius 0.03, down to −0.055 into the housing. The well stays free for its travel.

**Cables.** Two hoses, radius 10, `rubber`, from the housing's back down the outside of the post at −24°, three steel clips, into a gland on that post's foot. At the back of the pad (0°) a gland box in the frame; from z −0.56 two larger hoses, radius 12, part of `Duct`, bend down into the duct.

**Duct.** A flat floor cover people step over: 0.24 wide, 0.030 high, both long sides sloped, z −0.64 to −2.64. Four sections with a visible joint, each with two flush screws; the first has a raised mouth for the hoses, at most 0.10 high, down to the duct's height by z −0.80. Its far end is cut to z = −2.640 + 0.268 x, because it meets the tower's slab at a slant.

## Colour

The hall is dark blue: walls lightness 11 to 28 (CIE L), painted floor 41, slate racks and gantry 44. So:
- `gunmetal` #31363E, L 22, for frame, feet and housing: clearly darker than the floor.
- `steel` #B3B9BF, L 75, for rail, guard, cage bars and bolts: brighter than anything behind it.
- `copper` #AA6840 for windings. `deck` #465359 for treads.
- `glow` #F59A0A, the power core's amber. It shows on 15 to 35% of the walking face: steel with light in it, not a lamp.
- No yellow, ochre, slate, green or blue. **No text, no arrows, no logos, no hazard stripes.** No rust, dirt or scratches.

## Form

- Every piece shows how it was made: cast with broken edges, rolled, turned, wound, folded. No plain boxes, no raw sheet edges.
- Every joint is shown once: a proud bolt head, a clamp with a gap, a weld bead.
- From 8 m: a dark ring, a bright rail, four lit posts, one round button. From 2 m: windings, straps, cage bars. From 0.7 m: guard, glass and bolts with real thickness.
- Grooves under 2 mm can't be seen. Hexagon heads have 6 sides, small rounds 8 to 12, rail and tubes 12 to 16, the pad's rings 48. Only truly round faces are smooth.
- Solids may overlap, must be closed, and must touch another. Faces of two paints never lie in one plane where both show: leave 0.5 mm.

**Triangles:** at most 16,000, of them 1,500 in `Duct`. There is one in the hall, so spend them: about 2,500 each on treads and rim, 4,500 on posts, 1,200 each on rail with clamps and on housing with button, 1,500 on frame, glass and hoses.

## Script

```python
import importlib.util, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("rig_kit", HERE.parent/"rig-kit"/"build.py")
kit = importlib.util.module_from_spec(spec); spec.loader.exec_module(kit)
Part, obj, V, rot = kit.Part, kit.obj, kit.V, kit.rot
kit.OUT = HERE/"output"
kit.PALETTE.update(gunmetal=("31363e", .3, .45, 0), copper=("aa6840", 1, .38, 0), glow=("f59a0a", 0, .4, 1.5))
# ... p = Part(); root = obj("CraneTeleporter", p); obj("Button", b, (0, 1.176, -.462), root, rot((1, 0, 0), 50)) ...
if __name__ == "__main__":
    kit.reset(); teleporter(); kit.bpy.context.view_layer.update(); kit.export("crane_teleporter")
    loose = {"__file__": str(HERE.parent/"rig-kit"/"check.py"), "__name__": "kit_check"}
    exec(compile(Path(loose["__file__"]).read_text().split("\ndef main():", 1)[0], "check", "exec"), loose)
    got = loose["check"](kit.OUT/"crane_teleporter.glb"); print("SOLID" if got["ok"] else "NO  loose", got["loose"])
```

`Part` is in `models/rig-kit/build.py`: read its `class Part` and `obj` once (lines 151 to 312). Each call adds one closed solid in a named paint: `lathe`, `ring_solid`, `torus`, `sweep`, `rod`, `prism`, `span`, `loft`, `bolt`, `hexa`, `anchor`; `with p.frame(m)` moves what follows. `Button` is drawn in its own frame, +Y toward the player.

Run and check in one command:

`blender -b --factory-startup --python-exit-code 1 --python models/workshop/crane_teleporter.py 2>&1 | grep -E "SOLID|NO|Error|line" | tail -20; python3 models/workshop/crane_teleporter_check.py`

The check holds the main sizes above, the player's room, the button's travel, the walking face, the share of light, paints, triangles, closed and outward solids. A crude stand-in passes it, so the limits fit each other. If one looks wrong, keep it, finish, and say so.

## Sheet

Copy `models/parts-trolley/sheet.py` to `models/workshop/crane_teleporter_sheet.py`; change the model's name and folder, the output to `output/crane_teleporter.jpg`, and `EYES`; drop the trolley's loads. After each `reset` set the `Floor` material's base colour to (.082, .122, .194, 1), add a wall `kit["block"]((-6, 0, -7.2), (6, 6, -7), "2a4361")`, and in the first view a grey block 0.45 × 1.70 × 0.28 beside the pad for a person.

| View | Eye | At | Field |
| --- | --- | --- | --- |
| from the hall | 1.7, 1.63, 5.0 | 0, 0.65, 0 | 36 |
| walking up | −0.6, 1.63, 2.1 | 0, 0.70, −0.15 | 50 |
| pressing it | 0, 1.75, 0.12 | 0, 1.10, −0.46 | 75 |
| from behind, with the duct | −1.9, 1.63, −3.0 | 0, 0.50, −0.6 | 46 |
| button | 0.34, 1.60, 0.10 | 0, 1.16, −0.46 | 34 |
| rim, foot and treads | 1.05, 0.75, 0.95 | 0.32, 0.12, 0.10 | 38 |

## Order and rules

- Pad with rim and treads, one post, rail, button; settle the look on one sheet; then the rest. Save, then go straight on.
- Blender in the foreground: start exec with `// @exec: {"yield_time_ms": 600000}`. One Blender at a time, never a window. Never poll. Trim every output. Don't re-read your own scripts or the check.
- After each full run view the sheet once; fix. Ask of each part: is it still a plain cylinder or box?
- Write only the two scripts and the two outputs; change nothing else, the check least of all. Don't commit.
- Keep `models/workshop/work/C1/CHECKPOINT.md`, at most 15 lines, rewritten each round. At 180k context write it and finish the round.

## Done

`SOLID` and `PASS crane_teleporter.glb`, and the sheet. End with at most 10 lines: files, triangles, what you changed against the painting, anything in the sizes that looks wrong.
