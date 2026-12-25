# Parts trolley: Astra look brief

This brief is self-contained. Don't open AGENTS.md skills, workshop state or other docs unless named here.

**Size S:** one hand cart, about 40 steps, two render rounds at most. Work in `models/parts-trolley/`. A plain cart in grey boxes is there and passes all of
its check but the pin holes: **turn it into the real thing.** You edit `build.py` and write `NOTES.md` (40 lines at most). `check.py` and `sheet.py` are finished: run
them, don't change them. Change nothing else.

```
blender -b --factory-startup --python-exit-code 1 --python models/parts-trolley/build.py     then check.py, then sheet.py: one command, 2>&1 | grep -E "BUILT|NO  |PASS|FAIL|Error|line|sheet"
```

**What it is.** The cart a person pushes in this workshop to carry a mecha's parts from the shelves to the work. A real industrial order-picking trolley,
built from plate, tube, bolts and welds: heavy, plain, used every day. It stands beside rigs made from the kit in `models/rig-kit/` and must look like their
maker's. Player's eye 1.63 m high, 0.8 to 2 m away. **Look once** at `models/rig-kit/output/renders/contact-sheet.jpg` (console_pedestal, landing, handrail_bay,
lock_pin, ride_bar are its nearest relatives) and at `models/parts-trolley/output/start.jpg`, the boxes you start from.

**Frame.** Metres, Godot axes: +Y up, origin on the floor. Length along X; the rack is on **+Z**; both ends are the same. `SIZES` at the top of `build.py` is
the game's own collision, packing and steering: use the names, never change a number.

| Node | What is fixed | Shape it as |
| --- | --- | --- |
| `Body`, decks | Upper faces y 0.86 and 0.30, flat; plan X ±0.65, Z −0.41 to 0.21; 0.04 deep at the edge | Folded plate: a 5 mm deck with its edge turned down 0.04 and back in 0.015 below, corners welded, a 3 mm break along the top edge. Under it, inside the fold, two long hat-section stiffeners and four cross ones on the lower deck (down to y 0.20 at most), two long ones on the top deck, inside its 0.04 |
| `Body`, corner posts | 0.04 square at X ±0.62, Z −0.39 and 0.19. No bracing: the way to the lower deck stays open | Square tube, closed at the top by the deck; a foot plate 0.07 × 0.07 × 0.006 with bolts standing **outside** the load's room: only on the outer two sides, under the deck, or as a weld bead |
| `Body`, rack uprights | 0.05 × 0.04 at X ±0.45, Z 0.23, y 0.18 to 1.22 | Slotted channel. On both X faces a row of **52 square punched holes** 0.010 wide, middles at y 0.19 + 0.02 n, real recesses 6 deep or more (the check counts all 208). Cap on top; bolted to both decks' edges with a plate and two bolts each, on the face toward the deck or the sides, nothing in front |
| `Body`, bar posts | 0.03 square at X ±0.625, Z −0.34 and 0.14, y 0.86 to 1.02 | Tube with a small base plate and two bolts at its outer side (X beyond 0.60), a round saddle at the top that takes the bar |
| `Arms_1` to `Arms_4` | Origin (0, height, 0); the game moves each up and down by holes of 0.02. Two arms at X ±0.45, Z 0.25 to 0.45. **Parts lie on y 0:** nothing above it, no stop at the tip. In front of the upright 0.02 thick and no more; the next part may lie right below | A flat bar with a shallow channel underneath and a rounded tip; a fork of two 6 mm cheeks beside the upright; a pull pin through both cheeks and the hole, with a ring at its outer end and a short chain of four or five links hanging from it to the cheek, all between Z 0.21 and 0.25 and y −0.05 and 0 |
| `Bar_0` (−X), `Bar_1` | The bar's middle; 0.038 round, Z −0.36 to 0.16 | Ochre tube with end caps, a `rubber` sleeve on each half with three shallow rings, and between them the lens' housing in `graphite`, X ±0.02 |
| `Lamp_0`, `Lamp_1` | Origin on top of the bar. A lens 0.03 × 0.03 × 0.09, by itself: the game hides it when it isn't lit | A bar lens with its two long upper edges rounded, five fine ribs across. The housing under it keeps a dark floor, so that an unlit one looks switched off, not missing |
| `Swivel_0` to `_3` | Origin on the swivel's axis, y 0.25; turns all the way round within 0.125 of it | Heavy caster: a fixed top plate with four bolts (in `Body`), a race of two rings with a gap between them, a pressed fork with a rounded crown and raked legs, axle bolt and nut. On `Swivel_0` and `Swivel_3` a brake pedal over the wheel in `ochre` |
| `Wheel_0` to `_3` | Child of its swivel, origin on the axle; 0.14 across, 0.045 wide | Rubber tyre with a crowned tread, steel rim, five-hole disc or spokes, hub with bearing cover |

**Form, in this order of weight:** two thick flat decks with air between them; the tall slotted uprights at the back; the ochre bars at both ends; four sturdy
casters just inside the corners. Square and symmetrical, no curves but tube, pins and wheels. From 2 m it reads as "a cart to load", from 0.8 m as something
folded, welded and bolted in a workshop. Never a plain box: every plate shows its thickness, a broken edge of 1.5 to 3 mm and how it is held.
**No text, no numbers, no drawers,** no diagonal braces, no invented hoses or panels.

**Materials,** by the kit's names; the game colours them by name: `deck` both decks, `slate` posts, uprights, plates, `ochre` push bars and pedals, `steel` arms, pins, rims, bolts, `deep_slate`
forks, `graphite` housings, caps, `lamp` lenses, `rubber` tyres and grips. Flat colours only: no wear, dirt or textures, those are the game's.
**14,000 triangles at most;** the holes may take 4,500 of them. Large flats stay one face; no bolt over 40 triangles.

**The kit's helpers,** imported at the top of `build.py`: `p = Part()` then `p.span(mat, low corner, high corner, bevel)`, `p.box(mat, middle, size, bevel)`,
`p.prism(mat, outline, axis, from, to, bevel)`, `p.lathe(mat, base, axis, [(along, r), ...], sides)`, `p.rod(mat, a, b, r, sides)`, `p.ring_solid(mat, base, axis, [(along, r), ...], inner r, sides)`,
`p.torus(mat, middle, axis, R, r, nu, nv)`, `p.sweep(mat, path, r, sides)`, `p.bolt(base, axis, r, h)`, `p.loft(rings, mat)`, `with p.frame(matrix):`. Every one adds a closed solid; a mesh is solids that touch or cut into each
other, so holes and channels are made of the pieces round them or as one loft: no booleans.

**Order:** decks and posts; uprights and arms; casters; bars and lamps. After each, build and check. Sheet after all four, then again after the fixes.

**Working rules**

1. Run Blender in the foreground with a long yield (start the exec call with `// @exec: {"yield_time_ms": 600000}`). Never background a job and poll it.
2. Trim every output. Read files with `rg` or `sed -n`, only the lines you need; don't re-read your own script.
3. New code only for geometry.
4. View the sheet once a round, two rounds at most. Ask of each picture: does any piece still look like the box it started as?
5. Keep `models/parts-trolley/CHECKPOINT.md`: 15 lines at most, rewritten at each round's end: what passed with numbers, what is next.
6. Stop at 180k tokens of context with the checkpoint written. Don't commit.

**Done** when `check.py` prints PASS and the second sheet is looked at. End with five lines: triangles, files, what is not right yet.
