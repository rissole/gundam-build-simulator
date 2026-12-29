# WM4 soft-faced mallet and bed clip

## Done

- `505de2c9` adds `models/workshop/mallet.py`, its output GLB and the identical copy at `game/workshop/assets/rig-kit/mallet.glb`.
- `b49897cd` adds [the sheet](../../../../models/workshop/output/mallet.jpg). Rebuild both outputs with `blender -b --factory-startup --python-exit-code 1 -P models/workshop/mallet.py -- sheet`. Copy the GLB separately.
- Two independent, unturned mesh roots. Mallet has 2,184 triangles and Clip has 584. Together 2,768 triangles and 87,712 bytes. The GLB keeps separate paints for RigKit to fold into one surface per node.
- Passed the unchanged `chamber_check.common` on both nodes including closed solids, winding, palette and coplanar paint. Checked exported bounds and striking normal.

## Placement in metres, +Y up

- Mallet origin is the striking face centre, normal −Y. Handle along +Z. Swing around grip centre `(0, .055, .21025)` in Mallet space. Overall length .300, head Ø.055 × .110.
- Place Clip at `(-.355, .300, .560)` in Bed space with identity basis. Its back lies on the deck edge, mouth towards +Z.
- Relative to Clip, hung Mallet origin is `(-.055, .044, .052)`. Basis columns are `(0,0,-1), (1,0,0), (0,-1,0)`. The ferrule rests on the spring jaws.
- Exported hung bounds give 71.5 mm above the floor and 24.5 mm clear of the bed. Furthest projection including clip is 79.5 mm.

## Picture and limits

[mallet.jpg](../../../../models/workshop/output/mallet.jpg) shows the tool at roughly half a metre, hung on the actual bed, the empty clip and face contact on a 46 × 50 × 40 mm proxy. Hung and impact views are crops from 1.62 m eye height.
The yellow barrel separates the two dark caps clearly. The head hides most of the clip from above. Paint is smoother and rim wear less varied than [the approved finish](../../rig-redesign/concepts/t1-style.jpg).
No game import, normal field-of-view visibility, swing clearance or real vane contact verified. Jaw flex and dead-blow internals are implicit.

## Next steps

1. Load both nodes through RigKit and place them as above. Check the chosen side with the chamber installed.
2. Withdraw the shaft outwards through the sprung mouth before swinging. Keep Clip fixed and drive Mallet from the grip, with no carry state.
3. Verify the return path, three contacts per vane on all six vanes and visibility from the player's actual stance.

## Questions

Is the +Z long side accessible throughout the vane page? If the opposite side is needed, rotate the mount 180° about Y around the bed centre and retain the relative pose.
