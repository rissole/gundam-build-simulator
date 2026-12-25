# Swivel drive (`swivel`)

The round waist disc on the outside of each booster. It swings the engine's bells back 14° and holds them there. Pieces and fits are in [swivel.py](swivel.py), the list in [swivel.csv](swivel.csv).
![Pulled apart](swivel-apart.jpg) ![Together](swivel-together.jpg)

## How it works
The engine's axle ends in a flat tongue. It drops into the slot of the **hub**; whatever turns the hub turns the engine. On the hub sits a **toothed sector**, a 30° slice of a gear wheel 0.72 m across. A **worm** lies along its teeth: one turn moves it one tooth, 2°. The worm's thread is so flat (4.1°) that the teeth can't push it round, so the drive **holds with no power**. A sealed motor turns the worm through two bevel gears, 3 to 1. A finger on the sector's far side meets a **stop screw** at each end, and an angle sensor sits in the middle under the ochre boss.

## Pages

| Page | Control | Joint | What you see |
| --- | --- | --- | --- |
| 1 Back plate | Press | Press fit, sunk screws from behind | A round plate with a bronze ring |
| 2 Worm | Thread on and screw | Bearings and bushes slid on, two blocks | A fat screw lying in its two blocks |
| 3 Hub and sector | Line up and drop | Square in a square hole, a keeper plate, four screws | Teeth settle into the worm |
| 4 End stops | Set and lock | Screw and locknut | Two screws point at one finger |
| 5 Bevel wheel | Spin on | Square shaft end, nut | A toothed wheel you can turn with your fingers |
| 6 Turn it by hand | Turn (test) | | Seven turns swing the sector 14°. Push the sector itself: nothing moves |
| 7 Motor | Clamp | Two equal clamp halves, pressed pinion, plugs, clips | Small gear bites into big; hand turning is over. Its lead runs over the top of the works to a plug at each edge |
| 8 Round cover | Long screws | Eight through three layers, six pillars | The works disappear |
| 9 On the arm | Torque wrench (rig) | Six M12 × 130 through the pillars | The slot stands straight up, waiting for the engine |
| 10 Sensor and boss | Snap (rig) | Screws, plug, sprung ring | The ochre eye snaps on |

70 pieces, 32 part numbers, 10 pages, about 9 minutes by the kit's count; 217 kg. Three part numbers more than asked: the keeper plate and its screw, which make one sector serve both sides, and the lead's clip.

## What moves, and what was checked
Hub, sector, keeper and its screws turn 14° against everything else. Nothing leaves the disc's outline (radius 0.50 to |P| 0.97, 0.44 to 0.99, 0.26 to 1.04), widest point 2.99 from the middle. In [arms.py](arms.py): the drive goes on from outside, the tongue comes down into the slot, and hub and tongue turn together inside the outer cup.

## Motor (`swivel.py torque`)

| Load | On the hub | At the teeth | Worm | Motor |
| --- | --- | --- | --- | --- |
| Bells back, standing: 2.5 t, 0.3 m off the axle, leaning 18.3° | 2.3 kNm | 6.4 kN | 31 to 40 Nm | **11 to 14 Nm** |
| The whole 0.3 m across, about the same as three times | 7.4 kNm | 20.4 kN | 99 to 128 Nm | 35 to 45 Nm |

The motor (with its own small gearbox) must give 15 Nm: at 80 turns a minute the swing takes about 16 seconds and 125 W. It isn't meant to move the bells at three times the load, only the worm has to hold them then: teeth 158 MPa, sector 71, tongue 144, worm block's inner screw 178. All fine for hardened steel.

## The second one
The same pieces but one: the worm block comes as a right and a left one (BP-412-R and -L), and **the sector is laid other face up**. The drive sits turned half round on the left booster, so its bells must swing the other way seen from outside; turning the sector over does that, with the slot still straight up. A finished right drive therefore doesn't fit the left side. The sector's two faces must show which is which: a right and a left mark, no words.

**Its power comes from in front on both sides.** The motor's lead has two plugs in the back plate, at Q +0.40 and −0.40, A +0.10, |P| 0.90, facing inward, Ø32. On either booster one of them is in front, where `lines` brings the power; a dust plug shuts the other.

## Ready-made
Two ball thrust bearings 25 × 47 (sealed); the drive motor with its gearbox (sealed, 125 mm with its shaft); the angle sensor (sealed electronics, 86 mm).

## Against the README's numbers, and not proven
- **Six arm screws, not eight:** see [arms.md](arms.md). The ochre boss ends at |P| 1.038, not 1.04, or the disc would be 2.992 wide.
- The worm holds when friction is above 0.07; greased steel gives about 0.10 to 0.15. Strong shaking could lower it: the motor's gearbox is the second brake.
- The worm's thread is drawn as rings, so it only matches the teeth truly at both ends of the swing. Tooth shapes, wear and heat aren't calculated.

**Later:** with the finished weights (3.6 t, its middle about 0.25 m above the axle) the motor needs up to about 17 Nm: make it 20.
