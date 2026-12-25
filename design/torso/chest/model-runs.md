# The chest's models: what needs Astra and what doesn't

For Modelling. Every part number of the chest, sorted once by [model_runs.py](parts/model_runs.py); run it again after a part number is added.
Shapes, sizes, holes and places are exact in `parts/NAME.py`, with pictures beside them; joints and jobs in `parts/NAME.csv`. The look is on [the direction page](direction.md).

<!-- sorted: written by parts/model_runs.py -->
| Kind | Part numbers | How |
| --- | --- | --- |
| Plain hardware | 150 | One script from the number itself: screws, washers, nuts, pins, rings, seals, bearings |
| Made by script | 593 | 6 scripts, below, from the kit's own solids |
| Astra | 280 | 18 runs, below |
| **All** | **1023** | |
<!-- /sorted -->

## Astra runs, in the order the player meets them

One `.blend` each. These are castings, armour, padding, grips and mechanisms the player handles and looks at closely; the kit only blocks them out.

<!-- runs: written by parts/model_runs.py -->
| # | File | What | Types | CH- |
| --- | --- | --- | --- | --- |
| 1 | `chest_base_mounts` | Castings of the base; the rubber mount and its latch | 15 | 106, 107, 110-R, 113-R, 115-R, 118-R, 131, 132, 301, 304, 308..310, 313, 314 |
| 2 | `chest_skeleton_neck` | Rib joints, spine ends, lifting brackets, the neck's flange, spoke and foot | 15 | 201, 204-R, 205-R, 207-R, 211, 214, 222, 224, 226-R, 243, 252-R, 283, 355, 356, 361 |
| 3 | `chest_wheels` | Drive housing, wheels, tyres, brake, brackets | 15 | 401, 411..413, 418..420, 423, 426..428, 434..436, 451 |
| 4 | `chest_dock` | Cradle, bow, rear ring, shutter and nose socket, the cable end | 15 | 151..153, 157, 158, 162, 170..174, 176, 199-A, 199-B, 199-C |
| 5 | `chest_sealed_a` | Sealed things of the dock, shoulders and cockpit | 23 | 179, 180, 184, 195, 196, 198, 198-B, 421, 425, 462, 465, 478, 522, 532, 542, 582, 584..586, 823, 830, 839, 849 |
| 6 | `chest_shoulder` | Shoulder socket: rim, petals, crown, ring, bridge | 15 | 801, 805, 811..814, 821, 822, 831, 833..835, 838, 841, 842 |
| 7 | `chest_cockpit` | Cockpit corners, fan, lamp, handles, padding | 15 | 455, 456, 468, 477, 501, 511, 531, 533, 535, 541, 571, 575, 577, 579, 583 |
| 8 | `chest_sticks_pedals` | Pedals and their bracket; stick, boot, both grip halves | 15 | 751, 752, 756, 758, 774-A, 774-B, 775, 777, 779-A, 783, 786, 789, 794, 796, 797 |
| 9 | `chest_seat` | Pads, headrest, belt reel, buckle | 15 | 707, 717, 722, 725, 726, 730, 734..737, 741, 742, 744, 747, 748 |
| 10 | `chest_door_screens` | Door skin and pad, latch, hinges; the screens' latch and corner | 15 | 611, 612, 620..623, 626, 628, 631, 637, 653..656, 671 |
| 11 | `chest_sealed_b` | Sealed things of the seat, sticks, door, screens, intake, hatch and front | 17 | 638, 659, 661, 665, 673, 676, 749-A, 771, 776, 863, 879-E, 885-A, 894-A, 894-B, 897, 906-B, 919-J |
| 12 | `chest_front` | The right half's armour, rail hook, hatch fittings (the left half is mirrored by script) | 15 | 907, 908-R, 909-R, 910-R, 911-R, 912-R, 913-R, 914-R, 915-R, 916-R, 917-R, 918-A, 919-F, 919-H, 920-R |
| 13 | `chest_intake` | The right intake's ochre frame and filter drawer (the left ones are mirrored by script), vanes, catches | 15 | 852, 853, 857..859, 862-R, 864-R, 868, 869, 873-R, 879-K, 981-R, 982-R, 983-R, 984-R |
| 14 | `chest_fan_opener` | The fan and its motor; clutch and gear carrier of the hatch's opener | 15 | 870..872, 876, 877, 878-A, 878-B, 878-C, 879-A, 879-B, 879-G, 879-H, 879-J, 885-E, 887-A |
| 15 | `chest_hatch` | Hatch armour, both handles, catch, hinge arm | 15 | 881-A, 881-B, 881-C, 881-D, 884, 888-R, 892-A, 892-B, 892-C, 893-A, 893-B, 893-C, 895-A, 895-B, 896 |
| 16 | `chest_top_backs` | Roof, collar, right back plate's skins, hook arm (left skins by script) | 15 | 929, 930-R, 931-R, 932-A, 932-B, 933-A, 933-D, 938, 939-R, 940-R, 941-R, 943, 992-R, 993-R, 994-R |
| 17 | `chest_belly` | Belly, panel and cover skins; catch, spring drum, hooks | 15 | 951-A, 951-B, 951-C, 964-R, 970-B, 971-R, 972, 973-A, 973-D, 973-E, 974-A, 977-A, 977-G, 978-A, 978-B |
| 18 | `chest_core_frame` | Core frame round the core's door: ivory skins, gunmetal plates, window rims, clamp bar, hanger, cover key (left skins and plates by script) | 15 | 321, 323-R, 325..327, 330, 333, 334, 335-R, 338, 343-R, 344, 345-R, 346, 347 |
<!-- /runs -->

- **Not all at once:** runs 1 to 5 carry the first playable stretch, from the empty lift to First light.
- **Keep exact:** holes, threads, bores, mating faces and the origin. Between them Astra is free within the look: draft, ribs, rounded corners, cast texture, wear.
- **Armour** (12, 15, 16, 17, 18) must match the approved outside; plates that aren't quite flat are folded along a diagonal in the kit. Give those runs the approved picture.
- **Sealed things** (5, 11) are small housings with a plug, a label plate and a lamp or a shaft; one style for all.

## Scripts

One Blender script reads the kit's solids (`Piece.add`, `Piece.cut`), joins and cuts them, and bevels the edges by size. Five small generators replace the solids where the kit draws a stand-in.

<!-- scripts: written by parts/model_runs.py -->
| Script | What it needs | Count | CH- |
| --- | --- | --- | --- |
| Mirrored lefts | The right one, mirrored | 71 | 110-L, 113-L, 115-L, 118-L, 120-L, 125-L, 133-L, 204-L, 205-L, 206-L, 207-L, 226-L, 241-L, 252-L, 323-L, 335-L, 343-L, 345-L, 367-L, 502-L, 601-L, 700-L, 702-L, 802-L, 827-L, 848-L, 862-L, 864-L, 873-L, 888-L, 908-L, 909-L, 910-L, 911-L, 912-L, 913-L, 914-L, 915-L, 916-L, 917-L, 920-L, 930-L, 931-L, 939-L, 940-L, 941-L, 942-L, 952-L, 959-L, 960-L, 964-L, 971-L, 975-L, 976-L, 981-L, 982-L, 983-L, 984-L, 985-L, 986-L, 987-L, 988-L, 989-L, 990-L, 992-L, 993-L, 994-L, 995-L, 996-L, 997-L, 998-L |
| Cables, straps, wires | Swept along a line: section, line, ends | 34 | 190..193, 193-F, 194, 464, 466, 467, 469, 524, 544, 674, 675, 688, 721, 729, 738..740, 749-B, 778-A, 778-B, 778-C, 798, 824, 829, 846, 847, 879-D, 894-C, 906-E, 906-H, 958 |
| Springs | Coil: wire, diameter, turns, ends | 22 | 175, 178, 306, 311, 348, 424, 494, 610, 705, 727, 746, 757, 764, 768, 793, 860, 882, 886-D, 957, 970-C, 973-C, 976-R |
| Toothed | Gears, pinions, racks: teeth, size, bore | 14 | 407..410, 486-B, 486-C, 615, 616, 770, 788, 885-B, 885-C, 885-D, 889-B |
| Round | Turned: outline, bore, keyway, cross holes | 162 | 130, 140, 154..156, 159, 160, 177, 189, 193-D, 193-E, 197, 198-C, 198-E, 261, 262, 284, 302, 303, 305, 322-A, 322-B, 329, 340..342, 349-G, 358, 368, 372, 403, 405, 406, 415..417, 422, 431, 433, 452, 474, 480, 481, 485, 488, 489-B, 491..493, 495..498, 523, 534, 543, 561, 607, 619, 624, 625, 627, 629, 630, 632..636, 639..641, 660, 662, 677, 704, 706, 708, 710..716, 719, 723, 724, 728, 731, 733, 754, 755, 760..762, 765, 767, 769, 773, 779-B, 782, 785, 787, 790..792, 795, 807..810, 815, 816, 818, 820, 826, 828, 832, 836, 837, 840, 843, 855, 861, 867-A, 867-B, 874, 879-C, 879-L, 883, 886-A, 886-B, 886-C, 886-E, 887-B, 887-C, 898, 906-A, 906-C, 906-D, 906-G, 918-E, 919-K, 926, 927-B, 934-A, 934-B, 946, 947, 954, 955, 965, 966, 969, 970-D, 970-E, 973-B, 977-E, 977-F, 977-H, 978-E |
| Flat and straight | Plates, bars, channels, strips: the solids and holes of the kit with a bevel | 290 | 101..105, 108, 111, 112, 114, 116, 117, 119, 120-R, 121..124, 125-R, 126..129, 133-R, 134..139, 161, 163..169, 181..183, 185..188, 193-B, 193-C, 198-A, 198-D, 199, 202, 203, 206-R, 212, 213, 221, 223, 225, 227, 231..236, 241-R, 242, 244, 251, 271..273, 281, 282, 312, 324-A, 324-B, 328, 331, 332, 336-A, 336-B, 336-C, 336-D, 337-A, 337-B, 339, 349-A, 349-B, 349-C, 349-D, 349-E, 349-F, 349-H, 351..354, 357, 362..366, 367-R, 371, 373..375, 414, 453, 454, 457, 458, 461, 463, 471..473, 475, 476, 483, 484, 486, 486-A, 487, 489, 489-A, 490, 499, 502-R, 503..510, 512, 513, 521, 551..559, 572..574, 576, 578, 581, 601-R, 602..606, 608, 609, 613, 614, 617, 618, 651, 652, 658, 663, 664, 666, 667, 669, 670, 681..687, 700-R, 701, 702-R, 703, 709, 718-A, 720, 732, 743, 745, 759, 766, 772, 779-C, 779-D, 781, 784, 802-R, 803, 804, 806, 817, 819, 825, 827-R, 844, 845, 848-R, 865, 866, 887-D, 889-A, 890-A, 890-B, 890-C, 891-A, 895-C, 901, 902-A, 902-B, 902-C, 902-D, 903..905, 906-F, 906-J, 907-S, 918-B, 918-C, 918-D, 919-A, 919-B, 919-C, 919-D, 919-E, 921..925, 927, 928, 933-C, 935, 936-A, 936-B, 937-A, 937-B, 937-C, 937-D, 942-R, 944, 945-A, 945-B, 945-C, 948, 952-R, 953, 956, 959-R, 960-R, 961..963, 967, 970-A, 974-B, 975-R, 977-B, 977-C, 978-C, 978-D, 978-F, 978-G, 979-B, 985-R, 986-R, 987-R, 988-R, 989-R, 990-R, 995-R, 996-R, 997-R, 998-R |
<!-- /scripts -->

- **Springs** are drawn as plain tubes in the kit: take length and diameter from there.
- **Teeth** are drawn as a few blocks or a plain disc: tooth counts are in the sub-assembly's page.
- **Look first:** render each script family once on a sheet before making the rest. If a visible plate looks like a plain box, move it to the nearest Astra run.

## Not settled

- Whether scripted beams and channels look good enough beside the cast parts; the big ones the player stands next to are CH-101, 102, 202, 221 and 227.
- Threads: modelled on large screws the player winds in by hand, or a normal map throughout.
