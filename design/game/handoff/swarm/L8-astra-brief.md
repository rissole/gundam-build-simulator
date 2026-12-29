# L8: open the front thigh brackets for their upper bolts

This brief is self-contained. Don't open AGENTS.md skills, workshop state or other docs unless named here. Work from the repository root (this worktree). Size S: about 30 steps, one build and at most 2 render-compare-fix rounds.

On a robot's thigh, two mirrored brackets, LG-260-A (outer) and LG-260-B (inner), each bolt to the leg's beam with four M24 bolts and later carry the front armour plate. The player fits the bolts by hand from a deck in front. At the upper two bolts of each bracket the bracket's own bars stand in front of the holes, so neither the bolt nor a driver gets in. Reshape that joint so both go in, and let it still read as a real, strong, forged structure. Everything else about this leg is finished and accepted.

Look once at `models/leg-3d02/work/L8/before-round.jpg`: the old bracket from the deck, the front, the outer side and below. The orange rods are the 0.5 m a driver needs out from the two upper bolt heads. They run into the bars.

## Files and axes

- **You may write only:** `models/leg-3d02/leg-3d02.blend` and files in `models/leg-3d02/work/L8/` (your script `reshape.py`, montages, `CHECKPOINT.md`). Leave `base.blend`, `base.glb`, `shot.py` and `before-round.jpg` there as they are. Don't export a GLB, don't commit, don't touch git, and change nothing in `game/`, `models/kit/` or elsewhere.
- **`reshape.py` is rerunnable:** it opens `work/L8/base.blend` (the untouched original), builds, and saves over `leg-3d02.blend` with `save_version = 0` in the file preferences and `save_as_mainfile(..., compress=True, relative_remap=False)`, or the image paths change.
- **Axes, in metres in the file, millimetres here:** X towards the robot's middle, Y forward (away from the leg), Z up. Both objects have an identity matrix, so mesh coordinates are leg coordinates. Bracket A is at X below 0. B is A mirrored in X (faces flipped back), so model A and mirror it.
- **Objects:** `LG-260-A__001` and `LG-260-B__001`. Keep each object, its mesh datablock, its `Area normals` modifier, its custom properties, its two material slots (K.Frame, K.Steel), its UV layer `Detail` and its colour layer `COLOR_0`. Write new geometry into the same mesh. Every other object in the file stays exactly as it is.

## What is there now (bracket A)

Each mesh is 15 closed solids that overlap one another. That way of building stays. Bars are chamfered boxes.

| Piece | Centre X, Y, Z | Size | Runs |
| --- | --- | --- | --- |
| Upper foot plate | X -417..-323, Y 315..361, Z 6774..7026 | 46 thick | Bolts at X -370, Z 6813 and 6987. Its front face, Y 361, is the washer seat |
| Lower chord | -326, 629, 6675 | 70 (X) x 54 x 685 | Along (-0.129, 0.120, 0.984), Z 6332..7018 |
| Upper chord | -376, 706, 7480 | 86 (X) x 63 x 947 | Along (-0.013, 0.077, 0.997), Z 7005..7955 |
| Upper strut | -370, 514, 6955 | 70 (X) x 54 x 334 | From the foot plate's middle, climbing forwards along (0, 0.944, 0.331) to the chords' joint |
| Upper diagonal | -345, 505, 6790 | 42 x 40 x 344 | From the foot plate, forwards and down along (0.145, 0.75, -0.645) to the lower chord |

The diagonal crosses the bolt at Z 6813 only 93 in front of the seat (the bolt is 105.3 long with its head). The strut crosses the one at Z 6987, 163 out. The two chords and their joint stand in front of both, 255 to 333 out.

**These four bars are all you may change.** The other 11 pieces stay vertex for vertex: both foot plates with their holes and seats, both end pads with their steel sockets, the block at the lower joint and the two struts at it.

## What it must do

1. **Room at the upper two bolts.** Around each axis (X -370, Z 6813 and Z 6987, along Y) nothing of the bracket within **29.0** of the axis, from the seat at Y 361 all the way out past Y 877. That is a 58 socket on a 40 wide bolt head. Aim for 29.5 so rounding can't spoil it. Facets count: a polygonal hole must clear 29 at its flats.
2. **Same outline.** The mesh bounds don't move. Outside Z 6660..7080 no surface moves: the chords keep their line, section and chamfers there. Between those heights new metal stays within X -420..-286, and at most 3 in front of the old chord fronts (lower chord front: Y = 656.4 + 0.120 (Z - 6675); upper chord front, from Z 7005 up: Y = 737.8 + 0.077 (Z - 7480)). Nothing new behind the foot plate's front face except where a web is sunk into the plate (no deeper than Y 349).
3. **Real structure.** The load from the chords still reaches the foot plate through a main strut and at least one triangulating web, both meeting the plate squarely. The metal cut by a plane at Y 450, 500 and 550 is at least 4,400 mm2 each (old 5,850). Total metal at least 93 % of the old 16,421 cm3. At least 14 of metal remains beside any opening.
4. **Sight.** From the deck, eyes about 1 m above and 1.2 m in front of these bolts must still see them past the bracket: at least 90 % of the eye points that see each head now (128 at Z 6813, 321 at Z 6987). Metal just above or inward of the lower bolt costs the most.

## Form: a layout that fits by arithmetic

Use this unless you find something better within the limits above. Its plain-box version was measured against every limit above and passes. The shaping is yours.

- **Knuckle:** one forged node joining the two chords, about Z 6690..7060, X -417 to -323 beside the bolts (the foot plate's own width) and following the lower chord's inner edge below that; about 70 deep in Y, its front 1 to 3 ahead of the old chord fronts, leaning with them. Two round access bores straight through it along Y, one in front of each bolt, with clean chamfered lips. It blends down into the lower chord and up into the upper chord with shoulders, not a stuck-on slab. The chords stop inside it, short of the bores (lower chord end about Z 6745, upper chord start about Z 7033). Don't rebuild the chords from the table: slide the end vertices of the existing pieces along their own axis.
- **Main strut:** level, Z 6877..6933, X -402..-326. It may flare where it meets the knuckle, staying 29.5 clear of both bolt axes.
- **Side web instead of the diagonal:** a gusset X -340..-325 on the inner side of the lower bolt. Its lower edge runs from the plate at Z 6779 to the knuckle at about Y 600, Z 6690; its lower band is about 40 deep. One window with round corners: its rear edge at about Y 385, its top edge the strut's own underside. Leave no band of web under the strut, it hides the lower bolt.
- **Finish:** the same quiet forged look as the untouched bars: 5 to 6 chamfers on outer edges, as on the foot plates, 3 to 4 on lips and the thin web, all K.Frame. No bolts, text, greebles, colour or steel added. No loose blocks, knife edges or paper-thin slivers. No two faces lying in the same plane and overlapping (they flicker): sink pieces into each other or step them at least 1.
- **Mesh:** every piece closed, outward, manifold; at most 2,600 triangles per bracket (now 1,684). 32 segments for a bore is enough.
- **Masks and UVs:** build the new pieces as their own temporary mesh, run `finish(mesh)` from `models/kit/src/finish.py` on it (it writes `Detail`, `COLOR_0` and the smooth and sharp edges; faces must be smooth-shaded first), then join it into the bracket. Run it on the mirrored copy separately. Don't run it on the untouched pieces. Then set `COLOR_0` red to 0.08 on the bore walls: `finish` paints their narrow facets as worn.

## Checks: all must print `ok`, last line `PASS`

```
/opt/homebrew/bin/blender --background models/leg-3d02/leg-3d02.blend --python-exit-code 1 -P models/leg-3d02/src/bracket_access_check.py -- models/leg-3d02/work/L8/base.blend 2>&1 | grep '^ok\|^FAIL\|^PASS\|Error'
/opt/homebrew/bin/blender --background --python-exit-code 1 -P models/leg-3d02/work/L8/shot.py -- round models/leg-3d02/leg-3d02.blend models/leg-3d02/work/L8/round-1.jpg 2>&1 | tail -2
```

The first measures room, outline, sections, metal, sight, closed pieces and mirroring at all eight seats against `base.blend`, that nothing else in the file changed, and that nothing nearby except the bracket's own bolts and washers comes closer than 10. Not measured, so check them yourself: 14 of metal beside openings, webs square to the plate, no faces lying in one plane. The second makes the four judging views. Look at each montage once and fix what looks weak: does the joint read as one forged part from the deck, are both bores plainly in front of their bolts, do the chords flow into it? Run both scripts, don't read or change them. Never loosen a check. If one can't be met, stop and say which, with numbers.

## Working rules

1. Run Blender in the foreground with a long yield (`// @exec: {"yield_time_ms": 600000}`), one Blender at a time. Chain build, check and montage in one command. Don't background a job and poll it. The lock for Blender is already held for you: don't touch any `*.lock` folder.
2. Trim every output (`| tail -20`). Don't `cat` whole files or re-read your own script.
3. New code only for the geometry. No new audit tools.
4. Keep `work/L8/CHECKPOINT.md`, at most 15 lines, rewritten at each round's end: what is saved, what passed with numbers, what is next.
5. After the checks pass and the last montage looks right, stop. End with at most 12 lines: what you built with its main sizes, the free radius at all eight seats, triangle count, rounds used, anything that isn't met.
