# W1b: the workshop plan, second round (Astra)

Self-contained, with [W1](W1.md)'s rules still in force. You are correcting `design/game/workshop-upper-body/` (plan.md, plan.py and the four drawings). Write only there. Don't commit.

## Keep

The chest lift at (-7.4, 10.4) with its clear 8.4 x 7.7 m bay, the core and boosters on the module rig, the core's door post and yoke place, the removed and moved stands, and all crane routes and clearances. Don't redo them unless storage forces it.

## Redo: storage

Round 1 needs 1,027 columns, racks five tiers and 12 m high, a ridden pick machine in every aisle, up to 50 m of riding a fetch, and a room 22.75 m longer. The cause is the packing, not the parts:
- **Small parts got big drawers.** Of the chest's 843 different part numbers, 447 fit a bin of 0.27 x 0.17 x 0.12 m, and 549 fit your 0.54 x 0.35 x 0.25 drawer. A 10 mm pin must not take the space of a gearbox. Use at least three drawer sizes, and show the count in each.
- **One rod, one column.** 246 columns are uprights holding one kind each. Rods, tubes, rails and thin plates share racks: slotted, side by side, several kinds a column, each kind with its own marked slot and pickup point.
- **Shared hardware is stored once.** 51 of the chest's numbers are used in more than one sub-assembly. Screws, washers, pins and O-rings come from one shared hardware place near the aisle mouths, for all sections, and the same part number has one home.
- **The 10% and the 30% were both applied, per module, rounded up.** Apply 30% once, to the section's total, and only to sections still being split. The chest's list is nearly final: 3,505 pieces, 843 numbers. Give it 10%.
- **Scaling arms, head and boosters from the chest by old column ratios doubles their error.** The boosters have two like halves and the arms are mirrored, so the part numbers are far fewer than the pieces. Estimate in different part numbers, then pack those.
- Pack the chest from the CSV files in `../CH1/design/torso/chest/parts/` (skip `whole.csv`; mounts x 4, sockets x 2; the others as listed there) and the core from `../P3/design/torso/core/core-components.csv`. Copy the numbers you need into plan.py so it runs without those folders.

## The player comes first

- **Day-to-day parts are fetched on foot from the floor.** Nothing picked often sits above 2.1 m. A second storey is allowed for bulky or rarely picked parts, reached by a stair (treads over a ramp) or a lift that already exists. No ridden pick machine.
- A player building one sub-assembly should find its parts together, in a stretch of about 6 m of one aisle, shared hardware aside. Say which stretch, for the chest's 20 lists and the core's four.
- Walk from the shelf to where that sub-assembly is built and back: aim for 35 m or less, and list the ones over it.
- Aim to keep the hall's depth at z -21.65, which is what is being built. If the parts still don't fit after honest packing, say by how many columns, and give the smallest change that makes them fit.
- Later armour behind the gantry (z 38.85 to 61.6) is a big step for parts not designed yet. Leave it out of the build: show only that one place for it exists, as an outline.

## Deliver

The same files, updated, with `plan.md` at most 120 lines in plain, full sentences: a person who has not seen round 1 must follow it. Add to plan.py a check that every chest and core part number has exactly one home that it physically fits. In `after.svg` fit the whole room on the page.
Look at the drawings once and fix what overlaps. Finish with at most 20 lines: columns needed and available by section, drawer sizes with counts, the longest walks, what changed from round 1, and what isn't proven.
