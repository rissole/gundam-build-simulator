# CH5 and A3: the chest's data with the new shoulder

Everything is on `swarm/A3`, which holds all of `swarm/CH5`. The design (socket stand, three eyes, swapped laps) passed its recheck; what the recheck asked for is in the data and the pages. Delete this page once it is on main and the open items below have a home. The arm's own handoff is `A3-handoff.md`.

## Open, before modelling

- **Neck foot, too weak by hand estimate:** the rear screw of each side plate into the foot would carry about 117 kN; an M12 holds about 48. A way out is in [neck.md](../../../torso/chest/parts/neck.md#not-proven). It touches CH-361, which is in Astra run 2, and CH-367, made by script. Run 2 waits for this; the head's weight, 5 t counted twice, is a guess.
- **Runs 11 and 18** touch neither shoulder nor neck. **6 and 5b** (823, 839, 849): shapes unchanged by A3. CH-802, with its round window, and CH-845, 22 mm longer, are in no run; Modelling may want CH-802, 803 and 816 in one, and `model_runs.py` counts the new numbers of `turn` and `hubmotor` as made by script.
- **CH-804** (two eye holes at Y ±0.22) and **CH-353** (two eye threads in its top) are made by script. No brief names them and the drawings show no holes.

## Open, for the Workshop

- [Equipment without a model](../../../torso/chest/parts/README.md#equipment-without-a-model), with sizes. New since the last list: four shoes for the trestles, and the timbers' place across them. `workshop-upper-body/plan.md` doesn't link to that list yet.
- The socket stand needs 2.2 m of free width while it turns; the plan has 1.6 (`workshop-upper-body/plan.md:81`). `where` has the value "socket stand", which `workshop-upper-body/plan.py:698` doesn't know and would take for the lift.
- The trestles are planned at the booster stand; neck, cups and hatch need the crane over them.
- `list-sizes.json` was measured before the shoulder's last changes and these, so `lists.py` refuses it: `python3 design/game/workshop-upper-body/measure_lists.py chest`.
- `homes.csv` is still the old one: with fresh sizes `plan.py` stops at "('chest armour', 'r', 'no room')", one rack slot too few on that job's shelves (`FACES`). Until then C-12030, C-12040, C-12050 and CH-323 and CH-343, right and left, have no home, and CH-908 has an old one. The neck now takes four more C-12050.
- Parts trolley: loading without lifting and sliding across are still to be built, and the reach at the raised lift is unchecked.

## Open, not proven

- The hatch's opener is too weak: 368 kg, not 90 ([hatch.md](../../../torso/chest/parts/hatch.md), "Not proven"). Motor, pinion and clutch need a redesign.
- A side screen panel and the seat weigh 59 kg each, right under the limit, and are carried by hand.
- By hand estimate only: the push to lean a tie and press it home, about 5 kg; the stresses in the socket's eyes, peg, fork and ball rod ([sockets.md](../../../torso/chest/parts/sockets.md#not-proven)); the crane's reach over the trestles.
- The floor hoist's reach to the ring's peg, and the arm's build taking both ring halves off that peg again by crane or hoist.
- `units` lets through a thing built beside the lift on a page that itself waits for another sub-assembly. `turnovers` doesn't see whether a thing would stay put in the way a page names.

## Checks

`whole.py turns` passes: twelve pages turn more than 60 kg, none without a machine. The check now takes "unhook the crane", "let the hoist go" or "lock the hand wheel" for no machine, and reads "flip", "roll", "tip it over", "on its back" and "face down" as turning over. It refuses 24 of the old pages of `f2dade84` and each of those words put into the hatch, joint, socket and neck pages.

Also passed on this state: the own checks of `neck`, `turn`, `hubmotor`, `sockets`, `hatch`; `sockets.py more`; `turn.py more`; `coreframe.py tests`; `model_runs.py`; weights of finished units and all screw holes, 0 wrong. Redrawn: the two neck pictures.

**Not finished when this was written:** `whole.py fit` on this state, needed because the long webs, carrier, front and rear plate have new holes, and the long webs a new way in. The last full pass is on `196eed0d`.

By hand: the sums for the long webs' ends, the bottom plate and the foot in [neck.md](../../../torso/chest/parts/neck.md).
