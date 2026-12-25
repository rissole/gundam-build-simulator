# Chest model runs: what every one shares

Read this and your own brief, nothing else: no AGENTS.md skills, no workshop state, no other document unless one of the two names it. Work from the repository root. 

**You write, the coordinator runs.** Blender can't start where you work: never call it, nor `run.py`. You write one script, `models/chest/src/RUN.py`, and end your turn. The coordinator reads it, builds and checks every part, and sends you the check's lines and the picture sheet, **at most twice.** So the first script has to be nearly right: take every number from the facts below, never from a guess.

You are shaping parts of a robot's chest, 5.3 m tall, that a player builds in a browser game **from single pieces**: picks each one up, turns it, fits it, and stands beside it afterwards. The design already fixes every size, hole and place. Your work is what it only blocks out: **turn plain boxes and tubes into believable castings, forgings and machined parts.**

## The tool

`models/chest/src/chest.py` builds the parts from the design, exact, and does everything after shaping. Import it and read only this section.

```python
import sys; sys.path.insert(0, 'models/chest/src')
from chest import *                     # bpy, bmesh, Vector and:
r = Run('RUN')                          # a fresh scene: one object a part number, exact, in its place on the robot, in its finish
o = r['CH-106']                         # its mesh is in metres from its own origin, turned as on the robot: X right, Y forward, Z up
r.body(o)                               # its solid again without any hole. Shape that, break its edges, and last
r.holes(o)                              # cut the design's holes back in
r.solid('box', x0, x1, y0, y1, z0, z1, on=o)      # a tool, given in robot metres. Also ('bar', a, b, wide, high), ('rod', start, direction, length, r, r0=inner, r2=far r),
                                        # ('ball', centre, r), ('prism', [(u, v), ...], 'x', from, to): a convex outline pushed along an axis
r.join(o, tool, ...); r.cut(o, tool, ...)         # exact booleans; any closed mesh will do as a tool, and is used up
r.local(o, (x, y, z)); r.parts['CH-106'].at       # a robot place in the mesh's metres; the object's origin on the robot
r.parts['CH-106'].piece.add / .cut                # the design's solids and holes, each with .lo and .hi, in robot metres
r.paint(o, 'K.Steel', lambda at, normal: ...)     # a second finish on some faces, robot metres
r.check('CH-106', o.data)               # what is wrong with it, as a list; quick, use it while shaping
r.relieve(110, 113)                     # the parts your table marks *relieve*, once, before any check: see Exact and free
r.plain(224, 'why', '-Z')               # one part may keep a large bare flat that faces this way: see Form
r.turn(419, 'Y')                         # a part whose second copy faces it, and which looks the same every way in the design: the half turn that makes one from the other
r.together(419, 'why', 420)             # its teeth reach between the pieces of its own page: no check against its way in, and none against 420, shaped here to leave them room
r.finish(budgets={}, grow={})           # finish, save, check, place every copy, export, sheet. Prints PASS, or each fault with its place
```

- Write **one script,** `models/chest/src/RUN.py`, that shapes every part and ends with `r.finish(...)`. **One function a part,** called as `r.shape(665, tile)`: it gets the object, and if it breaks, only that part is lost and its line is named. It rebuilds the lot from nothing each time.
- **Allowed in the script:** `sys`, `math`, `chest`, `curved`, `mathutils`, `bpy`, `bmesh`, `itertools`, `random`, `functools`, `collections`. No files, no other programs, no `bpy.ops.wm`: the run is refused. It may write only `models/chest/RUN.blend`, `models/chest/output/RUN.*` and `models/chest/work/RUN/`, all through `finish()`.
- Before you end a turn: `python3 -m py_compile models/chest/src/RUN.py`, and read once through your own numbers against the facts: does each cut start outside the part, with no edge of the tool exactly in the face it cuts (that can leave a film over the pocket), does each join bite at least 0.5 into it, does every pocket leave a wall?
- `finish()` writes `models/chest/RUN.blend`, `models/chest/output/RUN.glb` and `RUN.jpg`. Names, origins, copies, keys, wear, UVs and extras are its business. Never move, turn, scale, rename or add an object.
- Shape one mesh a number, where it stands. Copies follow by themselves, some turned round, so a part may only gain what suits every place it goes; the check tries them all.
- Helpers of your own go in your script. Don't change `chest.py`, `design.py` or anything outside the three output paths, your script and `models/chest/work/RUN/`.

## Exact and free

**The facts, in plain Python:** `mkdir -p models/chest/work/RUN; python3 models/chest/src/design.py facts RUN > models/chest/work/RUN/facts.txt`, then read it part by part (`grep -A30 '^CH-665'`). For every part, in robot millimetres: each solid, each hole and who sits in it, and for all six sides what touches where and how much air is beyond. Tools take metres.

View the starting sheet once: `models/chest/work/RUN/start.jpg`, every part from in front above and from behind below, three a row, in the order of the facts.

- **Red stays:** walls of holes and slots, and faces a screw, washer or part touches. They may be off by 0.6 mm. Outer edges you may break by 2% of the part's length, 2.5 to 6 mm, and an outer corner by about twice that. **The mouth of a hole a screw or washer sits on: 1 mm at most;** its seat is a ring a few mm wide, and the check watches it by itself.
- **Orange is a seat on another part.** It stays like red, unless the table says *relieve*: then sink its middle as deep as you like, as real fitted faces are, and keep a land about 10 mm wide along its edges and round its holes (7% of the length on parts under 150 mm). At least 35% of every seat must still touch. A plug that vanishes into a socket is still picked up and turned over first: give it lands, flutes or an I-section.
- **Pale is yours:** cut in as deep as you like while the part stays strong and whole (35 to 130% of the design's volume), stand out up to 10 mm where nothing is in the way. The check knows every neighbour and screw and how each piece goes in; leave room for a spanner beside screw heads yourself.
- **Walls and bosses:** no wall under 2% of the part's length (never under 1.5 mm, 6 mm is always enough), unless the design itself is that thin. Of every hole's own wall at least half stays, so leave a boss round a hole that a pocket reaches.
- Don't move, drop or add a hole, and add no bolts, rivets, text or labels: every screw is its own piece, and a hole nobody fills looks like a mistake.

## Form

Look at `models/leg-3d03/output/cradle.jpg` once: this robot's own inner frame, accepted. Same family: dark cast or forged bodies with broad flats and clear chamfers, lighter machined faces only where another part lands.

- **Every part answers "how was it made?"** *Cast:* walls of even thickness, pockets between ribs, thick bosses round holes, draft, rounded inner corners. *Forged:* solid, generous radii, a waist between two heavy ends. *Machined:* crisp, flat, square pockets with round corners, a turned shoulder. *Pressed sheet:* one thickness, rounded folds.
- **Follow the load:** thick at bolts, pins and seats, thinner between. A rib runs from a seat to the next seat, never to nowhere.
- **No plain boxes.** The player picks up every one of these alone, and this robot is about detail. From 2 m a part needs one clear shape of its own; from arm's length two or three real features on **every side,** also the ones a neighbour hides later.
- **The check refuses bare flats:** any flat, other than the floor of a pocket or a second finish `K.Steel`, with an empty circle on it wider than 45% of the part's second longest side (never under 70 mm); a pocket's floor may be 1.7 times that. Answer it with form that has a reason, and not the same one each time:
  a pocket between ribs, best with a boss left standing round its hole · a raised pad where something bolts on · a step or band where two sections meet · draft from a ridge · a waist · an outer corner cut back to follow the load · a cored window where nothing needs the metal. Pockets are 8 to 14 deep on castings, 15 to 30 where the face is free; one 2 deep reads as a scratch, and the check takes anything under 1% of the part's length (2.5 mm at most) as if it weren't there.
- **The check refuses a part nobody shaped:** at least 5% of its surface must differ from the block-out, by form, not by broken edges or paint. For a turned pin, a plain sleeve or a magnet that is right as the design draws it: `r.as_drawn(434, 'a ground axle')`, three a run at most; each reason is read.
- **Where a flat is right,** a sole on the floor or a seat that must bear all over, say so with `r.plain`, for the one way it faces. At most three parts a run; each reason is read.
- Broken edges: 4 to 6 mm at 45° on castings over 0.4 m, 1.5 to 3 mm on hand-size parts, 0.5 to 1 mm on pocket-size ones and at the mouths of large holes. One flat facet each. **Round things have 24 sides or more, small ones too:** the finish wears every narrow facet between two bends of 17° to 77° like a broken edge, so a tube of 16 sides
  or a lip of short facets comes out scorched black all over. Round a profile in steps under 17°, or with one facet wider than 8.
- Wear, scratches and dirt come from the finish. Add none.
- **What was sent back so far, though it passed:** a thread that is a smooth rod, flutes that end in a zigzag, a knurl of uneven teeth, contacts that are a blank disc, paint that stops in the middle of a flat, a pocket that lays half a tapped hole open, a groove of odd width round
  a screw, leather whose cushions are flat between cut lines. Look for these before you end.

## Finish

Grain and wear follow the part's size by themselves, so small parts come out smooth. The object starts in its own: `Frame` dark steel, `Steel` machined, `Chrome` ground and hardened, `Bronze`, `Copper`, `Rubber`, `Ochre` for what a hand works, `Grey` pale cockpit paint, `Ivory`, `Red`, `MotorGreen` for small motors and boards, `Leather`, `BlueGlass` for screens, `Glass` for the one clear lens. Keep it.
On parts in `Frame` that are lifted by crane or in two hands, paint the machined seats and the inside of large bores `K.Steel`: whole flat faces with a small step or a broken edge round them, never a patch on a bigger flat. No other second finish unless the brief says so.

## Triangles

The table gives the most for one of each. The game shows about 3,800 pieces of this chest in a browser: spend on outline and depth, not on small rounding. Runs 1 and 2 used half of what they were given and were sent back for plain parts: use 60 to 90% on anything carried in two hands or by crane. Large flats stay one face.

## Working rules

- Trim every output. Don't re-read your own script or the tool. End your turn when the script is ready: don't wait, don't poll.
- Start with the largest part and settle the family's look on it, then the rest. Each round you get the check's lines and `models/chest/output/RUN.jpg` (after a FAIL too): view it once, fix every `NO` and what the eye finds, end the turn. At each look ask of every picture: would I know what this part does, and is any side of it still the box I was given? PASS answers neither.
- **Look once at what is wanted:** `models/chest/output/chest_base_mounts.jpg`, row 1 third, row 2 first and row 3 first: a shoe, a head and a bracket that were plain boxes with holes; and `models/chest/src/chest_base_mounts.py` `def ring`, `def pocket`, `def shoe`, `def leg_head`, `def bracket`, whose `loft`, `rounded` and `pocket` you may copy.
- A clash between numbers: keep what touches, change form, report it. A fault the check reports that you believe is the design's own: say so with its line, don't work round it.
- Keep `models/chest/work/RUN/CHECKPOINT.md`, at most 15 lines, rewritten each round: what passed, what is next.
- Don't commit. End each turn with at most 10 lines: files, deviations, anything in the design that looks wrong, which parts you are least sure of.
