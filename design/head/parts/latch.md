# Hinges and catches: what holds the face

[latch.py](latch.py), [latch.csv](latch.csv). Pictures: [apart](latch-apart.jpg), [together](latch-together.jpg) (there the left side stands next to the right; apart shows the first catch only).

**How it works.** Like a car door. On the robot's right each half hangs by a pin in a **lug**. The lug's neck comes at the pin from inboard, because the mask's folded edge sweeps round everywhere else. A **stop rod** through both lugs ends the swing (mask at 94, faceplate at 96 degrees); a round-nosed, sprung **plunger** pops up behind the fork's arm just before. The mask is too heavy for that alone, so a yellow **hold-open hook** under its lower arm snaps up behind the arm as well, like the dog behind a gate: steel stands in the way until you press its tab. On the left the pin runs into a **catch**: it pushes the open **jaw's** rear finger, the jaw turns 50 degrees, its front finger closes in front of the pin, and a yellow **hook** drops behind the jaw's tooth. **One spring** hangs between jaw and hook and does both jobs: opens the one, pulls in the other. Each hook has a shaft up to a **yellow knob** above the mask's edge, the mask's inside the faceplate's like the hands of a clock.

## Pages

Glow to fetch is the first piece named; the green pose is that piece seated.

| Page | Control | What goes on, and its joint | Held until then by | Glows as the place | Green pose | What you see |
| --- | --- | --- | --- | --- | --- | --- |
| 1 Hinge lugs | Press and wind in | Four bushes, click pins, springs and plugs. Short steel HD-545 in the smaller faceplate lug, long copper HD-568 in the tall mask lug | Finger and bore | Horn underside | Bush flush, pin springs back | Two different lugs |
| 2 Hold-open hook | Pin and press | Spring, hook, pivot, spring ring, ball, ball spring, set screw | Pocket and pivot | Mask lug ears, groove, then side bore | Pin through both ears, screw seated | Press the yellow tab until it stays down. Push the horn to reset |
| 3 Lugs and seats | Torque | Two lugs right, two seats left, 16 sunk screws into the posts' strips | The first screw | Four holes in the post | Foot flat on the post | Two hooks, two grooved plates |
| 4 Jaw | Press, then turn by hand | Lower plate; heel and sleeve stand on it; bush pressed into the jaw, peg pressed in; jaw over the sleeve | The bench, then the sleeve | The sleeve | Jaw's bore over the sleeve | A polished claw turns |
| 5 Catch hook and spring | Hook, then try it | Hook's journal in the plate, its peg; spring over both pegs; spacer with rubber ring; upper plate, four screws | Journal, pegs, spacer | The two pegs | Hook round its peg | **Push HD-303 borrowed from the faceplate tray (return after release) in: the claw closes, the hook drops with a snap. Turn the hook: the claw springs open** |
| 6 Second catch | Screws | The same 16 pieces, order free where it can be | As before | A second place beside the first | As before | Two alike |
| 7 Catches and releases | Slide, then drive the pin | Dovetail into the seat from inboard; taper pin, the upper from above, the lower from below; mask's shaft from below, tube from above; two levers clamped, two knobs | Groove, nose, your other hand | The groove's open end | Heel against the groove's end | Two knobs; each opens its own claw |
| 8 Stop rod | Screw in | One rod down through the upper lug into the lower | The upper lug | Hole in the upper lug's horn | Rod upright in the hole | Each half swings out, clicks, stands still |

- **Free order:** the catches (4 to 6) wait for nothing, so they can also be built first.
- **Page 7 before the bridge:** the catches come from inboard, through |X| 0.54.
- **Page 8 last, after both halves hang** (face.py's `hangf`, `hangm`): the forks slide on over the place where the rod stands. **One hoist.** Leave the faceplate upright on its click pin. Transfer the hoist to the mask and keep it there until the stop rod is in. The new hook doesn't change that: it keeps the open mask from swinging shut, but only the rod keeps it from swinging too far.
- **Hanging the mask.** Bring the pinned faceplate shut to clear the hoist approach. Light the yellow tab and press until it clicks. With the mask supported, bring its fork straight in from the front. The hook comes up under the fork from 12 to 2 mm out (`mount_at`). Light the lower bore and insert the pin from below. Swing both halves open together under hoist control before fitting the stop rod. Keep the mask supported until the stop is in.

## What moves

At the top of the file, each from 0 to 1: `JAW` (0 open, 1 shut), `PAWL` (0 dropped, 1 lifted), `SPRUNG` (plunger up, down), `HOLD` (hold-open hook dropped in, lifted). `jaw_at(d)` and `pawl_at(d)` give both for a pin d before home: the pin turns the jaw over its last 50 mm; the hook rides on the rim (14.5 degrees), and drops 9 mm in the last 1 mm. The spring is 39 mm open, 57 mm shut; draw it between its pegs. Knobs turn with their hook, 22 degrees, towards you.

**Hold-open hook.** `hold_at(o)` gives `HOLD` for the mask o degrees open: 0 up to 22, then the arm comes over the nose's slope and presses it down, 0.8 from 54 on; at 93.5 it is 0 at once: the snap. The mask stops at 94.2. Turn the hook (HD-548) about its pivot, 13 degrees in all; tab and nose go down together. Its small spring stands between two pockets: 40 mm long, 31 pressed.

**Letting go of the mask.** Press the yellow tab and let go. The 8 mm ball catches the dimple and holds the hook down. Walk to the glowing left cheek and pull its rear edge. In `shut_at(o)` the fork meets the horn at 11.0° and trips the hook by 8.7°. The hook springs up for the next opening. Ball friction and spring forces still need a physical trial.

## Strength and hand force, by hand

face.py's pieces now weigh **57 kg (faceplate) and 176 kg (mask)**, not 125 each. Open, their middles are 0.79 and 0.78 in front of the posts.

| | Faceplate | Mask |
| --- | --- | --- |
| Moment on the lug | 440 Nm | 1,340 Nm |
| Neck, 50 wide | 20 MPa | 19 MPa |
| Foot's rib below the neck | 31 MPa | 113 MPa |
| Most loaded screw, M8 | 2 kN | 3.0 kN |
| 25 mm pin, bending | about 85 MPa | about 200 MPa: alloy steel |
| Bushes, pressure | about 41 MPa | about 32 MPa |
| Friction in the lined bushes | 16 Nm | 26 Nm |
| Click pin, with rubbing | 16 Nm, 257 N spring | 18 Nm, 420 N spring |
| **To pull it out of its hold, one hand at 1 m** | **32 N** | **44 N**, tab pressed |
| **Stays put on a tilt of** | 4 degrees; click alone 1.6 | **over 15 degrees by the hook;** without it 1.9; click alone 0.7 |

- **Long click spring:** wire 2.8, 13.6 across, 16 turns, 30 N/mm; 66 mm long up, 61 pressed; 420 and 555 N, 990 MPa at most.
- **Hold-open hook, 5 degrees of tilt:** 117 Nm about the hinge line. Half a millimetre of play, 0.8 degrees; then the arm meets the nose 40 mm from the line: 2.9 kN, square to the way the hook moves, so it can't push the hook out. The nose stands 12 mm deep behind the arm.
- The lug's front wall backs the hook right behind the nose with 3.7 kN; the pivot pin gets only 0.8. Most strained is that wall at its low place, about 92 MPa with bending and twist. At three times the load (350 Nm, 15 degrees) that is 280 MPa; forged and tempered steel stands 450, so **nearly five times over**.
- Bearing under the nose's edge 24 MPa, hook's overhang 21 MPa, the foot's screws 0.6 kN more each.
- **Tab: about 35 N.** Spring 15 N in, 28 N pressed (wire 1.2, 11 across, 1.5 N/mm). While the mask leans on the hook, friction holds the tab fast: push the mask back against the rod first.
- Stop rod: 150 N at 1 m against the stop gives 4 kN on it, about 500 MPa in a 9 mm hardened rod.
- Catch: 3 kN on the pin gives 126 Nm on the jaw and 4.9 kN on the hook, which stands square to the tooth. The knobs need about 25 N (mask) and 45 N (faceplate) with nothing pushing on the face.

## Ready-made

Nothing. The bushes' slippery lining is part of the bush.

## What others need

- **Frame:** 16 threads M8, 34 deep, in `TAPS`: |X| 0.721 and 0.768/0.769, in the posts' strips. The mask lug's two lowest moved down to Z 15.808 and 15.850, or the new catch would stand in front of them; its foot now reaches to Z 15.790.
- **Plunger and fork:** the arm presses the plunger down as it passes (`MEETS`).
- **Face:** the upper bushes' flanges fill the 2 mm above each lug, so the fork's upper arm rests on them (Z 16.260 and 16.091).
- **Guards:** a catch's outer cheek ends at |X| 0.798, about 27 inboard of the guards' returns.

## Not proven

Strength and friction are by hand. The spring is checked as a straight rod between its pegs. Overlaps up to 1.5 mm count as touching, so thin gaps are by calculation: 2.7 between stop rod and the mask's folded edge, 1.9 round the horns, 0.2 at the bushes. How the forks slide on past the raised plunger isn't checked.
