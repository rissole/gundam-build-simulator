# Cables1 • LG-511 trial

On recovery read [Current shift](board.md#current-shift) and [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) in main. Check PAUSE and status within 15 minutes and before transitions. Hold on stale or unavailable readings. Stop at 20% or pause. Local `swarm/Cables1`, `.claude/worktrees/Cables1`, base `3b76b569a`. [Brief](CABLES-task.md). One plain two-ended cable only until the player tries it.

## Inventory before implementation

Families from the game definitions, including rest stock and arm units. Check each unit's contacts and whether it runs through guides before converting. Keep clips, plugs, contacts, screws and collars separate when already separate. Number ranges below use the prefix in their row.

| Stock | Cable and hose candidates |
| --- | --- |
| Foot FA and hip PV | FA-605-L/R shin disconnect and 606-A/B/C actuator branches with FA-607 guides. PV-402 cylinder hose pair, capped free ends. |
| Leg LG | 255 service loop, 502-A/B knee hose pairs, 504 knee feeds, 506-A/B calf feeds, 510 branched thigh harness, **511 crossover**, 512 shin harness with parked ignition branches, 635 five-plug ignition loom. |
| Chest CH | Core dock 190, 191, 192, 193, 193-F, 194 including neck pull. Floor 466, 467 and 469 brake release. Walls, roof, displays, seat and pedals 524, 544, 674, 675, 688, 749-B, 778-A/B/C, 798. Drives and front 824, 829, 846, 847, 879-D, 894-C, 906-E/H. |
| Booster BP | 176, 221, 225, 227, 229, 234, 235, 432, 433, 537, 540, 564, 572, 588, 616, 732-L/R, 740-L/R. Include staged and parked leads and clipped looms. |
| Head HD | Eye 602, 645, 646, 650, 654. Mast and bridge 663, 693, 723, 724. Neck and head 731, 747. Ribbon, inlet and fan 775, 777, 796. |
| Arm AR | Motor 114, 138, 140. Bone, roll, elbow and valves 179, 227, 317, 318, 352, 354, 355, 372-A/B. Cooler and wrist 458, 459, 478, 526. Finger and thumb pulls 557, 569, 597. Hand wires 631–636. |
| Check construction first | Earth straps CH-199, CH-374 and HD-751 are screwed down. Core PC-257, PC-315–318 use links, bars, jackets and locking pins. Preserve rigid parts and coil winding. Compact robot service placeholders ch-service, bp-service and sh-service precede full designs. LG-631 is a spring wire. Lead screws and workshop rigging are outside this inventory. |

## Trial

Load **Left-leg construction** (`./play.command -- --stage=left_leg_build`). In **Left-leg construction**, **STEP 56 OF 58** “Knee crossover harness”, does the cable follow your aim naturally between the two sockets? Verified via `build-stages.json`, materialised V12 manual index 35 and `manual-chapters.json`. Earlier foot routes have guides and the shin's far plug sits inside the foot. LG-511 has two exposed ends above the hoses on the raised inner walkway. Its two collars stay separate.

The next picker stage, Calf engine, already supplies the fastened cable guard. No later picker start leaves LG-511 to fit. Goal “Fit the harness across the knee and turn the collars at both ends.” → “Click each harness socket, then turn both collars.” Reuses “Already fitted” on a repeat click.

Code in `scripts/cable_run.gd`, `cable_drape.gd` and the shared component, guidance, targeting, loose-body and save paths. `tools/author_leg_armour.py` regenerated `assets/leg-armour.json`. The two sockets share one physical slot. Drop, walking too far and loading a first plug leave the loose coil on that same fitting for pickup by E. Click two installs the original route.

`verification/regressions-20270101T221108.186434Z` passed 8 page tests and 3 text tests. `verification/Cables1/plan.log` lists 21 edit cases. No rendered review, browser run or player verdict.

## V12 objective evidence

| Objective | Check |
| --- | --- |
| Grip headstock | Already gripped when the knee cylinders are supplied |
| Release clamps | Already released at entry |
| Raise leg | Already raised at entry |
| Roll rear up | Supplied at 180°, confirmed on reload |
| Inner walkway HIGH | Empty hands light LG-511. E fetches the compact coil. Climb the stair and work the lever to HIGH. |
| Fit LG-511 | Loose feed nut blocks fitting. Both sockets amber, each green from the 3.2 m deck in both orders. First click leaves the slot open. Refusal on a second click at that same socket. Moving aim changes the free end and gravity bends the cable. Q, walking away and reload each leave the same fitting attached with no new stock. E recovers the coil directly. Click two installs the original harness and deploys the shin branch. |
| Turn both collars | Both controls light, E turns each and a loose collar blocks the guard. Repeated thigh turn and reload with one end tight. The guard covers the seated collars. |
| Inner walkway LOW | Lever ride down. V12 stays complete through the guard ride. |

`verification/regressions-20270101T221245.226937Z` has 36 shin-first input checks (42 s, 76 s including fixture). `verification/regressions-20270101T221405.694786Z` has 93 thigh-first and guard checks (80 s). The same run passed `cue_left_leg_build_7_end` (77 s), including both green socket targets at p35.6, HIGH and LOW arrows at p35.5 and p35.8 and four reloads overall. Both fixture producers passed. The cold editor import reported missing B612 caches before building them. Routine runs succeeded with unchanged inputs. The 60 s warnings remain open. Most time went to play, including 19.6 s cue refresh and 10.6 s saves.

Next coordinator to dispatch fresh review and shared targeting and save checks in an allocated slot. Browser behaviour, frame rate, other cable types and interchangeable coils await play. No publishing or merge. Weekly 62% remaining at 09:17 AEDT. No running jobs.
