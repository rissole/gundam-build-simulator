# Parts trolley: Astra look brief

This brief is self-contained. Don't open AGENTS.md skills, workshop state or other docs unless named here.

**Size S:** one hand cart, about 15% of a window, two render rounds at most. Work in `models/parts-trolley/`:
`build.py` (Blender 5.2, from nothing, like `models/rig-kit/build.py`), `output/parts_trolley.glb`, `NOTES.md` of 40 lines at most.
Change nothing else.

**What it is.** The cart a person pushes in this workshop to carry a mecha's parts from the shelves to the work. A real
industrial order-picking trolley, built from plate, tube, bolts and welds: heavy, plain, used. It stands beside rigs made from
the kit in `models/rig-kit/output/` and must look like their maker's. Player's eye 1.63 m high, 0.8 to 2 m away.

**Frame.** Metres, Godot axes: +Y up, origin on the floor under the middle. Length along X. The side rack is on **+Z**; the
push bars are at the two X ends, and both ends are the same.

| Part | Size and place (the game's own collision and packing: don't move them) |
| --- | --- |
| Whole footprint | X ±0.65, Z ±0.45. Nothing outside it but the wheels' swing, 0.02 at most |
| Top deck | Upper face y 0.86, X ±0.65, Z −0.41 to +0.21, 0.04 thick with a turned-down edge |
| Lower deck | Same plan, upper face y 0.30 |
| Between the decks | y 0.30 to 0.82 empty over the whole deck (parts lie on the lower deck's face), and open on all four sides but for the corner posts |
| Corner posts | At X ±0.62, Z −0.39 and +0.19, 0.04 square tube at most. No cross-bracing: it would hide the lower deck |
| Rack uprights | Two, at X ±0.45, Z 0.23, 0.05 × 0.04, y 0.18 to 1.22, with pin holes every 0.02 from y 0.20 |
| Rack arms | Four pairs. Each pair is one node, `Arms_1` to `Arms_4`, its origin at (0, 0, 0): two arms at X ±0.45, Z 0.25 to 0.45, **upper face at y 0**, 0.02 thick, pinned to the upright. Nothing above y 0, no stop at the tip: a part lies from Z 0.25 out past the tips to Z 0.58. The game sets each node's height |
| Push bars | At X ±0.625, y 1.02, along Z from −0.36 to +0.16, 0.035 to 0.04 round, on posts from the top deck. Nodes `Bar_0` (−X) and `Bar_1` (+X) |
| Ready lamps | One on each bar's middle, a lens 0.03 × 0.03 × 0.09, nodes `Lamp_0` and `Lamp_1`. Take the lens and bezel of `status_lamp.glb` |
| Casters | Four **swivel** casters under the corners, wheel 0.14 across, 0.045 wide, rubber on steel. Nodes `Swivel_0..3` (origin on the swivel's axis) and in each `Wheel` (origin on its axle), so the game can turn them |

**Detail wanted:** folded deck edges and welded corners, bolt heads where a thing is bolted, plate ribs under the lower deck only, the arms' pins on short
chains, rubber on the bars, a brake pedal on two casters, worn paint on the deck edges and bars. **No text, no numbers, no
drawers.** The top deck and its turned-down edge stay within their 0.04.

**Materials,** by the kit's names: `slate` posts and rack, `deck` both decks, `ochre` push bars, `steel` arms, pins and wheels, `deep_slate`
caster forks, `lamp` lenses, `rubber` tyres and grips. 12,000 triangles at most. One mesh for each node above, all else one mesh `Body`.

**Form, in this order of weight:** two thick flat decks with air between them; the tall slotted rack uprights at the back; the ochre bars at both
ends; four sturdy casters set just inside the corners. Square and symmetrical, no curves but tube bends and wheels. From 2 m it reads as
"a cart to load", from 0.8 m as something welded and bolted in a workshop.

**Checks, in `check.py`:** every node above is there with its origin; the footprint and both decks' faces to 1 mm; the space between
the decks empty; every piece touches another; normals outward, no open edges; the triangle count.

**Evidence:** one sheet, 1600 px at most: from the player's eye at the deck side, at the rack side and behind a bar; from above; one close-up of a rack arm
in its hole and one of a caster. Grey boxes 0.9 × 0.34 × 0.38 on the lower deck and 2.1 × 0.34 × 0.33 on the lowest arms.

**Working rules**

1. Run Blender in the foreground with a long yield (start the exec call with `// @exec: {"yield_time_ms": 600000}`), the render and its check in one command. Never background a job and poll it.
2. Trim every output (`| tail -20`). Read files with `rg` or `sed -n`, only the lines you need; don't re-read your own scripts.
3. Run the kit's helpers rather than rewriting them: start `check.py` and the sheet from `models/rig-kit/check.py` and `render.py`. New code only for geometry.
4. View images as one montage per check.
5. Keep `CHECKPOINT.md` in the work folder: 15 lines at most, rewritten at each round's end and before a long render: saved paths, what passed with numbers, what is next, what not to regenerate.
6. Stop at 180k tokens of context with the checkpoint written.

**Stop** after the second round, with the sheet, the GLB and five lines of what is not right yet.
