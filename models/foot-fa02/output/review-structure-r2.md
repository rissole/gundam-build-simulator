# FA-02 structure review r2: 07b forefoot frame and hinge, 06b roll and forefoot actuators

Reviewer: fresh Opus pass, 2026-12-22. Renders and measurements come only from the committed snapshots `foot.blend` (07b, commit 2b93785) and `actuators.blend` (06b, commit 315ea25). I read the 06b part sets into `foot.blend` read-only for the fit sweeps. Clearance figures are BVH overlap plus nearest-surface checks; penetration depth uses signed distance to the partner surface. Renders: `r_*.png` in the scratchpad folder.

## Verdict

- **07b: accepted for the look demo at 4.**
  - The hinge stack, the approved frame shift, the 0–30° sweep and the 25 mm toe cap gap all check out.
  - Remaining work: the forefoot base-eye seat, carry-over finish items and two small dimension slips.
- **06b: fit and mechanism accepted; finish fixes come first.**
  - Both actuators reach full stroke with at least 20 mm clearance everywhere.
  - Finish repeats the 06a defects, so apply one shared material pass to all three actuators.
  - The 12 removal FAILs are real small overlaps (washer rims 1.3–5.2 mm into neighbouring walls), not 0.1 mm contact.

| Model | Breakup | Engineering / mechanism | Kit finish | Sheet match | Armour on/off / installed fit | Game asset |
| --- | --- | --- | --- | --- | --- | --- |
| 07b forefoot frame and hinge | 4 | 4 | 3 | 4 | 4 | 4 |
| 06b roll and forefoot actuators | 4 | 4 | 3 | 4 | 4 | 4 |

## 07b forefoot frame and hinge

### Approved shift (measured)

| Item | Approved | Model | Result |
| --- | --- | --- | --- |
| FA-104-A/B rail ends | Y 2415 | Y 1500–2415 | ✓ |
| FA-105 | Y 2255–2415 | Y 2255–2415, X ±650, Z 200–440 | ✓ |
| Front FA-107-C pair | centre Y 2335 | centre Y 2331, pads Y 2241–2421 | Pads overhang the rail end by 6 mm. The approved 2335 would overhang by 10 mm, so the centre needs to be ≤ 2325. |
| Rear FA-107-C pair | centre Y 1590 | 1586 | ~ (−4 mm) |
| Outer top over Y 2370–2415 | Z 400 | Z 319 at the outer 80 mm, Z 237 at X −620…−520, Z 395 inboard | Lower than approved. This only adds toe-cap clearance, but the nose reads chopped. |

### Hinge stack

- **Axle FA-210:** X −605…580. The head is on the outer (−X) side ✓.
- **Cap FA-213:** X 580…608, on the inner side ✓.
- **Bushings FA-211:** X ±310…450, matching the moving lugs ✓.
- **Thrust washers FA-212:** X ±451…459, 8 mm thick in the 10 mm gap to the fixed lugs at 460 ✓.
- **FA-106:** reaches back to Y 1243 to wrap the Ø160 axle boss. That is reasonable.
- **FA-104 jaw zone** (Y 1650 ±100, Z 240–440, outer face): clear ✓.
- **FA-104 features out to X ±702:** these are the toe locator sockets (Y 1832–1868, Z 425–471), which match the toe tabs at (±680, 1850, 473) ✓.
- **Features up to Z 542:** these are the toe-cap mount posts (Y 1596–2334). Their contact with FA-400 is the designed mount.

### Forefoot sweep, 0–30° about H (0, 1340, 350)

I moved the forefoot frame, forefoot sole and toe cap through 0°, 10°, 20° and 30°. I checked them against:
- rear frame and rear fittings;
- rear sole, upper plate and heel cover;
- both guards.

There is **no overlap at any angle.** Closest pairs, constant through the sweep:

| Pair | Gap |
| --- | --- |
| FA-106 / FA-211 to FA-102 | 10.0 mm (concentric with the axle) |
| FA-106 to FA-100 rails | 23.1 mm |
| FA-106 to rear FA-107 pads | 24.5 mm |

The raised render (`r_raised30_side.png`, `r_raised30_frame.png`) reads right: the toe cap and pads rotate as one unit, the axle sits visibly at the rear rail ends, and no shell tears.

### Toe cap gap

| Toe cap to | Gap |
| --- | --- |
| FA-105 | 26.0 mm |
| Front FA-107 pair | 26.0 mm |
| FA-104 outer face | 26.0 mm |
| FA-104 top deck | 43.9 mm |
| Bolt heads | ≥ 33.9 mm |

**The 25 mm is met.** The only zero-gap points are the locator sockets and mount posts, which are designed contacts. One shell note outside 07b: FA-301 sits 1.7 mm from the toe cap.

### Forefoot actuator seats

- **Base eye (0, 790, 520):** the nearest FA-102 surface is 116 mm away. The eye is carried only by the LG-01 stand-in FA-220-E, whose foot is buried up to 17 mm in FA-102 (Y 1027–1180, Z 421–440).
  - dimensions.md calls this a "front-frame clevis", so FA-102 should give it a real seat or receiving ears. This is the same gap that 07a's pitch eye had.
- **Rod eye (0, 1400, 570):** carried by the FA-220-F stand-in, which sits in clean face contact on FA-106 at Z 480. Acceptable for now.

### Finish and asset

- **Fasteners:** 82 fastener objects in 07b are all K.Frame: H-36140 ×20, W-36 ×20, H-12030 ×20, W-12 ×20, H-24060 ×2, W-24 ×2. The shells use K.Steel. This repeats the 07a fix.
- **Edge wear:** heavy chipping on the axle and lugs, the same issue as 07a.
- **Triangles:** about 38.8k for the forefoot frame and 6.1k for the rear fittings. FA-102 is now 11.3k. These are fine.

## 06b roll and forefoot actuators

### Stroke

| Actuator | Required | Swept |
| --- | --- | --- |
| Roll | 496.48–615.20 (limits 480–640) | 496.5 / 557.6 / 615.2 mm ✓ |
| Forefoot | 494.55–612.05 (limits 470–640) | 612.0 / 573.7 / 534.2 / 494.5 mm ✓ |

### Installed fit

- **Roll:** checked at 9 poses (pitch −20/0/+20 × roll −10/0/+10). The base group was posed with the ring and the rod with the adapter. Against the frame, all shells, the FA-200 ring and the FA-201 adapter and calf, nothing comes within 30 mm at any pose ✓.
- **Forefoot:** checked at 0/10/20/30° with the base fixed and the rod following H + (0, 60, 220). Against the rear frame and fittings, all shells and the moving forefoot frame (including FA-106), nothing comes within 20 mm ✓.

### The 12 removal FAILs

I used signed-distance depth over each hardware item's vertices and face centres against every part in its own actuator. Each actuator has about 45 touching hardware pairs. Of those, about 31 are pure contact, with no surface crossing. The rest:
- **16 pairs, 8 per actuator (mirrored), go deeper than 1 mm.** In every case a washer rim clips the next wall over:

  | Seat | Washers | Depth |
  | --- | --- | --- |
  | FA-515 | 2 | 3.8–5.2 mm |
  | FA-528 | 2 | 2.4 mm |
  | FA-511 | 4 | 1.3–2.4 mm |
  | FA-521 (forefoot) | 1 | 1.6 mm |

  Only 1–9 of 240 samples sit inside, so it is the W-12 OD (24) overhanging a land that is too small, not a buried fastener.
- **Verdict: real interferences, small and local, not contact tolerance.** The parts should move, not the hardware: give each seat a flat Ø ≥ 26 spot-face, or shift the bolt about 3 mm off the wall. No bolt shank crosses a part.
- **Pitch has the same pattern** at a smaller scale: 0.3–1.0 mm.

### Finish (unchanged from 06a)

- Rods FA-518 are K.Chrome.
- Eye bearings FA-526 show K.Chrome and K.Bronze liners.
- FA-530 carries K.Bronze and K.Ochre on the sensor and label, and FA-510 carries K.Ochre. The orange ticks read clearly in `r_fwd_iso_a.png`.
- These break the dark-ankle rules: satin rod, no bronze, ochre only on the toe and heel bands.

### IDs and asset

- **IDs:** all BR/BF build-step parts are present in `triangles.csv`, with none short. That covers the FA-510…530 A/B/C suffixes, FA-524/525 A–F, FA-526/527 ×2/×4, FA-528 ×6, FA-530 ×3 and the H-/W-12 hardware.
- **Triangles:** about 94k per actuator, the same as pitch even though these are smaller. That is about 287k for the three, which is acceptable now but the first place to cut when the FPS pass comes.

## Fix lines

### 07b

1. Give FA-102 real forefoot base-eye receiving ears or a boss at (0, 790, 520). The FA-220-E stand-in is buried 17 mm in FA-102 at Y 1027–1180, Z 421–440.
2. Re-material all 82 07b fasteners to K.Steel. This is the 07a carry-over.
3. Move the front FA-107-C pair to centre ≤ Y 2325 so the pads end at or before the rail end. They currently reach Y 2421, past 2415.
4. Raise the rail nose top to the approved Z 400 over Y 2370–2415 (currently 319 outer and 237 mid-band), or record the lower nose as intended.
5. Halve edge-wear chip density on the axle, lugs and rail tops to match the shells.
6. Shells, not 07b: open FA-301 to at least 5 mm from the toe cap (currently 1.7 mm).

### 06b

1. Give the washer seats on FA-515, FA-528, FA-511 and FA-521 flat spot-faces Ø ≥ 26, or shift the bolts about 3 mm. This clears the 16 rim overlaps of 1.3–5.2 mm behind the 12 FAILs. Apply the same to the pitch actuator (0.3–1.0 mm).
2. Change FA-518 rods from K.Chrome to a satin steel (roughness ≥ 0.3) on all three actuators.
3. Remove K.Bronze from the FA-526 liners and FA-530, using K.Steel or K.Frame.
4. Remove K.Ochre from FA-510 and FA-530 sensors and labels, using K.Grey or K.Ivory.
5. Apply the 06a barrel see-through-gap fix to roll and forefoot too. They share the barrel build; I did not re-measure the gaps in this pass.
6. Later, at the FPS pass, not now: cut roll and forefoot to about 60k each. Their 94k equals the larger pitch unit.
