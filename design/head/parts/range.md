# Range finder on its folding mast

[range.py](range.py), [range.csv](range.csv). Pictures: [apart](range-apart.jpg), [together](range-together.jpg). 85 pieces, 51 part numbers (39 our own, HD-661..699), 11 pages, about 10 minutes of handling, 5 kg.

**How it works.** A lamp sends a very short flash through two small glasses. A big glass beside it catches what comes back, a dark red filter keeps other light out, and a board counts the time between: seven thousand-millionths of a second for each metre. In front of the lamp a wedge of glass turns in a bearing and bends the beam by two degrees, so the beam draws a ring: that is the glint in the slot. The head stands on two tubes with rungs. A sprung cone in the hinge holds it without play, standing or lying.

## Pages

All on the normal workbench. The green pose is the first piece named, seated at the place that glows.

| Page | Control | What goes on, and its joint | Held until then by | Glows to fetch | Glows as the place | What you see |
| --- | --- | --- | --- | --- | --- | --- |
| 1 Range finder foot with its socket | Spring ring | Socket in its step, ring over it; two rubber buffers pressed in | The step | Socket | Step in the foot | A green socket looks down |
| 2 Hinge | Push a pin through | Bushes pressed in, two springs between the ears, mast's base over them; pin, spring ring | It stands over the ears | Bush, spring, base, pin | Ears, then the hole through all | Push the base down, it comes back |
| 3 Catch | Wind in, let it snap | Spring and bolt in the sleeve, sleeve on its thread in the leg, yellow knob | The sleeve | Sleeve | Hole in the right leg | **Click upright, click lying; pull the knob and it is free** |
| 4 Mast | Slide on, then clamp | Two tubes, two rungs, top block; eight clamp screws | A hand | Tube, rung, block | Base, then the tubes | A ladder without play |
| 5 Sender | Drop in | Glass, spacer, glass, spacer; lamp pressed in | Each lies on the last | Next piece | Open end of the tube | The lamp shuts the tube |
| 6 Receiver | Close a spring ring | Big glass, spacer, filter, ring; catcher snaps on | Each lies on the last | Next piece | Open end of the tube | Look through: the room is red |
| 7 Lens plate, and aiming | Screw in by hand, then turn one screw | Sender's ball and its ring, receiver's thread; bracket with two screws, spring, yellow screw | Its thread | Sender, receiver, bracket, yellow screw | Two holes, then the screw | **One turn walks a red spot into the ring on the bench card; the small lamp goes from amber to green** |
| 8 Turning prism | Press, then spin | Bearing and toothed ring pressed on, prism under a spring ring; motor, two screws, pinion | The press fit | Bearing, ring, prism, motor | Hub round the sender | Spin the ring and the spot draws a ring |
| 9 Range finder housing and cables | Slide in, then plug | Works from the front, four screws; board in two grooves; three cables, four plugs | Ledges, grooves | Works, board, plug | Housing's front, then its rear | Four yellow plugs in a row |
| 10 Window | Press into rubber | Rubber frame, dark glass, front frame, four screws | The rubber | Rubber, glass, frame | Recess, then the housing's front | Two dark glasses, a glint in the left one |
| 11 Range finder on its mast | Bolts, then swing | Head on the top block, four screws from below; cable through the rungs; cap, seal, two screws | It stands on the block | Head, lead, cap | Top block | Pull the knob, lay it down, lift it: click, and the prism turns |

Mast (1 to 4), sender (5) and receiver (6) are free in order.

## What moves

`SWING`, `SWEEP` at the top of the file. Slot (`SLOT_Z`, `SLOT_HALF_H`, `SLOT_HALF_W`, `BROW_Y`, `BROW_OUT`) and mast length `MAST` stand there too; tubes, rungs and head follow the slot's height.

- **Swing** 90 degrees, 0.5905 from the hinge line, |X| 0.097. Lying it fills Z16.215 to 16.446.
- **Springs** carry 8.8 of the 17.9 Nm: about half. The head weighs 1.8 kg in your hand instead of 3.6. Let go halfway and it still sinks on to its buffers.
- **Light** leaves through the slot 5.8 mm from its nearest edge (`CLEAR`, at least 5): the sender's ring comes that near, the receiver's narrow nose, 24 mm open (`STOP`), keeps 6. An echo from the ring comes back 2 degrees askew and uses about those 6 mm, so a slot a little off costs a little light and nothing else. If the slot sinks or rises, set `SLOT_Z`; for a much deeper brow run the check again.
- **Cable** bow at the hinge 112 mm long at every angle.

## Ready-made

Socket, cable plugs (sealed contacts), sender lamp, catcher, measuring board (chips soldered on), prism bearing (ground, sealed), geared motor (0.3 mm teeth inside). None larger than 0.125. Shared with the camera: motor HD-620, pinion HD-626, plug HD-659, rings, seal and screws. The socket's lower end is the camera's; it has its own number because the camera's is one piece with its lead.

## What the bridge needs

Four M8 threads and the 36 mm hole as in the README. **Fit the range finder foot with the mast lying down:** upright, the yellow knob (|X| to 0.069, over the front right screw) is in the wrench's way. The four M8 low screws are the bridge's; their heads sink into the foot.

**On the bridge** (page `finder` of `bridge.py`). Page 11 here leaves the mast up, so `finder` starts by laying it down: the yellow knob glows; pull it and swing the mast back. To fetch, the whole range finder then glows. Glows as the place: the range finder pad with its four threads. Green pose: foot flat on the pad, socket over the round hole, mast lying to the rear.

## Not proven

Strength, stiffness, water, heat. The springs' wire is worked hard, 1670 N/mm². Overlaps up to 1.5 mm count as touching, so thin fits and the cone's seat are by calculation. Gears are checked at rest, not tooth by tooth. Soft cables' ways in aren't checked. The aiming screw is out of reach once the housing is on.
