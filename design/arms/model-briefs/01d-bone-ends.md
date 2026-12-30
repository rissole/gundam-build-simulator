# Run 1d: the bone's ends

**Draft. Don't launch:** the numbers below were measured on the drawn solids, but no fresh agent has checked this page, the tool doesn't know the run yet, and `start.jpg` and `facts.txt` don't exist. The [handoff](../../game/handoff/swarm/AM1-handoff.md) says what to do first.

This brief is self-contained with the two shared pages that [README](README.md#what-every-run-shares) names. RUN is `arms_bone_ends`.

**What it is.** What the bone carries: the two halves of the shoulder ball, three lugs for the motors, two for the crane, the ring and ears for the pauldron, a junction box and the cap over the roll drive. Eight numbers, twelve pieces.

**Look.** `design/arms/images/arm-mix.jpg`, `design/arms/parts/bone-apart.jpg` (which part is where), `models/arms/output/arms_bone_box.jpg` (the same family), `models/chest/output/chest_base_mounts.jpg`. **One ordered pattern a part, the same bay repeated: no pocket just because there is room.**

| AR- | Part | Copies | Finish | Size, mm | Triangles | Drawn walls | Shape it as |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 164 | Ball half | 2 | Steel | 676 × 676 × 338 | 8440 (plain 5266) | shell 16, webs 14 | Cast bowl, ground outside. **All form is inside:** each of the six webs (14 thick, Z −75 to −125, radius 95 to 312) gets one long window and flares into hub and shell. A band inside the rim, with a boss at each of the three pins (radius 330, at 0°, 120°, 240°) |
| 184 | Cap | 1 | Frame | 594 × 594 × 355 | 3000 | 4, front disc 5 | Spun sheet. **The wall is 4 and stays 4:** no pocket. Form is pressed: two or three rings in the front disc and one bead round the barrel, pushed out up to 8 with the inside following |
| 171 | Pauldron ear | 2 | Frame | 470 × 245 × 128 | 2400 (442) | 28 to 38 | Forged bracket: a long pad with two bosses, one web, a foot with four screws. The web's two faces thinned between flanges, the pad waisted between its bosses |
| 170 | Bracket ring | 1 | Frame | 520 × 520 × 22 | 2400 (1490) | 22 | One channel round the +X face between two machined rims, broken only by the bosses and seats |
| 169 | Lifting lug | 2 | Ochre | 200 × 180 × 156 | 1660 (246) | plate 18 | Forged hook: a block 120 wide on a screwed plate, an I-section from both sides, gussets into the plate |
| 160 | Corner lug | 2 | Frame | 261 × 245 × 92 | 1760 (906) | saddle 22, cheeks 12 | Saddle over the box's corner, two cheeks to the eye. One window or one waist in each cheek, a boss round each screw |
| 161 | Middle lug | 1 | Frame | 251 × 251 × 92 | 1760 (914) | the same | As 160, with the same helpers |
| 174 | Junction tub | 1 | Frame | 190 × 150 × 96 | 1340 (830) | walls 8, floor 6 | Cast box: outside, a post at each lid screw and a pad round each gland |

## Faces that must not move

- **164: the outside is a ground ball, radius 338, that turns in the chest's socket. Nothing in it and nothing on it.** The joint face Z 0 stays flat and its outer edge sharp, so the finished ball shows no seam. Hub radius 100 outside, 70 inside, end at Z −235. Key slot X 60 to 82.5, Y ±10. The check doesn't know the socket.
- 184: mouth at X 200, five holes on radius 280 at X 217, drive opening Y ±120, Z −1280 and below. Closed in front by the disc X 535 to 540.
- 171: the pauldron's foot bears on X 300, Y 318 to 410. Thread sleeves at Y 360, Z −800 and −1160, their collars behind, X 254 to 262. Foot on the ring at X 172.
- 170: −X face on the bone. On +X the ears bear at |Y| 165 to 257, Z −900 to −1060, and five cap blocks at radius 246 (at 55°, 90°, 125°, 225°, 315°, 90° up).
- 169: **underside Z −860 flat and full:** the crane's tongs carry the arm there. The X 200 face meets the cap's rim.
- 160, 161: 62 clear between the cheeks, where the motor's rod eye turns. The motors swing past: nothing stands out over 2 here.
- 174: rim X 246 under the seal, floor X 150 on the bone, cavity as drawn.
- **Walls.** What is drawn stays as drawn. New pockets leave 8 on 164, 169, 170 and 171, and 6 on the saddles. The cheeks take no field: a window or a waist. The tub's and the cap's walls take no cut at all.

## In this run

- **Relieve:** 169, 170, 171. **Paint `K.Steel`:** the ring's rims, the ears' X 300 face, the eyes' faces. No `r.as_drawn`.
- **Outer edges,** one 45° facet: 5 on 171 and 169, 4 on 160 and 161, 2.5 on 170 and 174, 1 on the cap's front, 4 on the webs of 164.
- **Order:** 171 and look; 160, 161, 169, 170, 164, 184, 174. **Export at most 1500 KB.**

Rounds, evidence, pass and stop as in [run 1](01-bone-box.md#rounds-and-evidence), with this run's name and 1500 KB.
