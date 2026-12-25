# After CH3: what others need from the chest

The chest is designed from single pieces in 20 sub-assemblies: 3,850 pieces, 916 part numbers, 486 pages, about 10 hours before walking. Start at [the direction page](../../../torso/chest/direction.md), then [the interfaces](../../../torso/chest/parts/README.md).
`python3 design/torso/chest/parts/whole.py fit` runs every check. After a change run that `NAME.py`, then this, then `model_runs.py`. `NAME.py pick CH-955` is the quick try. `door.py swing` and `screens.py way` run only when asked. At most two of these run at once; the kit makes the rest wait.

**First: the trim round the core's door.** The user chose "Core frame A" on 2026-12-25: a gunmetal heart frame in two halves with four windows, ivory side plates and sill, from `design/torso/backpack/core-surround.md` (swarm/BP1 until merged). Not started. It needs a new sub-assembly with its own numbers, pages and checks.

- **Lower corners are separate covers** (agreed with the coordinator): each frame half's lower corner goes on from the rear rope, after the waist bolts; the big pieces stay on the lift. That is a small exception to "no armour at the gantry": call the covers structure trim, and say so on the direction page and in its order table.
- **Why:** the rear waist bolts are upright, M36 × 160, heads at |X| 0.84, Y−0.58, top Z11.46. `keep_clear()` in base.py keeps Ø0.18 × 0.89 free above each for the wrench. The window, Ø0.18 at |X| 0.745, Z11.62, Y−1.11, is 0.53 behind the bolt and 0.16 above its head. An upright wrench can't pass it; a slim ratchet held level would get about 15° a stroke, blind. With the corners open the bolts are worked as today.
- **Also the chest's:** the rear face of kerb CH-135 gunmetal, the pilot's side stays yellow; the back plates' inner post and foot rib ivory, with a 15 mm chamfer on the skin there; a slot, open upward, in the side plates' top for the back plates' rubber feet at |X| 1.20, Z12.64.
- **Check:** the round gauge (Ø0.84), the core's way in (|X| 0.65, Z11.30..12.60, behind Y−1.15), the rib pins' and header's ways in, and the frame's four bolts a side into the spine leg at |X| 1.14 against what is in that leg.

**Known and open**

- `sockets.py more` fails, and did before CH3: the arm's motors run into clevises CH-835 and bushes CH-836. `whole.py fit` doesn't run it.
- `screens.md` counts two link plugs and two screen cables, `whole.py` counts four of each (413 or 417 pieces).
- The left socket and left intake are drawn only in `whole.py fit`; supports, plugs and screw tips are tried on the right ones.
- Thin after CH3: 6 mm of aluminium under the M16 heads in CH-919-B and the M10 heads in CH-905; the foot's stub CH-833, now with two pin holes; fan plate CH-865.
- Small moves since the last drawing don't show in the pictures of the sockets, base, skeleton, sticks, pedals and front.
- No check notices an empty screw hole, or a piece whose solids don't touch. Modelling's tool finds the second.
- A `fits` entry excuses any depth; its amount is only words.
- The intake's wires CH-879-D touch the filter runner CH-866 by 0.2 mm.

**What CH3 changed**

- **Overlaps:** every sub-assembly passes at 1.5 mm. Planned squeezes are named in each file's `fits`.
- **One number, one shape:** [shapes.py](../../../torso/chest/parts/shapes.py) compares every copy. Pieces that fit both sides by turning round are one part; the rest are `-R` and `-L`. Shared screws, washers, nuts and rings have one size, in `kit.py`; `L-ddlll` is a screw with a low head.
- **Modelling's questions:** CH-176 was in two pieces: its ring now joins its disc. CH-420 slides in along the shaft, between the coupling's halves. The hole in CH-361 is Ø80, 10 mm from the edge (already modelled with Ø100). Joined up: 915, 916, 971, 978-A. CH-888-L is now a true mirror image. The grip halves are CH-774-A and -B, because they are two different parts. 911-L, 852 and the blades 878-B are right in the design: their copies are exact, so the placing tool misses a turn.
- **Already modelled (runs 1 and 2):** CH-110, 113, 115, 118, 204, 205, 207, 226 and 252 are now `-R` as modelled and `-L` mirrored. Of the 45 parts in runs 1 to 3 only two changed shape: CH-110 (its peg is 24 mm long, not 28, because it stood in a bolt's head) and CH-361 (the cable hole, Ø80).

**Next**

- **Modelling:** [what needs Astra and what doesn't](../../../torso/chest/model-runs.md): 17 runs in the order the player meets them, and the script families.
- **Look:** the hatch's roller sits about 50 mm lower than in the approved picture, because it would hit the chest's own roller when open; a small lamp in the hatch's lower recess and dark notches beside the roller are new. Flat armour quads that
  weren't flat are folded along a diagonal, a faint crease. 26 mm of yellow pull strap shows under the belly plates, with thumb tabs beside the top one.
- **Workshop:** drawers by kind for 120 or so kinds of screws, washers and pins; racks for members up to 2.9 m; three rolling stands for armour, with clamps that hold a plate while the player turns its cams or screws; the clamps come off and also hold track arms, column head, neck pad and C-bridge at the lift and bench; a crane sling for the beam's back plates; a door stand open on both faces, two low stands for the cockpit's floor; a removable sling set;
  new hand tools: round gauge with a power lead, test stud, wooden test ball, grease pump, small gas bottle.
- **Integration:** finished sub-assemblies should merge into one object; a page is one idea, 1 to 24 pieces. Pages, waits and refusals are in the `NAME.py` files, the default order in `whole.csv`. Pairs (mounts, sockets, sticks, side screens, intakes) are built
  in more than one pass there, so a page can come up twice.
- **Head and arms:** nothing changed at the neck and shoulder. The shoulder's locating pins are fitted with the socket's four bolts.

**Not proven anywhere:** strength, weights and balance; hand room; how anything feels; crane swing; soft parts, springs and cables while they move; the arm, intake fan and hatch on one breaker.
**The kit's drawings** don't show holes and let thin frame lines through finished armour.
