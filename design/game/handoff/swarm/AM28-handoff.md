# AM28 — Left hand closure

Local on swarm/hand-models after AM27. Packet 920a6121. No checkpoint.
Used ignored models/arms/work for temporary files because $SWARM_SCRATCH is outside the worktree.

## Done

- 94ff174a Two form studies with real hinges. Kept the second. Rebuild with `python3 -B design/arms/parts/hand_form.py`.
- a71e25b7 d53a6619 Palm 16 after First grip adds AR-643 heel cover, AR-644 thumb post cover and AR-645 palm fold. Ten H-10030 with holes and lands in both posts and inner rail. Palm now has 19 pages, 112 pieces, 34 numbers. Brief 19 covers the changes.
- c6f14067 AR-638 wraps the wiring on three sides, 146 mm deep with 23 mm bevels tapering to the original seats. AR-639 keeps its legs, orange face and six screws. Short end returns below the plate.
- dc97b37f 58516e90 440fc23f Hollow AR-600 over the yoke and fold drive, ivory on AR-599's outer wing, all five AR-565 shoulders 59 mm deep. The 64 mm trial exceeded the thumb stop. Closed the gap between rails and narrowed the jaw slots to 16 mm along the plate depth.
- 4a103ff9 32469e79 Comparison, sweeps, loads and final exports. All five changed runs passed run.py and accept.py. In KB, palm_cases 54/200, palm_plate 422/900, palm_frame 618/930, hand_armour 234/400 and finger_armour 119/300. Post and frame rebuilds reordered identical triangles.

## Pictures

- [Approved](../../../arms/images/arm-mix.jpg), [form](../../../arms/parts/hand-form.jpg), [finished pairs](../../../../models/arms/output/hand-poses.jpg). Rebuild with `python3 -B models/arms/src/hand_compare.py`. Four unchanged cameras, open HAND and closed HERO, SIDE and BACK.
- BACK and HERO no longer see through the post windows. The plate reads deep. Its bevel is narrower than painted. The orange ends show a step. The fist is squarer, the thumb farther out in SIDE. In BACK there is still air inside the curl. The thumb does not cross the fingers as far as painted at the glove stops.
- [Palm skins](../../../../models/arms/output/arms_palm_cases.jpg), [plate, guard and thumb](../../../../models/arms/output/arms_hand_armour.jpg), [tips](../../../../models/arms/output/arms_finger_armour.jpg). Pins and dark knuckle cheeks still show. The tip is blunter but the exposed joint and shoe look more mechanical than painted.

## Evidence and limits

- `blender -b --factory-startup --python-exit-code 1 --python models/arms/src/hand_sweeps.py --` passed all ten groups. 202 finished pieces, 42 numbers, 244,356 triangles. Both closures reached −0.7008 m within −0.7015. Thumb stop passed separately. Both finger lengths touched the radius 80 mm bar with three pads. Thumb squeeze 1.54 mm. All 70 palm seats and driver paths passed.
- RM1 staggered glove travel, independent swing samples, straight boot, A11 parked posts, thumb lift release and guard and plate jaw paths passed. Requires local swarm/A11 (tested at 1a834008). Sampled geometry only. Hardware and unfinished pieces use drawing solids. Bent pictures omit flexible leads. No cuff.
- `python3 -B models/arms/src/hand_bench.py` returns 1 for the straight wrist. Net addition about 32.2 kg from changed exports and ten screws. Estimated hand 1,051 kg from GLB volumes, kit densities, remaining drawing weights and sampled centres. A11 frame passed at 9.3 times tipping, busiest foot 8.29 kN, rail 51/120 MPa. Plate and guard peak pad loads 306 and 891 N under the 2,000 N limit.
- **Wrist red.** wram.check_grip assumes 1,230 kg at 0.76 m. Straight at 1.096 m needs 31.39 kN, 118.6/100 MPa lip pressure and 28.2/26.63 kN per front screw. Closed at 0.825 m passes at 89.3 MPa and 21.2 kN. Removing 33 kg at 2.2 m saves only 73 of the required 181 kg·m. No limits changed.

## Next in order

1. Wrist owner to verify centres and jaw capacity with the actual straight load before a loaded trial. Include boot and cuff through wrist travel.
2. Cart owner to integrate page 16 and new stock into A11. Verify all holder transitions, pickup and withdrawal. Full cart travel, mirrored hand and game controls remain unproven.
3. Ledger owner to regenerate whole.csv, whole-stock.csv and groups.csv from the new palm, thumb and finger lists. Refresh the older exploded illustrations for the manual.
4. Review the four pairs before changing thumb pose or knuckle coverage. Retest glove and bar if any joint changes.

## Questions

Can the wrist support the straight pose with revised jaw hardware? Is more thumb overlap worth revisiting the glove stops? Kept current stops, pivots and accepted finger hardware.
