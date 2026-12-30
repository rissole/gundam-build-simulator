# PD1 · Pilot's pedals

On `swarm/PD1` from `faac0438`. No checkpoint. Solo, local commits only.
- `a92daf9c` stocked all 69 pieces and 28 numbers, added the stage, manual and recipe. The 15 bench pages use 58 pieces. Eleven wait for installation.
- `dc76edfb` built the dampers, rod, air puff and screw. `448c95aa` added the hub choice, spring return and stomp.
- `51bef111` finished the tray, mixed stock and destination cues, pictures setup and [playtest entries](../../robot-workshop-playtest-checklist.md#pilots-pedals-on-the-workbenches).
- `fe70035f` made the supplied seat's reel follow its parent and checked both stage boundaries. `351ec31b` split the walk and checked saved glows.
- Stage `cockpit_pedals` uses the existing Torso group and chest module. It follows the seat in print. Both chapters unlock after Cockpit mounts. No later chapter depends on pedals.
- In play the tray stays on C. Stage jumps past it supply and clear the tray. Reconcile `build_stages.gd` with SE1's own seat completion when merging. No seat file changed.
- Shared behavior beyond registration includes inherited `kept_out` in assembly_model, simultaneous stock and placement cues for the three pedal builds and `finish_page` in look_shots.

## Cue walk and real input

All rows ran. Each fit had a lit source and destination and went green before the click. Drags showed the control, ghost and green stop. New goals and prompts are in the checklist.
The full walk checked all holes, 31 objectives and 18 reloads. Routine cases `cue_cockpit_pedals_1` through `_3` passed after splitting. Run named cases with `--jobs 1 --only`.
Real input from in front without turning passed in `pedal_air_test`, `pedal_plate_test`, `pedal_stomp_test` and `pedal_finish_test`. These isolate the chapter and supply preceding pages.

| STEP | Fetch glow | Place or control that went green |
|---|---|---|
| 1 Pistons | 790, 791, OR-020 | E, rods, discs, grooves |
| 2 Glands | OR-008, 792 | rod seals and glands |
| 3 Cylinders | 789, 795 | barrels and vents |
| 4 First puff | rod, yellow screw | push, turn, slower push |
| 5 Springs and forks | 793, N-08, 794 | cylinder shoulders and rod ends |
| 6 Buffers | 781, 782 | C and four stops |
| 7 Brackets | 783, 784, H-08020 | three brackets and six holes |
| 8 Pedals | 786, 787 | F and four hub ends |
| 9 Pedal sectors | 788 | either end of one hub, opposite on the other |
| 10 Cross shaft | F, 785, R-20 | brackets, shaft and clips |
| 11 Dampers in | E, D-08030 | under the pedals, four pins |
| 12 First stomp | left then right pedal | down to each stop, release |
| 13 Sensors | 771, H-06016 | sectors and four screw holes |
| 14 Pedal lead | 798 | Y lead |
| 15 Treads | 796 | both faces |

- `pedal_stage_test`, `pedal_save_test`, `pedal_reload_test` passed. A mid-push save keeps the screw setting and resets the incomplete stroke. Every page opened with a visible glow after reload and Z. Z has no desktop binding here, so undo is unproven.
- Stock, generation, picker, core parts, manual objectives and shelf aim passed. Aisle 2 held 973 right and 13 wrong. The first batch accidentally used default parallelism. Subsequent runs used one job. Combined runs and shared fixture setup exceeded 60 s. Individual final pedal cases were below 60 s.
- Red on `manual_walk_test` and `manual_completion_test`. The starting commit has empty objectives for seat Tug test, Five clicks and Sit down. The final crown assertion also requires all chapters complete.

## Pictures and next steps

1. Coordinator to reconcile the seat changes, regenerate shared data, run the full checks and arrange independent review.
2. Photograph the four places on GitHub. Expected under `$SWARM_SCRATCH/PD1/shots/swarm-PD1-<run>/` are `pedals-start.png` (drawer), `pedals-puff.png` (screw), `pedals-stomp.png` (first push ready) and `pedals-finished.png` (both treads).
3. Compare with `design/torso/chest/parts/pedals-apart.jpg` and `design/torso/chest/parts/pedals-together.jpg`, heel plate off. Only those references were inspected. No game pictures yet. Check tiny controls and spring travel in play.

## Questions

The two dampers travel together from E and the pedals together from F. Every loose piece goes on separately. Is carrying the pairs satisfactory in play?
Hardware uses normal workshop clicks, including pins and screws. No separate mallet or torque tool exists here. Does the real push feel heavy enough?
