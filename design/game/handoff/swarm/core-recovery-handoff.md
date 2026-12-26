# Power core recovery

Resume from [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery)
and [Current shift](board.md#current-shift) in the main checkout.
Game Integration, `swarm/core-recovery` from `7fdfacab`, part 1 of
`design/game/handoff/swarm/assembly-undo.md`. The coordinator records the
reviewed commit and CI run on the board.

The Core delivery chapter in `game/workshop/assets/manual-chapters.json`
already waits for the shell. The coils can wait until later.
`scripts/module_supports.gd` now requires the shell's `ready` milestone
for pickup from storage. `scripts/service_crane.gd` checks the receiver's
start rule even with the route already selected and again before lifting
at the source. This covers undo after engaging magnets. A load in transit
can still land or return. New refusal “Finish the core shell first.”

In `scripts/core_saddles.gd`, a core already in the chest leaves its stand
free for the shell. The usual support transfer runs on load or when the
second rail goes on. A bare rail still comes off by hand. The stand can
hold a partial build through the change to backpack inserts. Keep the
stand until the prepared core is retired. Save format, stock, manual,
Z and the pause menu are unchanged.

Headless checks in `game/workshop/tests/` covered early pickup, undo after
magnet engagement, return with a part removed and shell-first delivery.
`core_recovery_test` reconstructs older snapshots from the real delivery
and earlier stock, reloads through the save reader, checks ownership
and fits backpack inserts with E. `core_crane_ends_test` checks the
physical return. Also checked `core_shell_input_test`, `core_pages_lit_test`,
`core_build_content_test`, `crane_policy_test`, `hip_order_freedom_test`
and `test_review_rules`. No rendered review or player feedback.

Next, check the pushed commit with `game/workshop/tools/ci_result.sh`
and independently review the branch. The coordinator owns shared docs
and the merge. Player undo retirement remains deferred.
