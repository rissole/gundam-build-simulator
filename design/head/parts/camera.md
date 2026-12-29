# Camera: the robot's eye

[camera.py](camera.py), [camera.csv](camera.csv). Pictures: [apart](camera-apart.jpg), [together](camera-together.jpg). Two alike, X+0.30 and X−0.30. One is 139 pieces, 78 part numbers (59 our own), 16 pages, about 16 minutes of handling, 10 kg.

**How it works.** A studio camera on a motor head. Light comes through the big **amber glass** (drawn blue, like all glass) and a second one, then through a hole of eight **iris leaves**. Behind it three glasses in a **lens tube** throw the picture, upside down, on the **picture board**. A bronze **slot ring** pushes the leaves' pins, so one turn of the ring closes all eight. A **focus screw** walks glasses and iris 10 mm along two rods. A **worm** on a fixed bronze arc turns the whole eye; a worm can't be pushed back, so the eye stays where it looks. Round the glass, 24 lamps light one **ring of amber**. Three equal motors do the moving.

## Pages

All on the bench. Glow to fetch is the first piece named; the green pose is that piece at the place named, seated.

| Page | Control | What goes on, and its joint | Held until then by | Glows as the place | Green pose | What you see |
| --- | --- | --- | --- | --- | --- | --- |
| 1 Camera foot with its lock pin | Spring ring | Cable's socket under a ring; sprung yellow pin under a cap; two stop bolts | The step, the pin's hole | Step in the foot, hole behind it | Socket flat in its step | Lift the pin, it snaps back |
| 2 Turning table | Press, then turn by hand | Two bearings and ring in the table, stop pin; ring nut on the foot's thread | The press fit | Foot's hub | Table down over the hub | Push it round: silent, stops at 30 degrees each way |
| 3 Worm drive | Wind in | Bronze arc from under the foot; bracket, bush, worm, motor, cross pin | The foot, a hand, the bush | Foot's rim, bracket's rear hole | Worm's nose in its bush | Spin the worm and the table creeps; push the table and nothing moves |
| 4 Saddle | Bolts | Saddle over the cable, four sunk screws, stop pin | It lies on the table | Table's top | Groove front to back | The cable comes out behind |
| 5 Lens tube and three glasses | Drop in | Glass, brass, glass, brass, glass, threaded ring | Each lies on the last | Open end of the tube | Flat on the step | Look through: the bench is upside down |
| 6 Eight iris leaves | Lay in a fan | Base on two studs; each leaf's rear pin in its hole | Its pin | Next free hole | Leaf swung open | Eight blades round a hole |
| 7 Slot ring | Turn with a finger | Eight slots over eight pins; spring ring | It lies on the leaves | The eight pins | Every pin in a slot | **You turn the ring and the hole closes** |
| 8 Iris motor | Push through | Motor from behind, two screws; pinion pressed on | Shaft in its hole | Hole over the lens tube | Ears on their holes | A small wheel finds the ring's teeth |
| 9 Front barrel and the big glass | Screw in | Middle lamps clicked in, four long screws; second glass, its threaded holder; seal, front glass, threaded ring | It sits on the iris base | Iris base, then the seal | Lamps' contact in its hole | Now it is an eye |
| 10 Camera picture board | Set screws | Plate on three springs and screws; board snaps on | The springs | Rear plate | Stem through the slot | Three screws tilt it |
| 11 Rods and yoke | Slide on | Bushes and nut pressed in; two yoke halves round the tube; four rods from behind; rear plate | A hand, then the rods | Ears of the lens tube | Rod's thread at the yoke | The eye glides on two rods |
| 12 Focus drive | Spin the wheel | Motor; screw with bearing and ring; wheel and nut; pinion last; two cables | The nut's thread | Lowest hole of the rear plate | Screw at the nut | **You turn the wheel and the glasses walk 10 mm;** then the pinion ties it to the motor |
| 13 Camera housing | Slide, then clamp | Ribbed housing over the works, four screws; rail into the saddle, two clamp screws | The dovetail | Groove of the saddle | Rail against its stop | The works vanish |
| 14 Ring of lamps | Lay in, wind on | Trough with four screws, wiper, cable through the wall; six strips; reflector; light guide; lamp rim on a thread | Each lies on the last | Housing's front, next strip's gap | Strip on both ledges | One amber ring round the glass |
| 15 Signal board | Plug in | Three pillars screwed in, board snaps on; five plugs | Split heads | Rear plate, next socket | Plug square on its socket | Five yellow plugs, one after the other |
| 16 Camera rear cap, and a first look | Screws, then run | Seal, cap, four screws | Its rim | Housing's rear | Cap's rim in the housing | The ring lights, the hole closes and opens, the glasses walk, the eye turns to you |

**Second camera.** The first teaches the order. Now base (1 to 4), lens (5 to 9) and rear plate (10) are free in order; only 11 needs 9 and 10, and 13 needs 4 and 12.

## What moves

`TURN`, `FOCUS`, `IRIS`, `LEAF` at the top of the file, each from 0 to 1.

- **Turn** 30 degrees each way, 110 worm turns to one of the eye. Room used over 21 turns and both ends of the focus: X0.148..0.452, Y0.271..0.572, top Z16.461.
- **Focus** 10 mm, five turns of the screw.
- **Iris** 24 degrees of the ring; the hole goes from 53 to about 9 mm.
- **Main cable:** one loose turn inside the foot's hub opens and closes with the eye; its length changes by less than 1 mm.

## Ready-made

Bearings (ground, sealed), geared motors (0.3 mm teeth inside), main cable (moulded socket and rubber plug), middle lamps, lamp strips, picture board and signal board (soldered), cable plugs (sealed contacts). None larger than 0.125.

## What the bridge needs

The plate as in the README: bore 70 mm, three slots, 8 mm hole behind. Set the camera down turned 30 degrees to the left with the yellow pin lifted, turn it 30 to the right, let the pin drop. The right-angle plug pushes on from below.

## Not proven

Strength, heat, sharpness of the picture, water. Overlaps up to 1.5 mm count as touching in the kit, so thin fits are by calculation only. Gears are checked at rest, not tooth by tooth. The soft cables' way in isn't checked; the iris and focus cables need 10 mm of slack that isn't drawn. The stops meet at 30 degrees by calculation. Modelling should give the worm a true spiral; here it is rings.

## Second camera

Use the same bin stacks, one per number, in the order in `build.csv`. Leave the other camera on the trolley. The next piece and its original seat from the first camera light in sequence. Reuse the first camera's green poses and tools, including each screw. The six pages end at the worm, iris base, front glass, focus bearing retainer, lamp cable and powered test. Keep the barrel facing up until its glass ring is fitted. The separate rear plate rests flat beside the lens while the springs and board plate wait for their screws. Fit the pillars from behind before turning back to the lamp carrier. The bench plug lights last.
