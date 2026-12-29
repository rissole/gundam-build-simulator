# Brief: the arm mast, the jaws' lock

Built and swept in `check.py`. The two eyes are 280 mm apart. The Ø48 pin draws down 130 mm to clear the 88 mm deep hasp before it folds 200° back. Files: `build_head.py`, model `mast_head`. The idea is agreed: the head keeps its chosen outline, and one clasp with a pin right through it says "shut".

**Why:** the arm, about 8 t, hangs in two jaws. The bell ends .110 under the ball, the jaws lie at .12 to .42 under it, and only two hinge pins at (±.16, −.50) are seen to hold them. The front seam has nothing across it.

**What is known** (head's frame: x, f, h from the ball, upright)
- The seam is at x 0, f .30 to .47. The jaws' ring has its outer face at radius .48 from h −.17 to −.32, bolt heads to .488; below that it slopes in, to radius .39 at h −.34. The bell's rim above it reaches radius .471, down to h −.11.
- Tipped for the bone, the seam lies on top, at h 1.46 over the floor, and the player looks down on it from the jaw stand, (1.50, .50), eye 1.63. Upright it faces forward.
- `Jaw_L` and `Jaw_R` turn 80° outwards about (∓.16, −.50).

**What it must be**
- **Heavy:** half as much again as in the picture. One deep hasp over most of the ring's width, or two side by side; thick lugs with gussets welded into the ring; pin about Ø50. The first picture looked like a gate latch on 8 t.
- **Hinge on `Jaw_R`,** the player's side, so that it swings towards him. The picture has it on the left jaw.
- **"Locked" as on the bar's end seats:** ring in `yellow`, a red band on the pin that shows only while the pin is not home. Seen from the jaw stand, open and shut. Rays from (1.50, .50, 1.63) prove it.
- **Closed there is no gap** between hasp, lugs and ring.
- **Nodes:** `Hasp` on `Jaw_R`, `Lock_Pin` on what carries it. Both move, so the game's side has two new things to set: tell it in `README.md`, "Into the game".

**Checks:** hasp open and shut, jaws 0 to 80° in 5° steps, at B .99 tipped and at B 1.90 to 7.80: against the carriage, tower, both parked elbow holds, the jaw handle's way, and above all the cart rolling to its bone stop with the jaws at 80°. `jaws()` in `check_cart.py` turns only nodes whose name starts with "Jaw": a hasp hanging on `Jaw_R` has to turn with it, so extend that first. Planted faults: hasp 40 mm further out; pin home with its band showing.
