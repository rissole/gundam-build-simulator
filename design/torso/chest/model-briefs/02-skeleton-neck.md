# Run 2: joints of the skeleton, ends of the spine, lifting brackets, the neck

Read [README.md](README.md) first; with it this brief is complete. RUN is `chest_skeleton_neck`. Size: about 40 steps.

The chest's skeleton: four leaning ribs of channel and tube, a spine at the back, a shoulder beam across the top, and the neck mount on it. Plain channels and beams come from a script; this run makes what joins them. You stand inside this frame while it grows round you, and until the armour goes on it is the whole robot. It must look like it could carry one.
**Where they go,** view once each: `design/torso/chest/parts/skeleton-together.jpg`, `design/torso/chest/parts/neck-apart.jpg`.

## Parts

| CH- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 201 | Rib foot | 4 | Frame | 670 × 457 × 220 | 1900 | Cast steel foot of a rib; the player meets four of them at knee height. A leaning body with an even wall round its hollow, a shallow framed pocket in the big sloping front and side faces, a heavy sole that spreads out as far as the check allows, a boss round the drift pin's hole |
| 204 | Rib knee | 4 | Frame | 550 × 328 × 220 | 1690 | Cast knee where the rib turns upright. Show the bend: thick round its outer side, a deep pocket with one diagonal rib in each big side face, a band round the top and bottom where the spigots start. Spigots plain, with a lead-in |
| 205 | Rear rib fork | 2 | Frame | 1020 × 260 × 220 | 2350 | Forging that takes the end of the shoulder beam: a sleeve below, two unequal arms above. Taper the arms towards their tips, round the inner corner between them (10), relieve the blank side of the sleeve |
| 207 | Rib head | 2 | Frame | 210 × 210 × 170 | 1020 | Plug with a collar: a clean machined block, broken edges, a shallow round recess in the free top round its socket |
| 211 | Spine foot | 1 | Frame | 500 × 360 × 230 | 2020 | Cast base of the column, hollow for the cables. Window rims raised 3, rounded inside corners at the windows if they stay exact where red, the narrow upper block blended into the wide lower one |
| 214 | Column head | 1 | Frame | 450 × 280 × 230 | 1110 | The same family upside down: carries the beam on two tongues. Rim round the cable window, lead-ins on the tongues, a shallow pocket in the pale underside |
| 222 | Shoulder block | 2 | Frame | 440 × 380 × 320 | 1930 | Solid end of the beam, where the arm hangs: the most loaded block of the robot. Forged look: deep corner chamfers on the free side, a broad raised panel round the four bolt holes, no thin webs |
| 224 | Neck pad | 1 | Frame | 900 × 280 × 80 | 1870 | Thick threaded plate: clipped corners, a long shallow relief underneath between the holes, so it reads as machined from bar |
| 226 | Rib cap | 2 | Frame | 260 × 260 × 190 | 1110 | Cap over the end of the beam: cast, its thin flange stiffened by two small gussets, the box below with a pocketed underside |
| 243 | Lifting bracket | 4 | Frame | 600 × 180 × 140 | 1690 | Lifting bracket; the whole chest hangs from four. Forged: a heavy round eye-like boss where the post stands, the body tapering in plan and height towards the tongue |
| 252 | Rail riser | 2 | Frame | 203 × 170 × 160 | 1050 | Block with a tongue: waist the pale sides, broken edges |
| 283 | Turnbuckle | 2 | Ochre | 239 × 116 × 70 | 930 | Turnbuckle: grip hexagon or flats at mid length, thicker ends, rims round the two windows. Made to be turned by hand |
| 355 | Flange | 1 | Frame | 880 × 880 × 60 | 1960 | The seat of the head, 0.88 across, in plain view until the head lands. Forged and turned: a raised machined ring near the rim and one round the bore, a wide shallow turned recess between them, the four threaded holes in round bosses, outer edge chamfered 8 |
| 356 | Spoke | 1 | Steel | 665 × 440 × 440 | 2420 | The neck itself. Turned forging: keep cone, collar, pilot and key; on the long pale barrel turn a waist, up to 25 deep, with 12 mm shoulders and two shallow rings; a lead-in on top |
| 361 | Foot | 1 | Frame | 960 × 300 × 40 | 2110 | Long foot plate of the neck: clipped corners, a raised rib along each long edge between the holes where nothing stands, a turned rim round the cable hole |

## In this run

- **One family:** 201, 204, 205, 211, 214 and 226 are the same foundry's work: same wall, same pocket depth (10 to 14), same chamfer (5), same corner radius. Look at them side by side on the sheet before the rest.
- **Plain parts were sent back:** the seven in [02b](02b-skeleton-again.md) are shaped again, by what it says.
- **Mirrored copies** of 204, 205, 207, 226 and 252 are made for you.
- **Paint `K.Steel`:** the spigots and tongues of 201, 204, 214 and 243, the outer face of 222 round the bolts, the raised rings and bore of 355. Nothing else.
- **Order:** 204, 201, then the rest of that family; 222; 355 and 356 as a pair; the small ones last.

## Done

`r.finish()` prints PASS for all 15, in at most 2 rounds after the first full sheet. Report as the shared page says.
