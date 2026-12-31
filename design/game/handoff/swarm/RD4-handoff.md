# RD4 handoff: hand movements of the chest that failed

Branch `swarm/reds-4`, from `95dc1fbbe`.

| Case | Cause | Real or stale | What changed | Result |
|---|---|---|---|---|
| `chest_dock_across`, `_pull`, `_plugs`, `_sockets`, `_coils` (`_input_test`) | Since the hooks turn on the leg, a winding with no rise counts as clockwise. That gave every pulled dock cable a full turn round the chest, so its end left the hand's reach half way and the grip let go. | Real | `thread_wind.gd`: a cable feeds along its line and never turns (`9e4d69f20`) | 5 pass |
| `cue_chest_frame_bench_9`, `_13` | A frame half is 1.2 by 1.3 m. Stands E and F take 1.1 m, so the page led the player to put it back. Earlier runs supplied the half and never hung it. The script error came from the walk, not from `suspend_build`. | Real | The halves lie across Workbenches 3 and 4. The sill needs Workbench 4 too, so its page moved to Core frame on, before Sill on (bench 16 pages, on 12). The walk says "no stand is lit" (`1bb8a2bc9`) | 2 pass |
| `chest_hub_input_test` | Both shoulders' motor housings lie in one drawer without an order. E took the left side's. | Real | `chest_left.py`: the left one lies behind the right one (`363cd98c2`) | pass |
| `chest_trial_input_test`, `chest_dustcap_input_test` | The front armour's rack stood against the ring slots of rack C1. Nobody could stand within reach. | Real | `chest_racks.py`: the rings stand further south on C1, the two CH-816 lie in a pile, the thin plates stand closer (`c20f3d558`) | 2 pass, `chest_spring_input_test` too |
| `chest_power_light_input_test` | It expected no stroke left on the gauge. The air test added two. | Stale | It now expects the gauge away until the air test, and all four lamps dark (`f6aa97a12`) | pass |

## Changed words

- "Lay the right half on stand E." → "Lay the right half across Workbench 3."
- "Lay the left half on stand F." → "Lay the left half across Workbench 4."
- Stage picker, Core frame benches: "Build the four clamps, both frame halves and the sill." → "Build the four clamps and both frame halves."

The checklist's DK8 tables still count 17 and 11 steps. They are now 16 and 12: Sill is step 8 of Core frame on, and the steps after it move up by one.

## Also run

- The frame's other pages: `cue_chest_frame_bench_10` to `_12` and `_14` to `_16`, `cue_chest_frame_on_5` to `_12`, `chest_frame_hooks_input_test`: pass. `cue_chest_frame_on_1` to `_4` weren't run.
- `workshop_smoke_test` (islands and gaps), `chest_racks_test`, `chest_storage_test`, `chest_pages_test`, `stage_contract_test`, `manual_completion_test`, `hand_motion_test` and the data checks: pass. `test_review_rules` fails only on RD3's yellow strap goal.
- `trips_chest_frame_on` and `trips_left_chest_turn` still fail with the same lines and depths as in the full run (RD1's). The moved rings add none.
- `chest_hub_brake_input_test` and `chest_hub_power_input_test` weren't run.

## Left: other racks shut in stock (real faults, not mended)

`chest_racks_test` put the player inside other racks and passed. It now needs clear floor, and lists what fails in `SHUT_IN`, so it passes with these faults known. Take a number off the list when its rack has moved.

- **The front's web plates.** The engines' hand rack at the west wall stands 240 mm before `armour_webs`. CH-902-B, 906-H, 909-R/L, 910-R/L, 911-R/L and 912-R/L can't be fetched. Front frame 1, Front plates 2, 4 and 7 and Front left 1 and 5 need them. The cue walk takes stock without standing there, so those walks pass. The hand rack's own BP-208, BP-209 and BP-231 face the same gap.
- **The roof's stack.** `armour_backs` stands against `armour_roof`. CH-919-B can't be aimed at. The floor hoist has no ground before CH-929, 902-C, 930-R/L, 931-R/L, 933-D, 919-A, B, C and E, nor before CH-938 (`armour_covers`).
