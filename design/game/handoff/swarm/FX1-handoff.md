# FX1 · Core collision at stage start

## Done

- 303d3e9a checks enabled shapes on visible top-level builds and the presence of
  each expected solid piece on its carrier in the smoke test and stage fixtures.
  It inspects the live bodies without rebuilding them.
- af4ea4a3 limits the compound collision builder to fitted parts with a component
  identity. Equipment controls still draw and keep their targeting metadata.
- The original smoke test with the new assertion failed on “core missing solid
  for unowned mesh”. Direct staging reproduced the old stale-solids report.
  The probe at fresh startup and again at left_leg_build logged
  `enabled=5 compound=0 desired=4 ray=true`. Rebuilding gave 9 enabled.
- The five prepared context shapes already existed. The stale-solids helper
  counts only the fitted compound on this body. Core guide setup adds four
  PC-H16-CAPTIVE control meshes after the context is built. The old compound
  builder treated their source IDs as fitted parts and added boxes on rebuild,
  including save restoration. Now both starts and a rebuild give
  `enabled=5 compound=0 desired=0 ray=true` and no stale builds.
- The pre-fix probe found no visible top-level build without an enabled shape
  at any of 35 boundaries. Post-fix fixture logs passed the new checks for all
  35 distinct stage IDs across the named runs.
- Passed leg_armour_knee_input_test alone, workshop_smoke_test, nested_runtime_test,
  receiver_contract_test, core_crane_ends_test and empty_stands_test. The knee
  and late-stage runs warned over budget. No limits changed.
- The first pre-fix knee case passed but its runner flagged changed inputs
  because the probe was added during the run. Final runs had stable inputs.

## Pictures

None. Headless game code only.

## Not proven

The ray hit the stored core before and after. Walking through it and losing
player aim were not reproduced. The isolated runner loads a staged save even
when run alone. Direct staging bypasses that restore. No other order dependency
was observed. The stage sweep used successive boundaries, not 35 cold boots.

## Next steps

1. If pass-through recurs, capture the player's position and approach at the store.
2. Check the player sweep and aim ray there against the prepared context.

## Questions

Does any particular approach still let the player through the stored core?
