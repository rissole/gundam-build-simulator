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
| Large shapes | Panels 3 to 6% big, bottom shell 3% long; closed drum 1 to 3% long | Docked ring 1% big; its bore 0.40 of its width, as the guide |
| Wrong size | Coils 6 to 9% big; heart's front end 23% short; rails about twice as deep; front pads larger and thicker | Nothing beyond the bolt seats below |
| Counts | 23 parts, 4 ring quarters, 6 pins | 4 coils, 4 leads, 8 slots, 4 dock bolts; **7 pins in HALF IN, not 6** |

## True proportions

Metres. "Along" is measured from the drum's nose end towards the rear ring.

| Item | Size and place |
| --- | --- |
| Drum | Ø0.84 × 1.60; nose plug Ø0.18 × 0.08 in front |
| Rear ring | Ø0.94 × 0.11, bore Ø0.38; four equal quarters, joints and notches on the diagonals |
| Dock bolts | Four, captive, at top, bottom and sides on radius 0.445. The rim there is only 0.05 wide, so each seat stays under Ø0.05 |
| Light slots | Eight, radius 0.225 to 0.275, 22° long, 19° to 41° either side of each dock bolt |
| Panels | Three of one shape, 86° each; bottom shell 101°. The only long seams are 40° below and 47° above level, each side |
| Rails | At 45° below level, out to radius 0.447 only; the near one 0.06 wide, the far one 0.04 |
| Heart | Ø0.36 × 1.30: front end 0.24, cell 0.78, lock end 0.28 with a dish 0.07 deep. Home, its back sits 0.04 inside the ring's rear face |
| Cage | Six flat bars, 60° apart, and three hoops, flush with the metal ends; amber glass Ø0.30 behind them |
| Pins | Six, 60° apart, sleeve then thinner rod, out to Ø0.80 |
| Coils | Four, Ø0.60 outside, Ø0.38 inside, 0.12 thick, centred 0.47, 0.79, 1.11 and 1.43 along |
| Nose cover | Flat plate 0.03 thick, a slice of the Ø0.60 nose disc |
| Loose bolts | 20: far panel 3 from inside; ring 8; near panel 3 in one row, 25° below level, 0.27, 0.80 and 1.33 along; rear pad 2; front pads 2 each. None on the lid, leads, rails, nose cover or nose disc |
| Pads | Two front, 0.20 × 0.11 at most, 0.035 proud, 0.32 to 0.52 along, across the upper seams. One rear, 0.16 × 0.21 × 0.02 |

The guide draws the heart's cell 0.80 and its front end 0.22. Use the numbers above. It draws the dock bolts
as raised heads; they are recessed. It leaves out the loose bolts, except the rear pad's.

## Must not change

- A plain smooth drum. Detail is cut in; only the two rails and two front pads stand out.
- The heart is the one bright thing: steady amber behind dark bars, no halo, no rays. Heavy, not magic. Before
  priming it glows only dimly, so leave it room to brighten.
- Off-white shell, gunmetal ring, rails and heart ends, copper coils. Ochre only on pins and pads.
- Docked: only the ring, its four bolts, the dim slots, the rear pad and the heart's back with its pins folded.

## Look choices made here

Made by the Look lead so the sheets could be drawn. The user can overrule any of them.

- **Dark picture panels** on the Heart page, so the glow reads. The page only; not a workshop or robot colour.
- **Cage of six flat bars and three hoops** round the cell.
- **Eight light slots** in the rear ring, two to each quarter.
- **Three thin dark straps on each coil,** inside the coil's own outline.
- **The heart's details:** pins as a sleeve and a thinner rod, the dish and its dark hub, the glass set behind the bars.
- **One small red bar** on the bottom shell's near side, as the style sheet allows.
- **The nose end is off-white** like the panels; only the plug is dark.

## Known errors

**Heart**
- **HALF IN has seven pins:** two up, a short one facing you, four down. There are six, 60° apart. Drop the second
  from the left in the lower four, and follow Power core for spacing.
- HALF IN shows no slots in the ring. The eight in DOCKED are right.
- The bottom shell's near rail is missing; its edge is painted off-white. It is dark metal, as in Power core.
- Cuts across the bottom shell and far panel look like joints. Each is one piece.
- The coil slots show one wall and a ledge. Each coil sits between two walls.
- The dock bolts' seats are painted about Ø0.09 and would break through the rim.
- DOCKED paints the slots nearly as bright as the pins. They are dimmer until priming.
- The dark block and frame round DOCKED are stand-ins. The chest sheets rule there.

**Power core**
- **Most painted bolts aren't real:** those on the lid, leads, rails, nose cover and nose disc, in the panels' corners, and
  any beyond two on a pad. The lid snaps shut on catches; leads and nose cover go in by hand. Use the loose bolts above.
- The nose cover is painted as a thick curved piece of shell. It is a thin flat plate.
- Extra grooves on the lid, near panel and closed views look like seams, and one cut makes the lid look like two
  pieces. The seams are only those above.
- The cage has round bars about 40° apart, five in view where the guide has three. Follow Heart.
- The bottom shell shows one thick rib for each coil. It has a pair of slot walls.
- REAR: folded pins are 30° out, one pointing straight up, and some slots sit on the joints. Follow DOCKED.
- Top and left ring quarters touch. The left one shows one slot of its two, and stray bolts sit on two outer rims.
- An ochre lug in the lock ring's centre looks like a seventh pin. The hub is dark. The dish is
  painted nearly flat.
- Rails, coils, front pads and the heart's front end are the wrong size (table above).

**Neither page shows** the eight loose bolts that hold the ring's quarters together and to the shell, the catches, the nose key, or the two rail widths.

## Still to settle in the core breakdown

1. **The pins cut the rear ring.** With the heart home, the pins as drawn sink up to 0.05 into the ring at its bore and
   clear it only beyond radius 0.32, so they cut it all the way round the turn. They must lean back more or start
   further back. Dishing the ring instead would run into the light slots.
2. **The pins don't fold flat as drawn.** A pin needs 0.28 to reach Ø0.80, and folded towards the middle each has about
   0.10 before neighbours touch. A solid pin can't fit. A sleeve and one sliding rod, 0.10 each, reach Ø0.70 at best. A second rod,
   a sideways fold, a deeper dish or a smaller hand circle would close the gap.
3. **Coil slots and ribs have no settled size.** The guide draws walls 0.023 thick with 0.002 clearance each side of the
   coil, and ribs 0.06 wide that just touch it. Those are drawing values only.
4. **No light reaches the slots.** Home, the cell ends inside the last coil, with 0.01 round the heart. The slots need their
   own glow, for example an amber lens in each. The guides fake it with a lit disc.
5. **Straps on the coils** need room inside Ø0.60 × 0.12, or notches in the slot walls. In the bore the heart leaves only 0.01.
6. **Three identical panels, three different fixings.** The near and far panels' bolt rows sit in different places, and the lid
   has catches and no bolts. One shared part would show every hole on the lid; otherwise they are different parts.
7. **The nose cover's outline.** The guide draws a 120° slice reaching the middle, 0.30 deep. `core_checks.py` cuts it straight
   across, 0.15 deep, clear of the nose plug.
