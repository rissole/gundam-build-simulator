# Booster shells and nose

These runs share the placement, material and export rules in [runs.md](runs.md).
Use the booster axes from [groups.csv](groups.csv), in metres in Blender. X goes
across the booster, Y forward and Z up from the axles. The piece table there
gives the counts and hands. Keep the [contact faces](contacts.csv) in place.

The scripts take a run name. Each run builds one connected mesh per drawing,
then creates all the installed copies in one booster with the original part IDs
and page assignments. Use the cleaned source and checked GLB from the same run.

```
blender --background --factory-startup --python-exit-code 1 --python models/boosters/src/armour.py -- boosters_shells_a
blender --background --factory-startup --python-exit-code 1 --python models/boosters/src/nose_shapes.py -- boosters_nose_a
```

Change the last letter for another batch. One run at a time. A failed run can
also write files. Require the final PASS. Both scripts call the standard check,
`blend_clean.py` and the exporter. They skip the optional picture sheet.
The armour script also accepts drawing numbers after the run name for a check
without saving.

## Armour

The [shell drawings](../parts/shells.md) own placement, travel, catches,
screw holes and the outline. Leave the 9 mm panel lines and 18 mm runner
groove open. The 4 mm ivory sheet follows the pressed fields on both faces.
Keep the raised field edges within the envelope. The long ribs and joint
strips are dark metal. All dimensions below are millimetres.

| Run | BP drawings | Form and bearing faces |
| --- | --- | --- |
| shells_a | 650, 650-F, 651, 652, 653, 664 | Raised centres on the narrow side fields. The front scoop clears the axle at radius 520. The grip cup passes through the corner. Keep both mouths of the chamfered 900 × 160 window clear for the tray. Eleven dark louvres, solid back. |
| shells_b | 654, 655, 656, 656-F, 647, 647-F | Stiffen the leading edge around the fin stud. Leave the inside flat at the foot. Seat the bottom edges in the two lips and run the bridges up to the sleeve walls below their bores. |
| shells_c | 657, 658, 659, 660, 661 | Legs clear the bend strip on entry. The long wing of 660 carries the upper rib seat. Keep the folded return continuous above the diagonal. |
| shells_d | 662, 663, 643, 644, 645, 646 | Preserve the folded ends, grip cups and second tray seat. The ribs have raised stiffeners clear of claws, tube sockets and screw lugs. |
| shells_e | 641, 642, 641-F, 642-F, 652-G, 652-T | Keep the middle joint clear of the lower ribs. The groove has a separate liner. The tongue is made in its one installed hand. |

## Nose

The [nose drawings](../parts/nose.md) own the tenon and key seats, collar,
wiring, pivot axes, lifting-eye slot and cage. The ochre cheek and intake
frame stay separate from the ivory skins.

| Run | BP drawings | Form and bearing faces |
| --- | --- | --- |
| nose_a | 591, 599, 596, 601, 602, 603 | Pocket the floor and arch between the post seats. The side ribs keep their stringer slots. Roll the elbow in three continuous 3 mm sections from a rounded rectangle to a circle, preserving clip lands, the sensor bore and the eight-screw throat flange. |
| nose_b | 605, 606, 607, 611, 624, 625, 626 | Recess the grille rails and keep the back against the bird screen. Taper the vane between the two tongues. Cut alternating shallow channels within the existing louvre sweep. Keep cheek relief clear of both screws and of the cap on its way in. |
| nose_c | 617, 618, 620, 621, 622, 623 | The two unequal sides follow the leaning roof. Fold each crown over its return under the separate end sheet. Keep screw lands, eye slot and arch seats clear. |
