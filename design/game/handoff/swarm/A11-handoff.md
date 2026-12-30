# A11, A13 and A15 • Hand cart and hose lengths of the left arm

Recover from [Current shift](board.md#current-shift) and [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) in main. Branch `swarm/A11`, worktree `.claude/worktrees/A10`, from `f8bf2889`. Not pushed. Design only. Bone, elbow, the five A10 units, `design/arms/model-briefs/` and `models/` are untouched.

**Settled: the hand cart (A11).** The hand needs no pilot, shoe or recess for it, so fingers, thumb and palm can be modelled as drawn. The cart changed instead: every palm part now rides on shoes that keep it level, where one off-centre point let it tip or slide. See [What the cart holds the hand by](../../rig-redesign/hand_cart.md#what-the-cart-holds-the-hand-by). `palm_holds`, `sleeves_hold`, `pilots_hold` and `let_go` in `hand_cart.py` check it, and the same sum refuses each old single point. No number, piece, page or outside shape of the hand changed.

**Settled: the hand cart after its review (A15).** Nothing on the palm pages holds by rubbing except a squeezed clamp.

- **Supports.** Heel post, thumb post and slanted bracket have real side stops. The knuckle blocks got a hook through the wire hole, the back plate rides on four long rods. The hand's shapes, numbers, holes and counts are unchanged.
- **Test.** `palm_holds` covers all 18 pages, 60 screws and the 25 pieces without shoes, and refuses the three old supports. `thumb_sits` covers every thumb page and sweep.
- **Thumb.** Six sprung catches take its flange as it drops in. The tip rest is there from the start.
- **Player.** [One named control a page](../../../arms/parts/palm.md#build). A lit kneeling mat, driver rings and the Crouch prompt for the heel post.
- **Names.** Bevel bracket → Slanted bracket, Socket beam → Socket bar, Contact strip → Copper strip, Insulator → End cap, Digit socket → Finger socket, Wrist jumper → Wrist wire, Back spacer → Spacer tube. Numbers stay. `models/arms/parts.csv` and `groups.csv` still carry the old names.
- **Open.** The finger bench: six plain posts under a curled finger, no side stops, not in any holding test. The mats against the hall's floor plan.

**Settled: the two hoses and the cable across the elbow (A13).** Units: mm.

- **Radii.** 84 wherever a line slides round something, 200 where it slides in the open, 45 at the two upper ports and 60 into the cable's lower bore, which never move. [Every bend and its reason](../../../arms/parts/lines.md#how-tight-each-bend-is).
- **The corner above the upper shoe** is carried now. Each take-up track AR-361 has an arm with three flanged quarter saddles. Upper track: inside of the corner. Lower track, the same part turned round: under the lower runs. AR-361 grew from 537 × 116 × 44 to 650 × 262 × 183 and is the only outside shape that changed. The two cable shoes' blind spring pockets moved 0.9 outwards.
- **Cuts.** Return 4517, pressure 4559, cable 4572, all from the 4650 blank.
- **For the modeller.** [Centre lines at 0, 90 and 140°](../../../arms/parts/lines-paths.csv), [held places and gaps](../../../arms/parts/lines.md#the-centre-lines-for-a-model). Other angles come from `lines.run(line, degrees)`.
- **Checks.** `lines_move.py` measures radius and slide of every bend, refuses the old 45 and 55 corner and a cut that is too short. `lines_move.py gaps` searches the nearest neighbours, `table` writes the centre lines. `lines_fit.py` runs the first of them.
- **For the player.** [Threading the three elbow lines](../../../arms/parts/lines.md#threading-the-three-elbow-lines).

**Next**

1. A fresh review of the branch. **The lines have had none, the hand cart none since A15.**
2. Modelling: run `python3 models/arms/src/design.py` and `design.py groups` again. Both lists still give AR-361 its old size, and the Lines row of the brief index still says Blocked with the old cuts.
3. Workshop: the two tracks need a 700 × 560 × 200 tray.

**What I ran into**

- The parts checks share two slots over the whole machine. A script in `design/arms/parts` that starts its own helper processes takes both and stops everyone else's.
- A solid's `depth` outside a corner or a bore's mouth reads nearer than it is. For a true gap use `exact` in `lines_move.py`.
- The first saddle arm stood in the way of the rear draw plate AR-726 on shell page 10. Only `lines_fit.py` at 90° saw it. The arm is a flat plate now, and the check also slides the draw plate in from both sides.
- `finger`, `thumb` and `palm` together take over three minutes. Run them in the background.
- Searching the whole repo for `4553` prints pages of game data. Search `design/arms` only.
- A clamp on the liner's edge can back off 35 at most before it meets the wrist plate.

**Not proven:** the strength of the side posts, stems and portal, the clamps' opening movement, and the finger's first curl on the bench. On the lines: the hose and cable makers' bend ratings, wear on the saddles, whether the take-up springs are strong enough to keep stiff hoses down in their grooves, and hand room for laying each line on its saddle.
