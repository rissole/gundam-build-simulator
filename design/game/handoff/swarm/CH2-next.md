# After CH2: what others need from the chest

The chest is designed from single pieces in 20 sub-assemblies: 3,848 pieces, 862 part numbers, 486 pages, about 10 hours before walking. Start at [the direction page](../../../torso/chest/direction.md), then [the interfaces](../../../torso/chest/parts/README.md).
`python3 design/torso/chest/parts/whole.py fit` runs each sub-assembly's own check (every piece against its own sub-assembly, on its way in and in place), then checks the sub-assemblies against each other, what each finished unit rests on, plugs, screw tips and cable clips, and rewrites the tables on the direction page. It takes some minutes. Each `NAME.py` run alone also rewrites its CSV, and `front`, `top`, `backs` and `dock` test their finished unit's way in only there, so after a change run that `NAME.py`, then this, then `model_runs.py`.

**Open: 15 of the 20 checks fail, and so does `whole.py fit`.** The kit used to miss overlaps of up to 3 mm; it now sees everything over 1.5 mm. That showed about 45 places inside sub-assemblies, all 2 to 5 mm; none between them. Not yet sorted into real clashes and planned squeezes that need a line in `fits`. Run `NAME.py` for the exact spots.

- **base:** leg shoe CH-110 on its M20 screw; pin D-16250 past ledge rail CH-116; seal CH-139 against a seated wheel.
- **dock:** shoulder cable CH-193 on neck cable CH-194; rail chairs CH-162 on ring CH-157/158; nose arms CH-170 against their screws (perhaps only the order of that test).
- **sockets:** sensor lead CH-824 on CH-823. **wheels:** spacers CH-403 and CH-405 into their bearings. **cage:** rear pad CH-576 on roof lead CH-544.
- **floor:** M16 washer over its screw; drive cable CH-466 on corner CH-455; release wire CH-469 on beam CH-453.
- **seat:** tongue CH-742 into buckle CH-744; crush rings CH-711 past each other; pad CH-734 and lock CH-743 past lap strap CH-738.
- **sticks:** springs CH-757 on arms CH-756; M6 screw into sector CH-770. **pedals:** bushes CH-787 into brackets; heel plate CH-797 on CH-784; pushed pedal CH-786 on CH-782.
- **door:** hinge bushes CH-627 past each other. **screens:** rubber buttons CH-660 through fan and back plates.
- **intake:** link bar CH-864 on vane arms CH-857 at every angle, on its pins and past the arms; vanes at 70 degrees on wall CH-856-D; wall CH-856-C past rail CH-854-B; catch springs CH-860 past vane CH-858; magnet drum CH-876 on key CH-875; wires CH-879-D on motor cap CH-877.
- **hatch:** back plate CH-895-A on tube CH-887-D. **front:** face plates CH-913 and CH-914 rubbing past strips CH-918-D.
- **belly:** hang studs CH-969 in rib and strap; glide buttons CH-954 in the skins; pins D-08045, strap CH-958 and spring CH-970-C on their way in; catch CH-973-A on CH-971; cover rib CH-978-C on stud CH-978-E.

**Next**

- **Modelling:** [what needs Astra and what doesn't](../../../torso/chest/model-runs.md): 17 runs in the order the player meets them, and the script families. The briefs themselves are not written yet.
- **Look:** the hatch's roller sits about 50 mm lower than in the approved picture, because it would hit the chest's own roller when open; a small lamp in the hatch's lower recess and dark notches beside the roller are new. Flat armour quads that
  weren't flat are folded along a diagonal, a faint crease. 26 mm of yellow pull strap shows under the belly plates, with thumb tabs beside the top one.
- **Workshop:** drawers by kind for 120 or so kinds of screws, washers and pins; racks for members up to 2.9 m; three rolling stands for armour, with clamps that hold a plate while the player turns its cams or screws; the clamps come off and also hold track arms, column head, neck pad and C-bridge at the lift and bench; a crane sling for the beam's back plates; a door stand open on both faces, two low stands for the cockpit's floor; a removable sling set;
  new hand tools: round gauge with a power lead, test stud, wooden test ball, grease pump, small gas bottle.
- **Integration:** finished sub-assemblies should merge into one object; a page is one idea, 1 to 24 pieces. Pages, waits and refusals are in the `NAME.py` files, the default order in `whole.csv`. Pairs (mounts, sockets, sticks, side screens, intakes) are built
  in more than one pass there, so a page can come up twice.
- **Head and arms:** nothing changed at the neck and shoulder. The shoulder's locating pins are fitted with the socket's four bolts.

**Not proven anywhere:** strength, weights and balance; hand room; how anything feels; crane swing; soft parts, springs and cables while they move; the arm, intake fan and hatch on one breaker.
**The kit's drawings** don't show holes and let thin frame lines through finished armour.
