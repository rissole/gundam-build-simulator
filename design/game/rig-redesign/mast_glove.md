# The mast's glove

The control for the robot's hand, refining [mast.md](mast.md#the-controls). **You put your hand in a small powered copy of the robot's hand, and the big one does what yours does.** Numbers and checks: [mast_glove.py](mast_glove.py). Model: [brief](../../../models/rigs/arm-mast/brief-glove.md), [built views](../../../models/rigs/arm-mast/output/glove-sheet.jpg). Nothing is in the game.

![Worn at the stand: open, closing, thumb up, round the tie bar](mast-glove-a.jpg)

## How it is worn

| | **A: at its stand (chosen)** | B: worn, and you walk |
| --- | --- | --- |
| Put it on | Hold E: it lifts out of its cradle on to your hand and the view turns to the robot's fist, 0.35 s | Press E: it comes on to your hand, low on the right of the view |
| Work it | Same hold: draw the mouse | Hold E and draw the mouse; otherwise look and walk, up to 1.5 m from the stand |
| Put it back | Let go: it sinks into the cradle, its fingers as you left them | Aim at the cradle, press E |
| For | One hold, like every other control. The approved picture shows it | Your fist and his side by side from any place you choose |
| Against | You see the fist from one place | Two more presses each time, a cable that follows you, hands full until it is back |

[Picture of B](mast-glove-b.jpg). **The user chose A, worn at its stand, on 29 December.**

## What your hand does

Glove and robot turn every knuckle by the same angle. Mouse down closes, up opens; mouse sideways swings the thumb. Nothing else moves: the wrist is locked at each step where the glove is used, and its trial comes before there is a hand.

| | Your move | Robot |
| --- | --- | --- |
| **Fingers** | Down 500 px, at most 2.0 s for the whole way | Little finger first, each next one 12 % of a finger's travel later. Three knuckles together to 66, 84, 84° |
| **Thumb** | Sideways to the palm 300 px, at most 1.2 s | Swings to 41° and curls 30° over the first 0.6, then to 49° and 70°. Its fold stays at 0 (2° at the very end, robot only) |
| **With the tie bar in** | Down | Long fingers stop at 7, 90, 62°, short ones at 7, 80, 74°. Over the last tenth the thumb comes back from 41 to 35.18° on to the bar. Sideways does nothing: the bar is in the thumb's way |

- **Weight:** the robot follows 0.12 s behind. A finger that meets the bar stops yours too, one after another.
- **Fingers and thumb never block each other,** so any order works, and a thumbs-up is yours to find.
- Let go and both hands stay as they are. Saved per arm: how far the fingers are shut, how far the thumb is across.
- **Lens on the back of the hand:** dark without power, amber when it is wanted, green when the pose is right, red when held.

## The three times it is used, each arm

| Step | You do | Lit | Turns green |
| --- | --- | --- | --- |
| [First grip](../../arms/parts/palm.md), after the digit leads | Down, sideways, back, up: the first time the hand moves. The fingers shut, the thumb goes over them, and back in reverse | The glove in its cradle, then a ghost of the robot's hand in the next pose: fist, thumb across, thumb back, open | Hand in the ghost, each time; done when it is open again |
| Thumb ready for the bar | Sideways only, to a soft stop at 0.6 | The glove, then a ghost of the robot's thumb | Thumb in the ghost |
| Close on the tie bar | Down only, until the last pad bears | The glove, then the bar between the fingers | Fist round the bar |

Between them come the holders' pins and the bar, by hand, so the glove never follows itself. In between it is free to play with. **If the bar is next and the hand is shut or the thumb has moved, the glove lights up again** with the ghost of the open hand and its thumb ready; the bar's own place lights only when the hand is right. Once the arm is hauled up the glove does nothing.

| Tried | Told |
| --- | --- |
| The glove on the far side | "Use the other glove." |
| A finger or the thumb not plugged in | "Plug in the finger leads first." |
| Oil off | "Plug both oil hoses in first." |
| Mast power off | "No power" |
| The tie bar, hand not ready | "Open the hand first." |

## Sizes and places

- **Scale 0.15** of the robot's hand: fingers 0.18 long, 0.042 apart, 0.17 across the knuckles; hand and cuff 0.36 long behind them. Fourteen moving parts: three in each finger, two in the thumb.
- **Stand** at (±1.7075, 4.25), on the palm's side, foot 0.185 across x and 0.24 along f, nothing outside x 1.615 to 1.80 (the hand bench needs 0.75 on one side, the east wall on the other). Turned with its cradles towards the mast. The robot's palm side has the glove that works: x −1.7075 for the right arm, a right glove; +1.7075 for the left arm, a left glove.
- **You** stand on the outer side, at (∓2.18, 4.90) for the right and left arm, facing the robot's palm, the stand to your right. The glove is 1.00 from the eye and lies as the robot's hand does: same hand, thumb up, fingers to your left. So glove and robot curl the same way in the picture, and the robot's palm is turned to you.
- **Why not behind the stand, the first place:** the crane column's foot fills that place in the east, and from anywhere beside it glove and robot's fingers don't fit one view. From the outer side the whole hand, a metre of bar and the glove take about two thirds of it. The same place works in the west: it is clear of the empty pallet on its rest by calculation. No box for the glove's power.
- Lying: wrist (±1.7075, 4.13, 1.02), level, thumb up, fingertips away from the mast. Worn: wrist (±1.5875, 4.15, 1.20), tipped up 20°. It goes 0.10 straight up first.
- The game draws the cable from `Loom` on the glove to `Loom_Post`, Ø24, 0.75 long for A, 1.9 for B.

![Lying and worn](mast-glove-stand.jpg)

## Checked, and not

`python3 -B design/game/rig-redesign/mast_glove.py` uses the arm's own finger and thumb parts. All pass:

- Thumb against the first finger, 4,250 poses 1° apart: no touch. The same test refuses the thumb folded across a closed fist.
- Closing on the bar, 1° apart: only rubber presses it, 3.4 mm at most, 1.5 mm at the thumb. The same test refuses 3° more.
- The robot's fingers stay 120 mm or more from the worn glove, a single finger opened from its dock included.
- The hand clears the stand on the way up, and the whole glove in use (the finished sleeve against its cradle is `check_glove.py`'s job), and leaves room for somebody working at the [hand cart](hand_cart.md) (60 mm at the tightest stand).
- The glove never hides the fingers, the thumb or the bar. Hand and glove fit one 107° view, fingers open or shut.

**Not proven:** the glove against finished models of the hand and the cart's bench as they really stand; the cable's path; how it looks and feels. The fingers' stops at the bar come from [finger.md](../../arms/parts/finger.md), not from the finished tie bar.
