# Run 7c: the pauldron's drum and pillars

Self-contained with the two shared pages that [README](README.md#what-every-run-shares) names. RUN is `arms_pauldron_drum`.

**First step:** `python3 models/arms/src/run.py arms_pauldron_drum start` writes `start.jpg` and `facts.txt` to `models/arms/work/arms_pauldron_drum/`.

**What it is.** The dark barrel at the shoulder's inner end, round the chest's shoulder ball and open below: two rolled hoops with seven staves between them. Then the turned pillars and rubber rings that carry the armour. Seven drawings, 45 pieces. The design draws bent boards and plain tubes. **Your work: one heavy gunmetal barrel** that reads as a machine's bearing housing.

**Look.** View once each: `design/arms/images/hero-rams.jpg` (the drum beside the chest, which rules: **three calm bands round the barrel, two narrow grooves, a rim at each end, light on the edges**), `design/arms/parts/pauldron-together.jpg` (which part is where), `models/boosters/output/boosters_barrel_a.jpg` (accepted gunmetal barrel).

**Axes.** Level x out, y forward, z up, metres, by `at`: copy it with `CO` and `SI` from `models/arms/src/arms_pauldron_skins.py`, lines 7 and 10. Don't import that file: that starts its whole run. The barrel's line runs along x at y 0, z 14.4. Below, r is the distance from it and a the angle from forward over the top: y = r cos a, z = 14.4 + r sin a. Shape the stave where it is drawn, at the crown, a 75.1 to 104.9; the tool places all seven.

| AR- | Part, copies | Triangles | Drawn size |
| --- | --- | --- | --- |
| 672 | Drum stave, 7 | 3600 | shell x 1.98 to 2.59, r .940 to .963; end flanges r .895 to .942, x 1.98 to 2.025 and 2.545 to 2.59 |
| 671 | Inner hoop | 4400 | x 1.95 to 1.98, r .883 to 1.020, a −15 to 195 |
| 673 | Outer hoop | 4400 | x 2.59 to 2.62, the same r and a |
| 682, 689, 692 | Pillars, 10, 4, 4 | 700 each | tubes along y: r 26, bore r 6.6, pilot r 11 and 14 long at the panel's end; 200, 220 and 280 long in all |
| 687 | Cushion, 18 | 420 | ring r 11.2 to 26, 4 thick |

## Shape

Sweep one closed profile (x, r) round the arc: a stave in 8 steps of 3.725° (29.8°), a hoop in 56 steps of 3.75° (210°), so that both carry the same facets.

**672.** Outside, three raised bands, x 2.004 to 2.174, 2.200 to 2.370, 2.396 to 2.566, crest r .996, flanks straight, both edges of every crest broken by 6. Between them and at the ends the shell stays at r .963: that is the groove, 26 wide. Each band is **pressed, so hollow behind:** sink the inside to r .980. The three hollows are x 2.025 to 2.160, 2.214 to 2.356 and 2.410 to 2.545, so the end flanges stay whole. A closing wall 14 thick along both long edges, r .925 to the skin, from flange to flange; **from r .942 down, its outer side stands 2 in from the stave's side face.** The check reads the drawn inner edge at r .940 there and refuses a flush wall as a square edge. Under each groove a ring rib 16 wide down to r .915. In each flange one pocket 25 deep from its inner face, a 86.5 to 93.5, r .907 to .935: keep radius 24 round the two threads at r .924, a 81 and 99. The long edges beside the next stave stay **crisp and square outside,** 3 of gap: seven staves read as one barrel. Break the bands' edges and the inner edges instead, both end flanges' inner faces at r .895 too, by 2: the check refuses those square.

**671 and 673.** One function, mirrored. The outside face is x 1.95 on 671 and x 2.62 on 673; the other face is the staves' seat.
- A lip over the staves' ends, r 1.000 to 1.020, 20 along x (1.980 to 2.000; 2.570 to 2.590), so the rim is 50 deep and closes the seam. **A V groove 4 deep and 8 wide round the rim's outside at x 1.980 (673: 2.590):** the drawn back edge runs on into the lip there, and the check refuses it square. If its flanks wear black in the picture, make it a square slot instead, 3 wide and 3 deep.
- Facet 14 at the outer corner, r 1.020 with the outside face; 6 on the lip's end and the inner edge. **673: only 2 on the inner edge of its outside face,** where the crosshead's seat reaches it.
- Outside face: a field 9 deep, r .950 to .996, cut by ribs 16 thick at a 15, 45, 75 and so on to 165. It ends at a −8 and 188. The screw row at r .924, a 0 to 180 by 30, each ±9, stays on the full face.
- Inner edge: between the screw groups, at the same angles as the ribs, a shallow scallop from a −4 to +4, out to r .905, **18 deep from the outside face, not through:** the check refuses a scallop that reaches the staves' seat.
- Feet, a −15 to −10 and 190 to 195: whole and plain, ends broken by 6. The stand grips there.
- **673 only: both faces whole from a 50 to 130.** The crosshead sits there with four threads. Field, ribs and scallops only beyond.

**682, 689, 692.** One function with a length. Turned: a collar r 26, 24 long, on the frame; then **four long flats, 21 from the axis,** ended by 45° slopes, to a second collar r 26, 30 long; then the pilot. The flats lie at 45° to the arm's X and Z, so four ribs 8 wide stay on r 26: the check refuses a pillar that is thinner all round. A spanner takes the flats. **Break the rim of the collar at the pilot's end by 1.5** (the check refuses it square, cushion and all); no other break on the collars. Both end faces otherwise whole.

**687.** A rubber ring: both rims broken by 1.3, nothing else; `r.as_drawn('AR-687', 'a rubber ring')`. The check refuses a wider break (the seats) and, without that line, a plain ring as still the block-out. Nothing else.

These envelopes, filled solid, passed the design's sweeps: 168 bends, 52 leans, 133 stations, all drivers, every way in. Nothing may stand further in than r .883 on hoops or .895 on staves, or further out than r 1.020.

## Rules of this run

- **No facet under 8 wide between two bends of 17° to 77°,** it wears black: break by 6, never 3 to 5; the breaks of 2, 1.5 and 1.3 named above stay. Call `broken` with angle 50, and only on the edges named.
- All in `K.Frame`, the cushion in rubber: the finish is set. No `r.paint`, no other `r.as_drawn`.
- In `r.finish`: `grow={'AR-672': .036, 'AR-671': .023, 'AR-673': .023}`. No hole, thread or seat moves. A wall 7.5 at least.
- **Order:** 672 and look; 671, 673, 682, 689, 692, 687. **Export at most 1000 KB.**

**Rounds, evidence, stop conditions** as in [07a](07a-pauldron-skins.md#rounds-and-evidence), for this RUN, but **a refusal doesn't stop the run:** do [what the README says](README.md#when-the-check-refuses-what-a-brief-asks-for); `look 672 671 673 682`. Ask: does the barrel read as three bands between two rims, and is there a dark dashed line anywhere? **Pass:** the runner and `accept.py arms_pauldron_drum 1000` both print PASS, or the second "PASS, but 1 left plain". Commit nothing.
