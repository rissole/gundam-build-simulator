# BP13 · Second booster bell

2 January 2027. [Current shift](board.md#current-shift) · [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) · [Interface](BP5-interface.md) · [Rig](../../rig-redesign/bell.md#turnover).

Local branch `swarm/BP13` in `.claude/worktrees/BPhardware`, based on `799d44759` with the revised cradle at `97a053fa2`. Generator `5fa40250a`, Workshop `230ef0a0d`. Stop after both 200-piece bells are locked and indexed on separate saddles. The two engines stay on their carts. Compact delivery, both arm blocks and the bare neck stay in place. No head fitting.

The second neck follows the first proved lap. The turntable and cradle rails are shared. Each build has its own slot ledger, tools, loop test, travel and capture state. The player may fit the second set by hand, with opposite panels, banks and petals cued in pairs. Swap on the released bare neck takes the other 198 pieces through the lip, leaving the seal and the second turnover and lap live.

## Checks

Verification in `game/workshop/verification/BP13/`. The isolated setup `seed.py` takes BP12’s generated fixture and adds only unopened second stock, initial states and the next trip. Supplied progress covers staging. Hand positions and travel between stands are supplied in player input cases. No player feedback or rendered review. Earlier saves with a different inventory are rejected.

The local author checks passed for both bell registries and the layout. Bed SHA-256 `ab1564e2980febeecca6797eebf21c964a9bc62d2f7a325144bdd2dbb204097e`. Data and text evidence in `verification/regressions-20270101T230635.526704Z` covers 15 page, 28 review, 14 layout and 2 launcher tests. Workshop geometry in `verification/bp13-route/`.

The staged sequence ran 68 checks from the supplied second neck into Backpack delivery. The six ring routes and both turnovers matched the independent Workshop sweep on a second run. On live controls the neck and upper ring passed 53 checks, the lower ring 26, the shared table 30, Swap 29, the hand option 9, the left turnover 77, the seal and lap 35 and engine retention 30. With a loose BP-258 on the platen a pin outside the roller path stopped the second turn. Lifting the stop let the same stroke finish. The console returned to the partly raised yoke after a page change and reload. A blocked catch stayed amber and quiet until E, then the unobstructed grip stayed green through travel.

At `5d5e8c57b` the final shelf levels are 0.21 and 1.05 m, leaving 33 mm above both BP-276 seals and keeping the 24 BP-274 ribs on the lower shelf. The layout SHA-256 is `a9c773c1e1ce83949c65fee6432ba777de9ee1c9d540894f4cee2b1838daa2bc`. The documented earlier sweep predates the 60 mm shelf adjustment. The updated shelf study is in `clearance2.log`. The repeated sweep in `interference2.log` matches the earlier result exactly. The coordinator confirmed 1,831 parts hall checks in `verification/regressions-20270101T233032.477944Z`. The repeated layout, pages, wording, axes and geometry tool checks passed 15, 15, 28, 3 and 27 tests in `verification/regressions-20270101T232703.372123Z`. The 77.4 s batch retains its warning. The bell recipe check covered 29 catalogue images. The leg and lettering recipes matched.

The first two walks preceded the second deck passenger fix. The remaining cue walks used the revised deck. The second table test explicitly checks that the loose ring now stops travel. The live motion checks preceded the shelf change. Cue and geometry evidence uses supplied progress as indicated. After an initial runner contract failure the two ride tests now select their own unit. All 39 runner contract cases passed in `verification/regressions-20270101T233246.217658Z`. No old saves were converted. No remote jobs, interactive playtest or rendered review were performed here.

The nine cue walks and geometry reports were completed by `78458b9c5`. The Swap clearance correction is at `1964345df`. The combined candidate `60925c4ef` landed locally at `7425595ab`. The independent recheck cleared the Swap obstruction. The first two rides passed 52 and 26 checks on the joined tree. The revised second turnover passed 79. See BProute verification/BP13join, main verification/BP13/join.json and the [playtest checklist](../../robot-workshop-playtest-checklist.md#second-booster-bell-2027-01-02).

Earlier geometry in BPhardware verification/BP13/earlier/run-final covered 16 stage snapshots with 1,210 passes and 173 warnings across 23 distinct findings. The four control pages had no fitting seats. The snapshot and cue counts are separate. Timing, mobile platform access, remote testing and player impressions remain open.

All nine second stages passed geometry with unchanged inputs. See `geom1.log`, `geom2.log`, `geom3.log` and `geometry/*.report.json`. The snapshots visited 20 fitting pages. Neck ring, Lifting jaws, Turnover and Left cradle were covered by cue walk and input, outside the fitting pages. Across 737 passes and 477 informational observations there were zero failures and 112 warnings. Each stage repeats ten walk warnings for seven core rack shelves, both gallery ram arms and one steep floor sample. No step needed an inaccessible deck. The other 22 warnings are points where the reach samples needed the mobile platform. They cover BP-268__013 through 024 in Wedges and H-08025__BP104, 107, 109, 110, 112, 113, 116, 117, 118 and 119 in Lip segments and Finish the lip. Rig support chains belong to the separate foot stage. Each geometry snapshot took 24.4 to 49.5 s. All three geometry batches exceeded 60 s.

### Swap clearance after join review

In **Second booster bell**, stage 153 (`./play.command -- --stage=booster_bell_second`), STEP 2 OF 4 **Rollers**, Swap checks each new solid at the final lip build pose before spending stock. Existing shared messages appear on E only. At (7, 0, 3), 0.90 m south of the table axis, the player cleared the bare neck but crossed the future lower manifold. Aim stayed quiet and E showed “Step back”. At 1.20 m south a held seal gave “Hands full” on the action check. A loose seal crossing the future bell wall gave “Something's in the way” on E. The same seal inside the open bore allowed the exchange. No blocked attempt consumed stock. The successful exchange used the exact loose plate ring and debited 198 identities, including 30 H-08025. Reload resumed at **Lifting jaws** with the first indexed assembly preserved.

The targeted `bell_swap_test` in `cases-20270101T235632.596840Z` passed 29 checks in 40.3 s with unchanged inputs. Initial crane placement, loose part positions and the change between floor positions were supplied. The check used real E presses for the player refusal, loose obstruction and successful exchange. World and equipment bodies use the same query. No separate equipment obstruction case ran in this correction. Earlier walk, stage and geometry results predate the clearance fix.

### Input and staging evidence

Each case used the registered runner, a temporary profile and one staged save. Movement between the named standing positions and the initial obstructions were supplied. The passes below cover player controls in isolation, outside the cue walks.

| Case | Checks | Seconds | Evidence folder |
| --- | --- | --- | --- |
| stage_fixtures_turnover | 68 | 42.3 | cases-20270101T230918.988513Z |
| bell_turnover_second_test | 77 | 76.3 | cases-20270101T232342.129522Z |
| bell_seal_second_test | 35 | 52.3 | cases-20270101T231108.695955Z |
| bell_swap_hand_test | 9 | 33.0 | cases-20270101T231108.695955Z |
| bell_swap_test | 29 | 40.3 | cases-20270101T235632.596840Z |
| engine_trips_test | 30 | 52.5 | cases-20270101T231317.937094Z |
| bell_ride_second_test | 53 | 77.8 | cases-20270101T231317.937094Z |
| bell_lower_ride_second_test | 26 | 42.8 | cases-20270101T231648.107728Z |
| bell_table_second_test | 30 | 48.7 | cases-20270101T232342.129522Z |

### Cue and geometry evidence

Cue walks supply work between observations. “met” means a step was already satisfied when reached. A dash marks an inapplicable observation. Each chapter below includes only its own objective rows, excluding previews of the next chapter. The green column records ready placement checks. The live controls above cover movement and refusals separately.

| Stage | Steps | Objectives | Saves loaded | Ready placements | Cue seconds | Geometry pages seen | Geometry warnings |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Second booster bell | 4 | 27 | 10 | 18 of 18 | 97.9 | 3 | 10 |
| Second bell wall | 3 | 7 | 2 | 26 of 26 | 62.3 | 3 | 10 |
| Second bell cooling tubes | 2 | 6 | 1 | 24 of 24 | 82.4 | 2 | 10 |
| Second bell hoops | 3 | 9 | 1 | 24 of 24 | 61.4 | 3 | 10 |
| Second lower bell ring | 2 | 10 | 8 | 3 of 3 | 74.3 | 2 | 22 |
| Second bell coolant | 1 | 3 | 2 | 3 of 3 | 38.5 | 1 | 10 |
| Second bell heat shield | 2 | 8 | 2 | 24 of 24 | 56.4 | 2 | 10 |
| Second bell lip | 3 | 7 | 2 | 20 of 20 | 47.9 | 3 | 20 |
| Second bell turnover | 4 | 15 | 14 | 1 of 1 | 52.6 | 1 | 10 |

Observed 92 objectives across 24 pages with 42 saved states loaded and 143 of 143 placements green. Geometry snapshots in `geometry/` visited 20 pages.

Timing warnings remain open for batches over 60 s. Individual runs over 60 s include `bell_ride_second_test` 77.8 s, `cue_booster_bell_second` 97.9 s, `cue_booster_bell_wall_second` 62.3 s, `bell_turnover_second_test` 76.3 s, `cue_booster_bell_tubes_second` 82.4 s, `cue_booster_bell_hoops_second` 61.4 s, `cue_booster_bell_mouth_second` 74.3 s.

## New player text and step locations

The control reads “Finished bell” with “Swap”. Its manual action reads “Swap in the finished bell”. The new selector action is “Select the left cradle” and the crane destination is “Left cradle”. New refusals are “Roll the first bell”, “Upper ring missing” and “Lower ring missing”. The remaining machine labels and part numbers are shared with the first bell.

### Bell turnover

Stage 152, `./play.command -- --stage=booster_bell_turn`. The following BP12 wording changes also apply in this worktree. See the [first turnover evidence](BP12-handoff.md).

- STEP 1 OF 5 **Bell cradle** opens at load. “Turn the table home. Park the mobile platform clear and pin the cradle rails.” → “Turn the table home and park the mobile platform clear. Raise the cradle and pin the crossbars.”
- STEP 2 OF 5 **Lifting jaws**. “Lower the frame over the lip and pull the bar to lock all four jaws.” → “Lower the frame over the lip. Pull the jaw bar and engage the magnets.”
- STEP 5 OF 5 **Neck seal**. “Press the seal into the groove from the mobile platform. Step down and pull the rim one full turn.” → “Press the seal into the groove from the mobile platform. Lower the platform, step off and pull the rim one full turn.”

### Second booster bell

Stage 153, `./play.command -- --stage=booster_bell_second`. New picker line “Land the second neck ring. Swap for a finished bell or build from the rollers up.”

- STEP 1 OF 4 **Neck ring** opens at load. “Take the crane and lower the neck ring onto the turntable.”
- STEP 2 OF 4 **Rollers**. “Swap in a finished bell or press in the eyes. Fit the pins, rollers, spring rings and sleeve.”
- STEP 3 OF 4 **Upper ring**. “Lay the seal in the groove. Take the crane and lower the upper ring. Drive all twelve screws.”
- STEP 4 OF 4 **Tube plate**. “Fit both coolant seals and the tube plate. Tap in the dowel, snap the plate ring into place and lay the tube seal.”

Cue walk in `cases-20270101T231827.617068Z/cue_booster_bell_second.log`.

| Step and objective | Action | Fetch | Target or control | Green |
| --- | --- | --- | --- | --- |
| 1.1 | ride_call | - | service_crane ride:teleport | - |
| 1.2 | ride_pickup | - | service_crane ride:operate | - |
| 1.3 | ride_engage | - | service_crane ride:magnets | - |
| 1.4 | ride_carry | - | service_crane ride:operate | - |
| 1.5 | ride_land | - | service_crane ride:operate | - |
| 1.6 | ride_release | - | service_crane ride:magnets | - |
| 2.1 | fit or swap | bp-252 | lit | 2 of 2 |
| 2.2 | eyes | - | met | - |
| 2.3 | fit | bp-253, bp-254, r-16 | lit | 2 of 2 |
| 2.4 | fit | bp-254, r-16 | lit | 2 of 2 |
| 2.5 | fit | r-16 | lit | 2 of 2 |
| 2.6 | fit | bp-255 | lit | 1 of 1 |
| 3.1 | fit | or-898 | lit | 1 of 1 |
| 3.2 | home | - | met | - |
| 3.3 | ride_call | - | service_crane ride:teleport | - |
| 3.4 | ride_pickup | - | service_crane ride:operate | - |
| 3.5 | ride_engage | - | service_crane ride:magnets | - |
| 3.6 | ride_carry | - | service_crane ride:operate | - |
| 3.7 | seat BP-256__002 | - | service_crane ride:operate | - |
| 3.8 | ride_release | - | service_crane ride:magnets | - |
| 3.9 | fit | h-12035 | lit | 2 of 2 |
| 4.1 | fit | or-1050, d-08020 | lit | 2 of 2 |
| 4.2 | fit | bp-257, d-08020 | lit | 1 of 1 |
| 4.3 | fit | d-08020 | lit | 1 of 1 |
| 4.4 | plate_pin | - | met | - |
| 4.5 | fit | bp-258 | lit | 1 of 1 |
| 4.6 | fit | bp-261 | lit | 1 of 1 |

### Second bell wall

Stage 154, `./play.command -- --stage=booster_bell_wall_second`. New picker line “Fit opposite wall panels and clip the seams together.”

- STEP 1 OF 3 **Wall panels** opens at load. “Stand each panel in the ring. Feed a screw into the driver over the rim.”
- STEP 2 OF 3 **Close the wall**. “Fit the remaining panels and screw down each foot.”
- STEP 3 OF 3 **Seams**. “Snap a strip over each pair of folded edges.”

Cue walk in `cases-20270101T231827.617068Z/cue_booster_bell_wall_second.log`.

| Step and objective | Action | Fetch | Target or control | Green |
| --- | --- | --- | --- | --- |
| 1.1 | fit | h-08016 | lit | 4 of 4 |
| 1.2 | fit | h-08016 | lit | 4 of 4 |
| 1.3 | fit | h-08016 | lit | 4 of 4 |
| 2.1 | fit | h-08016 | lit | 4 of 4 |
| 2.2 | fit | h-08016 | lit | 4 of 4 |
| 2.3 | fit | h-08016 | lit | 4 of 4 |
| 3.1 | fit | bp-260 | lit | 2 of 2 |

### Second bell cooling tubes

Stage 155, `./play.command -- --stage=booster_bell_tubes_second`. New picker line “Fit opposite tube banks and screw them down.”

- STEP 1 OF 2 **Tube banks** opens at load. “Hook each bank onto the seal. Drive a screw through the foot.”
- STEP 2 OF 2 **Finish the tubes**. “Fit the remaining banks and screw down each foot.”

Cue walk in `cases-20270101T232621.923817Z/cue_booster_bell_tubes_second.log`.

| Step and objective | Action | Fetch | Target or control | Green |
| --- | --- | --- | --- | --- |
| 1.1 | fit | h-08025 | lit | 4 of 4 |
| 1.2 | fit | h-08025 | lit | 4 of 4 |
| 1.3 | fit | h-08025 | lit | 4 of 4 |
| 2.1 | fit | h-08025 | lit | 4 of 4 |
| 2.2 | fit | h-08025 | lit | 4 of 4 |
| 2.3 | fit | h-08025 | lit | 4 of 4 |

### Second bell hoops

Stage 156, `./play.command -- --stage=booster_bell_hoops_second`. New picker line “Hang three hoops around the cooling tubes and bolt them shut.”

- STEP 1 OF 3 **Small hoop** opens at load. “Hang both halves. Fit a washer, screw and nut at each joint.”
- STEP 2 OF 3 **Middle hoop**. “Hang the middle hoop and bolt both ends together.”
- STEP 3 OF 3 **Large hoop**. “Fit the large hoop and tighten both joints.”

Cue walk in `cases-20270101T232621.923817Z/cue_booster_bell_hoops_second.log`.

| Step and objective | Action | Fetch | Target or control | Green |
| --- | --- | --- | --- | --- |
| 1.1 | fit | bp-263, w-10, h-10050, n-10 | lit | 2 of 2 |
| 1.2 | fit | n-10, w-10, h-10050 | lit | 3 of 3 |
| 1.3 | fit | n-10 | lit | 3 of 3 |
| 2.1 | fit | bp-264, w-10, h-10050, n-10 | lit | 2 of 2 |
| 2.2 | fit | n-10, w-10, h-10050 | lit | 3 of 3 |
| 2.3 | fit | n-10 | lit | 3 of 3 |
| 3.1 | fit | bp-265, w-10, h-10050, n-10 | lit | 2 of 2 |
| 3.2 | fit | n-10, w-10, h-10050 | lit | 3 of 3 |
| 3.3 | fit | n-10 | lit | 3 of 3 |

### Second lower bell ring

Stage 157, `./play.command -- --stage=booster_bell_mouth_second`. New picker line “Fit the seal over the tubes, land the lower ring and drive the wedges.”

- STEP 1 OF 2 **Lower ring** opens at load. “Move the parts trolley clear. Fit the seal from the mobile platform, then land the ring.”
- STEP 2 OF 2 **Wedges**. “Turn the rim to bring each tongue close. Tap a wedge out through each slot.”

Cue walk in `cases-20270101T232851.934792Z/cue_booster_bell_mouth_second.log`.

| Step and objective | Action | Fetch | Target or control | Green |
| --- | --- | --- | --- | --- |
| 1.1 | fit | bp-266 | lit | 1 of 1 |
| 1.2 | home | - | met | - |
| 1.3 | ride_call | - | service_crane ride:teleport | - |
| 1.4 | ride_pickup | - | service_crane ride:operate | - |
| 1.5 | ride_engage | - | service_crane ride:magnets | - |
| 1.6 | ride_carry | - | service_crane ride:operate | - |
| 1.7 | seat BP-267__002 | - | service_crane ride:operate | - |
| 1.8 | ride_release | - | service_crane ride:magnets | - |
| 2.1 | fit | bp-268 | lit | 2 of 2, platform 2 |
| 2.2 | wedges | - | met | - |

### Second bell coolant

Stage 158, `./play.command -- --stage=booster_bell_fill_second`. New picker line “Fill the cooling tubes and plug both ports.”

- STEP 1 OF 1 **Coolant** opens at load. “Fit the relief valve. Hold the flask until the return runs clear, then fit both plugs.”

Cue walk in `cases-20270101T232851.934792Z/cue_booster_bell_fill_second.log`.

| Step and objective | Action | Fetch | Target or control | Green |
| --- | --- | --- | --- | --- |
| 1.1 | fit | bp-270 | lit | 1 of 1 |
| 1.2 | fill | - | bell_table_2 turn:0, bell_table_2 turn:1, bell_table_2 turn:2, bell_table_2 turn:3, bell_table_2 rim:0, bell_table_2 rim:1, bell_table_2 rim:2, bell_table_2 rim:3 | - |
| 1.3 | fit | bp-269 | lit | 2 of 2 |

### Second bell heat shield

Stage 159, `./play.command -- --stage=booster_bell_shield_second`. New picker line “Fit opposite petals and turn their studs.”

- STEP 1 OF 2 **Outer petals** opens at load. “Lower each outer petal. Feed a stud into the driver and turn the black grip.”
- STEP 2 OF 2 **Inner petals**. “Overlap each pair of outer petals. Fit and turn the studs.”

Cue walk in `cases-20270101T233051.570294Z/cue_booster_bell_shield_second.log`.

| Step and objective | Action | Fetch | Target or control | Green |
| --- | --- | --- | --- | --- |
| 1.1 | fit | bp-273 | lit | 4 of 4 |
| 1.2 | fit | bp-273 | lit | 4 of 4 |
| 1.3 | fit | bp-273 | lit | 4 of 4 |
| 1.4 | lock_outer | - | met | - |
| 2.1 | fit | bp-273 | lit | 4 of 4 |
| 2.2 | fit | bp-273 | lit | 4 of 4 |
| 2.3 | fit | bp-273 | lit | 4 of 4 |
| 2.4 | lock_inner | - | met | - |

### Second bell lip

Stage 160, `./play.command -- --stage=booster_bell_lip_second`. New picker line “Hook the ribs onto the bell and screw down the lip.”

- STEP 1 OF 3 **Ribs** opens at load. “Hook each rib under the large hoop and rock the foot over the ring.”
- STEP 2 OF 3 **Lip segments**. “Lower each segment over two ribs. Drive three screws through the access holes.”
- STEP 3 OF 3 **Finish the lip**. “Fit the remaining segments and tighten each screw.”

Cue walk in `cases-20270101T233051.570294Z/cue_booster_bell_lip_second.log`.

| Step and objective | Action | Fetch | Target or control | Green |
| --- | --- | --- | --- | --- |
| 1.1 | fit | bp-274 | lit | 2 of 2 |
| 2.1 | fit | h-08025 | lit | 3 of 3 |
| 2.2 | fit | h-08025 | lit | 3 of 3 |
| 2.3 | fit | h-08025 | lit | 3 of 3 |
| 3.1 | fit | h-08025 | lit | 3 of 3 |
| 3.2 | fit | h-08025 | lit | 3 of 3 |
| 3.3 | fit | h-08025 | lit | 3 of 3 |

### Second bell turnover

Stage 161, `./play.command -- --stage=booster_bell_turn_second`. New picker line “Land the second bell on the left cradle, fit the neck seal and roll the bell.”

- STEP 1 OF 4 **Lifting jaws** opens at load. “Turn the table home and park the platform clear. Lower the frame, pull the jaw bar and engage the magnets.”
- STEP 2 OF 4 **Turnover**. “Lift the bell. Pull down on the pins, select the left cradle and turn the rake wheel.”
- STEP 3 OF 4 **Left cradle**. “Land on the rollers. Hold the catch grip, release the magnets and lift the frame clear.”
- STEP 4 OF 4 **Neck seal**. “Press the seal into the groove from the mobile platform. Lower the platform, step off and pull the rim one full turn.”

Cue walk in `cases-20270101T233242.483843Z/cue_booster_bell_turn_second.log`.

| Step and objective | Action | Fetch | Target or control | Green |
| --- | --- | --- | --- | --- |
| 1.1 | home | - | met | - |
| 1.2 | ride_call | - | service_crane ride:teleport | - |
| 1.3 | ride_pickup | - | service_crane ride:operate | - |
| 1.4 | grip | - | bell_turnover_2 grip | - |
| 1.5 | ride_engage | - | service_crane ride:magnets | - |
| 2.1 | roll | - | service_crane ride:operate | - |
| 2.2 | slew | - | bell_turnover_2 slew | - |
| 2.3 | rake | - | bell_turnover_2 rake | - |
| 3.1 | ride_carry | - | service_crane ride:operate | - |
| 3.2 | ride_land | - | service_crane ride:operate | - |
| 3.3 | lock | - | bell_bed_2 lock | - |
| 3.4 | ride_release | - | service_crane ride:magnets | - |
| 3.5 | clear | - | service_crane ride:operate | - |
| 4.1 | fit | bp-276 | lit | 1 of 1 |
| 4.2 | lap | - | bell_bed_2 lap | - |

### Backpack delivery

Stage 162, `./play.command -- --stage=backpack`. Existing delivery.

STEP 1 OF 6 **Bring the backpack to the heavy module rig** opens at load.

### Left-arm delivery

Stage 181, `./play.command -- --stage=left_arm`. Existing delivery.

STEP 1 OF 8 **Bring the arm rig to the Limb Bay** opens at load.
