# Leg build audit

What each step of [build-steps.csv](build-steps.csv) still needs before it can be
played. Audited 2026-12-24 against main at 252b490, from the accepted GLBs in
`game/workshop/assets/robot-look/`, the game's definitions and the rig scripts.
Armour comes first because it is being built now; the other stages follow.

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
| C01, C02, C05 | LG-440, LG-444 ×2; H-36140 ×8, W-36 ×8, H-24090 ×4, W-24 ×4 | A26: nothing holds the shroud |

The first [model brief](model-briefs/README.md) covers A13, A14 and A21; the
second covers the cradle.

## Rig steps in the armour stage

| Step | Today | Needed |
| --- | --- | --- |
| A00 stow the braces | Braces slide back but never leave the leg | F2 |
| Before the real shin goes in | Knee brace pads and the upper shin rack contact are placed for the thin old beam | F9 |
| T02–T04 turn the leg | Lift, roll and hip clamp work in code (`leg_rig_interlocks.gd`) but have no controls | F3 |

## Findings the armour build must handle

- **F1: the accepted parts fit the real beams, not the game's blockouts.** Gaps
  to the blockouts in the game: LG-260-A/-B 0.235 m, LG-265-L/266-L 0.280,
  LG-270-L/271-L 0.385; LG-310's bolted root stands 0.226 off the shin. The thigh stays do meet the LG-01 spar
  exactly (front Y +0.315, sides X ±0.420, rear Y −0.405). So the real fork
  LG-110-L (accepted, in knee-left), then the shin and spar, should replace the
  blockouts.
- **F2: the joint braces occupy the armour's space, even stowed.** Their solids
  stand in front of the leg. The ankle brace crosses LG-400 at Z 1.80 engaged
  and stowed. The knee brace crosses LG-310 at Z 4.50 in both states, and its
  shoes sink into the real fork LG-110-L. The beam brace crosses LG-200,
  LG-260-A and LG-260-B engaged, and LG-310 stowed. A00 must take the braces
  off the leg altogether, and `braced` must then accept something else: the
  pinned knee cylinders once they exist, the fastened flange for the spar, and
  a stand-in until then. Stowing the ankle brace isn't in A00 today; add it.
- **F3: rear parts need the turnover.** A01, A02, A26–A33 are roll-180 work.
  Give the lift the accepted hand chain and the roll the accepted roll ring, so
  neighbouring steps differ and no new mechanism is needed. Without it, those
  plates can only be fitted from the walkways at roll 0, against gravity.
- **F4: no jib hoist exists.** Ten rows name one. The hip plates are carried by
  hand (`two_hand`); the biggest is 1.19 × 1.50 m. The leg plates are bigger:
  LG-210-L 1.13 × 2.75, LG-410-L 1.45 × 2.94, LG-400 1.67 × 2.95, LG-420
  1.86 × 2.91, LG-200 2.15 × 2.78. Hand-carrying matches the hip; check aisle
  and stair clearance for LG-200 and LG-420.
- **F5: two hardware families are missing from the game:** S-36140 and H-24090.
  The rest exist. W-36 in the game is still the foot's placeholder mesh.
- **F6: no storage.** None of these parts has a shelf, column or pickup point.
- **F7: the right leg has no part numbers.** Handed armour exists only as `-L`,
  mirrored in the game. LG-200 is asymmetric (X −1.150 to +0.999), so it needs
  `-L` and `-R` too. LG-260-A and LG-260-B mirror each other and swap sides.
- **F8: prerequisites not in the game.** A03–A07, A15–A18 and A30–A33 also wait
  for K, V, E and H steps in the CSV. Leave those out until each stage lands,
  then insert them; don't model a stand-in for them.
- **F9 (done 2026-12-24, with the real shin in the game): two supports would sit inside the real shin.** The beam is 0.640 × 0.620
  where the old one was 0.300 × 0.200. The knee brace's shin pads stand at |X|
  0.150–0.200, Y ±0.100, Z 4.38–4.62, so they must move out to the real side faces
  or go with F2. The shin rack's upper contact is at leg-local Y −0.100, Z 4.295,
  about 0.21 m inside the beam's rear face; the right rack is the same. Move it
  back to that face (`rack_contacts` in `author_workshop_blockout.py`). The lower
  contact and both crane magnets fit, because the brief keeps their faces.
