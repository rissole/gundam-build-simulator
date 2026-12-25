# A4: the mast. Handoff

Branch `swarm/A4`. **Done:** the rig's design, [mast.md](../../rig-redesign/mast.md); its solids and checks, [mast.py](../../rig-redesign/mast.py) (`python3 design/game/rig-redesign/mast.py`, about 70 s; `pictures` draws the
three pictures and the two painter's guides); the [painting prompt](../../rig-redesign/concepts/mast-prompt.txt), ready to run. The arm lead took every interface into `design/arms/parts/README.md` on `swarm/A3`.

**To do, in this order**

1. **Model briefs,** in `models/rigs/mast/briefs/`, form of [the core's](../../../torso/core/model-briefs/02-core-rig.md), at most 10 KB each, every number from mast.py. Slate is `#5D6A78`. Three runs:
   - **M:** carriage, fork, head, jaws with their gears, load lock, hinge pin. Hero part: the bell. Moving nodes: `Carriage`, `Head` (tips 0..90°), `Jaw_1`, `Jaw_2` (80°), `Pin`; mounts for `throw_handle`.
   - **S:** arm cart (`Prop` drops flat), tie bar with two ring pins, crane tongs (`Leg_1`, `Leg_2`).
   - **S:** glove on its post (four fingers of two joints and a thumb, left; the right one is mirrored), capstan bar, draw screw with the kit's hand wheel, their hooks.
   - **By script, no Astra:** uprights, feet, rakers, beams, crown, rails, notch strip, counterweight, foundation, low step, hoses, tank. **From the kit as they are:** `throw_handle`, `chain_wheel`, `chain_link`, `lift_buttons`,
     `hand_wheel`, `clatter_bar`, `valve_block`, `control_post`, `wall_lamp`, `handrail_bay`.
2. **A fresh `swarm-reviewer`** on mast.md, mast.py, pictures and briefs. Nobody has reviewed anything yet.
3. **Two table lines in [controls.md](../../rig-redesign/controls.md):** `capstan` and `glove`, under "Settled, not built yet"; and `lean` working downwards, with a cart that moves like the parts trolley.
4. Correct the direction where the mast changed it: [direction.md](../../../arms/direction.md) says 4.2 m, about 3 × 6 m, and that the head turns over for the right arm. That file is the arm lead's: ask.

**Open with the arm:** the thumb's exact reach (front rod at f +0.95 till then), the rear motor beside the rear lug (0.03 room), latches on the front outer corner, elbow to 100° on the mast.

**Look at twice**

- The tongs' legs at f ±0.68 pass the chest on the way into the socket by the old check of the crane's lines, not a new one.
- Standing in front of the upper shells there is 0.02 of room with the forearm bent: stand anywhere near (1.35, 1.35) to (1.45, 1.55).
- The gaps at both hall spots are read from today's layout; the east one is 0.75 beside the right foot's store, exactly the least allowed. Run `workshop_zones.py` with the mast in it.
- The arm in mast.py is blocks from the arm's README; swap in the real parts when they exist.

**For the user, if asked:** where it stands ([picture](../../rig-redesign/mast-place.jpg), my pick: east), and the painting when it is done.
