# Run S1: shelving, cabinets and drawer fronts

Read [README.md](README.md) first; with it this brief is complete. RUN is `S1`, your script is `models/workshop/storage.py`. Size: about 45 steps.

One system of slate steel storage for a whole parts hall, 1,300 part numbers in the end: posts every 0.80 m, one opening 1.80 m high between a plinth and a cap, and in it either shelves or a cabinet of drawers. Rows of 150, 225, 300 and 450 mm all divide that opening, so lines run straight along an aisle 13 m long. Think of a well kept instrument maker's store. Today it is cream boxes in a dark rack; the user has called the drawers ugly twice.

View the block-out once: run `rough.py -- S1` as the README runs a script, then open `models/workshop/work/rough/S1.jpg`.

## Models

| Model | Times in the hall | Size, m | Triangles | Block-out | Shape it as |
| --- | --- | --- | --- | --- | --- |
| `front_c` *first* | 170 | 0.369 × 0.294 | 340 | 252 | See Drawer fronts |
| `front_d` | 80 | 0.744 × 0.444 | 360 | 252 | The same, wide: its lower half is a shallow pressed field, or it reads as a door |
| `front_m`, `front_m2` | 630, 60 | 0.244 and 0.369 × 0.219 | 300, 320 | 188, 252 | The same |
| `front_h` | 540 | 0.144 square | 260 | 188 | The same, crisp at 0.4 m |
| `front_b1`, `_b2`, `_b3` | 4, 20, 48 | 0.573 × 0.272, 0.282 × 0.132, 0.1365 × 0.062 | 340, 320, 240 | 252, 252, 188 | The same three for the screw cabinet at the aisle's mouth. On `_b3` a low pull right under the card |
| `upright` | 330 | 0.09 × 1.95 × 0.588 | 700 | 464 | Post and side wall in one. The post, 50 wide, is a folded channel; its two edges fold back. **Its slots are real:** shelves and bars hang in them, so each of the 25 in `SLOTS` stays free as the check asks. The wall behind it is 5 thick and no more: two of the robot's braces need the width. So no beads: a folded front and back edge, and three small pierced holes a side at most. Foot: a bent bracket on a plate with two bolts |
| `bay_shell` | 320 | 0.80 × 2.10 × 0.60 | 180 | 104 | Three things in one mesh. Back: one large raised field, quiet, since parts are seen against it and in an empty bay it is all there is. Dividers and racks stand against that field, so it is true; the step round it is yours. Plinth: set back for toes, with a kick strip. Cap: a folded fascia with a lip below and a lip above; a name plate goes on its flat. Left and right ends are cut plain: they butt against the next one and the lines must run through |
| `end_panel_60` | 40 | 0.585 × 2.065, 21 thick | 220 | 164 | The row's end, first thing seen from the hall: a tray of folded sheet with corners folded in, six proud screws, one calm flat in the middle |
| `bank_body` | 1 | 1.20 × 2.10 × 0.45 | 220 | 100 | The screw cabinet's body, at the aisle's mouth: same plinth, sides and cap as a bay, and one dark sheet right behind the fronts that closes the gaps. A name plate goes on its cap |
| `cabinet_d`, `_c`, `_m`, `_h` | 75 | 0.79 × 1.80 | 140, 180, 220, 280 | 84, 120, 168, 228 | Only seen through the 6 mm gaps round the fronts: stiles, rails and posts that close them. Nearly right as it is. Rails with a front edge that catches light; nothing behind that a drawer would hit |
| `deck_80` | 300 | 0.795 × 0.06 × 0.58 | 230 | 176 | See Shelves |
| `deck_40`, `_160`, `_240` | 20, 110, 10 | 0.395, 1.595 and 2.395 wide | 200, 290, 350 | 164, 200, 224 | The same shelf in other widths, with a stiffener every 0.4 m |
| `clip_200`, `_114`, `_84` | 1,000 | for cards 200 × 100, 114 × 38, 84 × 28 | 90 | 80 | A card's holder for a shelf's edge: a plate, a lip folded round three sides, a tab that rises to a hook over the shelf's lip. The largest is higher than the lip: its lower half hangs free below it |

## Drawer fronts

What the player looks at most in this hall, from 1.5 m and then from 0.4.
- **One pressed sheet:** edges rolled back 25 deep with a rounded shoulder all round, corners closed, the field sunk 4 to 6 so that the rim catches the light on all four sides.
- **Card holder,** steel, above: a thin raised frame with a dark plate behind the card and, where there is room beside the card, a screw or rivet left and right. It must look right empty as well: many drawers are.
- **Pull,** graphite, below: the rounded bar on two feet of the paintings, with bent ends. Leave light between bar and sheet, or it reads as a black lump. Its outermost point lies 40 to 52 mm in front of the sheet's back, no further, and it never covers the card. The widths in `FRONTS` may shrink by a fifth, not grow.
- All eight are one family from one function; proportions change, thicknesses don't.

## Shelves

Parts stand on them for years, and the player looks down on two and up at the third.
- A folded tray turned over: top sheet, front lip 60 high with a rolled lower edge, side and back folds, two hat stiffeners you see when you look up at the highest one.
- A black mat lies in it with a narrow steel rim all round. Parts stand on the mat at y 0, and the check measures that plane.
- At each end two steel tabs hook onto the wall between the bays.
- The front lip's face is flat for the card holders. The corners are notched round the posts, as in the block-out.

## In this run

- Order: `front_c`, then all fronts; `upright`; `deck_80`; `bay_shell`; `end_panel_60`; `bank_body`; the rest.
- Put the hardware bank's three fronts beside the others on one `only` picture and check that the family holds.
- On the sheet look at the lines along the row: post, cap, rails and shelf lips must run through without steps or gaps.

## Done

`PASS S1, 23 models`, in at most 2 rounds after the first full sheet. Report as the README says.
