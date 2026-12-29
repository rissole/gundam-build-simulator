# PW1 waist handoff

The game shows all 27 items. Mechanical clearance remains open. The supplied branch started with the packet, with no prior waist checkpoint in its history.

## Done on swarm/PW1

- 741ce0d3 cradle, fd30a70f yoke and bearing, a343b078 first import.
- 2c1eac5e pinion and stops, 5c6734da bearings, caps, locks and keys, 671d7942 cartridges and pins, c6278b48 services.
- 39f04c73 and a80e2bbe registration and liners, 414b6696 insertion and seat fixes plus GLB audit, 57af2388 finished faces, f9803461 sheets.
- The single game GLB is 2,852,304 bytes. The registry generator maps all items plus three installed liners. PV-300 loses four transport shoes on fitting so its underside seats on the accepted PV-103.
- Source command from the repository root is `blender -b -t 3 --factory-startup --python-exit-code 1 -P models/hip-pv01/src/waist.py`. Append `-- sheets` for pictures or `-- audit` to report contacts, paths, seats and rays from exported files.

## Pictures

- `models/hip-pv01/output/waist/parts.jpg` shows all 27 loose items at individual scales, including the underside of the cradle and output pinion.
- `models/hip-pv01/output/waist/stack.jpg` shows neutral and exploded positions without game hardware, armour or band liners.
- `models/hip-pv01/output/waist/compare.jpg` pairs the three game primitives with the new loads at matching angles and scales.
- The races, pad bores and trunnion seats read clearly. The central shield is plainer than the frame reference. The cartridge has less hose and valve detail and the studio finish looks cleaner than PV-200. No in-game visual acceptance claimed.

## Evidence and limitations

- Final headless import and `author_visual_models.py --check` passed. Source and game GLBs are byte-identical.
- `run_regressions.py --jobs 1 --only` passed test_visual_model_rules, visual_models_test, workshop_smoke_test, crane_ride_hip_waist_test, equipment_clearance_test, hip_build_content_test, hip_build_drive_test, hip_order_freedom_test, hip_rig_clear_test and hip_rig_look_built_test plus fixture setup. The routine 60-second budget warning remains. No limits changed.
- Neutral stand rays at four pad locations per load found 0 mm height error on all 12. Cradle support is on the inner edge of each raised pad. The supports were unchanged.
- The GLB audit used the accepted frame and front and rear armour. At 5 mm pitch the residual band gaps gave 12 front and 12 back rays, 333 each side and zero from 30° above rear. The original study reported 34, 358 and zero respectively. Counts do not establish identical ray locations.
- No hits on the sampled straight approaches of the 27 items against frame and prior items. This excludes loose fasteners, moving controls, transport shoes, later armour and liners. It does not prove continuous paths or tool access.
- Eight rim samples per washer supported all 52 non-base seats. Only 4 of 24 PV-300 seats have full rims. At radius 760 mm the 16 intermediate centres fall inside PV-103 at Z 10.41, 60 mm above the game underside. Four near Y ±754 mm conflict with PV-540/541. The two yaw stops also put bolts within 24 mm of base bolts. No hardware moved.
- The drive uses 90 and 18 teeth at 675 and 135 mm pitch radii on 810 mm centres. Its wheel reaches X 661 mm, beyond the game box minimum 730 mm. The original 30 mm gap precludes mesh within both boxes. Tooth profiles are approximate. No rolling test or independent joint animation.
- The game origins, collision boxes and slot poses are unchanged. The visuals diverge at the drive, the relieved base, inboard cradle webs, fork and boss outlines. The service cassette tail narrows through the accepted riser.
- The 15 mm motion check **fails**. At ±25° yaw the forward lower eye, fork and pin meet fixed PV-540. The pin end at (720,500) mm reaches Y 757 mm against 740 mm inside. At −25° the opposite lower fork, eye and pin also meet PV-301.
- Motion samples cover neutral and all four ±25° yaw / ±10° lean combinations with ideal rod travel. Close running fits at the pins, trunnions and seated races are reported too. The audit cannot certify all contact faces, intervening angles, stroke limits or full load transfer.

## Shelf decision

- GLB sizes below are width × depth × height in mm. No shelf or stored orientation changed.
- PV-101 is 1040 × 1649 × 660. Even the shortest axis exceeds 540 by 120. Use a floor stand with room for 1649 × 1040 in plan.
- Each PV-111 is 976 × 976 × 789. Shortest exceeds 540 by 249. Use a supported 976 × 976 floor position per liner.
- PV-400 is 496 × 1022 × 724. A 90° vertical turn gives 1022 wide × 496 deep × 724 high, leaving 44 depth and 116 height on the 1600-wide lower L bay (210 to 1110 less 60). Check pickup and keel access after turning.

## Next steps and questions

1. Decide which interface can change for the base circle and the cartridge mounts. Can the bearing sit higher, and may the lower eyes move inboard? Keep the existing slots until decided.
2. Reconcile the drive envelope and tooth engagement, then check the full sweep with hardware and both lock strokes. Repeat the washer and insertion audit after those decisions.
3. Try the manifold turn and floor positions in a storage lane. Validate stand space and pickup before registering the three existing models.
