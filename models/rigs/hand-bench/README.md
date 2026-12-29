# Hand bench

The bench a robot hand is built on at the arm mast: [design](../../../design/game/rig-redesign/hand_cart.md).

| File | What |
| --- | --- |
| `spec.py` | Writes `spec.json`, places, rooms and free ways, from the design. Run it again when `AWAY` changes, then build and check again |
| `brief-bench.md` | The modelling brief for structure, covers, rails and mat |
| `check_bench.py`, `solids.py` | Checks the finished models through all their motions |
| `look.jpg`, `blocks.jpg`, `blocks-arm.jpg` | Finish to match; plain blocks for size |
| `spec_palm.py`, `brief-under.md`, `brief-side-arm.md`, `check_palm.py` | The same three for what holds the palm: under the table, slotted plates, side arms. `spec_palm.json` also lists every pad and path |

## Complete bench

Use the [game table](integration.md) for budgets, local pivots, motion and kit attachments. Fit slots in place of plain covers. From this directory, run each job separately.

```sh
blender -b --factory-startup --python-exit-code 1 -P sheet.py
# Compare output/together.jpg with look.jpg before checking.
python3 -B inventory.py
blender -b --factory-startup --python-exit-code 1 -P check_palm.py
blender -b --factory-startup --python-exit-code 1 -P check_posts.py -- --faults
blender -b --factory-startup --python-exit-code 1 -P check_together.py
cd ../../../design/game/rig-redesign
python3 -B hand_cart.py
python3 -B hand_sight.py
python3 -B hand_way.py .41 .91
```

The sheet shows the left hand, then block screws, first finger and seated thumb. The last strip hides the fingers to show the shoes at the seating stop in reverse release order. The player hangs the thumb with shoes already shut. Robot parts without matching exports use design surfaces without cutouts.

`assembled.py` poses the actual bench exports together. `check_together.py` adds triangle intersections, sight rays and projected floor bounds to the design checks. It uses the design Python interpreter for hall layout and walking. It checks both trips against design stock and the available hand and finger GLBs, with rails and mat fixed to the hall. The ±25 mm offsets test clearance to surroundings, outside the rail constraint. Separate design checks retain loads, bores and contacts. Surface intersections alone cannot exclude containment, unsampled motion or elastic deflection. The old stands and broadside approaches in the floor report remain negative examples.
