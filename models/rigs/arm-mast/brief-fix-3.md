# Brief: the arm mast, tie bar, end seats, holders, their rack

Built in `build_tie.py` with the numbers and motion checks in `tie_spec.json` and `check_tie.py`. The loaded rack uses both in `render.py -- tie`. Places are (x, f, h) in the mast's metres.

**The tie bar and what belongs to it.** How it works: [the end seats' lock](../../../design/game/rig-redesign/mast.md#the-end-seats-lock).

| Model | Own frame | Shape |
| --- | --- | --- |
| `tie_bar` | +x along the bar from its rear end, +h towards the shoulder | Radii: 0.035 to x 0.04, 0.05 to 0.29, 0.08 to 1.94, 0.05 to 2.12, 0.035 to 2.16. Body `yellow`, exactly Ø160 where the fist holds it; lands and spigots `steel`. At each end: spigot chamfered 10 mm at 45°, key 12 wide on +h, hole Ø16.5, 10 deep, on −h, 18 mm from the shoulder |
| `end_seat`, twice | x from the shoulder outwards, +h the magnet's side | Plate x 0 to 0.10, f ±0.10, h 0.08 to 0.10; hub round the bore Ø70.6 × 40 with a slot for the key; two webs, end plate. Node `Pin` at (0.018, 0, −0.065): Ø16, tip at h −0.025, 45° nose, travel 10 mm down; boss Ø34 to h −0.10; under it a red band that shows only when the pin is down, a yellow ring Ø34, all above h −0.15 |
| `bar_holder`, twice, both the same | Bar's axis at (0, 0, 0), strut along +h | Split foot, bore Ø100.6, 45 along x, 150 across; nodes `Jaw` (swings open away from the strut) and `Catch` (a sprung yellow lever that rides out as the jaw shuts and drops over it). Strut 60 × 30. Eye Ø41, bronze bush, 1.4796 above the bar's axis |
| `cuff_pin_front`, `cuff_pin_rear` | +x from the tip to the head | Ø40, 0.47 and 0.32 long, head Ø100 × 20 with a grip |
| `tie_rack` | The mast's origin; on the left upright's outer face, x −0.70, reached from the low step's deck | Peg along x at (f −1.73, h 2.32), out to x −0.955, two saddles for the holders' eyes. Two copies of the bar's spigot, along −x from a shoulder at x −0.74, at (f −1.54, h 1.05) and (f −1.54, h 1.80): the seats click on to them. A ledge at h 2.42 with two holes Ø42 at (−0.775, −1.58) and (−0.775, −1.47) for the pins |

   These rooms were cut against the finished tower, rack, left elbow hold and step: nothing stands in them. The removal check takes the outer holder off before the inner one. The left hold runs through its journey beside the loaded rack.

**Worked out since the draft**
- **Key:** 12 wide, outer radius .041, .004 to .036 from the bar's end. Seat's bore Ø70.6 with a slot to radius .042.
- **Pin of the seat:** shank Ø16; from h −.100 to −.090 a red band Ø26 that sits inside the boss (bore Ø26.5) when home and shows below it when the pin is down; ring Ø34 from h −.100 to −.125. Seen from ±f under the plate's edge: a line from the eye 0.7 m aside and 0.7 up passes .08 below it. The elbow hold's pin speaks the same language ([elbow holds](brief-fix-2.md)).
- **On the bar:** its rear end is at f −1.04, so the holders at f +.95 and −.80 sit at the bar's x 1.99 and .24, on the lands. Holders' eyes and cuff pins lie parallel to the bar.
- **On the peg:** holders' middles at x −.8475 and −.9025, feet below at h .72 to .90, strut f −1.765 to −1.695. Keep off the left collar rest's plate, x −.745 to −.70, f −1.78 to −1.42, h 1.50 to 1.61.
- **`mast_hooks`:** a `graphite` bush in the tie bar's cup, h .30 to .334, hole **Ø86, not Ø74**: the spigot's key reaches radius .041. In `hooks_spec.json`, "held", the bar becomes `"model": "tie_bar"` (2.16 long), and `rack()` in `check_hooks.py` stands that GLB up instead of its plain cylinder.

**`check_tie.py`,** on `Thing`, `cut`, `mesh` of `check_hooks.py` and `check_model` of `check.py`: (1) rooms, nodes, solids; (2) the bar's radii by rays, Ø160 from x .70 to 1.40; (3) seat slid on from 90 mm in 5 mm steps with the pin down: free; home with the pin up: free; pin up and 4 mm off: must cut; turned 180°: must cut; (4) holder on both lands, jaw 0 to open with the catch out: free; jaw 10° with the catch in: must cut; lifted off with the jaw open: free; (5) all on the rack beside tower, hooks, left hold, step and left collar: free, and each piece's way out. Planted faults: pin 5 mm short, no key slot, peg 40 mm lower.
