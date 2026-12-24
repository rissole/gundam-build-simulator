# FA-02 structure re-check after the Opus fix pass (commit 65daacf)

Reviewer: the same reviewer as 07a, 06a and r2, re-checking their own fix lists. Date: 2026-12-22.

**Sources.** All renders and measurements come from the snapshots `foot.blend` and `actuators.blend` in this folder. I ran `models/foot-fa02/src/foot_fix_check.py` against the snapshots through a copy at `rc/foot_fix_check.py`; the only change is its `HERE` path. My own scripts and renders are `rc/*.py` and `rc_*.png`.

## Verdict: all four accepted at 4

| Model | Breakup | Engineering / mechanism | Kit finish | Sheet match | Armour on/off / installed fit | Game asset | Was |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | --- |
| 07a rear frame and cradle | 4 | **4** | **4** | 4 | 4 | 4 | 4/3/3/4/4/4 |
| 06a pitch actuator | 4 | 4 | **4** | — | **4** | 4 | 4/4/3/2/4 |
| 07b forefoot frame and hinge | 4 | 4 | **4** | 4 | 4 | 4 | 4/4/3/4/4/4 |
| 06b roll and forefoot actuators | 4 | 4 | **4** | 4 | 4 | 4 | 4/4/3/4/4/4 |

- The disputed washer finding goes **to the fix pass**. My 06b numbers were false positives, and I withdraw that fix line.
- I accept all three deviations.
- One record fix remains, in the connection table. The rest are open notes, not blockers.

## Sweeps (their script, run on the snapshot)

Every check passes:

| Check | Result |
| --- | --- |
| Pitch spans | 671.16 / 717.01 / 799.53 mm, within 640–860 |
| Pitch to cradle | 10.5 mm |
| Pitch to plate | 10.0 mm |
| Pitch to ring | 42.5 mm |
| Pitch to outer guard | 58 mm |
| Pitch to rails | ≥ 46 mm |
| Plate +Z lift at −20 / 0 / +20° | clear for 500 mm |
| Roll to cradle (9 poses) | 52.4 mm |
| Forefoot to FA-102 | 32.8 mm (seat excluded) |
| Eye housing to FA-102 seat | 43.0 mm |
| Cradle to plate | 16 mm |
| Cradle to guards | ≥ 25 mm |
| Cradle to vent plenum | 10.5 mm |
| Cradle to heel flanges | 8 mm |
| FA-301 to toe cap | 6.0 mm |

**Independent check.** At neutral, the nearest pitch-to-cradle points are 10.5 mm (FA-512 to the outer backbone face at X −627) and 11.2 mm (FA-525 to the front cross member at Y 915).

## Settled dispute: 06b washer overlaps were false positives

I re-tested every hardware item that touches anything in its own actuator: 47 / 45 / 45 pairs. For each I used the generalized winding number, which stays correct on any closed or overlapping mesh. Samples were vertices, face centres, and two inward-shrunk copies of each item.

**Hardware to part.** The deepest point inside any part is **0.012 mm**. That is contact.

**Why my earlier test was wrong.**
- All 20 pairs my face-normal sign test called "inside" (up to 7.1 mm) have winding number 0, so they are outside.
- The cause: a washer rim hangs past the convex edge of its land. The nearest point is then on that edge, and one adjacent face's normal flips the sign.
- The parts are manifold: 0 non-manifold edges, 0 boundary edges.
- Ray parity over 7 directions agrees with the winding result.

**What is actually there: an overhang, not an interference.**

| Washer seat | Bearing face on its land | Rim overhang |
| --- | --- | --- |
| FA-515 (roll and forefoot) | 61–63 % | up to 4.8 mm past the edge |
| FA-524 (pitch) | 71 % | up to 6.4 mm |
| All others | 89–100 % | — |

This is optional polish and invisible at play distance.

**Hardware to hardware.** Bolt heads sit 0.26–0.62 mm into their own washers, in 54 head/washer pairs. These are same-stack items that are never separated, so they are harmless.

## 07a fix list

1. **Guard receiver posts: accepted as a deviation.**
   - Measured sections, 150 wide in Y:

     | Post | Depth (X) |
     | --- | --- |
     | Outer front | 32 mm (X −664…−632) |
     | Rear pair | 36 mm (X 632…668) |
     | Inner front | 48 mm |

   - Each post flares to 52 mm and 250 mm long in Y at a 120-deep socket on the backbone (Z 660–720).
   - The channels have ribs at about 200 mm pitch.
   - The depth is boxed in on every post. The plate's post slots are |X| 616–700, and the plate needs 16 mm lift clearance, leaving at most 52 mm. The outer front post also sits between the actuator (X −617) and the guard vent plenum (X −674.5): 58 mm, as claimed.
   - A diagonal brace above the plate would sit inside the plate's lift path. Below the plate there is only 38 mm (backbone top Z 642, plate underside Z 680).
   - The socketed bases, plus the guard panels bolted between the posts at Z 720 and Z 1450, are a credible substitute for a diagonal.
   - Note: the posts are 32–48 deep, not uniformly 48. `dimensions.md` already gives the 664 / 668 faces.
2. **Backbones and ties 120 × 120: met.**
   - Backbones: |X| 565–685, Z 522–642.
   - Ties: Y ±180–300.
   - Through the actuator zone (Y 440–990), the outer backbone becomes 57 × 280 deep. That is a reasonable section swap.
3. **Pitch clevis seat: met.**
   - The pad seat is at Z 600–624, with a 30 mm key at X −555…−525, on a front cross member at Y 915–990.
   - The outrigger beam is moved inboard to X −350…−230.
   - The hanging FA-220-A bracket itself is still unmodelled (open note 1).
4. **Fasteners: met.** All 84 frame fasteners are K.Steel. The sole H-24 bolts keep the accepted shell finish.
5. **Edge wear: met in practice.** It was not claimed, but the frame now shows only fine scratches and almost no white chips (`rc_hinge.png`, `rc_cradle_q.png`).
6. **Rail head blocks: met.** They are recorded as the F01 jaw end stop in `dimensions.md`.

## 06a fix list

1. **Datum: met.** The base eye is at (−540, 850, 540) and the spans are as above. `dimensions.md` is updated.
2. **Outrigger outside the swept envelope + 10: met.** The minimum is 10.5 mm, and the pad is above the eye.
3. **Plate relief: met.** The minimum is 10.0 mm, and the plate lifts clear at all three pitch angles.
4. **Barrel gaps: met.** I cast 22,860 lines through the barrel body at each stroke end, with offsets 0 / ±15 / ±30 mm and 5° steps. None got through. The same holds for roll (17,640 lines) and forefoot (16,920).
5. **Rod finish: met.**
   - The FA-518 rods are K.Steel.
   - The FA-526 eye bearings are K.Frame / K.Steel / K.Rubber.
   - Bronze stays only on internal faces of FA-514, FA-517, FA-519 and FA-522; lead screw FA-516 stays K.Chrome inside.
   - Visibility, from 16 hemisphere rays per face: no FA-514, FA-517, FA-522 or FA-516 face can see out. Only 3–8 of 896 FA-519 faces can, which is under 1 %.
6. **Ochre: met.** No K.Ochre is left on any actuator; it is now K.Grey.

## 07b fix list

1. **FA-102 forefoot eye seat: met.**
   - An arm from FA-102 runs forward to a keyed pad: 180 × 90 at Y 745–835, top Z 440, two M24 taps at X ±60, and a 30 mm key slot.
   - The eye housing sits 40–43 mm above the pad, which leaves room for the bracket (`rc_ff_boss*.png`).
2. **Fasteners K.Steel: met.**
3. **FA-107-C: accepted as a deviation.**
   - The pads are 170 long, at Y 1500–1670 and 2245–2415, and now end flush with the rails.
   - The holes stay at the approved 1545 / 1635 and 2290 / 2380.
   - The front end ligament is 35 mm from the hole centre, against 45 mm elsewhere. That is about 16 mm of steel round the M36 bore.
   - Re-centring the plate would have moved the holes out of the FA-105 and rail joint, whose own ends are already 35 mm from the same holes. This was the least-bad option.
4. **Rail nose: accepted as recorded.** The FA-105 wing caps reach Z 400 over Y ≥ 2369 at X −700…−620 and −520…−470. They dip to Z 340 only round the front bore. The lower rail top under the caps is documented as intended.
5. **Edge wear: met.** See 07a item 5.
6. **FA-301 to toe cap: met,** at 6.0 mm.

## 06b fix list

1. **Washers: withdrawn.** See the settled dispute above.
2. **Rod, bronze and ochre: met.** See 06a items 5 and 6.
3. **Barrel gaps: met.** See 06a item 4.
4. **Triangles:** pitch about 100k, roll and forefoot about 95k each. Deferred to the FPS pass, as agreed.

## Record fix (1 line)

1. `dimensions.md` connection table: "Toe crossmember / forefoot rails" still says Y 2305, 2395. The model and the FA-107-C row use **2290, 2380**, so update the table.

## Open notes (not blocking)

1. **FA-220 brackets are still not modelled.**
   - The LG-01 stand-ins are stale: FA-220-A is still at the old pitch datum (pin at Y 800, Z 480), and FA-220-E is buried 17 mm in FA-102 at Y 1027–1180.
   - Neither stand-in is in `visual-models.json`, so in game the pitch and forefoot base eyes show no bracket.
   - Model FA-220-A (hanging from the Z 610 pad) and FA-220-E (on the FA-102 pad) with the next actuator or bracket run, then delete the stand-ins.
2. **Washer overhang** on the FA-515 and FA-524 lands (61–71 % bearing). Optional: widen the lands by about 5 mm.
3. **Outer front post (32 deep).** Optional: close the channel into a box for torsion. There is no room to make it deeper.
4. **Actuator wear.** The barrels' white chips now read heavier than the de-chipped frame (`rc_fwd_iso.png`). Optional consistency pass.
