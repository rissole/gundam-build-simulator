# WS4 • The hall floor's budget, for the coordinator to decide

Branch `swarm/WS1`, not pushed. Nothing is in the game. Pages: [floor budget](../../workshop-upper-body/floor-budget.md) (new, with the picture), [mast and bench](../../workshop-upper-body/hand-bench-floor.md), [head stand](../../workshop-upper-body/head-stand-floor.md).

## Waiting for a decision

Moves 1 to 5 on the budget page: pallet's rest, one bed under the hip's three stands, ankle cradle's rack, workbench 4's longer end, the lifting frames' place. Moves 2 and 6 touch the hip rig, which is accepted. **Build nothing before the answer.**

## Then, in this order

1. **Moves 1 to 5 as a patch,** and ride the three crane trips they touch: `empty_pallet`, `right_foot`, `foot_cradle`. The cradle's ride platform hangs 3.9 m west of its load, so it goes over the hip's stands and near the lifting frames. Walk round the kit table and the pallet's rest. Take `BENCH_GUARDS` out of [hand-bench-lane.patch](../../workshop-upper-body/hand-bench-lane.patch) and make workbench 4 0.115 longer; its stand H stays.
2. **Carries' rerun** with both patches in: `chamber_carry_test`, `chamber_haul_test`, `pump_carry_test`, `band_carry_test`. All passed in WS3; the runner failed because files changed while it ran.
3. **Fingers' stock** by shelf at the mouth of aisle 7. Not started.
4. **The player's start** goes to x −8.6 to −6.6, z 1.4–3.4, with the head's stand. `SPAWN` in `workshop.gd` is Integration's.
5. **Arm cart's way and the crane for both arms** with the mast's last places. Not started. West glove stand: move 1 frees ground beside it; the mast's lead checks the view.
6. **Armour clamps' new place;** the old one lies on the chest's sinking stands.
7. **Into the game** when the coordinator says the booster jacket and the thigh plate are on main, then a fresh reviewer.

## Tools

In the session's scratchpad, `WS4/`: `sim.py` counts islands and gaps on paper by the game's own method, `run2.py` holds the moves, `pic.py` draws the picture, `stages.sh` counts stages in the game. `WS3/` as before: `queue.sh`, `kit/`; copy the kit into `game/workshop/tests/kit/`, apply both patches, run the three generators, never commit `harness.gd`.
