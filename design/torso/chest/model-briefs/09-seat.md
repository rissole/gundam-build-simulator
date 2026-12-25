# Run 9: the pilot's seat, its belts and buckle

Read [README.md](README.md) first; with it this brief is complete. RUN is `chest_seat`. Size: about 40 steps.

The one piece of furniture in the robot: a tube frame with webbing, leather pads hung on it, a headrest on two posts that clicks up and down, and a five-point belt with a reel that locks when it is pulled hard. The player builds all of it on a bench, then sits in it for good. Think of a rally car's seat and an aircraft's harness.
**Where they go,** view once: `design/torso/chest/parts/seat-apart.jpg`.

## Parts

| CH- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 735 | Back pad | 1 | Leather | 704 × 390 × 264 | 1700 | The back, leaning. See Leather. The two hooks at its top, `Steel`, hang it on the frame: bent strip 4 thick with rounded ends |
| 734 | Seat pad | 1 | Leather | 390 × 386 × 64 | 1600 | The seat: a front edge rolled down, two side rolls, a dished middle, the leg strap's slot with a sewn rim |
| 737 | Bolster | 4 | Leather | 300 × 107 × 63 | 1000 | Firm roll beside hip and shoulder: a D in section, thicker in the middle than at the ends, one seam along it. Its two hooks behind are `Steel`, bent strip |
| 736 | Headrest pad | 1 | Leather | 240 × 179 × 64 | 1200 | Headrest: domed, a sewn border, its two hanging lips at the top left as they are |
| 730 | Headrest block | 2 | Frame | 72 × 68 × 62 | 1050 | Guide a post slides through, with a round barrel for the click plunger: cast, the barrel growing out of the block with a radius, a rib each side, a flat milled for the clamp screw |
| 717 | Corner lug | 2 | Steel | 104 × 89 × 33 | 1100 | Cast lug where two tubes meet at a corner, like a good bicycle's: two sockets with a thick lip each, metal webbed smoothly into the inner corner, bosses at the cross pins |
| 722 | Reel frame | 1 | Frame | 102 × 93 × 81 | 1020 | U of folded plate 5 thick for the belt's reel: rounded folds, bearing bosses pressed out round the shaft holes, the middle band of its back as it is, a pressed window above and below it, two ears |
| 725 | Ratchet wheel | 1 | Chrome | 41 × 41 × 5 | 480 | Twelve hooked teeth, all leaning the way the belt pulls; on the free face a turned recess between hub and teeth, three small holes in it |
| 726 | Weighted pawl | 1 | Bronze | 47 × 14 × 5 | 450 | One hooked nose that fits the ratchet's tooth, a round eye, a fat tail that is its weight |
| 741 | Strap guide | 1 | Chrome | 176 × 34 × 31 | 990 | Two smooth slots for the shoulder belts under one polished bar: everything a belt runs over has a radius of 5 or more |
| 742 | Tongue | 4 | Chrome | 50 × 34 × 3 | 480 | Belt tongue, 3 thick plate: rounded nose, the catch's window, a wide slot with rounded edges where the strap folds through |
| 744 | Buckle box | 1 | Frame | 88 × 88 × 21 | 1110 | Case of the buckle, thin walls and two screw posts: the four upright corners broken 3, up to 4 below the rim, a mouth for each of the five belts with a lip outside, ribs in the floor round the spring's seat |
| 747 | Release button | 1 | Ochre | 30 × 30 × 17 | 700 | Round button struck with a fist: dished top, an even milled edge of 24 teeth, 1 deep, on its upper half (the lower half slides in the cover), a stepped stem |
| 748 | Buckle cover | 1 | Steel | 88 × 88 × 3 | 640 | Pressed cover, 3 thick: a ring 3 proud from radius 24 to 30, a groove 1.2 deep from radius 34 to 39 round that, the two screw corners flat and countersunk. Its outline and its back stay: it lies on the latch plate |
| 707 | Pull bar | 1 | Ochre | 367 × 333 × 24 | 990 | Bar under the front edge that lets the seat slide: round grip with a rubber-like ribbed middle, flat arms with a pressed rib, eyes for the wire at the rear |

## Leather

734, 735, 736 and 737 are one saddler's work, foam in a cover, and the same saddler's as the cockpit's walls. **Look once** at `models/chest/output/chest_cockpit.jpg`, the brown pads; `PILLOW` and `def pad` in `models/chest/src/chest_cockpit.py` made them and may be copied.
- **A cushion is a curve from seam to seam,** never a flat top between cut lines: from the seam's middle it has risen by 2 after 5, by 4 after 10, by 5 after 18, by 6 after 30, and goes on rising to its crown. The first pads of the cockpit were tiles and went back.
- Cushions between sewn channels, 7 wide, 5 deep, round at the bottom, each cushion domed by 4 to 6. On 735 and 734 three channels run **up and down** the middle panel, 65 to 75 apart, with a border roll 55 wide at each side and at the front and top; seams of seat and back meet.
- A piped hem 6 round at the edge where front and back panel meet. All long edges round, radius 12 or more where the design's solid allows it: a broken edge of 2 is not a cushion. That corner may move further than the shared page says, but not where the start sheet is red.
- The back is a plain cover with the webbing behind it: `r.plain` for the one way it faces, on 734, 735 and 736, with a zip line or hem on it.
- No buttons, no diamonds, no logos.
- **Relieve** all four.

## In this run

- **Hand-size steel,** so crisp: 1 to 1.5 mm broken edges, seats turned bright. **Paint `K.Steel`** on the bores of 730 and 717 and the hooks of 735 and 737.
- **Relieve** also 730, 717, 722 and 744.
- **748:** `r.together(748, 'the latch plate goes in before the cover', 745)`, or the check thinks the plate comes in through it.
- 725 and 726 work together: draw them side by side once and see that the nose lies in a tooth. If the check says so use `r.together(726, 'its nose lies between two teeth', 725)`.
- **Order:** 735 and 734 with 737 and 736; 744, 748, 747 and 742; 717 and 730; 722, 725, 726; 741 and 707.

## Done

`r.finish(budgets={'CH-735': 1700, 'CH-734': 1600, 'CH-737': 1000, 'CH-736': 1200, 'CH-747': 700, 'CH-748': 640})` prints PASS for all 15, in at most 2 rounds after the first full sheet. Report as the shared page says.
