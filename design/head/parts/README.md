# Head A from single pieces: the split and its interfaces

Metres, robot axes: X to the robot's right, Y forward, Z up from the soles. Numbers here win over a file's own. Each file checks itself: `python3 -B design/head/parts/NAME.py`.

| File | What | Numbers | Pages | Pieces | kg | State |
| --- | --- | --- | --- | --- | --- | --- |
| `guards` | Outer armour: three guards a side | HD-101..121 | 4 | 48 | 665 | Settled, in Modelling's hands |
| `bowl` | Outer armour: bowl, brow, roof | HD-201..231 | 7 | 67 | 539 | Roof and ring seats refitted |
| `crest` | Outer armour: crest | HD-401..413 | 5 | 20 | 255 | Settled, in Modelling's hands |
| `face` | Faceplate and mask | HD-301..315 | 6 | 54 | 224 | Both mask screws visible from the floor |
| `frame` | Baseplate, hub, two sides, bridge rails, shelf | HD-501..524 | 9 | 134 | 788 | Done |
| `latch` | Hinge lugs and catches for the face | HD-541..569 | 8 | 80 | 29 | Done |
| `top` | Seats for guards, brow, bowl rings and crest, roof blocks | HD-570..592 | 13 | 212 | 367 | Refitted to raised roof |
| `camera` | Camera, lamp ring and turning mount, two alike | HD-601..659 | 16 + 6 | 139 each | 11 each | Done |
| `range` | Range finder on its folding mast | HD-661..699, three of the camera's | 11 | 85 | 5 | Done |
| `bridge` | Bridge plate, runners, rubber mounts, its plug | HD-701..729 | 13 | 141 | 20 | Done |
| `wiring` | Neck plug and socket, signal box, cables, fan | HD-731..796 | 15 | 163 | 32 | Done |
| `stand` | The stand | HD-901..907 | 6 | 40 | 849 | Done |

The stand build has **113 pages, 1,281 pieces, 404 part numbers and 169 minutes** of estimated handling ([build.csv](build.csv)). The table above counts each file’s own pages. The crest nut and fitting page remain parked. Three tries use no new pieces. Power uses the wiring file’s final page.

| Pages | Work |
| --- | --- |
| 1–22 | Frame, signal box, shelf wiring and bridge keepers |
| 23–38 | First camera on the bench |
| 39–58 | Hinge and catches, arms one side at a time, top and brow arms |
| 59–79 | Range finder, hoops, bowl, stud, guards and brow |
| 80–85 | Second camera, same 139 pieces in six stacks of 22–24 |
| 86–98 | Bridge, both cameras and folded finder, then swing the mast up |
| 99–101 | Coupling ring, plug and power from the stand |
| 102–109 | Mask, faceplate and strap, hinge pins, stop and first closure |
| 110–113 | Close the roof on the stand, build the crest on the bench |

**Cues for the tries** are in the last two columns of the build table. In every row marked “again” use the original seat and green pose for each number on the second camera, translated 600 mm to the left when mounted. Let each stack light its next piece and the corresponding hole or seat. Retain separate handling of every fastener. For the full first and second eye order see [camera](camera.md).

**Weights** from the HD9 sample with the parked nut and raised supports (1,282 pieces) total 2,945.0 kg. The closed centre is X−0.014, Y+0.032, Z16.48. The neck target was 5,000 kg. The face weighs 224.4 kg.

For the closed estimate run `inside_fit.py weight`. For the open estimate run this from the parts folder. It uses the same samples with both halves swung 95 degrees.

```sh
python3 -B - <<'PYTHON'
import inside_fit, whole
inside_fit.PUT["face"] = [q for p in whole.opened(95) for q in p.placed]
inside_fit.heavy()
PYTHON
```

## The face

- **Hinge line** (+0.77, +0.47), upright. Faceplate and mask both hang on it, each on its own pin: one pin through both would have to come out again for the second half. Open 95 degrees, held there by the hinge.
- **Forks:** the same part, mirrored, sits at each end of a half. Right on the frame's hinge lug, left in the frame's catch at (−0.77, +0.47). A pin 25 mm thick stands between the arms.

| | Arms at Z | Free between them for lug or catch | Pin goes in |
| --- | --- | --- | --- |
| Faceplate | 16.180, 16.285 | 16.207..16.258 | From above, on the stand |
| Mask | 15.970, 16.116 | 15.997..16.089 | From below, on the stand |

- **Pull the faceplate** by its yellow strap (`shove`). **Draw the mask** by the rear edge of its left cheek plate, 22 mm off the mask (`lean`, S). Each closes in its own catch. Glow: the strap, then the cheek; green when the catch snaps.
- **All four eyelids are on the faceplate.** Until it shuts, the lenses are whole and round. The frame has no lids.
- **Open:** X+0.72..+1.37, Y to +2.05, Z15.696..16.46. The pauldron's rim is at X+1.95, its top at Z15.50. The gantry's upper fronts swing in at Z20.6, above the crest.

The mask pin lock screws lie 21.5 mm outboard of their axes, mirrored with the forks.
Both take a straight 250 mm driver on the Mask on page. The faceplate screws still face forward in plan.

## The neck

- Finished, no change: flange Ø0.88, top Z15.40; pilot Ø0.32 to Z15.58, key at the front; bore Ø0.12, its bush 0.096; four M24 threads at (±0.27, ±0.27). Collar opening X±0.80, Y±0.70, top Z15.62.
- **Hub** Ø0.44, top Z15.62.
- **Baseplate:** four plain holes over the threads, for M24 screws with their heads on the plate. The screws come with the fitting, below.
- **Neck plug:** socket facing forward at (−0.48, +0.30, 15.92), X−0.54..−0.42, behind Y+0.30. The neck's cable comes up through the hub.

## Room for the inside

- **Front posts** |X| 0.70..0.79, Y+0.31..+0.41. Rear posts about |X| 0.56..0.66, Y−0.62..−0.54. Between the front posts |X| 0.67 stays free from Z16.14 to 16.46: the bridge slides in there under the brow, whose lip is at Z16.498..16.506 over the cameras.
- **Bridge** underside not below Z16.14, plate top Z16.204, |X| ≤ 0.66, Y+0.02..+0.62; how it meets the others is below.
- **Camera with its mount,** turned any way it goes: |X−0.30| ≤ 0.17, Y+0.20..+0.575, Z16.204..16.462. Lens middle (0.30, 16.36), lens 0.15 wide. **It turns 30 degrees each way,** not 15, about the upright axis (0.30, +0.41), so that the eyes can follow somebody. The eyelids' ledges reach in to Y+0.618 there.
- **Range finder:** looks out through the brow's slot, |X| ≤ 0.09, Z16.722..16.758. Its mast turns about a line along X at (Y+0.60, Z16.23), |X| ≤ 0.05; it lies back while the bridge slides in, then you swing it up until it clicks. Everything within 0.595 of that line; |X| ≤ 0.10 at the head.
- **Front beam** for the crest stud: underside not below Z16.850; stud thread from (0, +0.493, 16.878) along (0, 0.963, 0.270).
- **Ledges for the armour:** hoops, inner faces at |X| 1.015..0.985, 0.970..0.954, 1.036..1.016 from bottom to top, undersides Z16.66, 16.515, 16.115; bowl rings, undersides Z17.010 and 17.495; six brow screws at `bowl.BS`.
- **Screws from the frame into hoops and bowl rings:** 15 a side. [The holes' list](ring-holes.md) has them, and the roof plate's 12 and the lids' 4; all fixed.
- **Metal the armour's models have and the design files don't show,** keep out of it: brow foot 45 mm deep and 14 thick on the foot line; rims 30 deep and 14 thick at the brow's rear ends (Y+0.501); a frame 12 wide and 8 deep round the brow's slot; lips 22 deep behind the bowl's seams; rims at the guards' upright front edge and rear seam, 12 thick and as deep as the foot's rim; a collar round each of the mask's breathing slots, 42 deep, within |X| 0.105.
- **Under the roof's two lids,** (0, +0.02) and (0, −0.42), a block each for a lifting eye; the lids' studs turn into them.

## Inside: who meets whom

Each file writes down what it needs from the frame as a list `TAPS` (place, way out, thread, depth) or `HOLES`; the frame cuts them. Touches meant between two files go in a list `MEETS`. `inside_fit.py` puts all files together and moves what moves.

| Between | Where | How |
| --- | --- | --- |
| Camera and bridge | On the plate's top, Z16.204, axis (±0.30, +0.41). The plate is 12 mm thick there and has a bore of 70 mm with three slots 14 wide, 9 deep, at 90, 210 and 330 degrees (90 is forward) | The camera's foot, 0.125 across or less, lies on the plate. Three lugs drop through the slots, and a turn of 30 degrees to the right locks them under the plate, Z16.180..16.1915. A sprung pin of 8 mm on the camera's foot then falls into a hole in the plate 0.052 straight behind the axis |
| Camera's cable | On the axis, underside of the camera's foot, Z16.180 or higher | A socket Ø0.030 facing down, held by the foot, so it doesn't turn. The bridge's right-angle plug pushes on from below and stays above Z16.142 |
| Range finder and bridge | Foot on the plate's top, |X| ≤ 0.070, Y+0.49..+0.615, middle of its four M8 at (±0.050, +0.515) and (±0.050, +0.590), from above into the plate | Its socket faces down at (0, +0.550), like the camera's, through a hole of 36 mm |
| Bridge and frame | Two frame rails, top face Z16.140, |X| 0.585..0.645, Y−0.02..+0.42, each with an edge outside it, |X| 0.648..0.660, to Z16.165 | Two runners slide in from the front to a stop at Y−0.02. A latch each side at the front end snaps into the rail's outer edge at Y+0.40. Rubber mounts between runners and plate |
| Bridge and signal box | Mating face at Y+0.010, middle (0, 16.170), 0.120 wide, 0.040 high; 25 mm of travel | The bridge's rear plug finds the box's socket by two pins as the bridge comes home |
| Signal box and frame | Shelf, top Z16.140, |X| ≤ 0.30, Y−0.50..−0.10, open in the middle (|X| ≤ 0.18) | Box within |X| ≤ 0.30, Y−0.50..−0.10, Z16.140..16.420, four feet at (±0.24, −0.14) and (±0.24, −0.46) |
| Fan and signal box | On the box's rear wall, |X| ≤ 0.14, Y−0.64..−0.50, Z16.150..16.420 | It draws air through the box from the front and blows it out behind |
| Neck socket and frame | Baseplate's top, Z15.430, foot within X−0.54..−0.432, Y+0.13..+0.29 | Its own bracket, two M10 from above; `HOLES` in wiring.py |
| Neck's cable | Comes up through the hub's bore, Ø0.120 at the top, Z15.620. The plug must pass it, so nothing on the cable is wider than 0.090 | It runs over the left front neck screw |
| Cable from neck socket to signal box | Along the baseplate at X−0.48, up the inside of the left rear post (|X| 0.56..0.66, Y−0.62..−0.54), into the box's left wall at (−0.30, −0.40, 16.25) | Snap clips, each on one M6 |

**Free above the neck screws:** nothing below Z16.14 within 0.45 of the middle, except the hub, the neck's cable and the shelf's two beams (down to Z16.068). However the head gets fitted, a hand and a wrench have to come in there.

## The stand

[stand.py](stand.py), [picture](stand-together.jpg): 40 pieces, 11 numbers, 849 kg. Workshop gear, it stands ready; you don't build it.

- **Place:** about (0.6, 33.5), 4.9 × 5.2 m with 1 m to walk all round. The face opens to X+1.37 and Y+2.05, on the robot's right only. The Workshop lead has the last word on the place.
- **Power:** feed the cable up the 110 mm rear port of HD-902, through the pilot and the hub. The stand supplies the test. The route below the stand and the connection to the robot are separate decisions.
- **Top:** the neck again: flange Ø0.88, pilot Ø0.32 × 0.18, yellow key at the front, four M24 threads. Seat 0.75 over the floor, so the bridge slides in at 1.55, the eyes look at you at 1.71, and the lowest guard ends at 1.05. The roof lies at 2.90: roof plate and lids from the mobile platform.
- **Nothing holds the head down** but its weight and the pilot. Its heaviest lopsided load, the open face, pulls 1.3 kNm over the flange's edge; the rest of the head's weight holds against 11.
- **Look:** the arm mast's: slate steel, webs and feet with bolts in sight, bare steel pilot, one ochre edge at the front, no text.

## Workshop gear to model

The files name these and nobody builds them. They stand ready.

| What | Named by | What it does |
| --- | --- | --- |
| Bench card with a ring on it | `range` | The sender's red spot is aimed into the ring, and the prism draws round it |
| Bench cable | `range` | Powers the range finder on the bench, pages `aim` and `prism` |
| Bench plug | `camera` | Powers and runs a camera on its last page |
| Two felt strips, 10 mm, on the parts trolley's deck | `bridge` | The bridge lies on its ribs on them |
| The stand's power cable | `stand`, `wiring` | Comes up through the pilot and powers the head in the power try |

## For a builder

- The arm's [rules for builders](../../arms/parts/BUILDERS.md) hold here too, with HD- numbers and this folder. Robot axes. No text on parts.
- In the build table, say for each page what **glows to fetch**, what **glows as the place**, and the **pose that turns green**.
- Whatever moves in the game is a function of 0..1 at the top of the file (turn, iris, focus, mast, bridge), and its `moves` are checked.
- Screws you can see: low heads (`shell.low`, `shell.hole`) or cap screws from the shared list. Vary the joints.

## Exterior datums

- HD-413 centres on the crest axis through (0, 0.878, 16.986). The HD-412 saddle
  starts at Z16.880 over the brow. The blades rake back 0.28 m per metre of rise
  to Z18.000. The stud shoulder ends 299.5 mm along the thread axis from the beam.
- HD-206 follows the upper facet taper from Z17.5405 to 17.550. The half-width
  goes from 360 to 339 mm. The two lift openings stay in place.
- HD-101 turns inward at Z16.930, ending at |X| 0.817 and Z16.960 along the side.
  HD-103 remains 2.400 m across at Z15.700.
- HD-311 reaches Z15.696, 76 mm above the collar. Its returns stand at |X| 0.812.
  HD-306 surrounds each optical centre with an 80 mm outside diameter ring.

## Checking the assembled head

Run `python3 -B design/head/parts/whole.py` for both face positions. Each pair
uses the shared kit tolerance of 1.5 mm and the parent part’s holes. Indices
after a part number give the placement and solid, both starting at zero.
The frame, cameras and collar in the drawing from whole.py are stand-ins outside this test.
For both actual camera stacks against the moving face, run
`blender -b --factory-startup --python-exit-code 1 -P models/head/src/whole_head.py -- fit`
from the repository root. The yaw cylinders enclose the seven saved camera parts per side
for every yaw. The check subtracts the maximum travel between angular samples.
It separately tests the saved mask against HD-542 and the guard rims at quarter degrees.
Run `python3 -B models/head/src/whole_head.py` with `$SWARM_SCRATCH` set for
the [comparison](../../../models/head/output/head_whole.jpg),
[stand and rope views](../../../models/head/output/head_on_stand.jpg) and
[section](../../../models/head/output/head_section.jpg).

Use the sampled mass above for the crane point. The old 900 kg allowance for the interior is obsolete.
The kit’s quick weight samples are less reliable on folded shells.

For the five pictures append `draw`. Drawing needs Pillow, numpy and manifold3d
in the calling Python and `blender` on PATH. The comparison uses the same projected
width per column. The two HD-306 glass guides ride on the lower lids and are
shown lit by the cameras only with the face shut. HD-222 marks the left brow.
The six flanged H-10020F bolts per upper guard use the taller HD-111 hoop
(Z16.660..16.875). The front returns end at |X| 0.851, 0.825 and 0.810.
The right brow anchors are at (0.906, 0.606, 16.700), (0.812, 0.923, 16.540)
and (0.358, 0.869, 16.840), mirrored on the left. Use `bowl.BS` for normals.

`inside_fit.py` does the same with the inside as well, at rest and with face, eyes, bridge and mast moving. It also tries the inside against stand-ins for the metal that only the armour's models have ([armour_inside.py](armour_inside.py)).

`build.py` holds the order of all pages and writes the page list with counts, minutes and weight; `build.py reach` tries a driver on every screw fitted on the stand and looks for a place to stand that sees it; `build.py places` does the same for sockets, handles and knobs.

## Fitting the head: waiting for the user's design

**Don't build from this.** On 29 December 2026 the user parked how the head gets onto the robot and will design it. Kept here is what was worked out for the last idea (whole head by crane from the stand, face open, the rest from one rope):

- You hang at X−1.10, Y+1.25, the next front rope beside the middle pair (|X| 0.40; there is none at X0). The faceplate passes 0.20 from your body, the mask 0.18, and you see the lenses 43 and 59 degrees off, so 30 degrees of turning brings the eyes to you.
- **Four long neck screws,** sprung up in tubes, heads seated at Z15.80: all four in plain sight from that rope, over the hub by 0.25 and under the bridge by 0.17, 1.3 to 2.1 m from your eye. With heads on the baseplate, as drawn now, the far rear one shows by 0.06 only.
- The neck plug last, from the same rope; then the eyes light and turn to you, then faceplate and mask shut.
- A stiff plate each side behind the middle guards, about X0.935..0.949, Y−0.25..+0.25, Z16.22..16.50, for the robot's palms.
- **Hanging level** remains unresolved. With both halves open, HD9 estimates X+0.068, Y+0.071, Z16.47. This is 51 mm forward of the front eye and 68 mm off the eyes’ centreline. The parked lifting plates could offset X over the 210 mm openings. Two vertical pulls at Y+0.020 and −0.420 cannot balance that forward moment. Recheck the mass and lifting arrangement before fixing a hook position.
