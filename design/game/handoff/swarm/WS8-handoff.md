# WS8 · Hall floor on swarm/WS6

## Done

- `71fd91b9` fixes the stale FA-01 continuity reference. The author already uses bench edges. Regenerated foot content was identical. Both drives and the junction box now retain their offsets from the working spans within 5 mm, independent of the longer top.
- Blockout matched byte for byte. Checked homes, wedge crane ends, stage stations and look places. No other stale north-row targets found. The close A views belong to the south row.
- `ec984115` checks all 43 chamber identities and the single Bed model. Move 2 removed both chamber_tie and Tie at (3.25, .05, 3.255). The base, top, five webs and 36 stool bodies remain unchanged. Neither player nor load can hit the deleted strip. The hip collider covers visible beams and decks at z 3.9–4.9.
- `ee5c20ea` corrects the [walk](../../workshop-upper-body/hand-bench-floor.md) only. `c3d84cd4` corrects the [net count](../../workshop-upper-body/floor-budget.md). No equipment moved in WS8.

## Separate moves

Tested from main `3e46b473` in this worktree, restoring HEAD after each trial. Main `58472e63` has identical workshop files. Take the listed commits in order as file diffs excluding tests/layout_limits.json. Use project identity for fresh commits. Omit the mixed checkpoint, its reversal and old commit metadata.
Paths below are under game/workshop. Shared-file ranges are inclusive at `c3d84cd4`. Deletions refer to main. Take all other files in each listed diff. Tested extraction per commit with HASH replaced twice
`git diff --binary HASH^ HASH -- game/workshop models/workshop ':!game/workshop/tests/layout_limits.json' | git apply -C1 -`

1. Pallet rest 0.19 m · `eeccafd9` then `700c893b`. Apply together for 0.51 m between pallets.
   - assets/workshop-layout.json 7519–7556, 11821–11832, 27409–27457 changed lines. tools/author_workshop_blockout.py 53–56, 907–908, 1644–1646. tools/workshop_zones.py 310–311. tools/look_places.json 1613–1657.
2. Hip bed · `37dcd759`, `835a1e69`, `ec984115`. Keep chamber geometry, removal of the tie and ride test together.
   - Delete main assets/workshop-layout.json 26338–26354 and 36980–36989. tools/workshop_zones.py 301–302. tools/look_places.json 1553–1612.
3. Ankle rack 0.87 m east · `e39f7bde`.
   - assets/workshop-layout.json 6701–6740 changed lines and 6790–6803. tools/author_workshop_blockout.py 79–86, 1902–1907, 1916, 2025, 2049. tools/workshop_zones.py 326–327.
4. Benches · `1bce71c7`, `c87ba023`, `2e94fa7e`, `71fd91b9`. Take together for the bored top and matched solids. Independent of 1–3. Keep the future lane patch out.
   - assets/workshop-layout.json 10188–10233, 10341–10386, 19897–19982 changed lines. tools/author_workshop_blockout.py 611–612, 676–679.
5. Frame reservation · `80a547b0` only, tools/workshop_zones.py 113–115. The east stand already ends at x 6.20 without 2. The reservation starts at 6.22. Independent of 1–4 to keep floor free. Actual storage needs separate proof.

## Limits and evidence

- Main tests/layout_limits.json lines 15 and 20 start at 65 islands and 10 gaps, excluding two lift islands. Subtract 2 for move 1, 1 for move 2 and 1 for move 3. Only 2 deletes main lines 4–5 and takes gaps to 8. Keep the lift allowance unchanged.
- Measured file islands/gaps → fresh total with lift. Pallet alone 63/10 → 65/10, hip alone 64/8 → 66/8, rack alone 64/10 → 66/10. Moves 4+5 without 1–3 gave 65/10 → 67/10. Combined 61/8 → 63/8.
- All four trials and the restored floor passed test_workshop_layout, zone_register_test, workshop_smoke_test and equipment_clearance_test. Trials 1, 3 and 4+5 passed crane_ride_clearance_test including the cradle ride. Move 1 passed crane_ride_right_leg_test by console for the pallet.
- Move 2 passed hip_rig_look_test and chamber_ride_test. The shipped GLB passed chamber_check.py bed. Moves 4+5 and combined passed test_foot_sources and foot_build_content_test.
- Combined chamber_ride_test passed 104 checks. After restoration both fixture jobs and the ride timed out once, then all passed on targeted retry at unchanged limits. Routine budget warnings remain.

## Pictures and limits

- [Standing controls](../../workshop-upper-body/mast-control-walk.jpg) at z −6.78, eye 1.63. Left x 21.05 leaves 157 mm at the brace but the far chain crosses the rims. Right 20.90 gives clearer buttons with just 7 mm spare. First hits on both caps and both strands from each point, farthest 1.719 m within 2.35 m. Isolated RM1 meshes, no live targeting.
- Earlier [hip](../../workshop-upper-body/hip-bed-comparison.jpg) looks heavier empty and predates the crossbeam fix. Earlier [ankle](../../workshop-upper-body/ankle-rack-comparison.jpg) opens the west floor but hides more table. Neither is a fresh hall capture or approval.

## Next in order

1. Refresh hip-stands-front, hip-stands-empty, hip-stands-close, hip-stands and rack-ankle-cradle on main and trial before presenting choices.
2. Assemble selected diffs and verify the resulting count. Check ridden pallet travel and ring pickup from the remaining aisle.
3. Test live mast targeting at x 21.05. Prove both collars, hanger and stand together before occupying the reservation.

## Questions

Which of moves 1–3 should ship? Should the empty hip bed sink later? Both decisions remain open.
