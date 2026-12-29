# CP6: the chest after its base

Branch `swarm/CP6`, from main `1c620b21`. Goes on from [CP1](CP1-handoff.md) (how the base's pages are written) and [CM1](CM1-handoff.md) (how a kind gets its shelf).

## The pages up to the end of the skeleton
484 pieces. All of them are stocked, on shelves or racks, already: no shelf is missing. H hand, T parts trolley, F floor hoist, C crane. A number is pieces.

| Slice, stage | Pages, in order | Missing |
| --- | --- | --- |
| **1 Cockpit mounts** `chest_mounts`, 132 | On the workbench, one mount: base 3, rubber 4, latch body 4, slide and jaws 5, flag and cap 6, pull ring 2 and its first pull, cone 5 and the test stud. The other three the same, or by Swap. Then on the lowered base: 4 mounts, 16 deck screws. All H | Test stud, a small tool |
| **2 Ribs and spine** `chest_ribs`, 80 | Rib feet 8 (F 4, H), spine header 14 (C 2, H), leaning ribs 8 (T 4, H), knees 12 (F 4, H), rear forks 4 (C 2, H), spine foot 17 (C 1, H), column 17 (T 2, F 1, H) | Crane trips to the lift when it is down |
| **3 Shoulder beam** `chest_beam`, 66 | On two floor stands: beam 14 (C 1, F 3, H). Over to the ribs by crane, wedges 2, rib caps 8, front ribs 10 (C 2, H), beam back 14 (F 2, H), backpack rails 18 (F 2, H) | **Floor stands, no model**; lifting bar and straps |
| **4 Top frame** `chest_frame`, 42 | Band floors 2 (C), top bands 14 on the stands (C 2, H), bands on 2 (C 2 units, H), cable line (pull), brackets 12 (F 4, H), front rail 10 on the stands (F 2, H), rail on 2 (C 1 unit, H) | The hoist's strap |
| **5 Skeleton closed** `chest_covers`, 72 | Rib covers 12, rail blocks 12, backpack pads 20 (T 2, F 2, H), lifting posts 16 (C 4, then wound), spine covers 12 (T 2, H) | |
| **6 Neck box** `chest_neck`, 36 | On the trestles: nest 9 (F 5, H), top and flange 4 (C 2, H), flange screws 4, spoke 2 (C 1), ring nut 2 (wind), foot and key 4 (T 1, H), walls 11 (C the nest, F 1, T 2, H) | Trestles and shoes as something to build on; lifting bar |
| **7 Neck on** `chest_neck_on`, 56 | Tray 3, side plates 22 (F 2, H), foot up 8 (C, twice), cover 3 (turn), strap 3, front key 3, cable line (pull), window 6, over to the lift (C 1 unit), neck screws 8 | |

- **Neck last, not first.** The design's default order builds it on the bench before the ribs, but nothing waits for it until the spine covers are on ("bench work can be done at any time before it is needed"). So the chest grows on the lift first.
- The front ties (14 pieces) wait for the cockpit's ride in, as designed: not in this packet.
- **Models:** the lifting bar is finished on `swarm/R1` and not yet in the game. Every magnet and eye place of the skeleton and neck holds on main's final models (`eyes_on_models.py`).
