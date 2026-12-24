# Leg build audit

What each step of [build-steps.csv](build-steps.csv) still needs before it can be
played. Audited 2026-12-24 against main at af9653d, from the accepted GLBs in
`game/workshop/assets/robot-look/`, the game's definitions and the rig scripts.
Armour comes first because it is being built now; the other stages follow. The
[turnover](turnover.md) and the [build slices](build-slices.md) have their own pages.

**Totals, 114 steps:** 14 play today (S01 and S13 with stand-in models); 29 have their
models and need only game work; 4 are on the armour builder's branch; 59 need a model first; 5 need rig work (T01–T04,
A00); 3 are rig motions that already work (D01–D03).

**Model:** *accepted* = in the approved look and already in the game as an
attachment. *Nothing* = no geometry anywhere.

## Armour: steps with everything modelled

| Step | Parts | Model file | Still missing |
| --- | --- | --- | --- |
| H06, H07 | LG-260-A, LG-260-B; H-24090 ×8, W-24 ×8 | thigh-armour-left | Real spar (see F1) |
| A01, A02 | LG-270-L, LG-271-L; H-24090 ×4, W-24 ×4 | thigh-armour-left | Real spar; rear access (F3) |
| A03, A04 | LG-265-L, LG-266-L; H-24090 ×4, W-24 ×4 | thigh-armour-left | Real spar |
| A05–A08 | LG-210-L, LG-215-L; S-36140 ×8, W-36 ×8, S-24090 ×4, W-24 ×4 | thigh-armour-left | Lifting (F4) |
| A09, A10 | LG-330 ×2; H-12040 ×8, W-12 ×8 | knee-left | Real fork (F1) |
| A11, A12 | LG-320-L, LG-325-L; S-24090 ×4, W-24 ×4 | knee-left | Real fork |
| A15–A18 | LG-410-L, LG-415-L; S-36140 ×8, W-36 ×8 | calf-armour-left | **Stays A13, A14**; lifting |
| A19, A20 | LG-460-A, LG-460-B, LG-461 ×2; H-12030 ×2, W-12 ×2 | calf-armour-left | – |
| A22, A23 | LG-400; S-36140 ×4, W-36 ×4 | calf-armour-left | **Stays A21**; ankle brace (F2); lifting |
| A24, A25 | LG-310, LG-300; H-24090 ×4, S-24090 ×4, W-24 ×8 | knee-left | Real shin (F1); knee brace (F2) |
| A26, A27 | LG-420; S-36140 ×4, W-36 ×4 | calf-armour-left | **Cradle C01 and hangers C05**; rear access; lifting |
| A28, A29 | LG-430, LG-470 ×2; S-24090 ×4, H-24070 ×4, W-24 ×8 | calf-armour-left | Rear access |
| A30–A33 | LG-220-L, LG-225-L; S-36140 ×8, W-36 ×8 | thigh-armour-left | Rear access; lifting |
| D04, D05 | LG-200; S-36140 ×4, W-36 ×4, S-24090 ×4, W-24 ×4 | thigh-armour-left | Lifting to deck 8.4 |

## Armour: steps with no model

| Step | Parts | Needed by |
| --- | --- | --- |
| A13, A14 | LG-482-L, LG-483-L; H-24090 ×4, W-24 ×4 | A15, A17: nothing holds the side shells |
| A21 | LG-480 ×2; H-24090 ×4, W-24 ×4 | A22: nothing holds the front plate |
| C01, C02, C05 | LG-440, LG-442 (on the cradle), LG-444 ×2; H-36140 ×4, W-36 ×4, H-12040 ×4, W-12 ×4, H-24090 ×4, W-24 ×4 | A26: nothing holds the shroud |

The first [model brief](model-briefs/README.md) covers A13, A14 and A21; the
second covers the cradle.

## The other stages

*LG-01* = only the old block model exists.

| Steps | Parts | Model | Rig, crane and stores |
| --- | --- | --- | --- |
| B01–B07 knee cylinders | LG-341…344, 347…354 | Nothing: brief 4 | [Fits a workbench](build-design.md#knee-cylinders-on-the-workbench), with TURN refused; storage |
| B08–B13 engines | LG-451…454, LG-455-A/-B, LG-441 | LG-01 whole engine: brief 5. Ring: briefs 2 and 5 | Fits a bench's long hold as it is; storage |
| S01 shin | LG-100-L | LG-01: brief 1 | Trip works; F9. The game's stand-in plays today |
| S02 | H-36090, W-36 | The foot's stand-ins; take both from the hardware kit | Works |
| S03, S04, S12, S15 | – | – | Work today; braces F2 |
| S05 socket | LG-513 | Stand-in: brief 6b | No slot. From the floor or walkway, roll 0 |
| S06–S11, S14 | Plug, bearings, spacers, fork, axle, cap, bolts | Accepted | Work today, the fork with its model; S10 gains the hand ram |
| V11, V13 shin harness | LG-512, LG-521 ×4 | Nothing: brief 6b | Moved to roll 0 (F12); V13 uses the clatter bar |
| S13 spar | LG-120-L | Brief 3 | Plays today with its model, LG-244 drawn on it (on the right leg LG-125 and LG-240/242 too) |
| S16 | LG-155 ×2; H-24070, W-24 ×4 | Accepted, knee-left | Fitted on the left leg, on the real fork's cheeks |
| H01–H03 | LG-125 ×2, LG-240-L, LG-242-L | Brief 3 | Plays on the left leg: `author_leg_armour.py` |
| H04, H05 | LG-250-L, LG-255, LG-256 ×2 | LG-01 in the wrong place; LG-256 nothing: brief 6a | Roll 0, in reach |
| H08 | LG-244-L | LG-01: brief 3 | Roll 180, in reach |
| C01–C05 | LG-440, 442, 444 ×2, LG-505 | LG-440 LG-01, the rest nothing: briefs 2 and 6a | Needs the turnover; new ridden trip and place for C01 |
| K01–K10 | LG-345/346-A/-B, LG-340 ×2, LG-P95280 ×4, LG-K95 ×4 | LG-01 or nothing: brief 4 | Needs the turnover; carried by hand |
| V01–V10, V12, V14 | LG-500…504 (502-A/-B), 510, 511, 520-A/-B/-C, LG-230; V14 LG-506-B | Nothing, except LG-230: brief 6a; V14: brief 6b | Needs the turnover |
| E01–E06 | LG-450 ×2, LG-506-A/-B | Briefs 5 and 6b | Needs the turnover; carried by hand |
| D01–D03 | – | – | Work today |

None of these parts has storage or a manual page unless the table says it plays
today, and none has a right-hand number (F7).

## Rig steps in the armour stage

| Step | Today | Needed |
| --- | --- | --- |
| A00 stow the braces | Braces slide back but never leave the leg | F2 |
| Before the real shin goes in | Knee brace pads and the upper shin rack contact are placed for the thin old beam | F9 |
| T02–T04 turn the leg | Lift, roll and hip clamp work; controls built 2026-12-24 ([turnover](turnover.md)) | F3 |

## Findings the armour build must handle

- **F1: the accepted parts fit the real beams, not the game's blockouts.** Gaps
  to the blockouts in the game: LG-260-A/-B 0.235 m, LG-265-L/266-L 0.280,
  LG-270-L/271-L 0.385; LG-310's bolted root stands 0.226 off the shin. The thigh stays do meet the LG-01 spar
  exactly (front Y +0.315, sides X ±0.420, rear Y −0.405). So the real fork
  LG-110-L (accepted, in knee-left), then the shin and spar, should replace the
  blockouts. Done 2026-12-24: all three are in the game with their own solids.
- **F2: the joint braces occupy the armour's space, even stowed.** Their solids
  stand in front of the leg. The ankle brace crosses LG-400 at Z 1.80 engaged
  and stowed. The knee brace crosses LG-310 at Z 4.50 in both states. (Its
  shoes sank into the real fork; since 2026-12-24 they press on the front of its cheeks.) The beam brace crosses LG-200,
  LG-260-A and LG-260-B engaged, and LG-310 stowed. A00 must take the braces
  off the leg altogether, and `braced` must then accept something else: the
  pinned knee cylinders once they exist, the fastened flange for the spar, and
  a stand-in until then. Stowing the ankle brace isn't in A00 today; add it.
- **F3: rear parts need the turnover.** A01, A02, A26–A33 are roll-180 work.
  Give the lift the accepted hand chain and the roll the accepted roll ring, so
  neighbouring steps differ and no new mechanism is needed. Measured in
  [turnover](turnover.md). The armour builder is checking whether A01, A02 and
  A30–A33 can go on from the gantry's rear deck instead; those rows are pending.
- **F4: no jib hoist exists.** Ten rows named one; the plates now go by the ridden
  crane, as the armour builder's LG-215 does, and the cylinders are carried.
- **F5: two hardware families are missing from the game:** S-36140 and H-24090.
  The rest exist. W-36 in the game is still the foot's placeholder mesh.
- **F6: no storage.** None of these parts has a shelf, column or pickup point.
- **F7: the right leg has no part numbers.** Handed armour exists only as `-L`,
  mirrored in the game. LG-200 is asymmetric (X −1.150 to +0.999), so it needs
  `-L` and `-R` too. LG-260-A and LG-260-B mirror each other and swap sides.
- **F8: prerequisites not in the game.** A03–A07, A15–A18 and A30–A33 also wait
  for K, V, E and H steps in the CSV. Leave those out until each stage lands,
  then insert them; don't model a stand-in for them.
- **F9: two supports would sit inside the real shin.** The beam is 0.640 × 0.620
  where the old one was 0.300 × 0.200. The knee brace's shin pads stand at |X|
  0.150–0.200, Y ±0.100, Z 4.38–4.62, so they must move out to the real side faces
  or go with F2. The shin rack's upper contact is at leg-local Y −0.100, Z 4.295,
  about 0.21 m inside the beam's rear face; the right rack is the same. Move it
  back to that face (`rack_contacts` in `author_workshop_blockout.py`). The lower
  contact and both crane magnets fit, because the brief keeps their faces.
- **F10 (done 2026-12-24, with the real beam in the game: magnet at Y +0.310, rack at Y −0.336, Z 6.430 and Y −0.300, Z 7.970): the spar's crane points move too.** The front magnet is at leg-local
  Y +0.100, Z 6.590; the real spar's front is at Y +0.310. The rack contacts are at
  Y −0.100, Z 6.540 and 8.140; the real rear faces are at Y −0.360 and −0.300. The
  magnet on the neck (Y +0.150, Z 8.680) stays.
- **F11: the engine retaining rings go on at the bench.** The bell is Ø0.790 and
  the ring's inner lip Ø0.620, so E02 and E05 couldn't fit a loose ring over a finished
  engine. Each ring now goes on the engine body before its nozzle (B09), arrives
  with the engine, and E02 and E05 only drive its six bolts.
- **F12: the shin's lower fittings are out of reach at roll 180.** From the HIGH
  walkways the socket is 2.58 m from the nearest eye, and the lower two cable clamps
  2.57 and 2.39 m; reach is 2.35 m. At roll 0 all are easy (0.5–0.7 m). So V11 and
  V13 now follow S06. Every other rear connection is within reach at roll 180.
- **F13: the clatter bar meets two pairs of clamps, not one row.** Brief 1 puts two on
  the shin's rear face (Z 1.640, 1.980) and two on its inner face (Z 3.000, 3.800), so
  the bar makes two pulls. One pull of four would need new lands on the shin.
- **F14: the outer front hip pin meets LG-260-A.** The pin needs 218 mm to come out and
  the bracket is in the way at 205. So H06 and H07 now go on at the gantry, after the
  front hip pins and before the front plate (D04).
- **F15: the braces come off, so `braced` needs new answers.** Lift, roll, table,
  travel and rise all ask for locked braces. After A00 they must accept the pinned
  knee cylinders, the bolted flange and the finished ankle instead.
- **F16: the armour builder's open measurements.** The holder's nose fills LG-210-L's
  window (A05, A06), and the locked beam brace meets LG-200 and LG-260-A/-B (H06,
  H07, D04). Those rows say "pending" until the results land.
- **F17: the hip's movement sweeps the inner front of the neck.** Swept through its full
  range, the LG-242-L cylinder reaches in to X +0.145 at the service arm's height, where
  the arm stood. Brief 3 moves the arm and LG-250-L to X -0.230…+0.070. The U-loop must
  now cross in front of that sweep to reach the hip's mate at X +0.146…+0.494; F25
  settles its length.
- **F18: the lug ears are trimmed to 42 mm radius beside the cylinder eye,** 52 mm on their
  outer half, for the same reason. That leaves 11 and 21 mm of metal round the pin hole.
- **F19: the knee cylinders drop straight in along -Y.** With the eyes at (Y -0.560,
  Z 6.550) and (Y -0.380, Z 4.780) nothing is in the way on the mock-up. From the HIGH walkway
  every pin, keeper and bracket bolt is in reach and in sight past the leg's own parts;
  the farthest needs 1.76 m of the 2.35 m reach. The lower brackets come in at 45° from
  behind and outside, because the knee fork stops them straight from the side.
- **F20: the knee bends 0–75° on the full-detail mock-up,** in 0.5° steps, with nothing
  touching. The cylinder goes from 1.779 to 1.176 m between eyes.
- **F21: the V-band and collar bands are bolted halves.** A closed ring can't pass the
  bell, so B11 and B13 fit two equal halves from either side, with a bolt from each side:
  LG-453 ×4, LG-455-A ×4 and LG-455-B ×4 per leg. The lower engine is the same unit
  turned 180° in its seat, so its hose ports face the foot; the upper engine's face the
  knee. The lower port mouths can't be seen from the HIGH walkways; a hose end 0.10 m out
  can, from 6 of the 34 places in reach. F24 settles it.
- **F22: the ring bolts were hidden, so their seats rise and the hanger rails wait.** With
  the seats of brief 2 (w 0.080), the cradle's side columns hide the lower three bolts of
  each ring from every walkway eye, and the hanger rails hide the lower engine's top one.
  Turning the bolt circle 30° still hides two; fitting the bolts before the bell changes
  nothing. Brief 5 raises the seats 35 mm on bosses (w 0.115), takes the leg's own
  LG-H24100 bolt instead of H-24070, and C05 now follows E05. All twelve heads are then
  in sight and in reach, 1.57–2.00 m from the nearest eye that sees them.
- **F23: the knee crossovers fold into an S.** Hoses hung straight down behind the knee crimp
  under 10 mm radius at 75°, or meet the shroud. With both ends facing sideways and 1.78 m of
  hose, LG-504 and LG-511 stay at 0.126 m radius or more, 5 mm apart, touching nothing from 0
  to 75° in 0.5° steps. This is calculated geometry, not a hose simulation.
- **F24: the lower engine's hoses go in before the engines** (new step V14). LG-506-B is fed
  down behind the shin and its end block parks 0.08 m below the ports. E06 then pushes
  it up by a grip 0.10 m out, in sight from 14 of 30 eyes in reach. The ports stay hidden.
- **F25: the U-loop is 1.45 m, not 0.95.** The hip notes drew the leg's block straight below
  the hip's. The parts now stand 0.40 m apart sideways, 0.919 m plug to plug, and hip travel
  stretches that to 1.175 m. The hip's own parts don't change; its notes need the new length.
- **F26: the service block is out of reach at roll 180.** Its five pipes are now part of
  LG-250-L and end on the spar's inner side, where V02, V05 and V06 join them (52 of 52 eyes
  in reach). The cable guard waits for V10 and V12, and takes a longer bolt, LG-H12230.
- **F27: two joints have few places to stand.** The cylinder sensor plugs show from 25 of
  78 eyes and the upper igniter from 26 of 90, both only by a grip 0.10 m long or more.
- **F28: the shin harness carries its loose branches in a hank** between the upper two
  clamps. V12 connects the crossover branch before the engines, because the upper engine
  covers its route, so E01 and E04 now wait for V12. The hank and the waiting upper igniter
  branch clear both engines, the cradle and the inner bracket on their way in.
- **F29: at roll 0 the lower shin fittings are in sight.** Socket bolts show from at least
  351 of 701 eyes in reach, the plugs from 512 of 677, the clamp bolts, harness in place, from 245 of 792.
