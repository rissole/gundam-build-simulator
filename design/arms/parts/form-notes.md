# Arm form run

The comparison uses the design solids and the five cameras of the chosen painting.
The first pass established the two folds. The next filled the intake and extended the guard.
The third buried the latch bank and closed the spine. The fourth checked the nested edges and cap. The last covered the rear screw rows.

| AR number | Drawing change | Plain outward planes in arm axes |
| --- | --- | --- |
| 683 | Fold over top and slope on unchanged screws | ±Y sides and +Z top turning towards +X |
| 724 | Open-backed cheek reaches f −430 and closes the shield corners | ±X flanks, ±X/+Y mitres and upper/lower slopes |
| 729 | Tapered back, covered races, heel rebate and shifted lower pivot | −Y back and closing slope |
| 730 | Trimmed cheek edges and two seats per side | −Y shield |
| 731 | Fold over shield with sloping ends and two screws | −Y brow, +Z top and ±X ends |
| 732, 733 | Longer cheek sweep and folded junction with shield | −X and +X respectively, turning towards −Y |
| 735 | New front and inside shell, hinge centres, slide beds and tracks | −X, +Y and three diagonal faces, including both slopes |
| 736 | New outer shell, keeper bed, guide return and intake seats | +X, +X/±Y bevels and their slopes |
| 739 | 100 mm mitred frame and four seats | +X land, inner and outer bevels towards ±Y and ±Z |
| 740 | Wide angled vanes with feet moved inwards | Dark blades |
| 741–745 | Unchanged drawings, clips moved to the mouth and latches under the seam | Steel and frame hardware |
| 748 | Nested sectors, track tabs, button seats and trim taps | ±Y, −X, short +X edges and four diagonals |
| 749 | Shorter shoe stem for concealed tracks | Bronze |
| 750 | Tapered shutter with internal races | +X and +X/−Z |
| 751 | Repositioned shutter button | Steel |
| 752 | Tapered apron and internal guide webs | +X/−Z |
| 753, 754 | Repositioned pickup and guide buttons | Steel |
| 758 new | Split wrist ring with ear caps | Radial ±X/±Y, flat ±X caps |
| 759 new | Removable latch slide | +X/+Y seam |
| 760 new | Keyed heel cover spanning the spine and bolt rows | −Y back |

The ring, slide and cover fit on pages 59–62. Unchanged hardware moves with its seats.
AR-723 retains its plain +Y plane and +Y/±Z slopes. AR-724 carries the corner returns.
The front reaches f 829 at t 3900, 96 mm inside the guide, then f 925 at 4035.
The first full-width sweep hit AR-723 by 23.5 mm at 140°. The rear guard overlaps the high rim.

Other differences from the picture

- The rear leaf begins at t 3720 below the guard. The top of the rear hinge relief is at 3846 to clear the fixed outriggers.
- The lower inner corner stays at e −660 at t 5314 to meet the 655 flange. The outer cheek closes to e 717.
- The outer skirt corner at t 4910 has a 355 cut instead of 309 for the recessed latch seats. The leaf ends with a 365 cut there. The lap is 19 mm on flats and 19.8 mm on bevels.
- The 255 mm shoulder fold spans |f| 695–950. A 450 mm fold intercepted AR-694/695 during approach to |f| 694.
- AR-750 carries a 340 × 26 mm red paint instruction. The comparison draws one material per piece so it omits the paint.
- Small clip feet and recessed entry holes remain for service. The brow returns to f −790 to clear AR-305/313.

## Verification

- shells_fit.py adds 21 withdrawal positions per service piece and ring half.
- armour_fit.py open_work expects 74 placements and 48 drivers with eight sliding parts after removal of six rim screws.
- whole.py includes shells.55–62 and orders 62 before the thumb operation. Its count assertion and print use 2406 pieces, 513 numbers, 495 pages and 23817 seconds.
- pauldron.py removes the old 683 MODEL entry and (683,2) flat-board fixture. Handed rejection remains.
- pauldron.py draw passed including 106 drivers, 168 poses and 133 arrival stations.
- lines_fit.py passed 29 elbow bends and the wrist restraints. lines_wrist.py passed 30 stations and 63 poses.
- shells.py draw passed 142 seats and driver paths, 23 swings, 21 latch positions, 23 slide stations, both stops, cover removal and kit assembly.
- form_look.py completed four quick comparisons and the final full-resolution sheet. Both kit drawings were regenerated.
- whole.py --write passed and refreshed both ledgers. The arm estimate is 9589 kg. The separately scheduled whole_fit.py was left to the caller.
- armour_fit.py passed 255 bend and roll combinations, 29 elbow routes per line, 63 wrist poses and both transport strokes. Hand clearance was 62 mm.
