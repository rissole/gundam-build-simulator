# A3: the left arm, for whoever continues

**Paused.** First job on resuming: put the shoulder on top of CH5, step by step in `CH5-handoff.md` beside this file on branch `swarm/CH5`. Until then `M12` screws 30, 40 and 50 long are still H- here.

Branch `swarm/A3`. Read [the interfaces](../../../arms/parts/README.md) (frozen; numbers there win) and [the direction](../../../arms/direction.md); builders get [BUILDERS.md](../../../arms/parts/BUILDERS.md) plus a brief of about 20 lines a machine. One builder manages **one big or two small** machines before its limit; ask for "one go, then draw", or it polishes the first and never starts the second.

| Machine | State |
| --- | --- |
| Open points, interfaces | done, `design/arms/arm_fit.py` |
| `hubmotor`, `turn`, `sockets` (chest) | drawn, with pages; **not proven together with the chest**. The last full check found 3 overlaps (ring half CH-841 on its peg against CH-803, CH-828, OR-828). Fixed since, and the ring alone rechecked against every other piece: clear. The full check hasn't been rerun |
| `motor`, `finger` | done, pass |
| `bone` | made: `bone.py`, its page and pictures. The last lead's check result isn't recorded: run `python3 bone.py more` first |
| `ring` | paused, not started |
| `thumb` | paused, half done: `thumb.py` and `thumb.csv`, unverified, no page, no pictures; must stay within f +0.90 |
| `palm` | paused, not started |
| `elbow`, `ram` | paused, not started |
| `frame`, `tray`, `cooler` | not started; the elbow's page says what the frame gives the second axle |
| `wrist`, `wram` | not started |
| `pauldron` | not started; front leg by `arm_fit.py` FRONT, UP |
| `shells` | not started; upper shells go on before the tray, latches on the front outer corner |
| Whole arm | `whole.py` for the arm after `design/torso/backpack/parts/whole.py`: counts, weight, order, crossings hanging, bent 100 and 140, rolled, raised 0 to 130 |
| Review | one fresh reviewer for the lot |

**Agreed with others.** Mast (A4, lead a8fccde92d5ff8f78): the section "For the mast" in the interfaces. Chest data: CH5 owns `kit.py`, `joints.py`, `shapes.py`, `skeleton`, `dock` and is **not merged in yet**. It brings `kit.screwno`, which picks H- or C- for a socket screw: use it in the arm's kit too. Anything over 60 kg gets listed in the chest kit's `HEAVY`; the arm's own heavy pieces aren't weighed yet.

**For Astra, chest runs.** Compared with main at 20,000 points each: CH-801, 805, 811..814, 821, 822, 823, 831, 833..835, 838, 839, 841, 842 and 849 are the same solids. Changed: CH-802 (Long plate, now with a round window) and CH-845 (Ring peg, 22 mm longer); neither is in an Astra run. CH-805 goes in from straight above.

**The ring's peg:** the inner ring half touched the turning joint's web, so both halves hang 22 mm further out, Y0.350 to 0.724; the peg ends at Y0.742.
