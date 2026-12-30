# AL10 · swarm/arm-joined · context stop, hold merge

## Committed slice
- 43b9c7497 then e2e168c75 joined elbow3 then wrist. Arm mast first. Supplied builds now include powered lines, returned heel and shells.
- cd333eabf fixed cold Continue hand binding. 47aad5211 rechecks blocked motion, lights the grip and shortens oil controls. a7db4c7ed changed ram reeving and shell suspension through seating. Hashes in `$SWARM_SCRATCH/AL10/lines-fix-commit.txt`.
- Applied all six AL9 fixes as 67c49113c, 7f37dde3f, 8ebfa99b6, ba5bd1ddf, 1f930c16b and ea5e667b2.
- 88e11e455 exported 20 seats. 0ca6abaf7 added Wrist power (arm_wrist_power), rows 341–356, five look places and tests. 64800606a covers Stretch and Vent in text checks.
- From “Rim clips” through four cuts, plugs, gates, jumper and bleed, drag both ram axes to ±45° and back with rolling hoses. Sweep twist, vent, connect cooler, stretch boot and seat lip.
- Step 16 “Dock screw” leaves the wrist level and booted, heel lowered and folded cart back in its bay. Next ledger page is row 357 palm.1 “Wrist plate” in the hand lane.

## Pictures and compromises
- `$SWARM_SCRATCH/AL10/join.jpg` pairs part references with the joined rig at wrist pins. Small pin detail gets lost against the assembled tip. Box fixtures remain conspicuous.
- `$SWARM_SCRATCH/AL10/power.jpg` pairs wrist-together with the first limit, sweep and boot. Tilt and hose loops read clearly. Dark folds lose separation and the pale split form dominates the reference silhouette.
- Blender views of headless meshes only. No in-game visual or player approval. Left the comb in Wrist power and omitted the spent V bench whose guard blocked withdrawal.
- Cutter blade works but coil changes at Plug, no loose offcut. Guides seat before the moving run appears. Rubber scales over the form. Test yoke has no pressure simulation.

## Evidence and gaps
- At e2e168c75 all 45 original named routine arm cases, stage_contract and test_finger_parts passed with budget warnings. No performance pass or complete rerun after fixes.
- Three Wrist power cases passed 188, 299 and 132 checks including mid-motion restore, lengths, stops and cart withdrawal. Targeted pins, shells, power, thread, ram guard and wrist pivots passed. Ledger and verb tests passed.
- Fifteen cold restores sampled operations 39, 40, 43, 44, 47–56 and 58 before final grip edits. Direct operations leave player reach, cues and interrupted hand gestures incompletely proven.
- arm_route_input_test passed 406 checks. After initial setup timeouts, prepared saves gave arm_cassette_test 36 passes. arm_delivery_test failed four of 153 checks on both arms at lines 56 and 75. rig_error returned no detach refusal at cup seating and after pins before brakes and load transfer. Actual release unverified.
- arm_preflight_test failed from pelvis at “Dock the foot” before rig parking. Check fixture assumptions. No limits changed. Initial runner used parallel defaults and wrote local logs, relocated to scratch. Later jobs serial. Temporary evidence override removed.
- 101-pose static triangle samples for two rams and nine shells found mounting and rig contacts. See check2.out and check5.out in AL10 scratch. Final sling roll came later. Moving pairs, extensions and player coverage incomplete.

## Resume in order
1. Trace both shoulder detach failures and preflight setup with prepared saves. Recheck RVL1 and RVJ decisions. Repeat ram sweep after sling roll and test moving supports against each other. Include earlier bone, plate and elbow loads.
2. Resume joined checks at Valve tray step 1 “Valve bed” (row 211). Scratch join_check.gd and prior.py are unrun drafts. Sweep tray, cooler, wrist, ball and ram loads against installed heel, shoes, shells and lines.
3. Prove cart, straps, pins, splice and driver access in transit and seated by real input. Check first pinch, side-on oil stance, aisle cue before Slide, blocked motion both ways and AL9 Swap.
4. Return to Wrist power step 1 “Rim clips”. Check every glow, reach and cold hand restore. Inspect cutting, moving endpoints, fasteners, boot and withdrawal. Rerun affected named cases serially.

## Look machines for modelling
Scripts under game/workshop/scripts. Dimensions in mm, world positions in m. Existing proxies only.
- arm_tray · arm_tray.gd · valve tray paired jaws 190×76×32, uprights 105×260×38, bed at (19.35,1.62,−1.51).
- arm_tray · arm_tray.gd · valve test stand TestCoupler manifold 90×320×54, Ø14–16 hoses, sleeves ±212, flags 54×42×23 on 164 stems, spring forks and eye slings.
- arm_tray, arm_cooler and wrist transfers · arm_oil.gd · jib pivot (21.25,2.86,−1.95), post R72, boom 2870×130×92, trolley 160×180×150, fall Ø18.
- arm_cooler · arm_cooler.gd · cart deck 580×96×1020, handle height 1080, wheels Ø180×80, beams 590×112×58, ways 580×46×38, shoes 65×20×38, pads 22×102×42.
- arm_wrist and arm_ball · arm_wrist_cart.gd · rail 100×120×1680 at y 2.84, winch 160×160×180, fall Ø16, twin spreader 470 wide, pick +550. arm_wrist.gd mandrel Ø152×310, splice Ø28×42.
- arm_wrist_rams · arm_wrist_rams.gd · bench 320×80×1160 at y 0.82, feet x 24.55, retracting V pads 262 wide, track 100 square, guard 330×1580×1640, comb guard 700×1520×1050.
- arm_wrist_power · arm_wrist_power.gd · shaft lock Ø26×350, yoke sockets Ø42×400 at 85 pitch, lever Ø34×160, split form R599 section Ø24, cutter blade 12×58×61.
- arm_shells · arm_lift.gd · transverse rails 6400×120×180, two 74×60×2100 bridges, blocks 130×140×140, fall Ø16. arm_rams · arm_rams.gd · wheel pitch R72.

## Questions
Should the split form come off after lip seating? It stays for now. Where should the spent V bench park if fixture continuity is required across stages?
