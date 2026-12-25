# CH5 and A3: the chest's data with the new shoulder

Everything is on `swarm/A3`, which holds all of `swarm/CH5`. The design (socket stand, three eyes, swapped laps) passed its recheck; what the recheck asked for is in the data and the pages. Delete this page once it is on main and the open items below have a home. The arm's own handoff is `A3-handoff.md`.

## Open, before modelling

- **Neck foot, settled:** the rear M12 of each side plate would have carried 155 kN with the neck's own weight counted, not 117, and five class 10.9 a side 65 against the 60 they hold. Now four lugs on CH-361 and two pins a side, CH-368, Ø40 ([neck.md](../../../torso/chest/parts/neck.md#how-it-works)). CH-361 is 185 high, not 40, of 42CrMo4, with a tooth on each edge; CH-367 has two pin holes instead of two threads and a notch for the tooth: it sets the foot fore and aft and keeps a foot turned round from coming up; CH-368 is 60 long with a nose; CH-365 has one M10 thread more; CH-374 is a flat bar. Modelling needs new rows for 361 and 367 in its briefs. The head's weight, 5 t counted twice, is still a guess.
- **Runs 11 and 18** touch neither shoulder nor neck. **6 and 5b** (823, 839, 849): shapes unchanged by A3. CH-802, with its round window, and CH-845, 22 mm longer, are in no run; Modelling may want CH-802, 803 and 816 in one, and `model_runs.py` counts the new numbers of `turn` and `hubmotor` as made by script.
- **CH-804** (two eye holes at Y ±0.22) and **CH-353** (two eye threads in its top) are made by script. No brief names them and the drawings show no holes.

## Open, for the Workshop

- [Equipment without a model](../../../torso/chest/parts/README.md#equipment-without-a-model), with sizes. New since the last list: four shoes for the trestles, and the timbers' place across them.
- The socket stand needs 2.2 m of free width while it turns; the plan has 1.6 (`workshop-upper-body/plan.md:81`). `where` has the value "socket stand", which `workshop-upper-body/plan.py:698` doesn't know and would take for the lift.
- The trestles are planned at the booster stand; neck, cups and hatch need the crane over them. This and the stand's width are now in `workshop-upper-body/plan.md` as open.
- `list-sizes.json` is measured again and `lists.py` passes. `homes.py` now knows `hubmotor` and `turn`, with the chest armour. **No shelf takes** CH-323 (1.3 × 1.2 m), CH-808, CH-816 and CH-827: they stand on the floor, seven new places. CH-361 moves from the slots for thin plates to a deep shelf.
- `homes.csv` is still the old one: `plan.py` stops at "('chest armour', 'r', 'no room')". That job needs two racks for long bars (17 numbers, up to 2.1 m) and its faces (`FACES`) have no gap for the second. Until then 55 numbers have no home: CH-368, CH-323, CH-343, C-12030, C-12040, C-12050, and every new number of the shoulder's turning joint and hub motor.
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

After the last change to the neck's foot (teeth, notches, pins with a nose): `neck.py`, which now also tries the foot turned round, pushed fore and aft and coming in with its straps; `whole.py turns`; `coreframe.py tests`; `model_runs.py`: 0 wrong. `list-sizes.json` still has the old CH-368, 53 long and not 60, and CH-361 and CH-367 a kilo or two off.

**`whole.py fit`,** the full check, passes on `b9c00865` and on `6771ef28`. After that only the neck's foot, side plates and foot pins changed; the run on that last state had not ended when this was written.

By hand: the sums for the long webs' ends, the bottom plate and the foot in [neck.md](../../../torso/chest/parts/neck.md).
