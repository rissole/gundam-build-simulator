**Merge after fixes** · fa64c1a4 · review verdict. RVA1 walked from spawn through done by desktop input, no staged poses (arm_route_input_test with temporary logging, 411 checks passed). Tab hid/restored and M matched at all 36 actions. Travel helper accelerated uninterrupted motion.
Amber object → ghost on grip, except button and carried fixtures. Prompt uses Hold E unless marked E. Green by lamp logic or observed Fit (arrow and ghost), – means no new green. Panel goals condensed. Five seconds is my visual judgement, not a player test.
Step · panel | Lit → destination | Prompt and motion | Green | Clear?
---|---|---|---|---
1 Push loaded cart to mast | bar → dock | Arm cart Push W | dock lamp | yes
2 Lock ball | handle → shut jaws | Jaw handle Close ↓ | jaw lamp | yes
3 Raise upper bone | chain → upright head | Mast chain Haul S | stopped lamp | no
4 Walk back | bar → bay | Arm cart Push S | – | doubtful
5 Move trestles | cart rear → hand | Rear trestle E Take | – | yes
5 Move trestles | ghost → rest | Rear trestle E Fit | both | yes
5 Move trestles | cart foot → hand | Foot trestle E Take | – | yes
5 Move trestles | ghost → rest | Foot trestle E Fit | both | yes
6 Fit supports | rest → hand | V post E Take | – | yes
6 Fit supports | ghost → cart | V post E Fit | both | yes
6 Fit supports | rest → hand | Heel post E Take | – | yes
6 Fit supports | ghost → cart | Heel post E Fit | both | yes
6 Fit supports | rest → hand | Axle catcher E Take | – | yes
6 Fit supports | ghost → cart | Axle catcher E Fit | both | yes
7 Raise to elbow height | chain → high head | Mast chain Haul S | stopped lamp | no
8 Push forearm to stop | bar → dock | Arm cart Push W | dock lamp | yes
9 Pump six times | bar → raised frame | Arm cart Pump ↓↑ ×6 | – | no
10 Lift catcher | cage → upper bore | Axle catcher Slide ↑ | – | doubtful
10 Lift screw | screw → upper bore | Draw screw Lift ↑ | – | yes
10 Turn press | wheel → nut plate stop | Axle press Turn ↻ | – | no
10 Lift catcher | cage → lower bore | Axle catcher Slide ↑ | – | doubtful
10 Lift screw | screw → lower bore | Draw screw Lift ↑ | – | yes
10 Turn press | wheel → nut plate stop | Axle press Turn ↻ | – | no
11 Walk backwards | right shoe → drums | Elbow hold Pull S | – | doubtful
12 Push shoes | right shoe → drum | Shoe Push inward | right lamp | yes
12 Push shoes | left shoe → drum | Shoe Push inward | left lamp | yes
13 Lower posts | bar button → table down | Cart posts E Lower | – | yes
14 Bend to 70° | wheel → bent frame | Elbow wheel Turn ↻ | – | no
14 Return | wheel → level frame | Elbow wheel Turn ↺ | – | no
15 Walk cart back | bar → bay | Arm cart Push S | – | doubtful
16 Hang straight | wheel → vertical frame | Elbow wheel Turn ↻ | – | no
17 Lift pin | right pin → up | Shoe pin Lift ↑ | – | yes
17 Pull clear | right shoe → out | Shoe Pull outward | – | yes
17 Lift pin | left pin → up | Shoe pin Lift ↑ | – | yes
17 Pull clear | left shoe → out | Shoe Pull outward | – | yes
17 Walk home | right shoe → mast | Elbow hold Push W | – | doubtful

### Must fix in order · temporary headless probes on the route above
1. Step 10 crosses the player. arm_forearm.gd:277–286,350–375 guards shoes and frame only. In zz_cross, resume each catcher and screw stop from arm_route_input_test, hold E and look up at normal travel. Visible vertices reached 36/106 mm from the capsule axis for upper/lower catchers and 138/133 mm for screws, inside the 260 mm radius (player_controller.gd:28). Reroute and sweep both tools, then retest reach and interruption.
2. Full hands still haul. zz_full, step 3, take FA-205 from its shelf, stage back at chain, hold E then S. Bone rose from 0.99 to 1.161 m with FA-205__001 still held. arm_mast.gd:95–109 checks inserts and selected handles but misses chain. Gate occupied grips consistently and retest jaws and wheels.
3. Wrong target. zz_wrong, step 1, walk the hand bench in with W for 28 ticks and release (away 1.9285). Amber cart still says “Park the bench” and E refuses. arm_mast_guidance.gd:80–112 ignores hand_bench.gd:128–130. Light the bench return until parked, including after reload.
4. Direction missing. zz_route at 3/7 still said Hold E Haul after gripping (rig_chain.gd:101,166), no S. At 9 the frame ghost cannot show the next half stroke. At 10/14/16 Turn and the target give no spin sense even when reversing (arm_forearm.gd:402–435). Show S like the cart and directional motion on pump and wheels before movement.
### Smaller findings and evidence · initial verdict 22748ae9, completed review in this commit
Keep goals. Change return Push to Pull and catcher Slide to Lift. Use W/S on the held drawer too. Cyan machine ghosts match mast_cart.md §Standalone mast cues. Earlier gear alignment and flush axle feedback remain absent. AR-257 is missing, so the press records seating without a visible axle.
zz_load and zz_full restored 36 stops, done and 26 mid-strokes. Active page, Tab, M and next light followed. Five carried fixtures correctly reset to Take per workshop_save.gd. Done clears the panel. Picker from partial pump to Left-foot frame restored the foot goal without a mast.
zz_wrong/full/cold confirmed jaw refusal while suspended, chain braking and lowering to 0.99 on docked cart, locked second press, early Lower refusal, fixed pump/wheel positions after release and no travel grip without posts. A held V post blocked chain and bench.
zz_turn released at 1.84/4.19/8.55/13.28/16.52, walked away and back on first turn, reached dock past pallet, glove and solid bench. Only one bar, behind only (arm_mast_cart.gd:158–176). One immediate in-place reload stalled at 5.147. Settled retry and all four fresh crossing resumes moved.
zz_sweep sampled 41 poses per lift, pump, axle tool, release and elbow stroke against player and simplified tower, step and bed interiors. Only tool/player hits found. Internal exclusions in arm_mast.gd:241 and arm_forearm.gd:277 leave exact mesh clearances and continuous support unproved.
zz_floor/lift on foot walked local approaches empty and carrying FA-205 from staged starts. Six rack mouths, stairs to balcony, both side lift ramps, platform ramp, crane, trolley, chest pit edge, hip bed, ankle rack, pallet and benches 3/4 passed. Front of left shaft is a wall. No all-load or every-route guarantee.
Shared · twelve extracted walking methods match main after substituting dimensions and grab callback. Same steering and acceleration logic, trolley keeps its hulls. Both bars pushed and released back to home. Foot save, M and tracking worked. No paired physics trace. targeting.gd unchanged.
GitHub 52557117480 on fa64c1a4 passed rules and geometry, 405 routine cases across five groups with budget warnings, including 67 cue walks (21 foot/hip/leg build or dock), six trolley cases, arm crane rides, leg controls, stage picker and save roundtrip. Diagnostics skipped.
Boot · build_stages.gd:335 and workshop_save.gd:8–9 preload scripts. Eight new scripts total 79,058 source bytes including shared WalkCart. Stage and manual data add 27 lines. Foot had zero mast nodes and 0/44 kit GLBs cached. Install on stage or restore adds 708 descendants under mast, 20,041,932 bytes of kit GLBs on disk. Shared workshop_world.gd preloads the 1,373,384-byte long bench everywhere.
Look · $SWARM_SCRATCH/AI5look/sheet.jpg against models/rigs/arm-mast/output/machine-sheet.jpg. Bell and tower read well, chain loses contrast on the wall. Clear bar arrow and Lower button. Known protruding hoses and dark purple bores obscure joints. No new render or player approval.
Next · fix 1–4, replay from both sides and partial saves, then check the known visual repairs. Keep the guided route and single bar pending the floor decision.
Questions · Should the mast cart gain a second grip? Which proposed hall moves may ship? Later hand, oil and final upper bone work remains outside this review.
