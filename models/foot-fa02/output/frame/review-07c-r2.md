# FA-02 07c review r2: junction box and wiring after the Opus fix pass

**Commit:** e2f39f1. **Reviewer:** same reviewer as r1, 2026-12-22.

**Snapshot.** The snapshot folder named in the request didn't exist, so I made it myself with `git show e2f39f1:` of `foot-fa02.blend` and `actuators.blend`, in `scratchpad/reviews/foot-07c-r2/`. Every render and measurement comes from that copy.

**What I read and ran:**
- The 07c section of NOTES, including its "07c fix" subsection.
- I read `src/wiring_check.py` and ran it on the snapshot through a copy whose only change is the `HERE` path.
- My own scripts are in `rc/`, my renders in `r2_*.png`. The fixer's before/after renders are in `scratchpad/reviews/foot-07c-fix/`.

## Verdict: accepted at 4, with two small required fixes

| Part breakup (player) | Engineering / credibility | Kit finish | Match to spec | Installed fit / service | Game asset |
| :-: | :-: | :-: | :-: | :-: | :-: |
| 4 | 4 | **4** (was 3) | 4 | **4** (was 3) | **4** (was 3) |

All six r1 fixes are in, and I re-measured them; I did not take the fixer's numbers on trust. Neither required fix touches geometry:
- the motion groups on the clips that ride the ring and adapter;
- the actuators.md text for the pitch branch.

## r1 fixes, re-checked

1. **Pitch connector: done.**
   - FA-530 has been re-clocked by −25°. Its face is at (−454.8, 682.6, 628.2), which matches the r1 target of (−455, 683, 628).
   - FA-528__001, its screw and washer, and their barrel lands moved with it. Signed-depth checks against the barrel and their neighbours show contact only.
   - The FA-606-A right-angle plug mates FA-530 at contact.
   - Their checker over pitch −20…+20° in 5° steps:

     | Branch to | Minimum |
     | --- | --- |
     | Plate | 28.0 mm |
     | Frame | 37.0 mm |
     | Own actuator parts | 17.0 mm |
     | Socket to plate | 23.5 mm |

2. **IDs: done.** `part_id` is now FA-605-L, FA-606-A, FA-606-B and FA-606-C.
3. **Finish: done.**
   - All 12 H-12040 screws are K.Steel.
   - There is no K.Bronze or K.Ochre left on the box, board, sockets or plugs.
   - One K.Red band remains, on the main-input plug.
   - Wear on the box, lid, clips and frame is now sparse.
4. **Shin plug: done.** It now sits 43.1 mm off LG-100.
5. **Roll ring-rear clip: done.** FA-607__006 is on a bonded shoe on the ring rear at (190, −360, 1020). The roll loop runs ≥ 37 mm from the ring and ≥ 50 mm from the roll actuator at every pose over pitch ±20° × roll ±10°.
6. **Checker: done.** The sequenced service pull clears 32/32 parts, plus the box lifting as one unit. It replaces the old "independent installed pulls" check.

The checker printed PASS.

## The four questions

### Pitch loop: credible; change actuators.md to match

**Route.** The centreline runs from clip 3 at (−144, 491, 594):
- forward to Y 600;
- down at Y 672 to Z 380;
- inboard to outboard under the outrigger beam, X −254…−319 at Z 380, 62 mm below the beam's underside at Z 450;
- up at X −419 to the right-angle plug.

**Clearance.** The loop stays 42 mm from the outer rail's inner face and more than 120 mm above the sole carrier. With the armour on it is hidden.

**Why it's credible.** To a builder it reads as an ordinary service loop dropped under a member to a right-angle plug (`r2_pitch_above.png`, `r2_pitch_front.png`).
- The plug only moves about 25 mm over the stroke. A 740 mm free run from clip 3 is generous, and about 640 mm of it is the loop itself.
- The fixer's reason for going under the beam holds. The plug faces the beam, so a run over the top would have to move 26 mm inside a 97 mm gap.

**Why the spec's loop can't be built.** The spec's "small eye-pivot flex loop" no longer fits this datum. The socket sits 185 mm from the base pin, under the plate edge.

**Required doc fix.** Change the pitch row in `actuators.md` (Routes table) to: "front frame → cradle → R ≥ 100 U service loop under the outer outrigger beam → right-angle plug; FA-530 clocked 25° down".

### Roll branch: acceptable; one optional rebalance

**Length.** 2121.5 mm against 2200 mm of stock leaves 78.5 mm spare. The 2200 is a trim-to-fit allowance, so this is fine.

**Clip spacing.** The spans are now 230 / 617 / 646 / 628 mm:
- box to clip 4;
- clip 4 to clip 5, which is static;
- clip 5 to clip 6, the pitch loop;
- clip 6 to the socket.

**The 617 mm static span:**
- It runs at Z 695 over the front tie, across the open cavity where the ring sits, and onto the rear tie.
- It stays 81–88 mm from the ring over pitch ±20°, so sag is not a rub risk.
- It is long for a 16 mm jacketed lead, though, and the seat it would naturally use is on the front tie directly under it at Y ≈ 198. The fix pass filled that seat when it moved clip 5.

**Optional rebalance.** Move clip 4 onto the front-tie seat. The spans become about 411 / 436 mm with the same three clips, which matches spec. Not required.

### Actuator face materials: restored correctly

I took per-face material areas and compared them with the commit just before 65daacf. The fix pass's material renames apply: K.Chrome and K.Bronze → K.Steel, K.Ochre → K.Grey.

| Mesh | Restored (e2f39f1) | Before 65daacf | Read |
| --- | --- | --- | --- |
| FA-510 ×3 barrels | K.Frame 95–96 %, K.Gap 1.9–2.6 %, K.Steel 1.6–2.1 %, K.Grey 0.3 % | same, plus a 12-face ochre tick now gone | dark body, steel clamp bands, dark gap rings, grey windows |
| FA-518 ×3 rods | K.Steel 95–97 %, K.Gap 3–5 % | Chrome / Gap, same split | satin rod with gap grooves |
| FA-526 ×6 eye bearings | K.Steel 47–49 %, K.Frame 26–27 %, K.Rubber 26 % | Bronze 25 + Chrome 22–23 = 47–48 %, Frame and Rubber same | steel ball and race, dark housing, rubber seal |
| FA-528 ×6 sensors | Frame / Rubber / Gap / Steel / Grey 0.5–0.8 % | same, Ochre → Grey | matches |
| FA-530 ×3 connectors | K.Frame 66–67 %, K.Steel 16–20 %, K.Grey 8–9 %, K.Gap 7–8 % | Bronze → Steel, Ochre → Grey, same areas | matches |

The renders confirm it (`r2_mat_pitch_base.png`, `r2_mat_pitch_rod.png`, `r2_mat_roll.png`, `r2_mat_fwd.png`): the bands and gap rings read correctly on all three actuators.

**Correction to my own fix re-check.** That re-check passed "satin rods, no visible bronze or ochre". I checked each object's material-slot list, not which material each face actually uses. In the 65daacf snapshot every one of these meshes was 100 % slot 0, so the bands and gap rings were missing, and I missed it.

**Housekeeping, optional.** `pitch_plug_fix.py` also gave the six reference objects `FA-528__00n__*_End_sensor_*` in the `context` collection duplicate "Frame.001" and "Indicator.001" slots. These objects are not exported.

### Motion group: wrong; required fix

**What's wrong.**
- FA-607__006 still has motion group "rear" although it is bolted to the ring.
- So do FA-607__010 (07c's ring clip) and FA-607__011 (on the adapter), plus each one's H-12030 screw and W-12 washer.
- The model's convention is that `motion_group` names the body a part moves with ("rear", "forefoot", "fa500r_base" and so on). Under "rear", these three clips would stay put while the ring pitches, about 125 mm at 20° for FA-607__006.

**Impact today.** None in the game: the foot clips are not mapped yet (`visual-models.json` keeps the FA-01 clips). But it is wrong data that the first animation or mapping pass will pick up.

**The fix.**
- Set `motion_group` to "ring" on FA-607__006 and FA-607__010 and their screws and washers (H-12030__3026, W-12__3038, H-12030__3030, W-12__3042).
- Set it to "adapter" on FA-607__011, H-12030__3031 and W-12__3043.
- These names come from the body list in build-design.md. Neither blend defines them yet, so the first mapping pass will need to add them.

## Open notes (not blocking)

- **Harness motion in game.** The four harnesses are rigid meshes. In game, their ring and adapter ends will separate from their clips and sockets whenever the ankle moves, until they get flex or skinning. The flex used in the check is not exported.
- **Actuator wear.** The actuators still show the heavy white chipping, which now reads heavier than the sparse box and frame wear (`r2_mat_*.png`). Do a consistency pass when the actuators are next touched.

## Fixes that must be made

1. **Motion groups.** Set "ring" on FA-607__006 and FA-607__010 and their H-12030 and W-12 hardware. Set "adapter" on FA-607__011 and its hardware.
2. **actuators.md.** Change the pitch route to the R ≥ 100 U service loop under the outer outrigger beam, ending in a right-angle plug, and record FA-530 as clocked 25° down. The model is correct; the doc is out of date.
