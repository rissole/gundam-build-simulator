# AM33 • Robot finger internals

## Done on swarm/finger-models

- 29d91cc86 and 0fa217eea register the runs and the eight previously unassigned fittings.
- e1e736c9a places 37 shared fasteners with the hardware builders. The three full socket screws cost 500 triangles each, R-32 costs 380. One mesh per number.
- 6a1f46b0b brings the hand castings and grip into the finger author’s file set. The hand originals stay untouched. The display teeth intersected, so I trimmed each gear and quadrant flank by 2.2% of pitch at the tip and 1.2% at the root. Shaft centres and worm stay put.
- b1b4773aa turns the bushes, pin, grommet and crank ring. 977657fdc supplies the motor, sensor and long lead.
- e825af1dd makes the sheet. 049f9b5cd clears facets at the motor, sensor and pin seats and limits the bright finish to the quadrant bore.
- All 20 numbers cover 89 seats. Sources in models/arms/src/arms_finger_*.py, matching blends and output GLBs. Build with blender -b --factory-startup --python-exit-code 1 -P and the source path. Run blend_clean.py on the hardware blend after rebuilding it.

## Picture

- models/arms/output/finger-inside.jpg shows every number, the middle clip of the lead, two joined views, both design pictures and the open long finger. Rebuild with finger_inside.py in background Blender then Python.
- Brass holes, pressed bushes and bright journals read clearly. The pinion and quadrant have less contrast against the dark background than the reference outlines. The motor winding reads as a copper band. Its two locking lands are shallow. The shared screws are steel and less conspicuous than the yellow drawing.

## Checks and limits

- accept.py passed arms_finger_drive at 473 KB of 670, fittings at 51 and rings at 30 of 160 each. Hardware passed closure, shared triangle ceilings and accept.judge at 103 KB. All five blends resolve the kit texture after a transient packing error on save.
- finger_pitch.py reimports the GLB. At each of the three joints both pairs cleared 97 positions over one pitch and intersected at every position with ±11% phase error. Static GLB inspection matched 105 seats and cleared the motor pilot, sensor and pin bores after correction. No continuous sweep, physical lock, load, cable flex or in-game lighting proof.
- **Red** on arms_finger_electrics. All three individual shapes passed. AR-557 has 1 of 2 placements. The short finger shifts the second and third sleeves by 31.2 mm. The rigid copy tool refuses that shape. No pass record. The playable long placement is present.
- **Red** with swarm/finger at 56c766e30 as checked in. author_arm_parts.py line 110 rejects all 89 obsolete nodes still in drawings.glb. author_finger_meshes.py hardcodes the old list.
- In scratch with only the fallback input replaced by an empty GLB with nodes=[], the unchanged author passed --complete then --complete --check, including the ledger, 105 distinct model nodes, 30 numbers and zero drawings. No game files changed here.

## Next in order

1. In the game lane retire the obsolete fallback nodes and have the drawing generator skip saved numbers. Regenerate with --complete and repeat with --check.
2. Settle the short lead representation, rebuild electrics and rerun accept.py arms_finger_electrics 160. Keep both seats and the one-mesh rule.
3. Inspect winding, motor insertion, lead routing and first curl under workshop lighting.

## Questions

- Should the short finger take up the extra lead in the palm with a flexible span between clips, or have its own lead number?
- The design gives a smooth Ø30 pilot and Ø30.4 bore without keyways. Is a working bayonet joint wanted? The current lands stay inside Ø30.
