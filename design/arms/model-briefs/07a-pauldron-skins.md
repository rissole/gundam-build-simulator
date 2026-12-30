# Run 7a: the pauldron's armour

This brief is self-contained with the two shared pages that [README](README.md#what-every-run-shares) names. Don't open AGENTS.md skills, workshop state or other documents. RUN is `arms_pauldron_skins`.

**What it is.** The open shoulder's ivory plates and ochre strike edges: the part of the arm everyone sees. Nine drawings, twelve pieces. The design draws them as flat boards. **Your work is to make them look like deep, heavy, folded armour,** as in the pictures.

**Look.** View once each: `design/arms/images/arm-mix.jpg` (the approved arm: LEFT ARM panel, the shoulder, which rules), `design/arms/images/hero-rams.jpg` (the same shoulder, larger), `models/chest/output/chest_front.jpg` (finished ivory: calm raised fields, corners cut off), `design/arms/parts/pauldron-together.jpg` (which part is where). What the pictures show and the boards don't:

- Legs and corners are **boxes**: a side face, one broad bright facet, then an outer face as deep as a third of the leg. No open board edge faces outwards.
- The ochre tips are **boots** that wrap the leg's lower corner. The brow wraps the shoulder's outer corner.
- Faces are calm. The light sits on a few broad facets, not on many small panels.

## Where you start

`models/arms/src/arms_pauldron_skins.py` holds the helpers and plain test walls for five parts. The walls' numbers are proven: the design's own checks pass with them (168 bends of the elbow, 133 stations of the way down, 52 leans, every way in). Keep the numbers, better the shapes, and write the other four. As it stands the check refuses it for square edges and for the boots' volume: that is yours to mend.

**Level axes.** Armour hangs 18.5° off the arm's axes, so all numbers below are **level**: x out, y forward, z up, metres. `at(x, y, z)` gives the arm place that `r.solid`, `r.paint` and `Face` want. `slab`, `wall` and `facet` take level numbers. `facts.txt` and the check speak in arm axes.

| AR- | Part, copies | Finish | Outline in level x, z | Level y | Triangles |
| --- | --- | --- | --- | --- | --- |
| 681 | Cheek panel, -R and -L | Ivory | (2.626, 15.335) (3.323, 15.34) (4.067, 14.672) (4.067, 14.30) (3.31, 14.474) (2.626, 14.803) | .74 to .782 | 2660 |
| 683 | Brow strip, -R and -L | Ochre | (3.29, 15.42) (3.47, 15.42) (4.20, 14.72) (4.20, 14.39) (3.956, 14.59) (3.434, 15.04), and a block x 4.07 to 4.20, z 14.43 to 14.66 | .782 to .824; block .51 to .82 | 2460 |
| 688 | Short skirt, front | Ivory | (3.563, 14.316) (4.126, 14.19) (4.126, 13.47) (3.918, 13.22) (3.707, 13.39) | .80 to .84 | 2620 |
| 691 | Long skirt, rear | Ivory | the same three lower corners .11 lower | −.90 to −.86 | 2620 |
| 690 | Front tip | Ochre | (3.75, 13.43) (4.20, 13.77) (4.20, 13.43) (3.94, 13.16) (3.75, 13.23) | .84 to .88 | 2520 |
| 693 | Rear tip | Ochre | the same, all .11 lower | −.94 to −.90 | 2520 |
| 694 | Top plate | Ivory | (2.627, 15.394) (3.329, 15.394) (3.329, 15.33) (2.627, 15.33) | ±.694 | 2680 |
| 695 | Sloping plate | Ivory | (3.335, 15.395) (4.048, 14.722) (4.048, 14.631) (3.335, 15.304) | ±.694 | 2680 |
| 696 | Nose plate, 2 | Ivory | x 3.97 to 4.026, z 14.287 to 14.62 | .003 to .48 | 2440 |

## Shape

**681, cheek.** Walls 20 thick, from y .625 into the plate, along both lower edges and the inner edge x 2.626 to 2.646, z 14.803 to 15.31: below, the plate then reads 157 deep. Two narrow flanges, y .680 to .745, close the gap beside the roof: (2.626, 15.322) (3.31, 15.322) (3.31, 15.302) (2.626, 15.302), and (3.298, 15.322) (3.31, 15.316) (4.055, 14.613) (4.041, 14.598) (3.296, 15.302). They pass 8 under the roof plates: never higher. Facet 30 along both lower edges. The outside stays one calm face, as in the picture: no fields.
Behind, bays up to 20 deep between the pillars, 40 clear of every screw at (2.797, 15.110) (3.016, 14.954) (3.365, 14.679) (3.625, 14.475) (3.922, 14.47) and of the brow's three taps (3.39, 15.225) (3.676, 14.93) (3.998, 14.637), which end 13 from the back face.

**683, brow.** Facet 16 round the whole outer face, along the block's two long outer edges (x 4.20, z 14.43 and 14.66, running along y) and where the block's end face x 4.20 turns into the side face, so plate and block read as one folded piece. The block's lower inner corner stands up to 51 outside the plate's lower edge: end that edge's facet cleanly at the block, x 4.06, without a fin. The block is a hollow box, open at its y .51 end, walls 14 or more. Shallow bays behind, between the screws. *Relieve.*

**688 and 691, skirts.** One function. The outer wall x 4.106 to 4.126 reaches from the plate to y .61 (rear −.61), full height: that is the leg's outer face. The other four edges get a rim 14 thick, 60 deep behind the plate. Facet 35 where outer face meets side face, from the top to z 13.80 in front, 13.69 behind, then running out from 35 to 5 at z 13.72 (rear 13.61), just above the tip and clear of its seat. The test facet ends bluntly: replace it. The side face stays calm, without fields: the two `r.plain` in the script say so. Bays behind, **at most 15 deep,** 40 clear of the pillars at x 3.812 and 3.925, z 14.102 and 13.80 (rear 13.69), and of the tip's three taps, which end 10.5 from the back face: (3.801, 13.426) (4.061, 13.53) (3.947, 13.327), rear .11 lower. The outer wall may have one long shallow recess, 5 deep, outside.

**690 and 693, tips.** One function. The boot's wall, 12 thick, runs from the plate to y .64 (rear −.70) along the two lower edges and the outer edge: 10 or more clear of the skirt all along. Close its upper end at the outside with a wall 12 thick right under the line (4.14, 13.725) to (4.20, 13.77), rear .11 lower, so it carries on the plate's sloped top edge without a gap. Facet 20 along all three edges, 10 on the upper edge, 6 on the inner: the bare-flat check refuses the side face at 226 and allows 223. *Relieve:* sink the seat's middle 10 to 14, or the boot is over the volume limit of 130%.

**694 and 695, roof.** Outside three raised fields each, 9 proud, sloped over 14, corners cut off 40: |y| up to .14, and |y| .43 to .65 on both sides, 45 in from the other edges. They line up over the ridge, and the two bands between them carry screws and lifting passages. Underneath a bay behind each field, 36 deep, |y| up to .14 and .45 to .655. Columns, passages and all under the bands stay whole. Facet 14 along the outer edges at y ±.694, 6 on the rest.

**696, nose.** The second copy is the first turned half round an upright line, so its other face shows: **both faces alike.** On each a sunk field 10 deep, y .04 to .445, z 14.51 to 14.60, corners cut off 20. The rail's seat, z 14.31 to 14.49, is *relieved* on both: sunk 4 deep over y .03 to .30, z 14.33 to 14.47, or the check refuses the flat. The rest of it stays. Facet 12 on the top edge, 6 on the rest.

## Rules of this run

- **Outer edges.** The check refuses a part with more than 35% of its outer edge square. Beyond the facets named above, break every other edge that shows by 4 to 6, before `r.holes(o)`. `broken(o, .005)` helps and says what it left.
- **A wall ends inside its plate,** and a facet runs out past both ends of its edge, or a film stays at a slanted end.
- No hole, column or seat moves. Nothing stands out past the drawing but what is listed here. Walls 6 at least. A screw's head sits on the bare plate: no field within 30 of one. Raised fields only on 694 and 695.
- Shape -R; the tool makes -L. Two parts of a kind share helpers, not numbers.
- Ivory and ochre keep their finish: no `r.paint`, no `r.as_drawn`, no `r.plain` but those two.
- `r.relieve(683, 690, 693, 696)`, and in `r.finish`: `grow={'AR-681': .125, 'AR-688': .20, 'AR-691': .26, 'AR-690': .21, 'AR-693': .21}`.
- **Order:** 688 and look; 691, 690, 693, 681, 683, 695, 694, 696.
- **Budget:** triangles as listed, use 50 to 90%. **Export at most 1700 KB.**

## Rounds and evidence

`start.jpg` and `facts.txt` are in `models/arms/work/arms_pauldron_skins/`. Each round: `python3 models/arms/src/run.py arms_pauldron_skins`, single parts with `only 688 690` behind it. At most two full rounds, a third only for a failed hard check. View `output/arms_pauldron_skins.jpg` once a round, and at the end `python3 models/arms/src/run.py arms_pauldron_skins look 681 688 690 695`. Ask of each: is it a folded, deep piece of armour from outside, or still a board?

**Pass:** the runner prints PASS for all, and `python3 models/arms/src/accept.py arms_pauldron_skins 1700` prints PASS.

**Stop and report** when two numbers here or in `facts.txt` contradict each other, a check still fails after round three, the context passes 180k, or a fix needs a file other than `models/arms/src/arms_pauldron_skins.py`. Save and write `CHECKPOINT.md` first. End as the chest's page says, in at most ten lines. Commit nothing.
