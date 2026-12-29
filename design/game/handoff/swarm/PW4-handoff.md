# PW4 handoff

Completed on swarm/PW1 after batch 48. No push. Accepted robot meshes unchanged.

## Done

- 7b3c0a9b9 and d165ee5c5 give registered pictures precedence for SVG, PNG and default paths. Invented yoke kinds cover all three. Shared kinds including the M36 washer keep the registered picture across generators. Redrew booster_engines.png and affected cards.
- Picture checks compare mesh, pose, finish, view and drawing version against assets/part-images/fingerprints.json. Use render_part_images.py --check --pixels for decoded pixels. Increment DRAW_VERSION for renderer changes.
- c7cad7c84 uses the hall mesh for both pulsing destinations and aimed previews. The slot still supplies pose and target.
- 2b96a7b86 and ac0f4beee seat the 12 PV-103 stacks at 1.181 m in the actual counterbores. The old 1.15 m seats buried even the tops of the heads. The bearing face remains at 1.21 m.
- Other seat corrections include both brace feet and recessed crowns, four lifting eyes, housing target heights, four relieved bearing pads and four keel washers over empty space. Keel bolts now sit on the two top rails.
- Keel goal changed from “Bolt the keel up through the open pedestal.” to “Bolt the keel beside the pedestal.” Front calf stays now has Outer and Inner figures. Other changes turn views or separate recessed stacks in drawings.
- PV-100 collision follows the milled socket pockets. PV-104 loses its invisible long bar. Aim for the service cassette's upper connector. No leg seat move was needed after accounting for the ankle snap offset and engine frame.
- 36fea1b54 fits load bodies to the bearing, fork ears and cradle rails and webs. Four shoes leave the bearing on fitting. Raised magnet centres by 45, 140 and 25 mm respectively.

## Pictures

- `$SWARM_SCRATCH/PW4/compare.jpg` puts the reviewer's depth comparison beside revised views. Twelve baseplate heads show, smaller than in the old block drawing. The kneecap now shows four distinct bolts.
- `$SWARM_SCRATCH/PW4/hardware.png` shows twelve revised figures. Orange heads and yellow washers are diagnostic colours. Front calf washers remain tiny at 3–9 pixels each before scaling. The near-face views show less depth.
- `$SWARM_SCRATCH/PW4/cards.png` shows printed card crops including BP-172 and BP-173, plus the three rack loads' catalogue images. Dark cradle details and the narrow calf stay are harder to read at this size.

## Evidence and limits

- Headless import completed. Review against main passed data rules and nine generator checks. Ran selected cases and geometry separately, serially, with verification output redirected to scratch.
- All 11 geometry reports passed. All 51 selected routine cases plus 39 additional cases and three fixture jobs passed with --jobs 1. The routine 60-second warning remains. No limit changed.
- manual_diagram_models_test passed on 588 pages, 859 registered highlights and 118 context pieces. It samples 400 washer seats and checks nearest highlighted triangles at pixel centres for 790 hardware appearances including unregistered parts. All 44 reported losses recovered.
- The contact test samples a matching face. It cannot prove a whole washer rim, shank clearance, tool access or later moving clearances. The earlier yaw conflict remains outside this packet.
- W from 1.6 m on the review diagonals reproduced 415 mm early at the bearing and 130 mm inside the yoke. Final sampled capsule gaps were 1.4 and 6.8 mm, and 1 mm on the cradle approach. The waist ride passed 54 checks including the three sweeps, rack rays and six magnet centres.
- Python -S passed the full picture check and hip and leg prototype checks without PIL. Five representative --pixels checks and author_lettering.py --check passed. No GitHub, browser, live renderer or human playtest result.
- Depth pictures exclude faint context. They establish visibility at manual resolution only. Imported foot models keep their source meshes. No separate right-leg diagnostic or stage_sequence_test run.

## Next steps

1. Coordinator pushes and runs the full batch including stage_sequence_test and the plain Python runner.
2. Inspect the manual, hotbar, printed cards and glows in the rendered build, especially small calf washers and plate recesses.
3. Keep the earlier mechanical clearance questions with the waist design work.

## Questions

No new blocking decisions. Front calf washer readability at the player's usual HUD scale remains open.
