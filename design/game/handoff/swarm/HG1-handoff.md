# HG1 · Head A in the workshop data

On `swarm/HG1`. No new stock, shelf, page, stage or change to the ready head. Fitting the head to the robot stays parked.

- d2a5a089 took the design and models unchanged from 691d29ce, plus the two shared modelling helpers.
- c2aae74a built 75 fastener numbers in `models/hardware`. The hardware builder's closed mesh checks passed for 601 drawn seats before repeating the camera.
- 26248fce shares mesh measurements and file publication. Both chest JSONs and their GLBs still match byte for byte.
- 0f219423 added the author, 14 game GLBs and headless imports, web exclusion and on-demand loading. 33d246d4 added the checks.
- [Rest](../../../../game/workshop/assets/head/rest/head-rest.json) holds 1,281 pieces on 113 pages, the ready stand's 40 separately and HD-413 on the parked crest fitting. 410 numbers overall, 28 reused kinds.
- 773 seats have models. The 549 remaining slots have design bounds in `missing`, never a drawable substitute. The author prints every missing number and `--complete` fails until none remain.

## Picture and checks

- Local montage `game/workshop/.godot/HG1/HG1.jpg` beside `design/head/images/sheet-a.jpg`. Adapted `crown_sheet.py` to use the game GLBs, seats and motions. Stand hidden, parked crest nut shown.
- Front and quarter keep the broad stepped guards, narrow eyes and crest. The brow looks flatter, the eyes much dimmer. The game uses K.CoreGlow for K.CoreHot too. At 95° open the missing posts and bridge leave floating hardware and an obvious gap above the hub.
- The three requested suites passed. The stock loader opens neither head JSON nor meshes. The web exclusion was checked in configuration only. No playable flow, moving clearance, reach, storage, lift or user verdict.
- Branch review passed data and text rules, 13 generator checks and foot geometry. Ran its 29 selected cases separately, one at a time, including the three above and workshop smoke. All passed individually. cue_actuator timed out first, then passed alone at the unchanged limit. The wider run and retry exceeded the 60 s budget.
- Source caveats retained from HM6 include a trailing blank line in head_crest.py and a stale roof ledge table. The hardware save reported a missing relative texture and retained the packed image. Godot checked kit finishes on every game copy.

## HD1 export list

253 missing numbers. Bare numbers below take HD-, and ± means both -R and -L. Export in installed robot coordinates with part_id and instance_id. Avoid duplicating the pins, nuts and screws in `models/hardware/src/head_set.py`.

- Frame 504± 505± 506–508 509± 510± 511± 514 515± 516± 517± 518–521 523–524 R-16.
- Latch 542–543 545–546 549–560 562–563 566 568 B-008 R-10.
- Top 570–574 578± 579 581–582 584 585± 586–588 589± 590± 591± 592±. Bring the supports up 150 mm with the crown. Check 592 against the live ledge, 1221 × 630 × 126 mm versus 775 × 383 × 126 in top.csv.
- Camera 601–602 604–606 608–609 612–630 633–639 642–647 650–652 654 656–657 659 OR-150 OR-164 OR-169 R-113 R-19 R-38 R-78.
- Finder 661–664 665± 666–667 670–691 693–699 R-30. Also uses 620, 626, 659, OR-150, R-10 and R-38. HM6's model list omits this module.
- Bridge 701–705 706± 707± 708 709± 711–720 722–726 727± 728–729.
- Wiring 731–732 734 736–739 741–744 746–748 750–751 755–771 773–783 785–794 796 OR-080 R-08 R-75.

## Put a head page in the game

1. Take the revised drawings and exports. If the fastener drawings changed, rebuild with `blender -b --factory-startup -P models/hardware/src/hardware.py -- head`. Run `python3 game/workshop/tools/author_head_parts.py`. Never merge the generated JSON by hand.
2. Match `order` to build.csv. Use `slots`, `ways`, `waits` and `motions`. Unit 2 reuses the first camera's meshes 600 mm left. Add `robot_y` (15.40 m) to stand-seat Y for the robot. The floor is at −0.75 m.
3. Add build (sub, page) pairs to STOCK and rerun. Missing stock is refused. Add the new head-parts.json to Core.FILES, ensure the stock also has the shared kinds it references, move needed motions into play and update the inventory tests.
4. Plan storage and lifts, author manual objectives, regenerate layout, cards and lettering, import headless and commit imports. Test ways, access, handling and reload before play.
5. Run `python3 game/workshop/tools/run_regressions.py --only test_head_parts test_chest_parts core_parts_test`. Update the current empty-stock expectations as pages move.

## Carry and machines

Each record has kg and carry. Mesh volume where available, sampled design otherwise. Totals are estimates. The floor hoist takes drawings marked crane with floor hoist as their tool.

| Group | Pocket | Hand | Both hands | Hoist | Crane | Total kg |
|---|---|---|---|---|---|---|
| 113 pages, count / kg | 1020 / 26.5 | 195 / 479.5 | 55 / 1336.0 | 11 / 1158.2 | 0 | 3000.1 |
| Ready stand | 26 / 1.6 | 10 / 19.3 | 0 | 0 | 4 / 875.8 | 896.8 |
| Parked nut | 0 | 0 | 1 / 34.3 | 0 | 0 | 34.3 |

- Needs new support or controls at 1–2 (turn over the 452 kg base), 5, 8, 47, 49, 56 and 76–79 (hold assemblies or armour on the head stand), 86 (rivet gun), 93–98 (camera locks, folded mast and sliding bridge), 101 (stand power), 106–110 (support both hinged halves, catches and removable roof).
- Bench actions to design include fan spin 15, camera turn, iris, focus and power 24–38 and 80–85, catches 40–45 and finder aim, prism and swing 65–69. No machine work shipped here.

## Questions

- Renumber the guard's H-10020 flanged bolt and OR-150 seal? The chest has an ordinary screw and a smaller seal. Local keys are hd-flange-m10 and hd-seal-150. Other common numbers share kinds. Check N-20 and N-24 heights before using shared drawers.
- Reassign heavy hand loads before play? The design gives each 38 kg blade core one hand and the 142 kg mask both hands, with a hoist at hanging. Roof travel uses the 250 mm insertion offset in reverse after releasing the screws.
