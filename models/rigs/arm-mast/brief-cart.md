# Brief: the arm mast's cart, its inserts, the axle catcher and the dock

This brief is self-contained. Don't open AGENTS.md, skills, workshop state or other documents unless named here.

**You write one file,** `models/rigs/arm-mast/build_cart.py`, and by running it six models in `models/rigs/arm-mast/output/`, plus pictures in `models/rigs/arm-mast/work/cart/`. Change nothing else. Don't commit.

**Look at once each:** `models/rigs/arm-mast/look.jpg` (the target for finish), `models/rigs/arm-mast/output/stands-sheet.jpg` (finished pieces it stands beside), `design/game/rig-redesign/mast-cart.jpg` (plain blocks: size and pose only).

## The machine
A low hand cart brings a robot's forearm, 1.26 t, to an 8.9 m mast. The player pushes it by its bar until two hooks catch it. He then pumps the same bar like a pallet truck's: an oil ram slides the cart's table 60 mm up a 45° slant and gear teeth mesh. Two posts carry the forearm: a V with two rollers under its elbow eye, a level pad under its heel. Later both posts lie down flat towards the mast, the bar lies down away from it, and the cart is walked out under the finished wrist. The axle catcher is a loose tool: a cage that catches a pilot when an axle is drawn into the elbow. The player stands within a metre of all of it: **welded plate, channel and turned steel with bolts and hoses that hold something, not boxes.**

## Coordinates
Metres, **(x, s, z)**: x right, s along the cart away from the mast, z up. Cart models: s 0 is the cart's origin, z 0 the floor under its wheels. `dock_strips`: the same axes in the mast's metres, the shoulder over (0, 0). `axle_catcher`: x is the axle's axis, 0 the elbow's middle. `±` means mirrored in x. The kit writes `(x, y up, z)`: inside the frame below you write (x, s, z) and axis names `'x'`, `'y'` = s, `'z'` = up. Node places go through `at()`.

```python
import json, sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.dont_write_bytecode = True
s = spec_from_file_location("rig_kit", HERE.parents[1]/"rig-kit/build.py"); kit = module_from_spec(s); s.loader.exec_module(kit)
kit.OUT = HERE/"output"; MAST = kit.rot((1, 0, 0), -90); at = lambda x, y, z: (x, z, -y)
SPEC = json.loads((HERE/"cart_spec.json").read_text())
def strips():
    p = kit.Part()
    with p.frame(MAST): p.span("steel", (.34, 1.20, 0), (.54, 2.10, .02), .002)      # both corners, bevel
    top = kit.obj("Strips", p, at=(0, 0, 0))
    # a child: kit.obj("Hook_R", part, at=at(place minus the parent's place), parent=top); its solids are drawn about its own place
    # an empty: kit.obj("Mount_Bar_Pin", at=at(.44, 2.129, .22), m=kit.rot((0, 1, 0), 90), parent=cart)
MODELS = {"dock_strips": strips}
names = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else list(MODELS)
for n in names: kit.reset(); MODELS[n](); kit.export(n)
```

Calls on a Part: `span(mat, lo, hi, bevel)`, `box(mat, centre, size, bevel)`; `prism(mat, outline, axis, lo, hi, bevel)` with the outline as (z, s) for `'x'`, (x, z) for `'y'`, (x, s) for `'z'`; `rod(mat, a, b, r, n)`; from here on `axis` is a vector: `lathe(mat, base, axis, [(t, r), …], n)`, r never 0; `ring_solid(mat, base, axis, [(t, r), …], inner_r, n)`; `torus(mat, centre, axis, R, r, nu, nv)`; `sweep(mat, path, r, n)` with `kit.fillet(points, radius, 4)`; `bolt(base, axis, r, h)`. Read `models/rig-kit/build.py` lines 126–300 only if a call is unclear.

## Places and rooms: `models/rigs/arm-mast/cart_spec.json`
For each model: triangles from and to, KB at most, empties (parent, place, turn about the upright axis in degrees), and for each node its parent, its place `at` in the model's metres and its `rooms`, boxes [lo, hi] in the model's metres at rest. **Everything of a node stays inside its rooms, and every room is filled to 70 % or more each way.** Every bolt, hose, weld and nipple fits in them too: sink it, or take the room from the plate it sits on. At rest no node is turned: posts upright, table down, bar up, wheels straight, hooks shut.

## The six models
**1. `arm_cart`.** Colours: `yellow` table and bar, `slate` bed, `deep_slate` cheeks and brackets, `steel` rollers, pins, rods, `graphite` grip, `rubber` tyres and hoses, `bronze` bushes and nipples.
- `Cart`: two channels, open sides outward, with stiffeners and welded end plates; side rails on outriggers; front beam below them, rear beam. In each front end plate (s .07 to .08) a **window x ±.235 to ±.285, z .145 to .195**, free behind it to s .125: the hooks enter there. Four cheeks with a **slot at 45°, 41 mm wide**, from the roller's low place (s .50 and 1.55, z .135) 42.4 mm up and 42.4 mm towards the mast; bronze liners. The rollers run clear in them at every height: no touching allowed, pin or not. Four wheel brackets with bearing cap and nut. Lugs for the ram, the pump and the bar, the bar's bored 25 mm. The pump's lug is two `deep_slate` cheeks up to z .27, one each side of its ±.014 barrel, 1 to 2 mm clear of it, a `steel` pin through both at s 1.94, z .257.  Two cradles on the left with rubber pads for the catcher. The pump gives its oil through its lower pin, like the post rams, so nothing loose hangs on the barrel. The lift ram's hose, Ø14, starts in a `steel` union sunk into the left rear corner plate (x −.40 to −.30, s 1.92 to 2.05, z .14 to .22) and lies in a recess in the rear beam's face towards the mast, never nearer the mast than s 2.001, with one short bend and two clips. It ends at x −.03, z .12 in a second union in the beam, behind the ram's left lug: from there the oil goes through lug and pivot pin (s 1.985, z .12) into the ram, whose own ports are plugged. Beside the bar's right hinge a flat seat, top at z .22, for the bar's lock pin.
- `Table`: a ladder frame that hangs on four rollers Ø40; sockets and dowel holes for the inserts, bolted lugs. Moves −.0424 in s, +.0424 in z.
- `Lift_Ram`, `Lift_Ram_Rod`: a short Ø62 cylinder with gland, ports, tie bolts; a chromed rod with an eye. Each game frame they are turned to face each other.
- `Bar`: two legs with clamps and a cross grip, a pawl lever, the pump's crank on the left leg, the release button's housing on the right one. Turns away from the mast about its place: 0 to 35° pumped, 77.3° lying.
- **Release button,** on the right leg's outer face, axis along x through s 2.2212, z .8314: a round `slate` housing Ø120, x .382 to .436, held by a two-piece clamp round the leg with four bolts; a `yellow` ring outside Ø100, inside Ø84, x .436 to .448. `Button_Cap`, a node of its own on `Bar`: `graphite`, Ø80, domed edge, face at x .460, a disc from x .447 to .460 on a stem Ø40 that goes back to .426; the housing is bored Ø44 from its face to x .414 for it. Pressed it moves −.010 in x, touches nothing and still stands 2 mm proud of the ring. A `rubber` cable Ø8 leaves the housing's clamp, lies along the leg's side towards the mast in three clips no more than 2 mm thick and dips into the leg 60 mm above the hinge: from there it runs inside the hinge pin, so no loop crosses the joint. All inside the leg's room.
- `Pump` on the bed, `Pump_Rod` on `Bar`: turned to face each other.
- `Fork_FR, FL, RR, RL`: each turns ±90° about the upright line through its place and stays within .115 of it. `Wheel_…`: rubber tyre on a spoked hub, rolls about x. A brake shoe on each fork.
- Empties: `Mount_Lamp` (the kit's `wall_lamp`, flat spot on the rear beam's outer face), `Mount_Catcher` (the catcher's own origin, turned −90°: it lies along the left, axis at x −.29, z .37, ring face at s .075, end plate to s 1.295; the checker lays it there, 1 mm up, while the table lifts, the posts swing and the wheels turn), `Mount_Bar_Pin` (the kit's `lock_pin`, .12 × .10 × .17, turned 90°). Leave those places free; don't model the kit's parts.
- The lock pin holds the bar upright. Its base lies on the Cart's seat at `Mount_Bar_Pin` (x .44, s 2.129, z .22), bolts at x .41 and .462, s ±.045 from it. Its pin runs along x at z .29, handle outboard (+x): home its tip is at x .364, pulled 90 mm at .454. The right leg's foot must be where the tip is (bored to fit, or solid), so that the pin home stops a 5° swing. Lug and pulled pin stay clear of the bar from 0 to 77.3°; the lug and the pin, home or pulled, stay clear of the cart at rest and of the wheels turned; nothing of it reaches z .45.

**2. `cart_v_post`.** `V_Foot` (bolted into the table): two lugs, hinge pin with nipple, two stops, the ram's clevis. `V_Post`: two box legs, hub with a lever, tie, head with two cheeks and two `steel` rollers Ø52 × 160. It stands **3° away from the mast** at work, against the stops, and lies 90° towards the mast. Built upright, so its head is 3° out of square: roller axes at (s, z) from the hinge (+.0599, .9501) and (−.0599, .9439). At work, table up, the rollers must bear on a Ø380 ring whose axis runs along x at s 1.000, z 1.376; nothing else may touch it. `V_Ram`, `V_Ram_Rod`: turned to face each other. Both post rams take their oil through their lower pivot pin: no loose hose on either post.

**3. `cart_heel_post`.** `Heel_Foot`: lugs, pins, stops, clevis. `Heel_Front`, `Heel_Rear`: two pairs of flat links .604 long, .16 apart, front pair inside, rear pair outside, so they lie down side by side. 3° away to 90° towards the mast. `Heel_Pad` stays level on them: ribbed plate with a flat `rubber` top .050 over its place (flat at least over x ±.12, s 1.68 to 1.90), no bolt heads on it. `Heel_Ram`, `Heel_Ram_Rod` as above.

**4. `cart_trestles`.** Used instead of the posts for the robot's upper bone. `Rear_Trestle` with its nose: two arms and a front bar with **the same windows** at s −.426 to −.416, free to s −.371. `Foot_Trestle`. Folded plate columns with gussets, rubber tops; each foot plate has two `graphite` hand screws on top. No locating pins: nothing goes below z .22 but the nose's front bar.

**5. `axle_catcher`.** `Catcher`: foot ring whose **flat face lies at x −.230**, radius .085 to .135; three rods Ø36 at radius .115, one of them straight up; ribbed end plate, thrust bearing, lock nut, outer rod stage. The way for the pilot stays free between radius .031 and .083 from the ring to x −1.4245. `Draw_Rod`: slides +x 0 to .68, radius .022; at rest it runs from x −1.440 to −.270 (both ends to 2 mm).

**The key seat in the draw rod's right end.** Depths from its end face at x −.270; "clockwise" as seen from the right.
- Bore Ø26, 60 mm deep, flat bottom. Two slots 8 mm wide, one up, one down, out to radius .018, 40 mm deep.
- Behind a lip 26 mm thick, from 26 to 40 mm deep, a pocket out to radius .018 runs a quarter-turn clockwise from each slot: from the upper one to +s, from the lower one to −s. Each ends in a flat stop, at z −.004 and z +.004. Everywhere else the rod is solid from radius .013 to .022.
- What it must take: a nose Ø25 × 56 with two lugs 7 wide, 27 to 39 mm from the shoulder, out to radius .0175. It slides in with the lugs up and down, turns clockwise 90° onto the stops and can't be pulled out there.
- Build that end of closed prisms along x, two half rings per level (lip 0 to 26, pocket 26 to 40, bore 40 to 60), each touching the next, the outside 24-sided like the rod.

**6. `dock_strips`.** `Strips`: two floor strips with ramps, countersunk anchors, worn edges in `yellow`; the stop with two foot plates, cheeks and rubber buffers, joined by a tie. `Hook_R`, `Hook_L`: forged `yellow` hooks with a sloped nose; they turn −4.8° (nose down) to open and then pass the windows; shut, the barb stands behind the end plate and stops the cart, or the rear trestle, within 12 mm of rolling away.

## Rules for every model
- **Materials by name:** `yellow` moves; `slate`, `deep_slate`, `steel`, `graphite`, `rubber`, `bronze`, `lamp`, `ochre`. No textures: the game adds grain.
- Round pieces 12–24 sides. Any edge 60 mm or longer between two faces both wider than 25 mm needs a bevel of 2–8 mm.
- Each solid is closed, faces outward, and touches or enters another solid of its node. The only exceptions: `V_Foot` and `Heel_Foot` are each exactly three separate groups (the lugs with their pin and stops; each of the ram's two clevis plates), `Heel_Rear` exactly two (its left and right links). On `Strips` a separate group standing on the floor is fine too. Faces of different colour never lie in one plane: keep them 1 mm apart. No lettering.
- Parts of different nodes never cut into each other through any motion above, except round the pin they share.

## Check and pictures
`blender -b --factory-startup --python-exit-code 1 --python models/rigs/arm-mast/build_cart.py`, then
`blender -b --factory-startup --python-exit-code 1 --python models/rigs/arm-mast/check_cart.py` must print `ALL PASS`: it tries the finished models through all their motions in fine steps, rolls them into the stop and shuts the hooks. Run it; don't read or change it. Then render one sheet, `work/cart/sheet.jpg`, 1800 × 1200, plain grey floor, one sun and a soft sky: the cart from the pusher's eye and from the front left, both posts at work with the table up; the cart flat with the bar lying; a close view of a wheel and a roller in its slot; the V head; the trestles on the bed; the catcher with its rod out; the stop with a hook in its window. Turn the nodes for this.

## Ways of working
Run Blender in the foreground with a long yield, build and check in one command, output through `| tail -30`. No whole files printed. Build all six, save, check, then go straight on to the pictures. **At most two rounds** of render, look and correct after the first `ALL PASS`: compare with `look.jpg` for weight, joints and bolts that hold something. Then stop. End with ten lines at most: triangles and KB per model, what of the lists you left out and why.
