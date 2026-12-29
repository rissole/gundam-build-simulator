# HD10 head export checks

One camera before duplication. Changed compares the GLB bytes with 2a43a16f. Each row uses the group’s original file limit. The three camera castings use the individual limits in [the camera brief](8-inside.md). Shape counts are messages, including multiple failures on one part. Over budget lists triangle failures.

| Group | Changed | Acceptance | KB / limit | Shape faults | Over budget |
| --- | --- | --- | ---: | ---: | --- |
| [head_guards](../../../models/head/output/head_guards.jpg) | Yes | Pass | 1457 / 1500 | 0 |  |
| [head_bowl](../../../models/head/output/head_bowl.jpg) | Yes | Pass | 738 / 1500 | 0 |  |
| [head_rings](../../../models/head/output/head_rings.jpg) | Yes | Pass | 484 / 900 | 0 |  |
| [head_brow](../../../models/head/output/head_brow.jpg) | Yes | Pass | 421 / 900 | 0 |  |
| [head_crest](../../../models/head/output/head_crest.jpg) | Yes | Pass | 539 / 1200 | 0 |  |
| [head_face](../../../models/head/output/head_face.jpg) | Yes | Pass | 470 / 900 | 0 |  |
| [head_mask](../../../models/head/output/head_mask.jpg) | Yes | Pass | 690 / 1200 | 0 |  |
| [head_inside](../../../models/head/output/head_inside.jpg) | No | Pass | 165 / 350 | 0 |  |
| [head_camera](../../../models/head/output/head_camera.jpg) | Yes | Red | 428 / 600 | 12 |  |
| [head_stand](../../../models/head/output/head_stand.jpg) | Yes | Pass | 346 / 650 | 0 |  |
| [head_bridge](../../../models/head/output/head_bridge.jpg) | Yes | Pass | 292 / 480 | 0 |  |
| [head_frame](../../../models/head/output/head_frame.jpg) | Yes | Pass | 275 / 480 | 0 |  |
| [head_top](../../../models/head/output/head_top.jpg) | No | Pass | 142 / 300 | 0 |  |
| [head_latch](../../../models/head/output/head_latch.jpg) | Yes | Pass | 88 / 120 | 0 |  |
| [head_posts](../../../models/head/output/head_posts.jpg) | Yes | Red | 905 / 740 | 28 | HD-504-R, HD-504-L, HD-511-R, HD-511-L |
| [head_rails](../../../models/head/output/head_rails.jpg) | Yes | Red | 656 / 710 | 34 | HD-514, HD-523 |
| [head_saddles](../../../models/head/output/head_saddles.jpg) | Yes | Red | 346 / 370 | 15 | HD-601, HD-602, HD-608, HD-647 |
| [head_lenses](../../../models/head/output/head_lenses.jpg) | Yes | Red | 761 / 500 | 36 | HD-615, HD-623, HD-624, HD-625, HD-627, HD-628, HD-630 |
| [head_focus](../../../models/head/output/head_focus.jpg) | Yes | Red | 377 / 310 | 24 | HD-606, HD-614, HD-620, HD-620-T, HD-626, HD-643, HD-644 |
| [head_sensors](../../../models/head/output/head_sensors.jpg) | Yes | Red | 426 / 510 | 22 | HD-633, HD-652, HD-656, HD-659 |
| [head_mast](../../../models/head/output/head_mast.jpg) | Yes | Red | 370 / 470 | 25 | HD-661, HD-663, HD-667, HD-671, HD-675 |
| [head_finder](../../../models/head/output/head_finder.jpg) | Yes | Red | 287 / 430 | 28 | HD-685, HD-694 |
| [head_prism](../../../models/head/output/head_prism.jpg) | Yes | Red | 352 / 310 | 18 | HD-676, HD-677, HD-680, HD-681, HD-688 |
| [head_drawer](../../../models/head/output/head_drawer.jpg) | Yes | Red | 477 / 480 | 29 | HD-711, HD-712-R, HD-712-L, HD-715, HD-718 |
| [head_loom](../../../models/head/output/head_loom.jpg) | Yes | Red | 168 / 300 | 15 |  |
| [head_hinges](../../../models/head/output/head_hinges.jpg) | Yes | Red | 275 / 410 | 13 | HD-542, HD-543 |
| [head_jaws](../../../models/head/output/head_jaws.jpg) | Yes | Red | 247 / 400 | 19 | HD-557 |
| [head_arms](../../../models/head/output/head_arms.jpg) | Yes | Red | 521 / 760 | 22 |  |
| [head_sills](../../../models/head/output/head_sills.jpg) | Yes | Red | 819 / 750 | 22 | HD-585-R, HD-585-L |
| [head_socket](../../../models/head/output/head_socket.jpg) | Yes | Red | 472 / 550 | 17 | HD-735, HD-736, HD-737, HD-738, HD-742, HD-743, HD-748 |
| [head_leads](../../../models/head/output/head_leads.jpg) | Yes | Red | 480 / 170 | 2 | HD-731, HD-747 |
| [head_signal](../../../models/head/output/head_signal.jpg) | Yes | Red | 410 / 540 | 27 | HD-755 |
| [head_cards](../../../models/head/output/head_cards.jpg) | Yes | Red | 160 / 310 | 20 |  |
| [head_inlet](../../../models/head/output/head_inlet.jpg) | Yes | Red | 258 / 320 | 14 | HD-773, HD-775, HD-777 |
| [head_fan](../../../models/head/output/head_fan.jpg) | Yes | Red | 352 / 400 | 17 | HD-785, HD-786, HD-788, HD-794 |
| [head_wiring](../../../models/head/output/head_wiring.jpg) | Yes | Pass | 142 / 190 | 0 |  |
| [head_bolts](../../../models/head/output/head_bolts.jpg) | Yes | Red | 549 / 920 | 30 | L-08020, L-10020 |
| [head_pins](../../../models/head/output/head_pins.jpg) | Yes | Red | 190 / 420 | 17 | B-008 |
| [head_rings_stock](../../../models/head/output/head_rings_stock.jpg) | Yes | Red | 206 / 440 | 39 |  |

1155 of 1183 placements exported. The assembled pictures also use the remaining 28 design solids. 0 unexpected placements.


## Finishing faults

The table below groups the shape messages by part. The form check excludes
a plain bevel. On a part that has only flat stock and bearing surfaces, do
not add cosmetic recesses to meet it. A square edge may run through a seat.
Check the neighbour before cutting more material. HD-624 also has two bare
pocket floor messages. The triangle column above uses the stricter export
limits even when the shape check permits a larger drawing.

| Group | Form | Square edges |
| --- | --- | --- |
| camera | HD-648, HD-649, HD-658 | HD-648, HD-649, HD-658 |
| posts | HD-505-L, HD-505-R, HD-506, HD-507, HD-508, HD-510, HD-511-L, HD-511-R, HD-512, HD-513 | HD-506, HD-507, HD-508, HD-510, HD-511-L, HD-511-R |
| rails | HD-515-L, HD-515-R, HD-516-L, HD-516-R, HD-518, HD-519, HD-520, HD-521, HD-522, HD-523 | HD-515-L, HD-515-R, HD-516-L, HD-516-R, HD-518, HD-519, HD-522, HD-523 |
| saddles | HD-603, HD-604, HD-605, HD-607, HD-609, HD-610, HD-611, HD-647 | HD-603, HD-605, HD-611, HD-647 |
| lenses | HD-615, HD-617, HD-619, HD-622, HD-623, HD-624, HD-625, HD-627, HD-628, HD-629, HD-630 | HD-615, HD-622, HD-623, HD-624, HD-625, HD-627, HD-628, HD-630 |
| focus | HD-612, HD-613, HD-620, HD-620-T, HD-641, HD-642, HD-643, HD-644, HD-645, HD-646 | HD-612, HD-613, HD-620, HD-620-T, HD-641, HD-642, HD-643, HD-644 |
| sensors | HD-634, HD-635, HD-636, HD-638, HD-639, HD-640, HD-650, HD-651, HD-654, HD-656, HD-657, HD-659 | HD-635, HD-636, HD-638, HD-656, HD-657, HD-659 |
| mast | HD-662, HD-663, HD-664, HD-666, HD-667, HD-668, HD-669, HD-670, HD-671, HD-672, HD-674, HD-675 | HD-662, HD-666, HD-668, HD-669, HD-671, HD-675 |
| finder | HD-685, HD-686, HD-690, HD-691, HD-692, HD-693, HD-693-C, HD-693-M, HD-695, HD-698, HD-699 | HD-685, HD-686, HD-690, HD-695, HD-698, HD-699 |
| prism | HD-676, HD-678, HD-679, HD-680, HD-682, HD-683, HD-684, HD-687, HD-688 | HD-676, HD-678, HD-680, HD-688 |
| drawer | HD-709, HD-710, HD-711, HD-712, HD-713, HD-715, HD-716, HD-717, HD-718, HD-727, HD-729 | HD-710, HD-711, HD-712, HD-713, HD-715, HD-716, HD-717, HD-718, HD-727 |
| loom | HD-720, HD-721, HD-722, HD-725, HD-726, HD-728 | HD-722, HD-725, HD-728 |
| hinges | HD-544, HD-545, HD-546, HD-549, HD-550, HD-563, HD-566, HD-568 | HD-544, HD-546, HD-566 |
| jaws | HD-551, HD-553, HD-554, HD-555, HD-556, HD-558, HD-560 | HD-551, HD-554, HD-556, HD-560 |
| arms | HD-570, HD-573, HD-574, HD-579, HD-580, HD-582, HD-583 | HD-570, HD-573, HD-574, HD-579, HD-582 |
| sills | HD-584, HD-586, HD-587, HD-588, HD-589, HD-590, HD-591 | HD-584, HD-586, HD-589, HD-590, HD-591 |
| socket | HD-733, HD-734, HD-735, HD-736, HD-738, HD-740, HD-743, HD-744, HD-745, HD-748 | HD-733, HD-738, HD-748 |
| leads | HD-750 | HD-750 |
| signal | HD-757, HD-758, HD-759, HD-760, HD-778, HD-779, HD-781, HD-782, HD-783 | HD-757, HD-758, HD-759, HD-779, HD-781, HD-782, HD-783 |
| cards | HD-763, HD-764, HD-765, HD-766, HD-768, HD-769 | HD-763, HD-764, HD-765, HD-766, HD-768, HD-769 |
| inlet | HD-770, HD-771, HD-772, HD-774, HD-775 | HD-770, HD-774, HD-775 |
| fan | HD-786, HD-787, HD-789, HD-790, HD-791, HD-792, HD-793, HD-795, HD-796 | HD-786, HD-791, HD-792, HD-795, HD-796 |
| bolts | H-04016, H-06008, H-06010, H-06012, H-06070, H-08020, H-08060, H-10020F, H-10030, H-10040, H-10065, H-10100, H-12050, H-16060, L-06006, L-06008, L-06010, L-06012, L-06016, L-06020, L-06025, L-06045, L-08016, L-08040, L-08045, L-10020 | L-06045, L-08040, L-10020 |
| pins | C-12030, C-12040, D-03012, D-06014, D-08110, D-1040, D-12030, G-10008, N-08, N-16, N-20, N-24019, P-3016 | N-08, N-16, N-20, N-24019 |
| rings_stock | OR-080, OR-1502, R-08, R-10, R-113, R-16, R-19, R-30, R-38, R-5012, R-75, R-78, W-08, W-10, W-24 | OR-1502, R-08, R-10, R-113, R-16, R-30, R-38, R-75, W-08, W-10, W-24 |
