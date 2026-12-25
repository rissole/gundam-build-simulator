# Run 4: the cradle that holds the robot's power core, its nose socket, the cable end

Read [README.md](README.md) first; with it this brief is complete. RUN is `chest_dock`. Size: about 40 steps.

The core, a drum 0.8 m across, slides into the back of the chest and locks in this dock: two hoops of cradle and bow, a rear ring in four quarters, and in front a socket on four arms where the core's nose pushes a blind shutter open and meets the contacts. The player stands behind it inside the bare skeleton.
**Where they go,** view once: `design/torso/chest/parts/dock-together.jpg`.

## Parts

| CH- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 151 | Shoe | 4 | Frame | 160 × 160 × 130 | 1050 | Foot with two ears round a pin: cast, ears tapering upwards to a rounded top round the pin's boss, a rib down each ear's outside |
| 152 | Cradle | 2 | Frame | 1104 × 517 × 64 | 3040 | Lower half of a hoop, 1.1 m wide. Cast ring of I-section: rims 12 to 16 thick, a sunk web 15 deep on both faces, solid round every hole, joint and foot; its two feet blend into the ring |
| 153 | Bow | 2 | Frame | 1104 × 504 × 64 | 2140 | Upper half, same section, same pockets, so the closed hoop reads as one |
| 157 | Ring side | 2 | Frame | 847 × 235 × 90 | 3400 | Side quarter of the ring the core lands on: the same casting, a step finer. The many small holes sit in one raised, machined band; laps at both ends stay flat |
| 158 | Ring end | 2 | Frame | 847 × 186 × 84 | 3400 | Top and bottom quarter: same band, same laps |
| 162 | Rail chair | 6 | Steel | 78 × 78 × 60 | 780 | Small steel chair for a rail: machined, broken edges, a shallow relief under the seat |
| 170 | Nose arm | 4 | Frame | 325 × 325 × 110 | 1620 | Arm to the nose socket: forged, deep at the frame, tapering in height towards the hub, a long shallow pocket in each side |
| 171 | Nose hub | 1 | Frame | 380 × 380 × 125 | 2400 | Hub of the socket, the one part here everybody looks into. Cast steel, turned inside: a flange with four flat pads for the arms and gussets between them to the barrel, a machined lip round the mouth, the key's groove crisp |
| 172 | Nose ring | 1 | Bronze | 213 × 207 × 19 | 1120 | Bronze lead-in ring: smooth cone, tiny outer lip |
| 173 | Cam sleeve | 1 | Chrome | 210 × 210 × 110 | 3990 | Ground sleeve with three slanting slots. The design draws each slot as a row of holes: cut one smooth slot along the same line instead |
| 174 | Shutter | 1 | Ochre | 186 × 186 × 25 | 1040 | Ochre nylon blind, what you see down the socket when it is shut: a shallow dished face, a raised ring, chamfered holes, three pin seats round the rim |
| 176 | Contact block | 1 | Ivory | 270 × 270 × 41 | 2420 | Insulator that holds four contacts: glass-fibre plastic, a collar round each contact, a step between body and flange |
| 199-A | Plug body | 24 | Ochre | 46 × 28 × 28 | 440 | Plug at the end of every cable, 24 of them: a chamfered nose, and between its two seats' lands three real grooves, 1.2 deep, as a grip |
| 199-B | Cable contact | 24 | Copper | 38 × 22 × 22 | 320 | Contact inside it: a shoulder with a groove behind it and a cup, broken edges; hardly ever seen |
| 199-C | Plug collar | 24 | Bronze | 28 × 28 × 16 | 320 | Collar nut: twelve grip slots, 1.2 deep, between two plain bands |

## In this run

- **One casting family:** 152, 153, 157 and 158 share web depth, rim and chamfer (4). The hoops sit one behind the other, so differences show.
- **Paint `K.Steel`:** the joints and laps of 152, 153, 157 and 158, the raised band of 157 and 158, the mouth and bore of 171. Nothing else.
- **Relieve** (151, 157, 158, 162, 170, 171, 199-A, 199-B, 199-C): the parts that take `r.relieve`. Not the hoops 152 and 153, the sleeve or the ring. The plug's three pieces are orange all round, because each lies in a clip or another piece somewhere: grooves are the only form they can take.
- **On every side:** 151's foot and the outsides of its ears, the back of 170's end pads, the outside of 171 between its pads and the rims of the hoops are where this run could stay a box. 171's barrel gets a waist outside, 162 a cored underside.
- **199-A, B and C** come in dozens: stay well under their limit.
- **Order:** 152 and 153 together, 157 and 158, then 171 with 170, then the socket's insides, the rest.

## Done

`r.finish()` prints PASS for all 15, in at most 2 rounds after the first full sheet. Report as the shared page says.
