# Run 8: the stick and the pedals, fifteen small parts under the pilot's hands and feet

**Plain test shapes with the numbers below passed for all fifteen parts, export and all.** Take the numbers, not their plain look.

Read [README.md](README.md) first; with it this brief is complete. RUN is `chest_sticks_pedals`. Size: about 25 steps.

The pilot steers with his right hand and both feet. Two **pedals** turn on a shaft in the **centre bracket;** each pushes a small **cylinder** through a **fork,** its **tread** is studded on, the **heel plate** covers it all. The stick stands in a **yoke** between two **cheeks;** two spring-loaded **arms** bring it back to the middle, a **boot** closes the box, and two **grip halves** hold trigger and thumb button.
Everything here is seen from 0.5 m and built by hand: parts of a cockpit, not blocks. **Where they go,** view once: `design/torso/chest/parts/sticks-apart.jpg` and `pedals-apart.jpg`.

## Parts and the numbers that passed

Robot millimetres. Each part keeps the finish it starts in, no second one. A pocket is given at its mouth, its floor 2 smaller all round; +X means from the face that looks there.

| CH- | Part | Triangles | Shape and numbers |
| --- | --- | --- | --- |
| 786 | Pedal, 2 | 1900 | Cast plate with a hub. On its back two tapered ribs, X 142 to 150 and 170 to 178, 13 high at s 4, 11 at 120, 4 at 226, a cross rib 9 high at s 108 to 118. In front, under the tread, two fields 2.5 deep, X 118 to 150 and 170 to 202, s 72 to 196 |
| 796 | Tread, 2 | 800 | Ten grooves across the front, every 21 from s 15, 12 wide at the top, 6 at the floor, 2.8 deep of 6. The back stays flat with its four studs |
| 797 | Heel plate | 1020 | 3 mm sheet. Twelve raised bars on top, X ±28, 75, 117, 159, 201, 243, 18 wide at the foot, 12 on top, 4 high, Y 548 to 738. Grooves pressed from below failed, too thin |
| 783 | Centre bracket | 1400 | U-shaped casting. Three gussets 6 thick in each inner corner at Y 700, 752, 798, 16 along the floor, 26 up the cheek. Outside each cheek two pockets 3 deep: Y 764 to 800, Z 12694 to 12726 and Y 691 to 714, Z 12694 to 12742. Sole: two fields 3 deep, X ±(9 to 46), Y 754 to 800, not further forward |
| 794 | Fork, 2 | 960 | Fork ends cut back by 7 at the corners, better round about the pin (Y 787, Z 12698); both sides of the shank a pocket 2.5 deep, Y 745 to 760, Z 12691 to 12705 |
| 789 | Cylinder, 2 | 990 | A hexagon for the spanner, 16 to its corners, Y 590 to 618; the eye's end cut back by 6, better round about (Y 565, Z 12698). The rest is kept |
| 751 | Wall-side cheek | 1300 | Machined plate 10 thick. +X, 4 deep, (Y) (Z): (182, 226) (13064, 13115); (114, 186) (13106, 13141); (102, 137) (12987, 13036); (163, 206) (12987, 13000). −X, 4 deep: (182, 226) (13006, 13052) |
| 752 | Cockpit-side cheek | 1700 | The same plate, seen by the pilot. +X, 4 deep: (182, 226) and (74, 118), both (13064, 13115); (92, 130) and (170, 208), both (12986, 13000). −X, 4 deep: (182, 226) and (74, 118), both (13006, 13052) |
| 756 | Centring arm, 2 | 990 | Lever: a web from eye to shank, X 494.5 to 502.8, corners (Y, Z) (147, 13057) (174, 13064) (166, 13036) (156, 13036); a gusset behind the foot, X 490 to 496, (165, 13003) (182, 13003) (165, 13026) |
| 758 | Yoke | 1600 | The block's upright edges cut off by 9 above Z 13098; the tube turned down to 19.5 over X 434 to 460; the arm flares into it, X 471 to 480, (Y, Z) (131, 13066) (169, 13066) (159, 13030) (141, 13030), its foot cut back by 5 × 7 |
| 779-A | Rubber boot | 1560 | `r.as_drawn('779-A', 'a moulded bellows')`, only its edges are yours. **No new metal:** the stick's tube and the wire pass close on its way in |
| 774-A, 774-B | Right and left grip half | 1410 each | Two hollows for the fingers across the front, radius 14 about Y 351.5, Z 13375 and 13390. Six slanted grooves for the thumb on the flat side, every 7 from Z 13414, 3.4 wide, 1.6 deep, Y 307 to 333. A ledge under the hand, 3 out on every outer side, Z 13360 to 13363, faded out at Z 13366: higher, and it meets the lower screw |
| 775 | Trigger | 450 | Front hollowed for a finger, radius 14 about (Y 363, Z 13431), which leaves a lip at the bottom |
| 777 | Thumb button | 750 | Dished on top by a ball of radius 16, 1.2 deep; a groove round it, down to radius 6.3, Z 13464.5 to 13465.9 |

`s` runs up the pedal from its foot, `d` stands out of the face, both in mm:
```python
back  = lambda x, s, d: (x, 788.1+.1388*s+.9903*d, 12752.2+.9903*s-.1388*d)      # 786, away from the pilot
front = lambda x, s, d: (x, 778.2+.1388*s-.9903*d, 12753.6+.9903*s+.1388*d)      # 786, under the tread
tread = lambda x, s, d: (x, 775.6+.1388*s-.9903*d, 12778.2+.9903*s+.1388*d)      # 796, under the foot
```
Ribs and pockets were `build(('hull', corners in metres), r.parts[o.name].at)` with `r.join` or `r.cut`.

## Traps

- **774-B's bore:** the design draws it with ten sides, and the check then finds the half running into its M6 screw 6 before home. After `r.holes(o)` cut a round bore of radius **13.6** along Z from 13350 to 13397.5 at (X 400, Y 320). 14.1 moves kept points. 774-A doesn't need it.
- **774's halves close at X 400** and their inside is all pockets: shape nothing at X 390 to 410 but the finger hollows, which run across both and have to meet.
- **756** is made twice, face to face, the second turned round: no metal at Y under 147 below the eye, or one stops the other on its way in.
- **751 and 752:** pockets of both sides never lie behind each other, 2 would be left. The studs, bosses and the thin slots at (X 360, Y 122 and 178, Z 13075) stay clear.
- **Bare flats that made these pockets necessary:** 783's sole 90, 751 and 752 on −X 81.
- **Pinch and wear:** nothing sharp where hand or foot rests; the grip's outer edges round, in two steps rather than one.

## In this run

- **Order in each part:** `r.body(o)`, joins, cuts, `broken(o, c)` from `curved.py`, `r.holes(o)` last. `broken` with 2 on 774, 1.5 on 783 and 786, 1 on 751, 752 and 758, .8 on 756, 775 and 794, .5 on 777; none on 789, 796, 797 and 779-A. On 758 0.4 of 1.9 m stayed sharp, on 774-B 0.5 of 1.3: break those edges on the bare `r.body` before the cuts if you can.
- `r.relieve(751, 752, 783, 786, 794, 796)`.
- `r.plain(796, 'the whole back lies on the pedal', '+Y')`, `r.plain(797, 'the underside of one sheet, nobody sees it', '-Z')`.
- **Yours on top of the numbers:** round pocket corners on the castings 783 and 786, finer chequering on the grip instead of six plain grooves, a weld bead where 797's sheet meets its sides.
- **Where this run could stay a box:** the four sides of 774 seen from behind, 758's block, 794's shank. Look at each.
- **Order of parts:** 774-A and 774-B, 775, 777, 786, 796, 758, 752, 751, 783, 797, 756, 789, 794, 779-A.

## Done

`r.finish(budgets={'CH-786': 1900, 'CH-796': 800, 'CH-783': 1400, 'CH-758': 1600, 'CH-752': 1700, 'CH-751': 1300, 'CH-777': 750}, grow={'CH-786': .014})` prints PASS for all 15, in at most 2 rounds. Report as the shared page says.

**Coordinator,** from the root of the worktree `swarm/M3`, one Blender at a time: `start.jpg` and `facts.txt` in `models/chest/work/chest_sticks_pedals/` are drawn on this data (not in git). Each round `python3 models/chest/src/run.py chest_sticks_pedals`, then `run.py chest_sticks_pedals look 774 786` to see parts large.
