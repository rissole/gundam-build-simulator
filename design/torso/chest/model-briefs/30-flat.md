# The flat parts: plates, brackets, rails, covers. One brief for every run `chest_plates_NN`

Read [README.md](README.md) first; with it, this page and your run's two files are complete. **RUN is the name you were started with.** Its parts are the ones in `models/chest/work/RUN/facts.txt` (already drawn, don't make it again), in the order of `start.jpg` beside it. 12 to 16 parts, one function each, about 25 steps.

Nobody has tried these parts before you. The design blocks them out as bare boxes with holes; every number you need is in the facts. A generator did some before: equal little frames in rows, **like the digits of a calculator.** That is what we don't want.

## How to read `facts.txt`

Robot millimetres, tools take metres. A block a part:

- `CH-116 name: X.. Y.. Z..; n placed; goes in by (..)`: the copy you model, and the way it moves in.
- `made`, `job`, `held by`, `tool`: what it is made of and does. **Choose its form from these.**
- `solid`, `hole ... <- who sits in it`: the design's exact shapes.
- `side -X: ... touches ..% in ..`: neighbours of this copy. **`touch` lines: the same for every copy;** where there are any, they count.
- `limits`: triangles, widest bare flat, least depth that counts, thinnest wall, land.
- `room +Z at 11420.0: X a to b, Y c to d, metal 30 | ...`: **rectangles nothing touches, already clear of edges, holes and seats, on all copies.** Fields and pads fit in them as they are; `metal` is what stands behind, at its thinnest. They are offers: use the one or two that make sense, join two that meet, leave the small ones. A flat without a room line has none.
- `under`: the same in the middle of a seat, only for parts you name in `r.relieve`; 35% of the seat stays.

In `start.jpg` red stays, orange is a seat, pale is yours.

## What each family becomes

| Family | Made as | Its form |
| --- | --- | --- |
| Floor, tread, deck plate | Rolled plate, walked on | Top calm: a shallow worn step along the edge, or treads as a few long bars, never a chequer of boxes. Underneath the stiffening: two or three deep fields between ribs that run from bearer to bearer |
| Web, shelf, frame plate, over 0.6 m | Cut and milled plate | One to three long fields a side, 25 to 35% of the thickness deep; a doubler round the bolts that carry; lightening holes only where nothing stands behind, each with a raised rim |
| Panel, cover, lid, 2 to 12 thick | Pressed sheet | One large raised or sunk middle with sloped sides, or two long swages; a folded lip only where the facts show air |
| Bracket, clevis, lug, arm | Cast or forged | Thick at the bolts, a waist between; gusset with sloped edge; pocket on both cheeks; outer corners cut to follow the load |
| Rail, bar, beam, post | Milled bar, rolled channel | I-section by one long groove a side, parted only at a bolt or a web; ends stepped or bevelled long. What slides stays smooth where it slides |
| Doubler, strap, gusset | Plate on plate | Sloped edges, cut corners, a joggle where it steps over a neighbour |
| Key, wedge, tenon, stop | Machined block | Bevelled leading end, a grip groove or thumb scallop, a spot face; wedges show their taper |
| Copper bar, link | Pressed strip | Rounded ends, a raised ring round each hole, one swage along the middle |
| Rubber strip, seal, pad | Moulded | One or two grooves along it, bevelled lips. Sheets: a broad rim and a sunk middle |
| Leather pad | Sewn over foam | Domed cushions between seams: take `def pad` from `chest_cockpit.py` |

**How much form**
- **Up to 150 mm:** one clear shape and two features: an outline that isn't a rectangle, a long bevel, one groove or spot face. No field narrower than 8.
- **150 to 600 mm:** an outline with a waist or cut corners, one field on each broad side, a boss or pad at the bolts.
- **Over 600 mm:** big and calm. One to three long fields a side, **each of its own length because of what stands between:** a bolt row, a web behind, a pin. 60 to 150 of full plate between them. One second step, doubler or rim as the accent, not more.
- Two parts of one family share a language, not a drawing: let holes, edges and loads set each one. **Never a grid, never two rows of fields, never the same frame repeated.** If a side has eight bolts, one field runs past them all; it doesn't become seven.
- A pair or row that stands side by side (ribs, posts) lines up its fields.

## Traps so far

1. **Films:** a tool with an edge exactly in the face it cuts leaves a skin over the pocket. Two outlines only: one 10 outside the part, one on the floor, sloping straight through.
2. **Winding:** outlines go round one way (`turned(line)` in `curved.py`), and both outlines of a tool have the same number of corners, or it comes out folded.
3. **Slivers at mitres:** where two tools or bevels meet at a slant, let one overlap the other by 0.5 or stop 3 short. Never end both on one line.
4. **Touching corners:** two fields, or a field and a hole, that share only a corner or an edge break the mesh. Keep a wall, or overlap clearly.
5. **Order:** `r.body(o)`, joins, large fields, `broken(o, c)`, `r.holes(o)`, then small fields. Bevels after holes tear. Fields cut after `r.holes` keep sharp rims and save 16 to 32 triangles each.
6. **Joins** bite 0.5 or more; a pad flush with a face is no join. A filler in an inner corner needs `grow`.
7. **Seats:** 35% must still touch on **every** copy, not only the first. Relieve only with `r.relieve`.
8. **Bare flats** count on both sides, hidden ones too, and on narrow edges of thick plates. A shallow field doesn't clear them: see `limits`.
9. **Way in:** nothing you add may stand out on a side the part slides past, or into a neighbour's way. Check `goes in by`. When in doubt, sink instead of raising.
10. **Hidden or walked-on faces** that must stay flat: `r.plain(n, 'why', '-Z')`, three parts a run at most. `r.as_drawn`, three too, for what is right as a plain sheet, glass, strip or key.
11. **Walls between two fields** on opposite sides: `metal` minus both depths, never under `wall`.
12. **Screws:** the mouth of a hole breaks by 1 at most. A field's edge stays 3 or more off a washer's ring, and a spanner needs room beside a head.
13. **Triangles:** a field of eight corners costs about 40, a round-cornered one about 100. Long parts with many holes are near their limit before you start: few, large shapes.
14. **A flat over 1 m long between small holes** stays bare however its ends are shaped: it needs a cut across its length, like the long grips on top of 127 (`front_floor` in `models/chest/src/chest_plates_01.py`, which passed; its helpers may be copied).

## In this run

- `from chest import *`, then `from curved import *`. A field on any flat face: `F = Face(p1, p2, p3, p4, inside=p)`, its corners in robot metres; `F.uv(point)` gives (u, v); `F.sunk(r, o, clipped(line, .012), .008, slope=.004)`, and `F.proud(...)` for a pad. Write one small helper on it that takes a `room` rectangle in millimetres, and use it everywhere.
- Largest part first. In `Frame`, paint only whole machined seats `K.Steel`.
- A part you can't make sense of: give it the plainest honest form, and name it in your report.

## Done

`r.finish()` prints PASS for all, in at most 2 rounds; limits are set by rule, no budgets needed. Report as the shared page says, and name the three parts you like least.

**Coordinator:** `python3 models/chest/src/run.py RUN start` draws `start.jpg` and `facts.txt`; then `run.py RUN`, and `run.py RUN look 105 116` for parts large. Remake any with little frames in rows, whatever the check says.
