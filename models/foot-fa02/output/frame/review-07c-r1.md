# FA-02 07c review r1: junction box, harnesses and clips

**Reviewer:** fresh Opus reviewer, 2026-12-22.

**Scope:** commit 4be7a43, judged as a hands-on build and for how credible it looks to Gundam kit builders.

**Sources:**
- All renders and measurements come only from the snapshots `foot.blend` and `actuators.blend` in this folder.
- The actuators are the committed fix-pass state; `actuators.blend` is unchanged since 88997fb.
- I read only the 07c section of NOTES.
- References: `actuators.md` (controller and harnesses), the `dimensions.md` FA-02 notes, `build-design.md` (S7, groups) and `build-steps.csv` (BJ01–BJ03, E01–E05, A02).
- Scripts are in `rc/`, renders in `rv_*.png`.

**Regression check:** 07c only adds parts.
- 72 instances were added and the 24 LG-01 electrical stand-ins removed.
- FA-102 and FA-103 gained their tapped clip seats.
- Every fix-pass object is unchanged.

## Verdict: fixes first

| Part breakup (player) | Engineering / credibility | Kit finish | Match to spec | Installed fit / service | Game asset |
| :-: | :-: | :-: | :-: | :-: | :-: |
| **4** | **4** | **3** | **4** | **3** | **3** |

The box and harnesses read as real equipment: a finned controller box with four keyed bulkhead sockets, jacketed leads, and steel-band clips on tapped seats. They fit, they come apart in a sensible order, and they stay hidden once the armour is on (`rv_arm.png`).

Three things hold it back:
- **Blocking:** the pitch branch does not reach the re-posed pitch actuator, and simply moving its end there would put the plug into the upper plate.
- The three harnesses share one part number.
- The finish has the accents that were removed from the actuators.

## 1. Removal FAIL 0/24: by design, not a service problem

**Why the test fails.** It pulls each of the 24 junction-box parts with the upper plate on and every screw still in, so a 0/24 result only shows the enclosure is closed.

**The real service sequence.** I re-ran it in reverse build order, with the armour off (guards, then the upper plate, which A02 already requires) and the actuators, ring, adapter and frame all in place:

| Step | Result |
| --- | --- |
| 4 lid screws +Z | clear 150 mm |
| Tool corridor above every lid and mount screw head | clear to 1 m |
| Lid washers, lid, gasket +Z | clear 150 / 400 / 400 mm |
| 4 board screws, then the board +Z, in place | clear 300 / 400 mm |
| 4 sockets −Y (plugs out) | clear 150 mm; +Y blocked by the housing, as a bulkhead flange should be |
| Plug withdrawal room in front of each box socket | 314–328 mm |
| 4 box mounting screws +Z | clear 150 mm, heads at Z 563 |
| Box as a unit +Z, plugs out | clear 800 mm (with the leads left plugged in it is held at 5 mm, as expected) |

**Result:** every part comes out on its own and in place. You can open the box, swap the board or a socket, or lift the whole box, without disturbing any frame or actuator part.

Opening it means removing both guards and the plate. That is acceptable for a sealed controller that sits under the deck. The checker's "individual installed pulls" test should be replaced by this sequenced pull (fix 6).

## 2. Pitch connector mismatch: the connector moves first, then the harness end follows

**Where the harness ends.** The pitch branch FA-606 (source FA-606-A) ends on the **old** socket face at (−446, 671.8, 613.4). That is where the LG-01 proxy FA-530.001 still sits, overlapping the plug by 2 mm.

**Where the socket is now.** The fix pass moved the pitch base eye to (−540, 850, 540). That rotated the base body 6.21° about X and moved the actuator socket face to **(−446, 708.1, 658.7)**:
- ΔY = +36.3 mm, ΔZ = +45.3 mm, 58 mm in all;
- plus the 6.2° tilt.

**How the socket moves over the stroke.** It rides on the base body, which turns −4.8° / +7.7° about the base pin over pitch ±20°. So the face travels Z 639 → 670.

**What happens if only the harness end moves.** I modelled a straight plug Ø32 × 56 mm on the new face. It runs inboard (+X) under the plate edge, where the plate underside sits at Z 679 at X −430 and Z 674 at X −400.

| Pitch | −20° | −10° | 0° | +10° | +20° |
| --- | :-: | :-: | :-: | :-: | :-: |
| Plug top Z | 686 | 682 | 675 | 666 | 655 |
| Gap to plate | **0 (in)** | 1 | **0 (in)** | 7 | 17 |

The plug touches or enters the plate from −20° to neutral. Making it a right-angle plug doesn't help, because the plug body stays under the plate edge.

**What should move:**
- **The actuator datum stays.** It is approved and the fix pass re-checked the spans.
- **FA-530 on the pitch barrel moves:** re-clock it about 25° downward about the barrel axis, toward the inner-lower side. The face then sits at about (−455, 683, 628) at neutral and Z 605–642 over the stroke.

  | Pitch | −20° | −10° | 0° | +10° | +20° |
  | --- | :-: | :-: | :-: | :-: | :-: |
  | Plug to plate | 26 | 31 | 39 | 49 | 61 |
  | Plug to cradle | 72 | 68 | 64 | 59 | 54 |
  | Plug to own actuator parts | 14 | 14 | 14 | 14 | 14 |

  - β = −15° leaves only 13 mm to the plate.
  - Beyond −30°, the plug runs into the outrigger.
  - Widening the plate relief inboard would also work, but it opens the deck. The re-clock stays hidden.
- **Then the harness end follows:** re-end FA-606-A on the new face with the specified small eye-pivot loop (R ≥ 100), and sweep it over ±20° against the plate and outrigger.

## 3. Checks

**Fit:**
- **Static fit (my BVH pass, 69 touching pairs):**
  - Every pair is contact (winding-number depth 0.0 mm): clips on seats, screws on washers, the box on the FA-102 ears and the sump step, and the roll and forefoot plugs on their 06b sockets.
  - **One exception:** the parked FA-605 shin plug sits **6.1 mm inside the LG-01 shin beam** stand-in at (273, 108, 1408).
- **Shell gaps:** the closest is 45.8 mm (lid to plate), with 47.3 mm for the pitch branch. Nothing shows with the armour on.
- **Jaw zones:** clear. Every clip is at |X| ≤ 345.
- **Box position:**
  - The box matches spec (X 150–450, Y 650–950, Z 460–620), with 60 mm under the plate.
  - It clears the forefoot actuator lane by 95 mm.
  - The forefoot branch clip sits on the FA-102 seat at (116, 787, 529).

**Clips against the spec routes:**

| Harness | Clips | Seats | Spec |
| --- | --- | --- | --- |
| Main | 5 | 3 cradle, 1 ring shoe, 1 adapter shoe | ✓ |
| Pitch | 3 | cradle | ✓ |
| Forefoot | 1 | FA-102 | ✓ |
| Roll | 3 | **all on the cradle** | the spec routes one via the ring rear |

- **Roll branch:** its last clip is at (323, −238, 684). From there the cable hangs as an 842 mm loop to the socket on the ring-mounted actuator (`rv_roll_br.png`). That is plausible, but nothing anchors it on the ring side.
- **Swept checks:** only the main harness was swept (roll pinch ±10°: 46.6 / 45.2 mm, reported). The pitch and roll branch loops were not swept for pitch.
- **Not re-derived here:** the reported bend radius (≥ 105) and free lengths (all ≥ 300 across each joint). I accept them as reported.

**Bench:** BJ01–BJ03 work. The housing sits on its stand, the sockets go in from outside, the board drops in, and the lid closes. The reverse pull above confirms the insertion paths.

**IDs:**
- `part_id` is "FA-605" and "FA-606" on all four harnesses.
- The spec and build steps E02–E05 call them **FA-605-L, FA-606-A, FA-606-B and FA-606-C**, which currently survive only in `source_id`.
- The three branches differ in length and route, so under the part identity rule they need distinct IDs, as the actuators already have (FA-510-A, FA-510-B, FA-510-C).

**Finish:**
- **Fasteners:** the 12 H-12040 box, lid and board screws are K.Frame. Every other frame fastener is now K.Steel.
- **Accents:**
  - FA-604 sockets are 48% K.Bronze, visible outside the box.
  - Plug bands are K.Ochre, 1–8% of each harness.
  - The lid label is K.Ochre.
  - The board is 7% K.Bronze.
  - The roll plug carries a K.Red band.

  This repeats what the 06a/06b fixes removed from the actuator connectors (dark ankle; ochre only on the toe and heel bands).
- **Wear:** chipping on the box, lid and clips reads heavier than on the de-chipped frame (`rv_box.png`, `rv_pitch_end_side.png`).

**Triangles:** the wiring is about 86k triangles: 12 clips at 2k each, 4 sockets at 3.1k each, and the harnesses at 27k. Defer this to the FPS pass, as agreed.

## Fix lines

1. **Pitch connector (blocking).** Re-clock the pitch FA-530 about 25° downward about the barrel axis: face about (−455, 683, 628), plug ≥ 26 mm from the plate and ≥ 54 mm from the cradle over ±20°. Then re-end FA-606-A there with an R ≥ 100 eye-pivot loop and sweep it. The actuator datum stays; the current face (−446, 708, 659) puts the plug into the plate at −20° to 0°.
2. **IDs.** Set `part_id` to FA-605-L, FA-606-A, FA-606-B and FA-606-C. They are currently FA-605 and FA-606 ×3, with the suffix only in `source_id`.
3. **Roll branch.** Move one of its three clips (FA-607__006, now at (323, −238, 684) on the cradle) to a bonded shoe on the ring rear, as the spec route says. Then add the pitch and roll branch loops to a ±20° pitch sweep.
4. **Finish.**
   - Make the 12 H-12040 box, lid and board screws K.Steel.
   - Take K.Bronze and K.Ochre off the sockets, plug bands, lid label and board; use K.Steel or K.Grey. At most keep one red band on the main input as the only colour cue.
   - Halve the chip density on the box, lid and clips.
5. **Shin plug.** Park the FA-605 shin plug at least 10 mm clear of the LG-01 shin beam (now 6.1 mm inside at (273, 108, 1408)) until 08a.
6. **Checker.** Replace "individual installed pulls, armour and hardware retained" with the sequenced service pull: armour off, reverse build order. It passes 24/24 plus the box as a unit.
