# After CH2: what others need from the chest

The chest is designed from single pieces in 20 sub-assemblies: 3,848 pieces, 862 part numbers, 486 pages, about 10 hours before walking. Start at [the direction page](../../../torso/chest/direction.md), then [the interfaces](../../../torso/chest/parts/README.md).
`python3 design/torso/chest/parts/whole.py fit` runs each sub-assembly's own check (every piece against its own sub-assembly, on its way in and in place), then checks the sub-assemblies against each other, what each finished unit rests on, plugs, screw tips and cable clips, and rewrites the tables on the direction page. It takes some minutes. Each `NAME.py` run alone also rewrites its CSV, and `front`, `top`, `backs` and `dock` test their finished unit's way in only there, so after a change run that `NAME.py`, then this, then `model_runs.py`.

**Next**

- **Modelling:** [what needs Astra and what doesn't](../../../torso/chest/model-runs.md): 17 runs in the order the player meets them, and the script families. The briefs themselves are not written yet.
- **Look:** the hatch's roller sits about 50 mm lower than in the approved picture, because it would hit the chest's own roller when open; a small lamp in the hatch's lower recess and dark notches beside the roller are new. Flat armour quads that
  weren't flat are folded along a diagonal, a faint crease. 26 mm of yellow pull strap shows under the belly plates, with thumb tabs beside the top one.
- **Workshop:** drawers by kind for 120 or so kinds of screws, washers and pins; racks for members up to 2.9 m; three rolling stands for armour, with clamps that hold a plate while the player turns its cams or screws; the clamps come off and also hold track arms, column head, neck pad and C-bridge at the lift and bench; a crane sling for the beam's back plates; a door stand open on both faces, two low stands for the cockpit's floor; a removable sling set;
  new hand tools: round gauge with a power lead, test stud, wooden test ball, grease pump, small gas bottle.
- **Integration:** finished sub-assemblies should merge into one object; a page is one idea, 1 to 24 pieces. Pages, waits and refusals are in the `NAME.py` files, the default order in `whole.csv`. Pairs (mounts, sockets, sticks, side screens, intakes) are built
  in more than one pass there, so a page can come up twice.
- **Head and arms:** nothing changed at the neck and shoulder. The shoulder's locating pins are fitted with the socket's four bolts.

**Not proven anywhere:** strength, weights and balance; hand room; how anything feels; crane swing; soft parts, springs and cables while they move; the arm, intake fan and hatch on one breaker. Clearances under about 3 mm are below what the kit sees reliably.
**The kit's drawings** don't show holes and let thin frame lines through finished armour.
