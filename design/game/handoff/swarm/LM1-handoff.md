# LM1 · Left front thigh plate and Foot Bay cradle

## Done

- 3d3eb8cc restored LG-200 in the source scene and both GLBs. Run src/front_face.py on the 77116e1a scene only.
  The starting commit was the packet. There was no checkpoint diff.
- 4174c9a5 refreshed the plate boxes. All eight L8 generators ran in order. The crane data stayed byte-identical.
- 2fd95fcc replaced the drawn blocks with two padded, open steel saddles and a channel bolted to the floor tie.
  The original collision boxes, footprint, 200 mm bearing height and load pose stay. Guides rise 61 mm beside the tips.
  The plate rests upright against flared jaws. Turning or tilting the load would change the pickup pose and magnet approach.
- 25cc953e added [the comparison sheet](../../../../models/leg-3d02/output/detail/LM1.jpg).

## Pictures and diagnosis

The original standalone game GLB showed three grooves and a frame. In the source these were K.Gap recesses
and a raised ivory insert, recorded in NOTES.md at thigh round 11, before the reliefs and triangle pass.
LG-210-L's framed service pad and ochre corner, LG-215-L's inset, LG-220-L and LG-225-L's seams and
the calf hatches are distinct. The knee and calf exports showed no matching front treatment. Only LG-200 changed.

The sheet compares the approved front, round 7 and the restored face at the same angle, then the stand and one shoe.
The panel shadow and black cuts are gone. The retained cylinder cutouts and crown folds still look busier than round 7.
The player view uses the headless Godot saddle mesh in Blender at the front-plate-stand viewpoint with simplified surroundings.
The inside still faces the hall. The live shader, specks in motion and player handling remain unverified.

## Checks

- Shared export passed at 95,986 triangles. detail_fit.py passed 61 paths, hip bounds and both 247-row seam scans.
- Shared fit with context and knee, --kit --release-mm 59, found 99 closed, 97 seated and zero interfering.
  Ordered pulls passed 99/99 over 1.2 m (LG-200, 220, 225, 210, 215, then brackets with owned hardware).
  Independent pulls failed 40/99, matching the earlier count. The legacy src/fit.py fails line 143 on both
  the starting and finished scenes because thigh_armour now contains 99 objects instead of five.
- Saddle triangles touched the lining at rest and cleared at 1 mm increments through 63 mm, above the jaws.
- leg_armour_test, test_visual_model_rules and visual_models_test passed. No new live input or full cylinder sweep.

## Next steps

1. At the next workshop capture, compare front-plate-stand and front-plate-on with the sheet under game lighting.
2. At integration, exercise the L8 pickup, release and save on the hook. Keep the established build order.

## Questions

None blocking. A hall-facing or tilted pose would need a separately verified crane rotation.
