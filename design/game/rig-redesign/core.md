# Power core on the heavy module rig: rig packet

2026-12-25. For Game Integration, Workshop and the clamps' [model brief](../../torso/core/model-briefs/02-core-rig.md). The build, its order and its refusals are in
[direction.md](../../torso/core/direction.md#the-build), the parts in the [breakdown](../../torso/core/breakdown.md). World metres on the rig: x east, y up, z to the gantry;
core axis x 3.25, y 1.30, robot Y = 13 − z.

## What it holds

| Steps | Held by | Load |
| --- | --- | --- |
| 1 to 15 | Four pads under the two rails, at z 12.65 and 13.75, y 0.97, as today. **They hold steel, like the bench stands:** the first pieces laid on them are two loose rails, on rubber faces at 45° | Up to 1.9 t; drum Ø0.84 × 1.71 with the nose, ring Ø0.94. Open door to x 2.54, z 14.95 |
| 12, 13 | The two clamps on the lid | Lid raised 0.06, pressed to y 1.72 |
| 16 on | The crane, both ends | Clamps must be raised and aside first |

The core never rolls, so there is no roll ring. Nothing on the floor but the button post.

**What is built here,** piece by piece: the bottom shell, 11 pages, 121 pieces, all from above and inside ([pages](../../torso/core/shell.md#the-build)). Everything else arrives finished from the workbench. You stand on the near side; the near rail's
screws and the near upstands' are reached from the rear or the nose end, so both ends stay free to walk to. The far panel crosses the empty shell 0.42 m up, over the nose plug's nut.

## Clamps

- **Two posts** at (2.67, 12.65) and (2.67, 13.75), on brackets from the core's own west rail (x 2.90, y 0.65). Fixed sleeve Ø90 to y 1.60, steel rod Ø60, hub Ø110.
- **They rise 0.25 m, then turn 100° aside** towards the nose. Arms 0.58 long, 0.10 square, axis y 1.77 down and 2.02 up; rubber heads 0.12 × 0.15, underside y 1.72 and 1.97.
  Over the head the arm steps up, y 1.782 to 1.84 when down, so rubber and arm don't share a space.
- **One bar** on a pin through each head, 0.12 above the arms' middle, keeps the arms parallel, so they swing as one, 0.19 m over the raised lid. It passes 20 mm over the front hub. Its grip hangs in front of the nose: y 1.91, 1.35 m from your eye over the lid,
  2.03 m aside. You pull it from the buttons' stand.
- Aside, everything is 0.10 m clear of the drum, and the core lifts straight out.
- **Looks:** fixed parts slate, moving parts yellow, rods bright steel, black rubber heads. Hoses run from each sleeve down to a valve block on the rail.

## The crane's rigging

- **Yoke (rear):** two fingers, r 0.424..0.466 at 38.6..51.4° each side, 0.12 deep, in the ring's upper notches; arch r 0.50..0.59, 0.04 thick, 0.02 behind the ring; magnet seat
  0.12 square, centred 0.545 above the axis, so it reaches in to r 0.485: everything inside r 0.48 stays open for the top dock bolt. It carries up to 10 kN.
- **Bridge (front),** reshaped for the new pads: two curved shoes at r 0.458, 41..53° each side, 0.10 long, from z 12.83; beam at y 1.88; handle at x 3.67, y 1.62. The handle arm starts
  at x 3.61, or it would cut the pad. It keeps the old limits: |X| 0.48, Z 12.22..12.56, forward to Y +0.17.
- **One new move:** the crane comes down 0.14 m behind, then slides 0.14 m forward with both ends. Off again the same way. In the dock, only the yoke does this: 0.14 m back, then up.
  No new control: it is the end of the crane's own trip. The magnets close with a clack; the yoke takes hold after 8 mm of lift.
- **The bridge still lifts straight off** at the dock's handover: its shoes only sit on the pads.
- New pickup points from the core's middle (Godot, y up, z rear): front (0, 0.58, −0.15) as now, rear (0, 0.545, 1.245).

## Controls

| Step | Control | Kit | Where |
| --- | --- | --- | --- |
| 6 Push the heart in | Lean | New `lean`; bar is on the heart | Stand (3.95, 15.60) |
| 7 Swing the door shut | Heavy door | New `shove`; bar is on the door | Stand (3.65, 15.25) |
| 8 Throw the lever | Door lever | New `haul`; lever is on the door | Same stand |
| 11, 15 Swing the clamps | Grab handle, both ways | `grab` with `t_bar` | Stand (4.55, 12.15) |
| 12, 14 Down, Up | Pair of buttons | `run` with `lift_buttons` on `control_post` | Post (4.15, 12.20), same stand |

All other steps are carried parts, bolts and the crane, as in the direction's table. No neighbouring steps share a control, and no control works two mechanisms.
Down stops on the lid at y 1.72. Letting go of the bar leaves the arms where they are. The arms turn only when fully up, and Down works only with them fully over.

### The three new controls

| | Lean (`lean`) | Heavy door (`shove`) | Door lever (`haul`) |
| --- | --- | --- | --- |
| **Input** | Hold E, then W or S. Player stands still, mouse looks | Hold E, mouse moves the hand; the view follows by a third | Hold E, mouse carries the hand round the boss; view as Heavy door |
| **Travel** | 0.845 m to go; rests at 0.845, 0.64, 0.32 and 0 | 100° to 0 | 90° (up) to −22.5° |
| **Speed** | Crawls 0.10 m/s to 0.02 m short of a rest's coil, then jumps 0.20, 0.32, 0.32 m in 0.35 s each | Hand gives up to 60°/s; slows 15°/s each second alone; the last 10° at 12°/s at most | Up to 90°/s for 26°, 45°/s to 68°, then the last 45° by itself in 0.15 s |
| **Let go** | Stays at the last rest | Coasts, or stops where it runs out | Before 68° it springs back up in 0.5 s; after, it finishes |
| **Back again** | S, the same rests, no snatch | Shove it the other way | Pull it up past 45°; the rest is light |
| **Sound** | Low strain, then a thump a coil | Hinge groan, soft air, deep thud | Bolts scrape, one boom |
| **Saved** | The rest it is at | Angle; a moving door saves as stopped | Up or home only |
| **Refused** | Docked: "Crane the core back to the rig first." (it can't be in before door and coils) | Shutting: "Push the heart home first." Opening: "Pull the door lever up first." | Down: "Swing the door shut first." Up: "Unhook the crane first.", docked also "Take the backpack off first." |

Each needs its own script beside `rig_ring.gd`, one line in `RigControls`, and a case in the controls test. Speeds are starting values for rough play.

## Refusals

Fitting: the table in [direction.md](../../torso/core/direction.md#what-stops-a-mistake). Taking off: the table in the [breakdown](../../torso/core/breakdown.md#taking-it-apart-again).
On the rig itself, and for the backpack:

| Tried | Told |
| --- | --- |
| Swing the bar with the clamps down | "Press Up to raise the clamps first." |
| Down with the arms part-way | "Swing the clamps over the lid first." |
| Crane trip for the core with the clamps over it | "Swing the clamps aside first." |
| Backpack trip with the door lever up, or the door open | "Throw the door lever first." / "Swing the door shut first." |

## What the hip build keeps

The core's clamps, bar, button post and saddles are one set, shown only with the core on this rig. **Unchanged, in look, place and feel:** feet, screws, crossbeam, corner marks, INSERT button, the
`pelvis` post, gear, riser and plate, its four hold-down hooks and pins, the hip clamp's wheel, and all their commands and saves. The other sections' inserts and jaws stay until their own packets.
Goes: the core's two fixed-post jaws and the crane-landing close. Proof: `hip_rig_look_inserts_test` and the hip stages pass untouched.

## For Workshop

- Floor for the button post at (4.15, 12.20), and stands (3.95, 15.60), (3.65, 15.25), (4.55, 12.15) kept free.
- Crane: the 0.14 m move, the new pickup points, and a place for the yoke with the bridge.
- **Storage:** the door needs its own place, 0.80 × 0.80 × 0.25, best standing near the rig. Its small parts, the skins and rails, and the finished pieces waiting for the rig are
  counted in the [breakdown](../../torso/core/breakdown.md#for-other-departments).

## Not proven

Real clamp and hose shapes, walked stands, the crane's slide in the game, and how any control feels. Sums and sampled geometry: `breakdown_checks.py`.
