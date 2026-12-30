# Shoulder motor

[motor.py](motor.py), [motor.csv](motor.csv). Pictures: [apart](motor-apart.jpg), [together](motor-together.jpg). Three of the same. One is 112 pieces, 61 part numbers (46 our own), 13 pages, about 13 minutes of handling, 27 kg.

**How it works.** A stage lift or an aircraft flap is pushed like this. An electric **motor** spins a shaft with twelve teeth. Three **twin gears** round it share the load and turn the **big gear** once for seven turns of the motor. The big gear is keyed to a **lead screw**. A bronze **nut** on the screw can't turn, because its **slide** runs on a **key**, so it climbs 10 mm a turn and pushes the **rod** out. Two bearings in one steel block take push and pull. Three springs hold the **brake** shut; current opens it, so without power the arm stays where it is.

## Pages

All on the bench, motor end up until the nut goes on.

| Page | Pieces | Control | Joint | Held until then by | What you see |
| --- | --- | --- | --- | --- | --- |
| 1 Bearing block | 4 | Press | Press fit, spring ring | The press fit | Two bearings go into a steel block, a ring snaps in over them |
| 2 Lead screw | 4 | Wind on | Key, ring nut | Its shoulder | A long bright thread; it spins but can't slide |
| 3 Three twin gears | 12 | Push on | Pressed pins, bushes | The pins | Turn one gear and all turn |
| 4 Gear plate | 8 | Bolts | Long screws through pillars | The pin noses | Gears in an open cage |
| 5 Stator | 8 | Push in | Coils pressed over iron teeth | A snug fit | Six copper coils in a ring |
| 6 Rotor | 8 | Snap | Magnets under a sleeve | The magnets' own pull | Magnets jump on to the shaft; its teeth find the three gears |
| 7 Brake | 17 | Stack | Bolts, flats, spring ring, springs | Each lies on the last | Before, a flick of the shaft runs the screw. After, nothing turns |
| 8 Motor tube and fixed eye | 11 | Screw in | Wide thread, M24, one pin through all; the ball behind the eye's lip | The threads | The motor disappears into a black tube. The [ball](#the-eyes) goes into the eye edge-on, its hole along the shaft, then turns a quarter until the hole faces out |
| 9 Travelling nut and rod | 9 | Wind down | Thread, clamp screws, sprung ring | The screw's thread | The bronze nut goes down the thread, the bright rod on it |
| 10 Guide tube | 8 | Slide over | Key and slot, screws from below | It stands on the block | The key finds its slot |
| 11 End switches and lead | 10 | Click in | Spring lips, contacts, sunk screws | Lips and groove | Two green windows, a strip over them, a yellow plug |
| 12 Nose and seals | 10 | Seal | Squeezed ring, pressed bush and seals | It sits on the tube | The rod comes out through a black nose |
| 13 Rod eye, and a first run | 3 | Run | M24, cross pin, [quarter turn](#the-eyes) for the ball | The thread | The rod runs out 0.29 and back; pull the plug half way and it stands still |

**Second and third motor.** The first one teaches the order. For the others, block, stator, brake and nose can be made in any order, two at a time, and only the first needs the run at the end to go on.

## The eyes

AR-128 and AR-146 end in the same ring: Ø90, 16 wide, with a round seat Ø78 in it. The seat closes to Ø76.3 at both faces and the ball is Ø77.8, so a lip of 0.7 mm holds it. On the closed face the lip runs all round. On the open face two notches interrupt it to let the ball in. That leaves two arcs of 74°, in line with the shaft.

- **Open face.** The same side on both eyes: your right with the motor end up and the yellow cross pins going in from the front.
- **Notches.** Cut from the open face to the middle of the ring, 8 deep. They stop there: the closed face stays whole. Each is 62.4 wide and reaches radius 39.05, which is 0.88 into the lip. They lie across the shaft, one on each side. The motor's push and pull run along the shaft, through whole metal.
- **In.** Hold the ball with its Ø40 hole in line with the shaft. Its two flats, 62 apart, then face along the shaft and its round edge fits the notches. Push it in to the middle, then turn it a quarter so the hole faces out.
- **Held.** The way out opens only at more than 52° of lean. The pins never lean past 32.0°, and at that lean the ball still fills the whole seat.

`check_eyes` in [motor.py](motor.py) turns the ball in on the solids to 0.05 mm, in both eyes.

## What moves

- Nut, slide, rod and rod eye: 0 to 0.29, clear of everything inside (checked).
- Gears 7:1. With 1.2 kW at 3000 a minute: 71 mm/s, the whole stroke in 4 s, about 6 kN of push at a guessed 35 % efficiency.
- The thread climbs 8°, so it could be pushed back. The brake holds it, not friction.

## Ready-made

Screw, front and rear **bearings** (ground and sealed), **end switches** and **lead plug** (sealed contacts), **switch magnet**. All smaller than a fist. The motor itself is built.

## Fit (`motor.py more`)

The 48 shoulder poses span up to 15° farther outward, 10° forward or back and 5° of twist. Four extra poses sample the edge of the cone, including the shortest and longest spans found between the original grid points. The required pin centres measure 817.651 to 1110.364 mm. Set the end switches to 817.5 and 1110.5 mm, within the original sensor windows. The 820 to 1110 mm travel remains nominal. The kit checks the internal slide over the full setting range.

Project both pin axes onto the plane across the motor shaft. Turn the body from the upper pin projection through 53% of the short angle to the lower one. The lower fork needs this extra share. At an equal split the rear rod eye clips its outer lug when the arm leans 10° out and 10° forward with 5° twist. Both ball bores follow the Ø40 pins independently of the housings. Check the through clearance at both faces of each eye.

## Delivery

At ball height 3.00 m, pin each completed motor to its lower lug with AR-163. Hold the body on the arm for the flight, with the upper eye at t 0.660, radius 0.46, directly below the fork centre at t 0.640. Keep each ball turned toward its pin. Set the brake at a pin spacing of 900.898 mm. Take out CH-837 and its two spring rings at each fork before docking.

The approach check takes all three motors through 96 stations over the 1.13 m entry. It includes the lifting toes, drive, lead, bracket, cap and the other motors. Hold the eyes still until the retaining halves have been bolted in. Connect the leads. Support one motor at a time, release its restraint and hold the button to extend the shaft by 18.676 mm. The eye rises 20 mm. Push in CH-837 when the bores line up and refit both rings before moving on. The check samples the extension every 2 mm of rise and measures the seated CH-837 and AR-163 pins inside the six ball bores.

The brake holds length only. The temporary restraints must hold direction and body angle until the forks can guide the eyes. Design and check their load path, release and operator access with the mast.

## What others need

- **Bone.** Forks 62 mm wide at the bushes, 80 mm behind the cheeks. The motor shaft tilts up to 27.6° from square on the lower pin and 32.0° on the chest pin.
- **Lead.** The checks include the parked lead and plug beside each tube, as well as the rotating tube, strip, nose and rod. Check the route to CH-839 after connecting the leads.

## Not proven

Strength, heat, efficiency, switch calibration under load or continuous clearance between samples. Threads and springs are plain rods and tubes. Only the overlap at rest is checked for gear teeth.
