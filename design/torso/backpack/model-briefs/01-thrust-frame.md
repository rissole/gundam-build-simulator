# Run 1: the thrust frame (group 01), without its box

**Run and passed.** The box, `BP-202`, `208` and `209`, is a run of its own now: [01b](01b-forged-box.md). This page stays for a rerun of the other eleven.

Read [the chest's shared page](../../chest/model-briefs/README.md), then [runs.md](runs.md); with them this brief is complete. RUN is `boosters_thrust_frame`. Size: about 40 steps. Booster axes, engine upright (the player builds it upside down).

The heart of a booster: a box of two side plates and two beams between a joint flange above and a base plate below, hung on two short axles. A round air way stands in its middle. All the engine's push goes through it.
**Where they go,** view once each: `design/torso/backpack/parts/thrust-apart.jpg`, `design/torso/backpack/parts/thrust-together.jpg`.

| BP- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 201 | Joint flange | 2 | Frame | 1380 × 940 × 25 | 3000 | Eight-sided plate, the face the booster's top lies on. The top is all contact: relieve it, lands 20 wide round every hole, the air way and the edge. Below, between the feet of the beams, a web of ribs 10 deep from the air way's ring to the eight corners; the 15° edge for the clamp band stays smooth |
| 203 | Stub axle | 4 | Steel | 415 × 300 × 300 | 2460 | Turned and bored: a flat tongue, a ground journal, a cone, a thread's shoulder. The bearing rides on the journal's half beside the tongue; the 120 mm beside the cone are free: turn them 4 to 5 smaller, with a swept shoulder at each side. A rolled lip at the bore's mouth, inside the bore a step with a wide groove. The tongue is milled out of the round with clean flats and a 5 mm lead-in |
| 206 | Axle nut | 4 | Frame | 296 × 296 × 41 | 1720 | A nut as big as a dinner plate, spun on by hand: a scalloped rim to grip, a turned dish round the five push screws, one raised boss a screw, the notch for the lock plate's tooth clean |
| 210 | Air way | 2 | Steel | 552 × 552 × 519 | 1500 | A thin aluminium duct, 6 mm: rolled beads that stand out, two near the ends and one in the middle, and one lengthwise lap seam 2 proud. The last 3 mm at the top and 11 at the bottom sit in grooves: plain. The wall is already as thin as it may be: no pockets |
| 223 | Socket housing | 2 | Frame | 140 × 140 × 76 | 900 | Cast: square foot with four screw bosses, a waisted barrel, four gussets from bosses to barrel, a turned lip at the mouth |
| 224 | Rear socket | 2 | Ochre | 118 × 116 × 116 | 880 | Sealed connector: a knurled ring as 24 coarse flutes, a step, a body with two key flats, its inner end stepped 3 down round the seat in the middle. Face, five holes and slot stay exact |
| 222 | Power plug | 2 | Frame | 90 × 75 × 60 | 560 | Sealed connector: a moulded flange with a step and rounded corners, two ears round the screws, a chamfered nose. The tail carries the loom's cap: leave it |
| 215 | Fuel plug body | 2 | Steel | 93 × 80 × 80 | 1280 | Turned stainless steel: three steps, the middle one, the free one, waisted and with six wrench flats, a lead-in at the tail |
| 216 | Fuel valve | 2 | Bronze | 38 × 38 × 37 | 480 | A small mushroom valve: a 45° sealing edge, a waisted stem, a dished head for a thumb |
| 219 | Fuel pipe | 2 | Steel | 502 × 38 × 38 | 700 | A straight tube, 24 sides: near each end a collar 20 long standing 3 proud and a rolled bead beside it |
| 207 | Lock plate | 4 | Ochre | 51 × 36 × 25 | 340 | A small forged tab: rounded back, a raised pad round its screw, the tooth with a lead-in |

## In this run

- **Relieve:** 201.
- **Paint `K.Steel`:** on 201 the top's lands and the 15° edge. Nothing else.
- **`r.as_drawn`:** none here needs it.
- **`r.plain`** only for 201's top, if the relieved fields don't answer the check.
- **Order:** 201, then 203; the small ones last.

## Done

`r.finish()` prints PASS for all 11, in at most 2 rounds after the first full sheet. Report as the shared page says.
