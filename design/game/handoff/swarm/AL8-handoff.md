# AL8 · Wrist, ball and both rams

## Done on swarm/arm-wrist

- ddb451fdb exports 62 wrist, 25 ball and 106 ram and pivot seats. From the root use `blender -b -P game/workshop/tools/author_arm_wrist.py` with GODOT_BIN set.
- 8058eebc6 adds **Wrist** (`./play.command -- --stage=arm_wrist`), rows 273–291. Plug the ferrules, build the drive, sweep both 45° stops and centre, close the gland, index the spider, lower and slide the neck, draw and crimp the lead.
- 2637e4683 adds **Wrist ball** (`./play.command -- --stage=arm_ball`), rows 292–299. Feed the lead, capture the ball, fit the feet and studs, rock on two axes with the keys fixed. The cable pays out from the bow.
- 5d51ef851 adds **Wrist rams** (`./play.command -- --stage=arm_wrist_rams`), rows 300–340. Build the rear ram in the V blocks, pull and return the piston, tip the eye, lift, fit the jaws. Repeat or Swap, then pin both eyes and seat four swivels. The bench V blocks retract for the barrel. The rear yoke keeps its fall beside the neck. The outer load descends 800 mm and slides 83 mm inboard.
- End view is the level arm with both rams pinned, supports off, tray ports occupied and four uncut coils parked. No oil power, boot or change to the robot's delivery arms. [Player checks and wording](../../robot-workshop-playtest-checklist.md#al8--wrist) remain open.

## RVO1 fixes in order

- 580e7f033 and f44fd3317 are isolated from the wrist. Full hashes in `$SWARM_SCRATCH/AL8/oil-fix-commit.txt`. Cart detour 430 mm, wheel travel over floor plates, guarded deck, load and slide, overlapping ways, pads down before withdrawal. Shared workshop_save.gd tries nearby ground-level positions within one metre before spawn fallback.
- Incomplete pulses retry centred, saved pulses resume without current. Only the selected block carries flags. Either grab bar works and the cue points around the front. Gear and fan turns are rate limited. Runs accept aim at free seats in the prescribed driver order. The two long ties alternate.

## Pictures

- `$SWARM_SCRATCH/AL8/compare.jpg` pairs approved sheets with flat previews. The recesses lose contrast and the ball looks faceted in the flat view.
- `$SWARM_SCRATCH/AL8/work.jpg` shows the seals, vane, neck, ball, tilt, bore, slung rear ram and pinned pair. The piston is dark and the lower fork is partly hidden. The game interpolates normals on tank, drums, elbow and wrist barrels and ball. No shading change needed.
- `$SWARM_SCRATCH/AL8/flags.jpg` shows all six pulses from opposite sides. The grey flag is weaker against a light wall.
- `$SWARM_SCRATCH/AL8/oil.jpg` shows gear contact, fan, extended ways and retracted cart. The grey teeth are hard to separate. Isolated headless game meshes with preview lighting calculated from vertex normals in Blender. No native lighting or player verdict.

## Checks and limits

- Aimed keyboard and mouse cases passed Wrist 368, Ball 226, rear bench 218, rear lift 237, outer bench 217, outer lift 241, pivots and swivels 146, Swap 144. Included interrupted motions, compound tilt, save and reload, blocked and resumed lifts, both supports through the second pivot. Staged feet and supplied prefixes. No continuous walk.
- Full mast triangle sweeps sampled 101 poses per crane load, barrel, ram, pin, cart and table operation. No unrelated rig crossing found on corrected routes. Contacts at barrel guides and lips, pin bores and cooler pilots and fasteners remain. The neck ghost is a duplicate. No continuous clearance, thread fit, driver body, load balance or engineering proof. The lifting fixtures and splice are simplified. No force simulation.
- Tray lift 311, fan and cart 354, cart saves and walk guard 23, gear, alternate seats, second bar and aisle sight lines 55. The 32.4%, 58% and 79.1% saves restored solid. A forced save inside the deck restored 600 mm away with the slide still held. Final 2 mm rail contact adjustment followed the sweep.
- All 15 standing checks, 14 ledger tests, inventory, stage contract 13, picker 189, page, stage and zone checks passed. Text review still rejects the approved elbow goal “Crimp each pair of valve leads.” AL6 owns the vocabulary fix. No limit changes, full suite, web export or push.

## Next in order

1. Integrate AL6's lines, heel, power and shells at supply_arm(). Recheck cart, straps, pins, cable splice and driver clearances with the returned hardware.
2. Resume at **whole.csv row 341, lines.29, Rim clips**. Fit two short and four long AR-373/374 clips. Continue with Rolling bends, then measure and cut the four lines. Keep the external supply lead off through the unloaded stroke and venting.
3. Playtest all three chapters and the oil fixes before treating the controls as accepted.

## Questions

- Are the grey flag and the dry piston readable in the workshop lighting?
- Is the guided route to the rear fork clear from the aisle? Keep the supported handover until both pivots are tight.
