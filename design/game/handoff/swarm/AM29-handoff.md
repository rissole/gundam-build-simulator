# AM29 — Left hand and wrist load

Local on swarm/hand-models after AM28. No checkpoint or push. Temporary work stayed in ignored models/arms/work because $SWARM_SCRATCH is outside this tree.

## Done

- 5a67c173 [Three studies](../../../arms/parts/hand-form.jpg) on real hinge axes. A shows the ivory, B gives fuller cheeks, C folds too high and exceeds travel. The blocks overlap.
- ca289c1c AR-568 snaps onto each fork, 12 on four fingers. AR-565 spans 273 mm. Finger page 11 gains three covers. Each finger has 110 pieces, 32 numbers, 12 pages.
- 2a44a067 and 70a36322 AR-600 covers the fold pin. AR-599 and AR-602 each take two H-10040 through the back. The separate thumb shield caught the lifting shoes so AR-602 carries its own outer shield. Page 9 stays at 18 pieces, thumb 98 pieces, 33 numbers, ten pages. Stock and briefs 13 and 19 updated.
- e0b01f97 [Jaw clearance and loads for AM26](../../../arms/parts/wram.md#straight-hand-load-for-am26). Straight stays red. Kept the wrist, posts, accepted plates and limits.
- 4a268de9 [Finger apart](../../../arms/parts/finger-apart.jpg), [together](../../../arms/parts/finger-together.jpg) and crossover search. [Thumb apart](../../../arms/parts/thumb-apart.jpg) and [together](../../../arms/parts/thumb-together.jpg) in 70a36322.

## Pictures

- [Five pairs](../../../../models/arms/output/hand-poses.jpg) beside the [approved sheet](../../../arms/images/arm-mix.jpg). LEFT ARM crops HERO as the sheet does. Rebuild with hand_compare.py.
- [Hand armour](../../../../models/arms/output/arms_hand_armour.jpg) and [finger armour](../../../../models/arms/output/arms_finger_armour.jpg). Two ivory faces and covered pins. HAND still has a narrower, straighter thumb, angular hood and too much space between the plates. Tips look square. Hardware shows between the backs.
- HERO and LEFT ARM show the thumb tucked beside the index, short of the painted crossover. SIDE has a straight edge. BACK still shows daylight through the curl.

## Evidence and limits

- run.py and accept.py passed for arms_hand_armour 285/400 KB and arms_finger_armour 179/300 KB. 214 finished pieces, 44 numbers, 256,314 triangles. Hardware and remaining parts use drawing solids. Bent views omit flexible leads.
- All 11 hand_sweeps.py groups passed on installed meshes. Staged and simultaneous closure reached −0.6893 m within −0.7015. Glove timing, A11 lift release, parked posts and clamp paths passed. Six back drivers per finger sample, ten thumb drivers and 70 palm seats and paths checked. Ø160 bar touched rubber on all three segments of both finger lengths. Thumb end squeeze 1.54 mm.
- Use finger.FIST (66,88,84) and thumb.FIST (49,2.5,76). A 67,90,84 curl hit the heel and 4° fold caught the index during simultaneous closure. hand_cross.py sampled 2,890 poses every 5°. Of 102 taking the end pad centre into the second finger lane, 47 exceeded 700 mm and 55 met fingers or palm. Other axes, lengths and intermediate angles remain open.
- hand_bench.py exits 1. A11 1a834008 frame passed at an estimated 1,082.5 kg, 9.2 times tipping and 8.42 kN busiest foot. Rail 52/120 MPa, leg movement rounds to 2.0 mm at limit. Clamp peaks 306 and 891 N.
- Fist 24.28 kN, 91.7 MPa and 21.8 kN per front screw. Straight 32.54 kN, 122.9/100 MPa and 29.2/26.63 kN. Even a zero-play round lip permits only 29.52 kN at 66.699° and 0.5 mm clearance. More screws cannot cure lip pressure.

## Next in order

1. AM26 to review AR-476 and the ram lever before any loaded trial. Check boot and cuff through wrist travel.
2. Investigate a different fold axis or link layout for crossover. Preserve flange, lifting shoes and bar. Repeat sweeps, loads and pictures.
3. Transfer the stops to the glove controller. Recheck moving cart, spring retention, leads, mirrored hand and game input. Only sampled geometry and static estimates have been checked.
4. Regenerate whole.csv, whole-stock.csv and groups.csv with the new stock.

## Questions

Can the stud or lever change while retaining full swing? Is a different thumb linkage warranted for crossover? Kept the existing axes and clear sampled poses.
