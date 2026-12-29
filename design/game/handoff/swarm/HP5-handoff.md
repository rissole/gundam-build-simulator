# HP5 · Eye and range finder

## Done on swarm/head-range

- a67b0d5eb takes the eight routine parts and times from 7aaa1f7e4. Filled gaps from GitHub reports and logs, including both cancelled parts. All 447 routine cases have times and land once each across eight parts. Largest recorded time 168.9 s. Limits unchanged.
- 83c5bac04 traces a small reachable grip's outer edge at 1.5 px in screen space. The housing could hide the depth-tested contour even when the hand could take the grip. No face fill. Ordinary controls and stand code unchanged.
- 39fe802f6 distinguishes requested controls from drawn ones. The walk checks the work arrow and dark grip and tries floor positions nearest the approach first. For a turn it requires the visible arc, applies the offered turn and reads the moved control again. Both glow and arrow must reach the grip. The walk restores the stand pose.
- All 16 cases passed headless with unchanged inputs. See $SWARM_SCRATCH/HP5/finalrun. Eye 1–3, range 1–5, leg engine 1–3, chest ribs, foot, core, arm_mast_cue_test and manual_control_guidance_test. The last covers obstruction, range, small edge and contour reuse.
- One job at a time with stage saves from the 02b1c92b1 review and local setup. The batch crossed the 60 s warning. Slowest case 123.9 s. No case hit 180 s.

## Pictures and findings

- $SWARM_SCRATCH/HP4look/sheet.jpg is the accepted game reference.
- $SWARM_SCRATCH/HP5/sheet.png shows 900p crops of projected game geometry. Across the top the pin is dark at distance and behind the work, then the turn arc shows, then the pin lights. Below are focus, aiming screw, prism ring and catch knob from far away, the close test angle and the floor. At right are the reference and the earlier pin and wheel edges.
- All 19 drags were dark at distance. At the close angle only the eye pin and focus wheel were hidden. A turn exposed the pin and a step revealed the wheel. All reached a glow with the arrow on the grip. See $SWARM_SCRATCH/HP5/finalcap.log.
- The wheel edge is complete now. The screw is still tiny. The software views have flatter lighting and less bench and hangar detail than the game. They use exported arrow and edge points, approximate materials and omit the HUD.

## What remains unproven

- GPU contrast, continuous walking and player understanding. The walk poses the camera and work. It does not perform mouse drags.
- The full GitHub run and 20-minute cutoff on this branch. No push or merge. The earlier long build result belongs to 02b1c92b1.

## Next steps

1. At integration, reconcile the small manual_control_guidance.gd change with SE4 and rerun the bench walks if the stand offer changes.
2. Check all eight routine parts in the next authorised GitHub run and refresh times from the completed logs.
3. At the next game look compare the pin, wheel and screw edges at 900p with the reference.

## Questions

None blocking. Mast coverage includes the standalone arm mast and folding finder mast.
