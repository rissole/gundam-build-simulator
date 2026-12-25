# A3: the left arm, for whoever continues

Branch `swarm/A3`. Read [the interfaces](../../../arms/parts/README.md) (frozen; numbers there win) and [the direction](../../../arms/direction.md); builders get [BUILDERS.md](../../../arms/parts/BUILDERS.md) plus a brief of about 20 lines a machine. One builder manages **one big or two small** machines before its limit; ask for "one go, then draw", or it polishes the first and never starts the second.

| Machine | State |
| --- | --- |
| Open points, interfaces | done, `design/arms/arm_fit.py` |
| `hubmotor` (chest) | done, passes alone |
| `turn`, `sockets` (chest) | with a builder; then `whole.py fit` |
| `motor`, `finger` | done, pass |
| `bone`, `ring` | with a builder (a half-done bone.py is in the branch) |
| `thumb`, `palm` | with a builder; the thumb must stay within f +0.90 |
| `elbow`, `ram` | with a builder |
| `frame`, `tray`, `cooler` | not started; the elbow's page says what the frame gives the second axle |
| `wrist`, `wram` | not started |
| `pauldron` | not started; front leg by `arm_fit.py` FRONT, UP |
| `shells` | not started; upper shells go on before the tray, latches on the front outer corner |
| Whole arm | `whole.py` for the arm after `design/torso/backpack/parts/whole.py`: counts, weight, order, crossings hanging, bent 100 and 140, rolled, raised 0 to 130 |
| Review | one fresh reviewer for the lot |

**Agreed with others.** Mast (A4, lead a8fccde92d5ff8f78): the section "For the mast" in the interfaces. Chest data (CH5): it keeps `kit.py`, `joints.py`, `shapes.py`, `skeleton`, `dock`; A3 owns `sockets`, `turn`, `hubmotor` and adds only its own lines to `whole.py`, `README.md`, `squeezes.csv`. Its kit will ask for C-12030, C-12040, C-12050 in place of H-: take its commit in, then turn `CAP12` to "C" in sockets, turn and hubmotor.

**Kept shape:** CH-805, 831, 823, 839, 849 are the same solids as on main (compared at 20,000 points each). Astra models them from the chest's old data, but nothing of them is merged before step 2's commit confirms it: tell the coordinator at once if a check touches one. That commit's message names CH-805's new way in, from straight above.
