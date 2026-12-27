# Run 4b: the spine's folded corners, shelves and ribs (group 11b, second part)

**Plain test shapes of all six passed, through the export too** (2026-12-26). Take the numbers, not the plain look: `work/boosters_spine_b/rough.jpg`.

Read [the chest's shared page](../../chest/model-briefs/README.md), then [runs.md](runs.md); with them this brief is complete. RUN is `boosters_spine_b`. Size: about 25 steps. **Robot axes:** X to the robot's right, Y forward, Z up.

What stands out of the spine's webs like branches and what folds round its corners ([webs, sides and front](11b-spine-box.md) are their own run). Shelves and ribs are tapped into the webs by hand and seen from every side until the side plates close over them; the corner plates stay in sight. The depth is **drawn: the forged frame the user chose.**
**The look:** view once `models/boosters/output/boosters_thrust_forged.jpg` and `models/boosters/output/boosters_cross_b.jpg`, both passed. Same hand, same weight.
**Where they go,** view once each: `design/torso/backpack/parts/spine-apart.jpg`, `design/torso/backpack/parts/spine-together.jpg`.

| BP- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 335 | Corner plate | 2 | Frame | 1020 × 193 × 190 | 2620 | Folded from plate 15 thick, one thickness, a rounded fold of 3 facets inside and out. On the slanting leg two panels, above and below the long hole: rails 12 and one slanting rib 10 proud, fields 4.5 deep between. Round the hole a turned-out rim 5 proud. Behind each panel one long field 4.5 deep |
| 340 | Rear corner plate | 2 | Frame | 1700 × 156 × 90 | 2480 | The same family, 12 thick and narrower: rails 12 proud, cross ribs at the height of the side plate's, one slanting rib a bay, six fields 3 deep; three behind |
| 336 | Spring shelf | 2 | Frame | 520 × 358 × 38 | 1700 | A bracket, 20 thick. Under it a boss round the rod cup's thread, five ribs 14 proud from it to tabs and corners, rails 18 along the edges, bays 5 deep. On top two fields 3 deep outside the spring's seat |
| 338 | Rib | 4 | Frame | 360 × 358 × 39 | 2000 | A plate, 15 thick, alike on both faces: a rim 12 proud round the window, six ribs 10 proud from it to the corners, fields 4 deep between. A small notch lets the web's front rail through |
| 334 | Wheel shaft seat | 1 | Steel | 156 × 156 × 28 | 1500 | Turned, its bore blind: spigot and seat stay. In the closed face a ring sunk 4, broken by a rib at each screw; six shallow scallops in the rim, two between each pair of screws |
| 337 | Rod cup | 2 | Ochre | 90 × 90 × 60 | 1100 | A turned cup, screwed down flush by its fine thread: 12 grip flutes round the free lower body, its bottom hollowed 5 deep with a broad rim |

## What makes it forged (335, 340, 336, 338)

- **Feet.** Each rib's foot is a true fillet of two facets, 5 to 8 radius, that runs round the rib's end and into its neighbour's. The boss of 336 and the rim of 338 flow into their ribs.
- **Tops.** Every rib and rail has a flat land with both edges broken 1.5 to 2. Rails stand above the ribs: keep that step.
- **Field corners** round, 6 to 10, in the triangles too.

## In this run

- **Relieve:** 335, 336, 338, 340.
- **Paint:** nothing. 334 is steel and 337 ochre as they start.
- **`r.as_drawn`** and **`r.plain`** aren't needed.
- 335, 340 and 336 have a right and a left: shape the right one, `finish()` makes the left. **338, 334 and 337 are their own mirror image: keep them so,** 338 also top to bottom.
- 340 stands edge on in the sheet: judge it by `run.py boosters_spine_b look 340`.
- **Order:** 336 and 338 first, then 335, 340, 334, 337.
- **Triangles** used by the test shapes: 335 702, 340 530, 336 880, 338 1,246, 334 1,116, 337 960.

## Numbers that passed, robot millimetres

On the slanting legs (u, Z), h out of the outer face; X and Y come from u and h with k = 0.7071:
335: X = 430 + k(u + h), Y = -1550 - k(u - h). 340: X = 463 + k(u + h), Y = -2322 + k(u - h).

- **335, outside,** floor h -4.5: (41, 13122) (117, 13324) (41, 13324); (133, 13051) (133, 13253) (57, 13051); (117, 13696) (41, 13898) (41, 13696); (57, 13969) (133, 13767) (133, 13969). **Behind,** floor h -10.5: u 26..146, Z 13030..13350 and 13670..13990.
- **340, outside,** floor h -3: (32, 13288) (81, 13680) (32, 13680); (94, 13132) (94, 13510) (47, 13132); (81, 13720) (32, 14180) (32, 13720); (47, 14360) (94, 13919) (94, 14360); (32, 14504) (81, 14768) (32, 14768); (94, 14400) (94, 14653) (47, 14400). **Behind,** floor h -9: u 30..104, Z 13125..13682, 13718..14362, 14398..14775.
- **336, below,** floor Z 13185, (X, Y): (418, -2275) (351, -2100) (348, -2100) (280, -2275); (437, -1988) (431, -1993) (393, -2097) (437, -2212); (276, -1805) (345, -1975) (379, -1986) (538, -1841) (538, -1805); (242, -1958) (310, -1995) (242, -1827); (242, -2262) (309, -2089) (268, -2018) (242, -2003). **On top,** floor Z 13197: X 250..440, Y -2282..-2115; X 250..525, Y -1960..-1800.
- **338, both faces,** floors Z 13663.5 and 13656.5, (X, Y): (502, -1920) (454, -1875) (313, -1875) (269, -1920); (242, -1897) (285, -1852) (285, -1717) (242, -1677); (318, -1580) (361, -1687) (376, -1685) (392, -1580); (427, -1594) (412, -1687) (446, -1710) (494, -1675); (526, -1697) (475, -1734) (475, -1845) (526, -1893).
- **334:** the sunk ring from radius 40 to 55, floor Y -1526, in three arcs from 12 to 108 degrees past each screw. Scallops: rods of radius 14 round radius 89.5, 40 and 80 degrees past each screw.
- **337:** flutes of radius 5 round radius 36.5, up to Z 13160; hollow radius 24, up to Z 13145.

## Traps

- **334, over the bore** (radius 35) only 6 of metal is left: cut nothing there. The rim is seat behind to radius 75: a deeper scallop fails.
- **336:** the clip bites its rear edge at X 480 to 523 behind Y -1950, 5 below the plate: no rail, no fillet there. The spring sits on top round (350, -2040) to radius 66.
- **338 and 336 butt flat on the web:** nothing of a rib nearer than X 235. Their tabs stay exact.
- **335, 340:** the short legs lie on front and side plate: leave their outer faces flat. The cross shaft and its collar go in through 335's long hole: the rim turns outward only, and stays off Z 13385 to 13460 along its outer edge.

## Done

`r.finish()` prints PASS for all 6, in at most 2 rounds after the first full sheet. Report as the shared page says.
