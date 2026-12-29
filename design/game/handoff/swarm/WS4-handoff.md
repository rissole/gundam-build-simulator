# WS4 • The hall floor's budget, accepted as the direction

Branch `swarm/WS1`, not pushed. **No move is built, nothing was ridden or walked in the game.** WS4 stopped at its context limit. Pages: [floor budget](../../workshop-upper-body/floor-budget.md) with the picture, [mast and bench](../../workshop-upper-body/hand-bench-floor.md), [head stand](../../workshop-upper-body/head-stand-floor.md).

The coordinator accepted the plan. The user is asked about moves 1, 2, 3 and 6. Nothing goes on main before the answer, and a move they refuse must come out alone: **one commit a move.**

## Next, in this order

1. **Build moves 1 to 5.** All tools in `game/workshop/tools/`:

| Move | Where |
| --- | --- |
| 1 Pallet's rest 0.66 south, rails to z −4.31 | `author_workshop_blockout.py`: `PALLET_REST`, lines 898, 1105, 2419; rails drawn by `sole_pallet_look.gd` `rest` |
| 2 One bed under the hip's stands, strip out | Stands: `author_hip_build.py` `RACK`, line 1012, `hip_rig.gd` `_rack`, `hip_rig_look.gd` from line 491. Strip: `chamber_storage.py` `bed`, the box `chamber_tie` and the model node `Tie`. Pieces and heights stay |
| 3 Ankle cradle's rack 0.87 east | `author_workshop_blockout.py`: `CRADLE_PAD`, line 82, −4.55 to −3.68 |
| 4 Workbench 4 0.115 longer at its east end, stand H stays | Hall benches in the generator; take `BENCH_GUARDS` out of [hand-bench-lane.patch](../../workshop-upper-body/hand-bench-lane.patch). Needs that patch, so last |
| 5 Lifting frames at x 6.22–7.52, z 3.8–5.0 | Keep clear only; the models are `swarm/WM2`'s |

2. **Prove them.** Crane trips `empty_pallet`, `right_foot`, `foot_cradle`: `crane_ride_legs_test`, `crane_ride_right_leg_test`, `crane_ride_routes_test`, `foot_rig_pallet_input_test`. **Watch the cradle's ride platform:** it hangs 3.9 west of its load, over the hip's stands and by the frames' place. Hip: `crane_ride_hip_waist_test`. Walk round the kit table and the rest. Carries: `chamber_carry_test`, `chamber_haul_test`, `pump_carry_test`, `band_carry_test`. Lower `layout_limits.json` only with what lands.
3. **A second picture for the user:** the hip's stands from where a player stands, "Now" beside "Planned". Needs move 2. `look_shots.py`, or GitHub's look workflow; never a window on the Mac. Not started.
4. **Armour clamps' new place;** the old one lies on the chest's stands, which sink flush at (−7.10, 15.40).
5. **Fingers' stock** by shelf at the mouth of aisle 7, 43 part numbers.
6. **Arm cart's way and the crane for both arms** with the mast's last places.
7. The player's start, x −8.6 to −6.6, z 1.4–3.4, with the head's stand. `SPAWN` in `workshop.gd` is Integration's.
8. Into the game when the coordinator says so, then a fresh reviewer.

## Tools

In the session's scratchpad, `WS4/`: `sim.py` counts islands and gaps on paper by the game's own method, `run2.py` and `run3.py` hold the moves, `pic.py` draws the picture, `stages.sh` counts stages in the game (`booster_chambers`, `left_arm`, `complete` still to do, about four minutes each). `WS3/`: `queue.sh` and `kit/`; copy the kit into `game/workshop/tests/kit/`, apply both patches, run the three generators, never commit `harness.gd`.
