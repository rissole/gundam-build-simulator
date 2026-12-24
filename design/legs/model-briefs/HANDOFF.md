# Handoff: leg model brief 6b

Delete this file once briefs 6a and 6b are accepted.

## State

- **Step list:** 115 steps, 629 objects, checker passes. Edit `gen_leg_steps.py`, never the CSVs.
- **Briefs 1–5:** modelled. **Brief 6a:** ready to run.
- **Brief 6b:** not written. Parts: LG-513, LG-512, LG-521 ×4, LG-506-A, LG-506-B and their
  bolts. Steps S05, S06, V11, V13, V14, E03, E06.

## For 6b

- Centre lines are in `models/leg-3d03/src/service_routes.py`: `512`, `512x` (crossover branch, to
  LG-505's turret), `ignL`, `ignU`, `506A1/2`, `506B1/2`. All clear of the finished parts at
  0° bend; everything here is fixed to the shin. `512` passes LG-100 with 5 mm.
- LG-506-B ends in one rigid block: two noses 0.10 m long into the ports, a grip at 0.38–0.47 m
  from the unit's axis, an igniter contact between them (unit s 0, w -0.205) and a socket on
  its +X end for the `ignL` plug. Seen from 14 of 30 eyes. It parks 0.08 m down its axis (clear).
- The hoses go in by feeding down from the open knee: 0.045 m clear all round. Straight in along
  -Y the cradle's cross tie stops them, so V14 comes before both engines.
- LG-506-A: the collar 0.36 m from the axis shows from 21 of 87 eyes; it comes off along
  (0, -0.208, 0.978). The upper igniter plug needs a 0.10 m grip (26 of 90).
- LG-512 comes off clear along +X, -Y or between them.
- Shin holes, already drilled: `01-shin-and-calf-stays.md`, "Socket land" and "Harness clamp
  lands". The harness runs 30 mm to one side of the clamp holes. LG-513: `README.md`.
- Fasteners from H-12030__033, W-12__085. LG-505's ports for 6b are in 6a's LG-505 row.

## Not proven

- Sight and reach at roll 0 (S05, S06, V11, V13, H04, H05). H04, H05 and the two upper shin clamps
  pass with the roll-180 eyes mirrored; the socket, plug and two lower clamps are out of reach
  from there and need eyes from the game with the leg lowered: change the pose in `eyes.gd`.
- LG-255 coupled, over the hip's travel, against the hip's guards.
- Clamps, blocks and guard were tested as boxes; pipes one at a time, not past each other.

## Scripts

`~/.cache/gundam-tools/leg-mockups/brief6/`: `b.sh` runs one in Blender (set its two paths);
`all2.py` clearances, bend, paths and sight; `box.py` blocks; `br.py` sensor branches; `scn.py`
the scene and `seen()`. `../brief4/eyes.gd` makes eyes, `../brief5/eyes.json` holds roll 180's.
