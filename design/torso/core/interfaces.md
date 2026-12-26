# Power core: interfaces between its sub-assemblies

2026-12-25, packet P4. Fixed by the Build Sequence lead before the sub-assemblies were designed; only the lead changes it. The look, the outside sizes, the door's eight bolts and lever,
the sequence push, swing, lever, and the rig are settled in the [direction](direction.md) and [breakdown](breakdown.md).

**Axes:** metres, installed in the robot, origin on the core's axis: X right (the player's side on the rig, "near"), Y forward, Z up. Angles from behind, anticlockwise from +X. r is the distance from the axis.
On the rig: x = 3.25 + X, height = 1.30 + Z, z = 13 − Y.

## Who owns what

| Sub-assembly (its id once finished) | File | Piece numbers | Built |
| --- | --- | --- | --- |
| PC-150 Pressure door, with its latch, lever, hinges, seals, windows | `door.md` | PC-501..569 | Workbench, long hold |
| PC-140 Heart (141 and 142 retire: it is one thing now) | `heart.md` | PC-401..449 | Workbench, long hold |
| PC-130 Coil ×4, PC-131 Coil lead ×4, one earth cap | `coil.md` | PC-301..339 | Workbench, two stands |
| PC-100 Bottom shell, PC-110 Side panel ×2, PC-112 Lid, PC-115 Nose cover, PC-120 Ring quarter ×4, PC-160 Pad ×2, PC-170 Front contact | `shell.md` | PC-201..299 | Bottom shell on the rig's four pads; the rest on the workbench |

A finished sub-assembly is carried as one thing under its old number, and merges into one object. Its pieces come out only on the bench.
**A workbench** has two magnetic stands (each a 0.55 m ball) and a long hold between them for work up to 1.6 m: the work hangs free, TURN spins it about the upright, TILT tips it. No fixtures.
A piece must hold itself (press, thread, clip, bolt or its seat) before the work is turned.

## Shared hardware

Dark steel. The H- screws and the W-12 are the game's own. **Nothing loose is smaller than M8, or, PC-F8016 apart, under 20 mm at its longest.** Add a type only if none fits, in your own numbers, and say why.

| Id | Name | Size |
| --- | --- | --- |
| H-12030, H-12040 | M12 × 30 / 40 bolt | **Hexagon** 18 across flats × 7.7, as the game draws them. H-12040 replaces PC-H12X40 |
| H-12050 | M12 × 50 screw | Head Ø18 × 12, round with a socket in the core's own model; the foot's H-12050 is a hex bolt |
| C-12030, C-12040, C-12050 | M12 × 30 / 40 / 50 socket screw | Head Ø18 × 12, round. For a pocket a hexagon won't go into: chest and boosters |
| W-12 | M12 washer | Ø24 × 2.5 |
| PC-F12025 | M12 × 25 flush screw | Head Ø24 × 7, countersunk 90° |
| PC-H8020 | M8 × 20 screw | Head Ø13 × 8 |
| PC-F8016 | M8 × 16 flush screw | Head Ø16 × 5, countersunk 90° |
| PC-H16030 | M16 × 30 low-head bolt | Head Ø24 × 9 |
| PC-D12025 | 12 × 25 dowel pin | Ø12, ends chamfered |
| PC-H16 | M16 captive dock bolt | Ø16 × 110, head Ø24 × 16; as in the game |

**One H- number, one head, on the whole robot.** The H- numbers in the lists of foot, legs, hip and core are hex bolts; a socket screw of that size is C-. The [chest's kit](../chest/parts/kit.py) reads those lists, picks the letter and fails on a wrong one. Open: the core's ten H-12050 should become C-12050.

Same shape means same number, everywhere in the core. Parts with different numbers must look different.

## Door to ring and heart

- **Hinge line** X −0.42, Y −1.12, upright. Barrels r 0.025, Z ±0.045..±0.122; at each end a sprung pin Ø16 shows 8 mm and enters a Ø16.5 × 8 socket in the ring. Door opens 100°.
- **Seat:** the door's front face, Y −1.06, touches the ring's flat floor metal to metal, r 0.19..0.395. Ring bolt heads lie flush in that floor at r 0.33 and 0.36.
- **Outer seal:** 22 × 13 rubber in a 30 × 10 groove r 0.240..0.270 in the door; the ring's floor is plain there, joints flush. **Heart's rubber:** 23 × 18 in a 27 × 8 groove r 0.153..0.180.
- **Eight latch sockets** Ø38 at 22.5 + 45k°, axis Y −1.10, r 0.40..0.439. Bolt Ø36, 50 mm travel, home tip r 0.437, last 14 mm tapered to Ø22. The disc's slots are 10.5 wide for a Ø10 roller. Cam law: a bolt stands back `max(0, t − 12.5) × 0.0005` m, t degrees short of shut.
- **Door envelope, shut:** r 0.395 (r 0.388 behind Y −1.10 within Z ±0.045 on the hinge side), rim back to Y −1.14, lever back to Y −1.28, lever up 90° to home −22.5°. On its front face, inside r 0.105 only, up to 8 mm may stand proud: the heart's bar is 12 mm away.
- Four finger studs on the hinge barrels stand 11 mm behind them, to Y −1.156.
- Carried and hung with the lever up. About 160 kg.

## Heart to coils, door and front contact

- **Envelope:** r 0.18, Y +0.245..−1.055 home. Nothing outside r 0.18 anywhere. It slides 0.845 m to the rear, straight.
- **Back:** flat rim r 0.150..0.180 for the door's rubber; hollow r 0.150, 0.070 deep, glass at its bottom; grab bar 0.026 square, level, Y −1.048..−1.022.
- **Front face,** Y +0.245, two flush copper contacts: a ring r 0.090..0.130 and a centre button r 0.030, insulated from each other.
- **Outside, as approved:** dark front end to Y +0.005, amber cell to −0.775 behind six flat bars 60° apart and three hoops, flush at r 0.18, dark rear end.

## Coil to shell

- **Coil:** r 0.19..0.30, 0.120 long, nothing outside. Centres c = Y +0.10, −0.22, −0.54, −0.86. It drops in from above, leaning 15° to the near side.
- **Cradle:** two walls 0.020 thick, 0.124 apart, r 0.27..0.39, 232..308°, floor r 0.302. **Dog** on the floor at 270°: 18 wide, 40 along Y, up to r 0.292. The coil has a notch 26 wide, 44 long, floor at r 0.288, over it.
- **Terminal socket** (coils and front contact): Ø26 × 22 deep, straight in towards the axis at 45°, mouth at r 0.300. Each coil has two alike, Y c − 0.035 and c + 0.035.

## Leads

- **Four alike,** each from its coil's forward socket (Y c + 0.035) to the rear socket of the next thing ahead (Y c + 0.285): two plugs 0.250 apart. Envelope r 0.300..0.360, ±0.035 across, Y c + 0.010..c + 0.310, plugs' pins excepted. They go in and out along 45°, towards the player.
  This moves the settled lead 30 to 60 mm forward: it used to end in the air.
- **The front one** ends in the front contact's own socket, Y +0.385, mouth r 0.300 at 45°. **The rearmost coil's rear socket** (Y −0.895) takes an earth cap, same envelope across, 0.05 long. Its sprung copper tongue runs back along 45° at r 0.303..0.331, 12 mm off the socket's middle, and is pressed 4 mm by the near panel's rear rim (Y −1.00): the coils have a way back to the robot only with that panel on.

## Front contact (PC-170, part of `shell.md`)

- Stands on the bottom shell between the front cradle (ends Y +0.182) and the nose disc (from Y +0.54). An insulating plate, Y +0.262..+0.290, carries sprung contacts for the heart's ring (three, at r 0.110) and button (one). Free, their tips stand at Y +0.239;
  the heart pushes them 6 mm at the end of its slide. Behind Y +0.262 nothing but the tips inside r 0.19.
- One bar takes the ring's current to the terminal socket for the front lead, another goes to the nose plug. It is fitted after the far panel, whose front bolt it would hide, and before the coils.
- **So the power runs:** heart, front contact, four coils in a row through their leads, nose plug, robot.

## Shell to rig, dock and crane

- Everything outside is unchanged: skin r 0.42 at Y −1.03..+0.57, rails, nose plug and key, ring, pads, seams. A plain smooth drum: no screw heads outside but those under the pads and the near panel's three.
- Lid: seams at 46.8 and 133.2°, rests 0.06 high, pressed home by the rig's clamps; the catches let go when you take hold of it. They sit at Y +0.37, −0.03, −0.43, −0.83, even about −0.23, so a side panel turned end for end still meets them.
- **Order on the rig:** bottom shell, far panel (0.42 m up over the nose plug's nut), ring (far, bottom, near, top), front contact, door hung (either way round), coils, leads, nose cover, heart, push, swing, lever, near panel, lid, press, pads.

## Rules for every document

- **CSV:** `rows-<name>.csv` with the header `part_id,name,subassembly,category,qty,handed,finish,visibility,status,source,merge_group,motion_group,pivot,axis,travel`. `qty` is for the whole core (four coils together). `category`: part, bolt, hardware or captive. `pivot` "x y z" in metres
  of the first one, `axis` "x y z", `travel` like "0..100 deg" or "0..-0.050 m"; empty for what never moves. No commas inside a field. Merge groups: one per sub-assembly and motion group, and per copy where the player fits copies one at a time; a range (`PC-120_1..4`) stands for several.
- **Colours:** Ivory, Frame (gunmetal, dark steel), Chrome (bright steel), Ochre, Rubber, Red, Copper, Gap (dark board), CoreGlass (clear amber glass), CoreGlow (the frosted arc tube). Finish names in words, as in the breakdown.
- **Threads** are plain cylinders at their outer size in the model. Real screws, plates with thickness, no text.
- **Checks:** `<name>_checks.py`, standard library, under 30 s, imports `core_checks` as `K` for the neighbours' shapes; prints "ok" or "NO" lines. **Drawings:** `<name>-apart.svg` and `<name>-together.svg` from `<name>_pictures.py`, each under 150 KB, every piece named once.
- **Look:** door, lever, heart, copper as in [images](images/README.md). Work inside those shapes.
