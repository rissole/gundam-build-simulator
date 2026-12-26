# Arm bone

[bone.py](bone.py), [bone.csv](bone.csv). Pictures: [apart](bone-apart.jpg), [together](bone-together.jpg). One. 177 pieces, 53 part numbers, 14 pages, about 27 minutes of handling, about 800 kg.

**How it works.** A crane jib or an excavator arm is a box like this: thin plates kept square by ribs. The ribs' **tabs** stand in slots of all four plates; pins and screws keep the plates from moving off them. The **neck** pulls from inside, its square foot under the thick **neck plate**. The **ball** is one half shell used twice, clamped between the neck's shoulder and a nut, with one long key against turning. The **foot rib** is thick because the motor lugs and the foot flange are screwed into it.

## Pages

All on two trestles, the bone lying on its rear plate.

| Page | Pieces | Control | Joint | Held until then by | What you see |
| --- | --- | --- | --- | --- | --- |
| 1 Neck | 8 | Slide on | Shoulder, four M16, two pins | It lies in blocks | A bright neck through a thick plate |
| 2 Rear plate and ribs | 5 | Slot in | Tabs in slots | The slots | Walls stand up like the ribs of a boat |
| 3 Side plates | 10 | Mallet | Cross pins through the tabs | The ribs' tabs | Pins end level with the plate |
| 4 Front plate | 13 | Bolts | Tabs, M10 into the plates' edges | It lies on its tabs | The box closes |
| 5 Foot flange | 19 | Roll over | M10 all round, M12 from below, two pins | The two pins | The bone rolls on its trestles and gets a square foot |
| 6 Motor lugs | 15 | Hook on | Saddles over three corners, M12 | Your hand | Two of the three are the same part turned over |
| 7 Bushes and motor pins | 15 | Press | Pressed bronze, spring rings | The press fit | Yellow pins turn with a finger |
| 8 Ball | 10 | Wind on | Key, three pins, nut with a lock screw, screwed cap | The neck | Two bowls become a ball 0.676 across |
| 9 Lifting lugs | 10 | Torque | M12 | Your hand | Two ochre lugs |
| 10 Pauldron bracket | 19 | Hold and bolt | M12 into the outer plate, then into the ring | Your hand | A ring with an ear in front and one behind |
| 11 Cap blocks and thread sleeves | 14 | Drive in | Long M8, press fit from behind | Their screws | Four yellow threads look outwards |
| 12 Junction box | 17 | Click in | Snap on a rail, glands with nuts | The rail | Five clamps side by side |
| 13 Arm cable | 15 | Thread through | Grommets, clips, screw collar, squeezed seal | Its own stiffness | The yellow plug is parked on the bone |
| 14 Cap | 7 | Quarter turn | Five quarter-turn screws | It sits on the blocks | Drive and box disappear |

Pages 10 to 13 come after the arm has gone up through the shoulder, or at least after the crane's test; page 14 comes after the roll drive.

## What moves

Nothing inside. The motor pins turn in their bushes. The ball turns in the chest's socket.

## Ready-made

**Wire clamps** (sprung contacts in plastic) and the **arm plug** (sealed contacts). Both smaller than a fist.

## Fit (`bone.py more`)

- Ball, neck, box, foot flange, motor lugs and lifting lugs come up 1.13 m along the arm's line through the shoulder as sockets.py had it on the day: clear.
- The box's corners are 0.209 from the arm's line, the screw heads 0.216, where the README allows 0.19 down to t 1.04. A box 0.30 × 0.30 can't be inside 0.19. The real path is clear, so the box stays.
- **Motors:** the lower pins stand 35, 45 and 55° round from the chest's pins, so a motor can't sit square on both. Turned on its own axis by up to 36°, every motor finds a place where both eyes are free, in all 48 leans. For that the forks are 62 wide only at the pin; behind it the cheeks stand 80 apart.
- `motor.py more` still **fails** against the lugs, because `seat` keeps each motor square on the chest's pin. Its own numbers for the bone's plain box pass. `seat` needs the same turn; the search is in `more` here.

## What others need

- **Roll ring:** the flange's underside is t 1.58, flat inside radius 0.17 too. Eight M16 threads, 30 deep, on radius 0.21, first at 22.5°, **from below only**: from above the box and the lugs are in the way. Four M10 threads, 25 deep, on radius 0.322 in two flange corners: 131.5 and 138.5° for the fixed stop, 311.5 and 318.5° for the click pin. Hole Ø0.16 through flange and all ribs.
- **Roll drive:** its place is e 0.15 up, f 0, t 1.07 to 1.28 under the cap; the cap's opening is f ±0.12, e up to 0.46. Four M12 heads of the bracket ring stand at (t 1.26, f ±0.10) and (t 1.29, f ±0.045), 12 high from e 0.172. No holes for the drive are in the outer plate yet. Its lead goes through a gland on the junction box's lower side, f ±0.045.
- **Pauldron:** four M24 thread sleeves as in the README. Ears f 0.31..0.41, t 0.745..1.215.
- **Chest:** the cable is 1.6 long from the junction box; 1.0 of it is parked on the front plate, against 0.8 straight from its hole to CH-849. The slack over the ball's whole range is not checked.

## Not proven

Strength, and the weight, which is a sampled figure. Threads are plain rods. The hoses' way from the chest into the box isn't drawn: the neck has a bore of Ø0.08, less than the Ø0.16 below it. The cable is soft and drawn at rest only; its way through grommets and ribs is a planned pass in `fits`. The motors' tubes and strips were tried unturned only.
