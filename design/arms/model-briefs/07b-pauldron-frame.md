# Run 7b: the pauldron's frame

Self-contained with the two shared pages that [README](README.md#what-every-run-shares) names. RUN is `arms_pauldron_frame`.

**First step:** `python3 models/arms/src/run.py arms_pauldron_frame start` writes `start.jpg` and `facts.txt` to `models/arms/work/arms_pauldron_frame/`.

**What it is.** The dark skeleton inside the open shoulder: two side trusses from the bone's ears to the nose, their feet, a crosshead under the drum, two cross beams, two leg ribs. Seven drawings, nine pieces. The design draws 40 thick plates and solid blocks. **Your work: heavy forgings,** deep I-sections and channels that show where the load runs.

**Look.** View once each: `design/arms/images/arm-mix.jpg` (LEFT ARM panel, the dark bar under the cheek: deep, calm, one broad facet), `design/arms/parts/pauldron-together.jpg` (which part is where), `models/arms/output/arms_bone_box.jpg` (this arm's bone: same metal), `models/boosters/output/boosters_thrust_forged.jpg` (accepted depth and edges).

**Level axes** as in the armour: from `models/arms/src/arms_pauldron_skins.py` copy `at` (line 10, with `CO`, `SI`), `slab` (13), `offsets` (18), `facet` (43), `rounded` (59) and `bay` (76); `broken` comes from `models/chest/src/curved.py` (line 64). End every wall flush with its outline. Level x out, y forward, z up, metres. Only 675 is given in arm axes.

| AR- | Part, copies | Triangles | Outline |
| --- | --- | --- | --- |
| 676 | Side truss, -R and -L | 5600 | chords y .51 to .55 between U (3.050, 13.757), P (2.81, 15.11), E (3.84, 14.31), L (3.164, 13.416): UP 102 wide, PE 112, EL 125, UE 95 |
| 675 | Ear foot, one shape, two copies, the rear one turned half round about X at Z −.98; keep it symmetrical there | 3000 | arm axes: plate X .30 to .34, Y .318 to .51; block X .34 to .402, Y .418 to .51; Z −1.21 to −.75 |
| 674 | Drum crosshead | 4200 | plate x 2.62 to 2.66, z 15.072 to 15.221; lugs to x 2.826, \|y\| .16 to .26, z 15.095 to 15.216; arms to x 2.90, \|y\| .41 to .51, z 15.072 to 15.14 |
| 677 | Crown beam | 3400 | x 3.045 to 3.205, z 14.81 to 14.98, \|y\| to .51 |
| 678 | Nose rail | 3800 | x 3.78 to 3.97, z 14.31 to 14.49, \|y\| to .51 |
| 679 | Front leg rib | 3600 | y .55 to .59: (3.63, 14.435) (3.96, 14.435) (4.035, 13.58) (3.80, 13.39) (3.715, 13.53) |
| 680 | Rear leg rib | 3600 | y −.59 to −.55, the same three lower corners .11 lower |

## Shape

**676.** Seen from outside: calm chords, facet 18 along both edges of each, no fields on UE and EL. **Only 6 where something sits on the edge:** where a leg rib covers it (EL's outer edge above z 13.97, UE's upper and PE's lower edge beyond x 3.62), and round the three pads at foot, crosshead and nose. From inside: channels. **Two flanges per chord, 16 thick at the crest, from the plate in to y .42,** so the bar is 130 deep. Between them sink the web 14 from y .51, to y .524. **The sink stands 20 in from the chord's edges:** the check refuses less than 19 of metal beside it. **The sink stays inside the flanges' lengths given below and short of every seat:** UP 12 to 90%, EL 14 to 88% (from E), UE 10 to 70% (from U: further, it leaves a thin wedge against EL's sink, which the check refuses), PE only x 3.225 to 3.70, ends square across the chord. Never run it on to the nose corner: the leg rib's M12 taps at x 3.76 and 3.88, z 14.30 and 14.395 end at y .5235 and it would open them. The sink and the facet of 18 on the open edges are **required, not optional:** the volume lands near the 130% limit. Leave a boss of radius 22 round the five pillar taps, which end at y .5205: (2.797, 15.110) (3.016, 14.954) (3.365, 14.679) (3.625, 14.475) (3.922, 14.47). One or two ribs across each channel, 20 thick, to y .44: the check refuses thinner. Flanges stop short of the seats: UP from 12 to 90% of its length, EL 14 to 88%, UE 10 to 84%. On PE the upper flange runs only from x 3.225 to 3.72 (the crown comes down at x 3.045 to 3.205; the crosshead is already fitted and the truss comes in along y), the lower one from x 2.88 to 2.95 and 3.19 to 3.70. Fill the inner corners of both openings with webs in the plate's thickness, up to 60 along each side, hollow curved. Seats of foot, crosshead, crown, nose and rib stay whole.

**675.** Three gussets in the angle, X .34 to .40, Y .33 to .418, 14 thick, at Z −.90, −.98, −1.06. Clear of them keep radius 30 round the M24 at Y .36, Z −.80 and −1.16. A pocket in face X .402: Y .434 to .494, Z −.89 to −1.07, 30 deep. Face Y .51 and face X .30 whole and machined.

**674.** Plate, face x 2.62: field 14 deep, \|y\| up to .30, z 15.09 to 15.205, two ribs behind the lugs. Face x 2.66: \|y\| up to .14 the same. Flat for \|y\| over .405: screw heads at (\|y\| .44 and .49, z 15.19). Lugs: a lifting socket of radius 12 at x 2.76, \|y\| .21 goes down to z 15.143. Side pockets 18 deep, x 2.685 to 2.805, z 15.112 to 15.195; outer top corner cut back 25. Arms: pocket from \|y\| .41 to .45, x 2.68 to 2.88, z 15.088 to 15.124; the screws end at \|y\| .468. A gusset between arm and plate, \|y\| .35 to .41, (2.66, 15.08) (2.73, 15.08) (2.66, 15.138): it starts above the plate's lower edge, which the check refuses as square where the gusset covers its break.

**677.** An I-beam. Both x faces: bays 45 deep, z 14.838 to 14.952, \|y\| up to .32, with two ribs, and small ones 25 deep, \|y\| .395 to .45. Top and underside 12 deep, x 3.075 to 3.175, \|y\| up to .31 and .405 to .47. The column at \|y\| .327 to .393 stays: roof screws at x 3.08 and 3.17, down to z 14.94.

**678.** Inner face x 3.78: bays 45 deep, z 14.335 to 14.465, \|y\| up to .32 with two ribs, and .395 to .45. Underside: 30 deep, x 3.845 to 3.94, the same \|y\|. Outer face x 3.97, *relieve*: 12 deep, z 14.335 to 14.465, \|y\| up to .32. Top: 12 deep, x 3.81 to 3.94, \|y\| up to .165, and x 3.82 to 3.91, \|y\| .243 to .315. Lifting sockets radius 12 at x 3.8645, \|y\| .21, down to z 14.417. Columns at \|y\| .327 to .393 stay.

**679 and 680.** One function. Outer rim 14 thick along both long edges and the two lower ones, y .59 to .68, from z 14.25 down. Inner rim, y .55 to .46: on the inner edge from z 13.95 down, on the outer from 14.22. **No rim above z 14.25:** the cheek's wall stands there from y .625. Between the rims sink both faces 12 to 14, as much as the 130% volume limit needs (with the rims they stand at 134 to 135%, so sink at least about 7% of each face); keep radius 40 round the four pillars outside, at x 3.812 and 3.925, z 14.102 and 13.80 (rear 13.69), and 24 round their taps inside, which end 8.5 from the face. Ribs 12 thick or more join the pillars. Above z 14.0 the inner face is the truss's seat.

These envelopes passed the design's sweeps with the finished armour's walls in place: 168 bends, 52 leans, 133 stations, all drivers and every part's way in, the corner webs, rims and gussets included. At y .38 the truss is in the way of the M24 drivers.

## Rules of this run

- Outer edges: every edge that shows broken by 6, square ones only (`broken` at an angle over 50, before the bays); broad facets keep crisp borders. **No facet under 8 wide between two bends of 17° to 77°,** it wears black: so never 4 or 5, more than 6 at sharp corners, one edge only on walls under 16 thick, and no lip on bays.
- Machined seats `K.Steel`, whole faces only: the ends \|y\| .51 of 674, 677, 678; 675's two seats. Break those end faces' outlines by 6 too: the check refuses them square.
- 676: shape -R; the tool makes -L. `r.relieve(678)`: only its seat on the nose plate 696. In `r.finish`: `grow={'AR-676': .095, 'AR-679': .095, 'AR-680': .095, 'AR-675': .065, 'AR-674': .065}`.
- **Order:** 676 and look; 679, 680, 678, 677, 674, 675. **Use at most 70% of the triangles:** 676 is stored twice. **Export at most 1400 KB.**

**Rounds, evidence, stop conditions** as in [07a](07a-pauldron-skins.md#rounds-and-evidence), for this RUN, but **a refusal doesn't stop the run:** do [what the README says](README.md#when-the-check-refuses-what-a-brief-asks-for); `look 676 679 674 675`. Ask of each: a forging whose load path a viewer can read, or still cut plate? **Pass:** the runner and `accept.py arms_pauldron_frame 1400` both print PASS, or the second "PASS, but 1 left plain". Commit nothing.
