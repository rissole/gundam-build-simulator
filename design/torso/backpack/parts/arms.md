# Swing arms (`arms`)

Two arms carry the boosters and swing them 48° apart, so the core's door can be reached. Pieces and fits are in [arms.py](arms.py), the list in [arms.csv](arms.csv).
![Pulled apart](arms-apart.jpg) ![Together](arms-together.jpg)

## How it works
A **fork** lies in the booster's waist. Its front beam is a closed box of four plates, 90 mm deep, because the inner half of the engine hangs 1.4 m out and would twist an open one. Its back stands at Q 0.510, so that the engine's armour rings (radius 0.50) can pass on their way down. A **cheek** at each end carries an **engine cup**: the engine's axles are laid in from above, a **hinged cap** swings over each and one **swing bolt** shuts it. Bronze half shells let the axle turn when the bells swing. At the outer end everything meets in one forging, the **shoulder block**. Six long screws tie it to the **hinge block**, whose sleeve turns on the **hinge post** in two bronze bushes. The weight stands on a bronze ring on the lower eye. The outer cheek ends in the round flange for the [swivel drive](swivel.md); the inner one has a tail with the **beam hook** that ties both boosters together when shut.

## Pages
| Page | Control | Joint | What you see |
| --- | --- | --- | --- |
| 1 Front beam | Slot together | Twelve tabs a side in slots | Four loose plates stand up as a box |
| 2 Beam screws | Screw down | Sunk screws into two diaphragms | Heads sink out of sight |
| 3 Corner blocks | Mallet | Tongue in the box, four dowels | A big elbow in one end, a plain block in the other |
| 4 Cheeks | Torque wrench | Sunk screws | The fork appears |
| 5 Hinge block | Press | Press fit, grease nipple | Daylight through two bronze rings |
| 6 Engine cups | Line up and screw | Sunk screws | One part, used twice, turned half round |
| 7 Upright | Long screws | One screw through four layers | Fork and hinge become one arm |
| 8 Beam hook | Bolt and nut | Lap joint, sunk screws | An open cradle with a hard bright seat |
| 9 Engine caps | Swing | Hinge pins, sprung shells | Caps flap, bolts flip up into their slots |
| 10 Shut the caps | Spin on | Nut on a swing bolt | Two round eyes, bronze inside |
| 11 Hang the arm | Crane (rig) | Trapped ring, rubber stop, open stop | Sleeve and eyes line up |
| 12 Hinge post | Lower and drive (rig) | Post, cap screw, cross pin | The crane lets go and the arm stays |
| 13 First swing | Push (test) | | More than a tonne moves with one hand |

For both arms 186 pieces, 44 part numbers, 13 pages, about 42 minutes by the kit's count. The cheeks, cups, hook arm and beam hook (29 to 81 kg) hang on the hoist until their screws are in.

## What moves, and what was checked
Right arm, with the README's shapes for spine, engine and armour, and the real swivel drive: hanging it from 0.5 m outside; the post dropped 1.5 m; swing 0 to 48° past both beams, eyes, spine and chest; each cap opening to 92° and its bolt falling away; 14° of swivel with band and armour; the beam's tongue lifted 0.62. Also against the real pieces of `spine` and `gears` (swing), `beam` (shut, and lifted) and `thrust` (in the cups, turned 14°). The left arm is its mirror image. **The engine's way in, with all 453 real pieces** (pump, chamber, thrust): 1.2 m down along −A in steps of 20 mm, past arm, swivel, spine and gears, with the arm at 0° and at 48°. Nothing touches. The tightest place is 10 mm, between the thrust frame's armour ring and the front beam's back plate; spine and gears stay more than 80 mm away. Then both caps and both swing bolts shut over the axles. The left engine is the same parts and not a mirror image, so it is checked too.

## Strength (`arms.py strength`)
Engine 1.02 + swivel 0.22 + bell 0.62 + band 0.04 + lower shells 0.11 + fin 0.05 + top 1.5 = 3.56 t, taken as 3.6 t, its middle 0.9 m from the post. Each arm weighs 1.2 t itself, without its post, and adds 21% to the hinge side; that is counted in.

| MPa | At rest | Three times | May be |
| --- | --- | --- | --- |
| Front beam: closed box, and its back and front plates alone at the dowels | 39, 57 | 117, 172 | 350 |
| Its tabs, pressed against their slots; its dowels Ø24, bending and twist | 117; 114 | 350; 341 | 525; 700 |
| Shoulder block's stem, the busiest solid part | 138 | 415 | 600 |
| Cheek screws, four M20; long screws, six M24, if the joint slipped | 85; 188 | 255; 563 | 380; 900 |
| Cup screws, four M16; swing bolt M20; hinge post | 43; 36; 33 | 130; 108; 98 | 380; 640; 350 |

**What had to change:** cheek screws M16 → **M20** (M16 would reach 397 of 380); long screws M20 → **M24**, still 900 MPa grade (M20 would reach 812 of 900); the **shoulder block** in 600 MPa steel, not 350; the beam's **dowels hardened**; six tabs a side → **twelve**. **No plate is thicker:** the thinner beam still does with 16 mm in good ordinary steel (350 MPa).

## The left one, and what is ready-made
Both are built page by page together; the left is the mirror image. Seven pieces come as a right one and a left one with their own numbers (-R and -L): shoulder block, outer cheek, inner cheek, hinge block, hook arm, beam hook and open stop. All other pieces fit both sides; the cup's threads run right through for that. **Ready-made:** only the grease nipple, a sealed valve with a ball and spring, 20 mm long.

## Against the README's numbers, and not proven
- **Six drive threads, not eight:** the two at 67.5° and 112.5° lie where the engine comes down. **One bolt a cap** (a nut on a swing bolt), two a booster, not two an axle.
- **Four things stand out of `arm()`,** all checked clear: post cap and screw to Z 14.09; the open stop to Y −1.485 (|X| 2.35 to 2.57, beside the chest); the shut stop to Y −1.702; the cross pin at Z 12.67, 0.095 from the hinge line. The open stop meets the lower eye's block at Y −1.53: `spine` must keep metal there, |X| 2.35..2.38.
- The booster leans, so it pushes 7 kN **outward**: the axle's shoulder at |P| 0.87 bears on the swivel's hub. Inward it meets two shelves in the inner cheek. `thrust` must keep both shoulders at 0.87.
- Not proven: springs and shocks of a landing, screws working loose, fatigue. Bushes and rubber are sized by feel.
