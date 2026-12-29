# HP1 · Robot's eye
## Done on swarm/HP1
- d212ca0b8 regenerated joined head data, stocked 78 numbers in existing aisle six banks and added cards, stage head_eye and chapter (139 pieces, 16 pages).
- 3e83a266d deferred meshes, hung the foot on stand C of Workbench 2 and built pages 1–7 with pin, table, worm and iris controls.
- 2fb32827f added pages 8–13 including a separate board until the rods join it and a moving focus drive.
- 92fa2ebde added lamps, signal board, cap, Test with gaze and aperture cycle, Store and supply to the aisle six shelf, including reload. Text and questions are in the playtest checklist.
## Evidence
The head_eye fixture passed 122 checks. Stage picker, manual objectives, walk and completion passed. Shelf aim passed with 13 wrong, unchanged.
Named headless input cases covered every page in sections with earlier parts supplied. Each passed under 60 s after splitting the worm out. Storage passed five checks.
Three cue walks passed with 11, 7 and 5 reloads. All three exceeded 60 s. They predate final lighting and shelf fixes. Detailed tables are in `$SWARM_SCRATCH/HP1/cue-{1,8,14}`.
The table counts objective rows. Each sampled fit reported 1 of 1 or 2 of 2. Controls are separate.

| Page | Work | Rows | Cue |
|---|---|---:|---|
| 1 | Camera foot with its lock pin | 8 | lit, lift |
| 2 | Turning table | 6 | lit, turn |
| 3 | Worm drive | 10 | lit, wind |
| 4 | Saddle | 3 | lit |
| 5 | Lens tube and three glasses | 7 | lit |
| 6 | Eight iris leaves | 2 | lit |
| 7 | Slot ring | 3 | lit, close |
| 8 | Iris motor | 3 | lit |
| 9 | Front barrel and the big glass | 8 | lit |
| 10 | Camera picture board | 5 | lit |
| 11 | Rods and yoke | 5 | lit |
| 12 | Focus drive | 11 | lit, focus |
| 13 | Camera housing | 3 | lit |
| 14 | Ring of lamps | 8 | lit |
| 15 | Signal board | 4 | lit |
| 16 | Camera rear cap, and a first look | 5 | lit, run, store |

## Pictures
- `$SWARM_SCRATCH/HP1/HP1.jpg` compares Blender views of the exported pieces with `design/head/parts/camera-together.jpg` and `design/head/images/sheet-a.jpg`.
- `$SWARM_SCRATCH/HP1/eye.png` shows the unpowered eye. The barrel, pins and slotted frame read well. The housing is paler, the glass darker and less blue and the ring peach. Colours approximate workshop materials.
- `$SWARM_SCRATCH/HP1/leaves.png` shows the fan. Adjacent leaves separate less clearly than in `design/head/parts/camera-apart.jpg`.
## Open checks and next steps in order
1. HD10 to check HD-645 iris cable (44.12 mm against 13 mm) and HD-734 clamp half (20.30 mm). All 1,322 pieces have models. Byte comparison passes but author_head_parts.py --check --complete stays red on dimensions. Four of five head author tests passed.
2. Check routed HD-693 finder cables 002 and 003 against the first variant. These two sizes fail core_parts_test. Keep the limits. Regenerate after model corrections.
3. Coordinator to capture eye-start, eye-lift, eye-turn, eye-wind, eye-close, eye-focus, eye-run and eye-running from game/workshop/tools/look_places.json. Inspect small targets, clipping, halo, hot core and iris visibility in Godot.
4. Coordinator to run the merge checks including parts hall and web exclusion, then independent review and continuous player trial. No full run, web build or player verdict here.
## Questions
- Does the running eye visibly meet the player’s gaze through the glass? The iris uses interpolated motion. No inverted optical image is simulated.
- Is direct transfer from Store to the reserved shelf acceptable? It frees the bench without a carrying trip.
