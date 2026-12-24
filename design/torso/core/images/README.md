# Power core concept sheets

2026-12-25 · **Look packet, ready for the user, not yet approved.** Both sheets are usable with the
errors listed below. Where a sheet and its guide differ, the guide is right.

Order of authority: the dock table in [backpack and power](../../backpack-and-power.md) and
[the core's direction](../direction.md) for numbers, the guide pages for shape, place and count, the
sheets for surface and light, the [turnaround](../../../visual-design/turnaround/README.md) for the
overall look.

| Sheet | State | Rules |
| --- | --- | --- |
| [Heart](heart.jpg) · [guide](guide-heart.jpg) | Use | The glow, the cell and its cage, copper, dark metal, and the docked rear view |
| [Power core](power-core.jpg) · [guide](guide-power-core.jpg) | Use | Which 23 parts exist, how the pins are spaced, and off-white, metal and ochre in daylight |

`python3 design/torso/core/images/p01_guides.py` redraws the guides (Pillow only). [notes.md](notes.md)
is the image run's own account; this page replaces its pass and fail marks.

## Measured against the guides

| | Power core | Heart |
| --- | --- | --- |
| Labels | All 19 right and within 4 px; subtitle set wider | All 10 right and within 4 px; subtitle set wider |
| Large shapes | Panels 3 to 6% big, bottom shell 3% long; closed drum 1 to 3% long, and as slim as the guide in FRONT (1.59 to 1) | Docked ring 1% big; its bore 0.40 of its width, as the guide |
| Wrong size | Coils 6 to 9% big; heart's front end 23% short; rails about twice as deep; front pads larger and thicker | Nothing beyond the bolt seats below |
| Counts | 23 parts, 4 ring quarters, 6 pins | 4 coils, 4 leads, 6 pins, 8 slots, 4 dock bolts |

## True proportions

Metres. "Along" is measured from the drum's nose end towards the rear ring.

| Item | Size and place |
| --- | --- |
| Drum | Ø0.84 × 1.60; nose plug Ø0.18 × 0.08 in front |
| Rear ring | Ø0.94 × 0.11, bore Ø0.38; four equal quarters, joints and notches on the diagonals |
| Dock bolts | Four, captive, at top, bottom and sides on radius 0.445. The rim there is only 0.05 wide, so each seat stays under Ø0.05 |
| Light slots | Eight, radius 0.225 to 0.275, 22° long, 19° to 41° either side of each dock bolt |
| Panels | Three identical, 86° each; bottom shell 101°. The only long seams are 40° below and 47° above level, each side |
| Rails | At 45° below level, out to radius 0.447 only; one 0.04 wide, one 0.06 |
| Heart | Ø0.36 × 1.30: front end 0.24, cell 0.78, lock end 0.28 with a dish 0.07 deep. Home, its back sits 0.04 inside the ring's rear face |
| Cage | Six flat bars, 60° apart, and three hoops, flush with the metal ends; amber glass Ø0.30 behind them |
| Pins | Six, 60° apart, sleeve then thinner rod, out to Ø0.80 |
| Coils | Four, Ø0.60 outside, Ø0.38 inside, 0.12 thick, centred 0.47, 0.79, 1.11 and 1.43 along |
| Pads | Two front, 0.20 × 0.11 at most, 0.035 proud, across the upper seams. One rear, 0.16 × 0.21 × 0.02 |

The guide draws the heart's cell 0.80 and its front end 0.22. Use the numbers above.

## Must not change

- A plain smooth drum. Detail is cut in; only the two rails and two front pads stand out.
- The heart is the one bright thing: steady amber behind dark bars, no halo, no rays. Heavy, not magic.
- Off-white shell, gunmetal ring, rails and heart ends, copper coils. Ochre only on pins and pads.
- Docked: only the ring, its four bolts, the dim slots, the rear pad and the heart's back with its pins folded.

## Look choices made here

Made by the Look lead so the sheets could be drawn. The user can overrule any of them.

- **Dark picture panels** on the Heart page, so the glow reads. The page only; not a workshop or robot colour.
- **Cage of six flat bars and three hoops** round the cell.
- **Eight light slots** in the rear ring, two to each quarter.
- **Three thin dark straps on each coil,** inside the coil's own outline.
- **The nose end is off-white** like the panels; only the plug is dark.

## Known errors

**Heart**
- Pins fan two up and four down. They are evenly spaced, 60° apart: follow Power core.
- HALF IN shows no slots in the ring. The eight in DOCKED are right.
- The bottom shell's near rail is missing; its edge is painted off-white. It is dark metal, as in Power core.
- Cuts across the bottom shell and far panel look like joints. Each is one piece.
- The coil slots show one wall and a ledge. Each coil sits between two walls.
- The dock bolts' seats are painted about Ø0.09 and would break through the rim.

**Power core**
- **Bolts are painted on the lid, the nose cover and the nose disc.** None of those has any: the lid snaps shut on catches
  and the nose cover slides in. The near panel has three, in one row, not one in each corner.
- **FRONT paints the nose end dark.** The loose parts beside it are right: off-white.
- The closed views have extra grooves that look like seams. See the seams above.
- The cage has round bars about 40° apart, five in view where the guide has three. Follow Heart.
- The bottom shell shows one thick rib for each coil. It has a pair of slot walls.
- REAR: folded pins are 30° out, one pointing straight up, and some slots sit on the joints. Follow DOCKED.
- Top and left ring quarters touch. The left one shows one slot of its two, and stray bolts sit on two outer rims.
- An ochre lug in the lock ring's centre looks like a seventh pin. The hub is dark.
- Rails, coils, front pads and the heart's front end are the wrong size (table above).

**Neither page shows** the eight loose bolts that hold the ring's quarters together and to the shell, the catches, the nose key, or the two rail widths.

## Still to settle in the core breakdown

1. **The pins cut the rear ring.** With the heart home, the pins as drawn sink up to 0.05 into the ring at its bore and
   clear it only beyond radius 0.32, so they cut it all the way round the turn. They must lean back more or start
   further out. Dishing the ring instead would run into the light slots.
2. **The pins don't fold flat as drawn.** Each must be a sleeve with a sliding rod, and even that is too long: the dish
   gives 0.10 from rim to hub, and a pin needs 0.28 to reach Ø0.80. Two 0.10 lengths reach Ø0.66 at most. Choose a sideways
   fold, a third length, a deeper dish or a smaller hand circle.
3. **Coil slots and ribs have no settled size.** The guide draws walls 0.023 thick with 0.002 clearance each side of the
   coil, and ribs 0.06 wide that just touch it. Those are drawing values only.
4. **No light reaches the slots.** Home, the cell ends inside the last coil, with 0.01 round the heart. The slots need their
   own glow, for example an amber lens in each. The guides fake it with a lit disc.
5. **Straps on the coils** need room inside Ø0.60 × 0.12, or notches in the slot walls.
