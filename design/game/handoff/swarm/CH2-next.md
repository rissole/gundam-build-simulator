# After CH2: what is left on the chest

The chest is split into 20 sub-assemblies, each designed from single pieces. Start at [the direction page](../../../torso/chest/direction.md), then [the interfaces](../../../torso/chest/parts/README.md).
`python3 design/torso/chest/parts/whole.py fit` checks everything together and rewrites the two tables on the direction page; run it after any change to a sub-assembly.

**To do, in this order**

1. **Leads to the intakes and the hatch.** Their sockets are on the chest front (`intake.md`, `hatch.md`, `armour.md` in the parts folder), but nothing brings power there. Suggested: a small loom fitted while the front is on its stand, ending in one plug
   a side that joins the frame by itself as the front drops onto the rail. Owners: `front`, `dock`.
2. **A review** of `intake`, `hatch`, `front`, `top`, `backs`, `belly` and the dock's plugs. The first review covered everything else and was "accept with fixes"; its fixes are in, but nobody has checked them.
3. **Default order.** `whole.py`'s ORDER does all of one sub-assembly before the next. Spread the bench builds between the lift steps, so no stretch of small work runs past about an hour. The neighbouring-controls check
   compares names only ("nuts" and "bolts" pass): read the list once by eye. Bolting is the most used control by far.
4. **The seat's suit lead** is 2 mm in the way of the pan bar if it is fitted first; make the pan bar's page come before it.
5. **Pictures.** `chest-build.jpg` still shows the frame starting whole in panel 1, and no picture shows the base growing. The kit's drawings don't show holes and let thin frame lines through finished armour.

**For other departments**

- **Look:** the hatch's roller sits about 50 mm lower than in the approved picture, because it would hit the chest's own roller when open; a small lamp in the hatch's lower recess and dark notches beside the roller are new. Flat
  armour quads that weren't flat are folded along a diagonal, a faint crease. Each side window's picture has a dark bar 11 cm high across the middle, where two panels meet. 26 mm of yellow pull strap shows under the belly plates, with thumb tabs beside the top one.
- **Workshop:** drawers by kind for 120 or so kinds of screws, washers and pins; racks for members up to 2.9 m; three rolling stands for armour, a door stand open on both faces, two low stands for the cockpit's floor; a removable sling set;
  new hand tools: core gauge with a power lead, test stud, wooden test ball, grease pump, small gas bottle.
- **Integration:** finished sub-assemblies should merge into one object; a page is one idea, 1 to 24 pieces. The kit's page list with waits and refusals is in the `NAME.py` files.
- **Head and arms:** nothing changed at the neck and shoulder. The shoulder's locating pins are fitted with the socket's four bolts.

**Not proven anywhere:** strength, weights and balance; hand room; how anything feels; crane swing; soft parts, springs and cables while they move. Clearances under about 3 mm are below what the kit sees reliably.
