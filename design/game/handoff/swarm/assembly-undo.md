# Assembly undo and loose-part recovery

Requested for the Christmas swarm on 26 Dec 2026. Part 1 assigned to Game Integration in batch 33. See [Current shift](board.md#current-shift).
The player wants to reduce the work of building and testing undo for each
new component now that placements are constrained. The coordinator should
review this before the next major milestone and record the decision on the
[board](board.md#current-shift). Game Integration owns implementation.
Coordinate changes to shared tests and generators with EN3 and CP5.

## 1. Fix the power core ordering problem first

Reproduced on main at the controller and model level. Start at Power core
shell (`./play.command -- --stage=core_shell`). Fit the core inserts, open
the upper gantry and deliver and connect the prepared core before starting
the shell. The crane offers `core_store` and the backpack inserts are then
available. Leave the core inserts in place. Set PC-201 on the saddles and
fit PC-202. The rig now holds the shell. Even after all 29 pieces are
fitted, INSERT demands that the player undo the shell to fit the backpack
supports. The shell cannot be lifted by hand. The model reports valid ownership.

In `game/workshop/scripts/core_saddles.gd`, inspect `station_error`,
`_model_changed` and `_room`. A prepared core arriving at the rig moves
the shell to its stand, but a core already in the chest misses that handoff.
See also `module_supports.gd` and `service_crane.gd`.

Prefer requiring the shell's ready milestone before the prepared core
leaves storage. Check the current manual and any new core work first.
Apply the rule to forward pickup only. Keep return trips possible.
For saves already past pickup, provide a way to clear the rig with the
shell intact, including a partially built shell. If the core must remain
deliverable first, use that intact transfer for both orders.

Add a focused regression for the sequence above, normal shell-first delivery,
and a reload with both rails trapped. Prove the backpack inserts actually
fit and no part is lost. Keep this fix independently shippable.

## 2. Retire player Z once forward progress is safe

- Check new branches for additional dependencies. The December audit found
  sufficient stock across 2,228 slots and the manual model completed 1,026
  rows. This did not exercise every machine order or physical approach.
- Trace `desktop_input.gd`, `workshop.gd`, equipment undo handlers, the
  assembly model, generated data, controls, prompts and recovery reference
  pages. Replace any instruction requiring Z with a valid recovery action.
  Keep history used for progress, saves and machine operations.
- Preserve supported lift-off, unseating, releasing clamps and returning
  unfastened loads. Crane, foot, hip, leg and core equipment use
  `undo_supported`. Keep dependency, occupancy and retention protections.
- Remove dedicated Z tests and just the Z assertions in mixed tests. Keep
  identity, wrong-part refusal, independent order, save and recovery checks.
  Reconcile test inventory, active workshop rules, README and assembly skill
  guidance so future packets stop implementing Z. Record player text changes
  in the checklist.

## 3. Optional pause-menu recovery

Proposed for consideration. A Return loose parts action would let the player
recover inaccessible hand parts without reloading. Use the source lookup in
`workshop_save.gd` and restrict it to unowned loose items. Preserve held
items, pockets, installed parts, assemblies, trolley cargo, lift shelves,
hoist loads and machine state. Clear stale physics bodies and refresh stock
and cues. Test repeated use, exact identities and a save after recovery.

Today the manual can point to a matching loose part and E picks it up.
Below −3 m the part reappears beside its shelf. Saving and loading restores
loose hand parts to stock. Both fall recovery and reload were checked with
PC-202. Set-down assemblies can retain their saved position. Equipment
cargo has separate ownership. See `workshop.gd`, `component_interaction.gd`
and `manual_placement_guidance.gd`.

## Verification and handoff

Register new cases in `game/workshop/tools/test_inventory.py`. Use
`python3 game/workshop/tools/run_regressions.py --only` with the new cases
and relevant existing cases such as `core_build_content_test`,
`core_pages_lit_test`, `manual_order_test`, `slot_state_gate_test`,
`save_roundtrip_test`, `manual_placement_guidance_test` and `parts_trolley_test`.
The audit rerun exceeded the 60-second budget. Keep the order regression
small. Report mechanical evidence and player feedback separately. Once
triaged, move the dispatch reminder into the board and remove it from the plan.
