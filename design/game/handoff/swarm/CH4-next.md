# After CH4: what others need from the chest

The chest is designed from single pieces in 21 sub-assemblies: 4,056 pieces, 973 part numbers, 509 pages, about 10.5 hours before walking. Start at [the direction page](../../../torso/chest/direction.md), then [the interfaces](../../../torso/chest/parts/README.md).
`python3 design/torso/chest/parts/whole.py fit` runs every check. After a change run that `NAME.py`, then this, then `model_runs.py`. `NAME.py pick CH-955` is the quick try. `door.py swing` and `screens.py way` run only when asked. At most two of these run at once; the kit makes the rest wait.

**Known and open**

- **Astra run 6:** clevis CH-835 changed shape while the run was going: one cheek further out, full round ends, a smaller back plate.
- **Astra run 16:** the back plate skins CH-939, 940 and 941 have a 15 mm chamfer on the inner edge, CH-939 on its foot too.
- **Workshop:** `design/game/workshop-upper-body/plan.py` lists the chest's old part numbers and not the core frame's.
- The left socket and left intake are drawn only in `whole.py fit`; supports, plugs and screw tips are tried on the right ones.
- Thin after CH3: 6 mm of aluminium under the M16 heads in CH-919-B and the M10 heads in CH-905; the foot's stub CH-833, with two pin holes; fan plate CH-865.
- No check notices a piece whose solids don't touch; Modelling's tool does.

**What CH4 changed**

- **Part numbers** follow the game's rule, at most one letter behind the digits, and the check refuses the rest. Changed, old → new (a slash means right and left, `-R`/`-L`):
  718-B → 700/; 778-1, -2, -3 → 778-A, -B, -C; 779-1, -2, -3, -4 → 779-A, -B, -C, -D; 851-A, -B, -C, -D → 981/, 982/, 983/, 984/; 854-A, -B → 985/, 986/; 856-A, -B, -C, -D → 987/, 988/, 989/, 990/; 879-F → 873/; 919-G → 920/;
  932-C, -D, -E → 992/, 993/, 994/; 933-B → 995/; 968-A, -B, -C → 996/, 997/, 998/; 977-D → 975/; 979-A → 976/.
- **Core frame,** new: [its page](../../../torso/chest/parts/coreframe.md). The lower corners are covers that go on at the gantry, after the waist bolts.
- **Shoulder motors** lean up to 40 degrees; the clevises are one-sided for it and one bush in each is long (CH-840). `whole.py fit` runs the turning check.
- **New checks:** [joints.py](../../../torso/chest/parts/joints.py) finds screw holes nothing sits in, and those filled on one side of the chest only; [squeezes.csv](../../../torso/chest/parts/squeezes.csv) says how deep each planned squeeze may go, and the check measures it.
- **They found:** the cockpit floor's corner bolts never reached the beams (now M12 x 80); the hatch opener's gear wasn't on its motor's shaft; the gap strips beside the track ran 80 mm through each other; the hatch latch stood in its seal; one hole too many in the back plates; the cockpit lamp's screws and one of the vane motor's never reached their threads.

**Next**

- **Modelling:** [what needs Astra and what doesn't](../../../torso/chest/model-runs.md): 18 runs in the order the player meets them, and the script families.
- **Look:** the hatch's roller sits about 50 mm lower than in the approved picture, because it would hit the chest's own roller when open; a small lamp in the hatch's lower recess and dark notches beside the roller are new. Flat armour quads that
  weren't flat are folded along a diagonal, a faint crease. 26 mm of yellow pull strap shows under the belly plates, with thumb tabs beside the top one.
- **Workshop:** drawers by kind for 120 or so kinds of screws, washers and pins; racks for members up to 2.9 m; three rolling stands for armour, with clamps that hold a plate while the player turns its cams or screws; the clamps come off and also hold track arms, column head, neck pad and C-bridge at the lift and bench; a crane sling for the beam's back plates; a door stand open on both faces, two low stands for the cockpit's floor; a removable sling set;
  new hand tools: round gauge with a power lead, test stud, wooden test ball, grease pump, small gas bottle.
- **Integration:** finished sub-assemblies should merge into one object; a page is one idea, 1 to 24 pieces. Pages, waits and refusals are in the `NAME.py` files, the default order in `whole.csv`. Pairs (mounts, sockets, sticks, side screens, intakes) are built
  in more than one pass there, so a page can come up twice.
- **Head and arms:** nothing changed at the neck and shoulder. The shoulder's locating pins are fitted with the socket's four bolts.

**Not proven anywhere:** strength, weights and balance; hand room; how anything feels; crane swing; soft parts, springs and cables while they move; the arm, intake fan and hatch on one breaker.
**The kit's drawings** don't show holes and let thin frame lines through finished armour.
