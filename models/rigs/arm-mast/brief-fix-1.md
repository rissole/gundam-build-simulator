# Brief: the arm mast, fix run 1: cart, glove stand, buttons' post

This brief is self-contained. Don't open AGENTS.md, skills, workshop state or other documents unless named here.

**You change three files** in `models/rigs/arm-mast/`: `build_cart.py`, `build_glove.py`, `build_stands.py`, and by running them the models `arm_cart`, `cart_v_post`, `cart_heel_post`, `cart_trestles`, `mast_glove_stand` and `mast_buttons` in `output/`. Pictures go to `work/fix1/`. Change nothing else, rebuild nothing else, don't commit. The models exist and are accepted: change only what stands here.

**Look at once:** `look.jpg` in that folder: the target for finish. A shop-made, heavy, greased machine in yellow and slate; every piece bolted, welded or pinned to the next. The player stands 0.6 to 1.5 m from all of this. Large faces stay calm: detail sits at edges, joints and feet, not scattered over a plate.

## Coordinates
Metres in this brief. `build_cart.py` and `build_glove.py` are written in millimetres.
- **Cart:** (x, s, z): x right, s backwards from the mast towards the push bar, z up from the wheels' floor. Read `build_cart.py` lines 1 to 60 for its helpers and the functions you change (`trestles`, `post`, `heel_link`, `bed`, `bar`), nothing more.
- **Glove stand:** (x, y up, z). Function `stand` in `build_glove.py`.
- **Buttons' post:** (x, f, h): x right, f forward, h up, inside `p.frame(MAST)`. Function `buttons` in `build_stands.py`.

Rooms are boxes in `cart_spec.json`, `spec.json` and `check_glove.py`. They are already the new ones; don't edit them.

## 1. The cart's posts look too thin (`post`, `heel_link`)
From the side a gear 0.9 m across stands on a stick 60 mm wide, and the heel's plate on bars 40 mm wide. Give every leg **a rib along its back**, the side away from the mast (+s), like the web of a jack stand: `yellow`, as wide as the table says, its foot end cut at 45°, its outer edge capped by a flat strip 6 mm thick, and a weld seam that shows where it meets the leg. Outlines in (s, z), millimetres, right side; the left one is mirrored. **Keep to them, cap included:** the heel's pad swings past the V's ribs with about 10 mm to spare. The V's rib is 26 mm wide: its long outer edges, or its cap's, get the 2 mm bevel.

| Node | x of the rib | Outline |
| --- | --- | --- |
| `V_Post` | 47 to 73 | (1021.2, 282), (1040, 301), (1046, 340), (1067, 450), (1024, 799), (1021.2, 799) |
| `Heel_Front` | 52 to 68 | (1746, 257), (1770, 278), (1770, 450), (1752, 559), (1746, 559) |
| `Heel_Rear` | 92 to 108 | (1906, 257), (1930, 278), (1930, 600), (1912, 719), (1906, 719) |

**The V's feet** (`V_Foot`): a doubler plate with four bolts round the hinge pin on the outside of each lug, so that the eye sees what the post stands on. The room ends at x ±94 mm, so make place: lugs |x| 80 to 86 on both sides, doubler 85 to 90, bolt heads out to 93.5 at most, at s 992.9 ±24, z 180.8 ±14, radius 6 at most; the box that joins the lug to the bed (`box(S,i*90,i*102,…)`) starts at `i*84`.

## 2. The trestles' two columns are plain boxes (`trestles`)
`Rear_Trestle` x ±.06, s .50 to .65, z .27 to .82, and `Foot_Trestle` x ±.055, s 1.49 to 1.54, z .27 to .72. Each is a closed box whose front and back sheets lie on the room's faces; its two x sides stand 9 mm back. Work on those two sides only; front and back stay flat. **Lips** at the four corners, the outer 10 mm of x, 10 mm deep in s; between them, on each side, one stiffening rib half-way up and a row of three plug welds. **Foot plate:** the `deep_slate` base's top goes down from z 270 to 254 mm; plate x ±100, z 253 to 262, four bolts at x ±85, s 575 ±55 (rear) and 1515 ±22 (foot), heads to 270 at most; the column's sheets and gussets start at 261. Same rooms.

## 3. The cradle for the axle catcher (`bed`)
Its front one stands at s .125 to .155 and cuts into the mast's open jaw. **Move it to s .430 to .460:** in the loop `for y in [140,1045]`, 140 becomes 445. On both cradles the base plate becomes z 220 to 227 mm, the two uprights start at 226, their tops stay, and two studs at x −280 and −240 bolt the plate to the side rail, heads to z 235 at most.

## 4. The push bar (`bar`)
- **The release button is a blank black cap.** Give it a down arrow like the mast's own buttons: `yellow`, raised, 46 mm tall, 34 mm wide, with a shaft 14 mm wide, pointing down (−z) when seen from +x. The cap's face goes back to x .457 and the arrow stands out to x .460, which is the cap's limit. It belongs to `Button_Cap`.
- **The lock pin has no hole.** The kit's pin, Ø29, lies along x at (s 2.129, z .290) and ends inside the right leg's solid tube. Cut the right leg there: an eye, `ring_solid` along x, x .341 to .379, outer radius .027, bore radius .017, 24 sides, centre (2.129, .290), with a `steel` face ring x .376 to .380 on its outer side, same bore. The leg stops at the eye above and below and is welded to it: its lower piece ends 32.5 mm along the leg from its foot, the upper one starts at 69 mm; the hose along the leg starts above that (now at 58). Nothing stands in the bore, all the way through. The left leg stays as it is.

## 5. The glove stand's foot (`stand` in `build_glove.py`)
The foot plate is .24 × .24. It gets **.185 across x**, .24 along z as before; its anchors move to x ±.070. Nothing of the stand may stand outside x ±.0925. All else stays.

## 6. The buttons' post, built where it stands (`buttons` in `build_stands.py`)
Until now the model was built elsewhere and turned into place. Now its origin is the mast's, (0, 0, 0), and nothing turns it.

- **Post:** axis at (1.25, −.92), on the mast's floor plate, top at h .02. The player stands at (2.45, −2.00) and the head faces him: the direction from the post to him is (.743, −.669). So write the post and head round their own axis, front towards +f, inside `p.frame(MAST @ Matrix.Translation((1.25,-.92,0)) @ kit.rot((0,0,1),-132))`: what is now at (1.80 + a, −1.15 + b, h) goes to (a, b, h) in that frame. Head, slope (25°), post .10 square, gussets, conduit and clips keep their shapes, but two things change sides: conduit, clips and hexagon to a +.025 (now −.020), the two gussets in the x planes to a −.026 (now +.026). So the conduit drops at (1.183, −.893) into the duct's lid.
- **Mount:** `kit.obj("Mount_Buttons", at=at(1.25,-.92,.885), m=kit.rot((0,1,0),-132) @ kit.rot(X,-25) @ FRONT, parent=top)`.
- **Foot,** not turned: plate x 1.13 to 1.37, f −1.04 to −.80, h .02 to .045, anchors at x 1.15 and 1.35, f −1.02 and −.82, clear of the turned gussets.
- **A low cable duct ties it to the mast's right foot,** whose edge is at x .98: from x 1.195, over the foot plate and against the post, along f −.97 to −.88 to x .992, then back along x .992 to 1.09 to f −1.31, top at h .11: `slate` with a `deep_slate` lid held by screws every 80 mm, mitred corner, sealed ends. A tab x .98 to .995, f −1.45 to −1.30, h .02 to .08 bolts it to the foot's side with two bolts at h .06.
- The forks and cup that once held a turning bar here are gone: don't add them.

## Rules
- Materials: only those that each model has now, plus `yellow` for the arrow. No textures, no lettering.
- Triangles and KB: limits are in the JSON and generous; no need to save.
- Each solid is closed, faces outward, and touches or enters another solid of its node. Two colours never share a plane: keep faces 1 mm apart.
- An edge 60 mm or longer between two faces both wider than 25 mm gets a bevel of 2 to 4 mm.

## Check and pictures
All from the repository's root, each as `blender -b --factory-startup --python-exit-code 1 --python models/rigs/arm-mast/FILE -- ARGUMENTS`:
1. build: `build_cart.py -- arm_cart cart_v_post cart_heel_post cart_trestles`; `build_stands.py -- mast_buttons`; `build_glove.py` (no arguments; it also rewrites the two gloves, unchanged).
2. check: `check_cart.py`, `check_glove.py` and `check.py -- mast_buttons`. Each must end in `ALL PASS`. Run them; don't change them.
3. one sheet, `work/fix1/sheet.jpg`, 1800 × 1200, six views, plain grey floor, one sun and a soft sky. Take the way of drawing from `sheet` in `build_cart.py`, in a script of your own in `work/fix1/`. Load the GLBs from `output/`; don't import a build script, because that builds and exports. Views: (1) cart from the right and a little behind, posts up, a plain disc Ø.90 and .06 thick on the V's rollers; (2) the V post's foot close; (3) the heel post from behind; (4) both trestles on the bed; (5) push bar's lower right corner with the button in view and the lock pin's hole open; (6) the buttons' post from the player's eye, (2.45, −2.00, 1.63), with `output/mast_tower.glb` at the origin and the kit's `lift_buttons` on the mount.

At most three rounds of render, look and correct after the first pass. Run Blender in the foreground with a long yield, build and check in one command, output through `| tail -30`. Then stop. End with ten lines at most: triangles per model, check results, what you left out and why.
