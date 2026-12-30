# Head interior export review

One camera before duplication. Hardware shared with armour is counted in its export. The page comparison below counts only interior and stand placements. Each picture link opens the run sheet. The last column lists part IDs above budget.

| Sheet | Acceptance | KB / limit | Shape faults | Over budget |
| --- | --- | ---: | ---: | --- |
| [head_inside](../../../models/head/output/head_inside.jpg) | Pass | 165 / 350 | 0 |  |
| [head_stand](../../../models/head/output/head_stand.jpg) | Fail | 346 / 650 | 2 |  |
| [head_frame](../../../models/head/output/head_frame.jpg) | Pass | 275 / 480 | 0 |  |
| [head_top](../../../models/head/output/head_top.jpg) | Pass | 143 / 300 | 0 |  |
| [head_latch](../../../models/head/output/head_latch.jpg) | Pass | 88 / 120 | 0 |  |
| [head_camera](../../../models/head/output/head_camera.jpg) | Fail | 422 / 600 | 12 | HD-648, HD-649 |
| [head_wiring](../../../models/head/output/head_wiring.jpg) | Pass | 142 / 190 | 0 |  |
| [head_bridge](../../../models/head/output/head_bridge.jpg) | Pass | 292 / 480 | 0 |  |
| [head_posts](../../../models/head/output/head_posts.jpg) | Fail | 902 / 740 | 28 | HD-511-R, HD-511-L |
| [head_rails](../../../models/head/output/head_rails.jpg) | Fail | 657 / 710 | 31 | HD-514, HD-523 |
| [head_saddles](../../../models/head/output/head_saddles.jpg) | Fail | 747 / 370 | 15 | HD-601, HD-602, HD-608, HD-647 |
| [head_lenses](../../../models/head/output/head_lenses.jpg) | Fail | 816 / 500 | 36 | HD-615, HD-616, HD-618, HD-621, HD-623, HD-624, HD-625, HD-627, HD-628, HD-629, HD-630 |
| [head_focus](../../../models/head/output/head_focus.jpg) | Fail | 406 / 310 | 25 | HD-606, HD-614, HD-620, HD-626, HD-643, HD-644 |
| [head_sensors](../../../models/head/output/head_sensors.jpg) | Fail | 419 / 510 | 22 | HD-652, HD-659 |
| [head_mast](../../../models/head/output/head_mast.jpg) | Fail | 380 / 470 | 18 | HD-663 |
| [head_finder](../../../models/head/output/head_finder.jpg) | Fail | 302 / 430 | 25 | HD-694 |
| [head_prism](../../../models/head/output/head_prism.jpg) | Fail | 356 / 310 | 16 | HD-677, HD-680, HD-681, HD-688 |
| [head_drawer](../../../models/head/output/head_drawer.jpg) | Fail | 501 / 480 | 26 | HD-711, HD-718 |
| [head_loom](../../../models/head/output/head_loom.jpg) | Fail | 180 / 300 | 15 |  |
| [head_hinges](../../../models/head/output/head_hinges.jpg) | Fail | 288 / 410 | 12 | HD-542 |
| [head_jaws](../../../models/head/output/head_jaws.jpg) | Fail | 262 / 400 | 19 | HD-557 |
| [head_arms](../../../models/head/output/head_arms.jpg) | Fail | 537 / 760 | 22 |  |
| [head_sills](../../../models/head/output/head_sills.jpg) | Fail | 847 / 750 | 19 |  |
| [head_socket](../../../models/head/output/head_socket.jpg) | Fail | 470 / 550 | 17 | HD-736, HD-737, HD-738, HD-742, HD-743, HD-748 |
| [head_leads](../../../models/head/output/head_leads.jpg) | Fail | 482 / 170 | 2 | HD-731, HD-747 |
| [head_signal](../../../models/head/output/head_signal.jpg) | Fail | 438 / 540 | 24 | HD-755 |
| [head_cards](../../../models/head/output/head_cards.jpg) | Fail | 167 / 310 | 20 |  |
| [head_inlet](../../../models/head/output/head_inlet.jpg) | Fail | 257 / 320 | 14 | HD-773, HD-775, HD-777 |
| [head_fan](../../../models/head/output/head_fan.jpg) | Fail | 358 / 400 | 17 | HD-785, HD-786, HD-794 |
| [head_bolts](../../../models/head/output/head_bolts.jpg) | Fail | 535 / 920 | 25 |  |
| [head_pins](../../../models/head/output/head_pins.jpg) | Fail | 185 / 420 | 12 |  |
| [head_rings_stock](../../../models/head/output/head_rings_stock.jpg) | Fail | 244 / 440 | 39 |  |

6 of 32 runs passed acceptance. 994 of 994 drawn placements exported. 0 missing, 0 unexpected.

The placement count compares the number of copies per subassembly, page and part ID. It excludes the faceplate and the second camera. The assembled [front and quarter views](../../../models/head/output/head_open.jpg) include both cameras and the swung HM2 skins.

Acceptance was repeated on a clean tree at f1322a8d. Shape faults count messages in the last modelling log for each group, so several may concern the same part. The 24 new groups use the provisional file sizes in [the inventory](9-stock.md). Their main failures are unchanged drawing surfaces, sharp edges and triangle counts. The stand fails on protected points at two seats. The camera cap meets its triangle limit but still fails on form and edges. See [the handoff](../../game/handoff/swarm/HD8-handoff.md) for the remaining work.
