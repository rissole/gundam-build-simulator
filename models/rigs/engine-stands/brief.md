# Engine stands

Use the chamber frame's slate, rubber, kit fasteners and steel lands. Compare at floor height with [the neighbour](../chamber-frames/output/chamber_frames.jpg). Follow the inverted thrust sequence. All dimensions are metres with Y up. Use the registered solids through WB4, including the machined lip missing from the drawing.

The row is the west end of the bed. Keep its four stations accessible from the south. Seat the shoulder on two replaceable strips and the tongue on a lower pad. The short steel pointer faces the key. No overhead tie across the row. Sink the empty machine below a floor cover before other stages.

Run from the repository root with Blender on PATH. Set TMPDIR to the scratch folder for temporary renders.

```sh
D=models/rigs/engine-stands
S="$SWARM_SCRATCH/WM5"
blender -b --factory-startup --python-exit-code 1 -P "$D/build.py"
blender -b --factory-startup --python-exit-code 1 -P models/boosters/src/thrust_hardware.py
blender -b --factory-startup --python-exit-code 1 -P "$D/sheet.py"
magick "$S/row.png" "$S/pair.png" -append -quality 94 "$D/output/axle-block.jpg"
blender -b --factory-startup --python-exit-code 1 -P "$D/check.py"
```

For the docked views run the sheet with `-- stands` and join stands0.png over stands1.png as engine-stands.jpg. Pose helpers in parts.py use Blender coordinates for imported GLBs. Apply strokes to the original local transforms. Keep bed and cart names in separate subtrees.

The docked cart is centred at (−.65,0,18.50). Both modules of the bed rise together. The service centre is 140 mm east of the WB3 suggestion. The rear foundations begin at Z 20.11. Use a common pit cover, flush when stowed, supplied by the stage. Keep it closed until the machine is called and clear before sinking. The two towers install only for chamber work. Pin the unfolded forks before the final 30 mm. Load on the rim, never on bolt tips.

## Lifting

Run the sheet with `-- lifts`. Join 201.png and axle.png over 212.png and transfer.png as lifting-frame.jpg. All heads take the same lift_bridge at the identical origin. Fit one at a time. Bolt lands and magnet pattern come from the chamber frame builder. The two flat loads share the expanding head. The journal needs a transverse pivot and a clamp that can back off past the plate. The expander would be trapped against the air way after turning the axle. Neither grip has a measured load rating.

The fourth view is the chamber ride. The earlier hoop encircles the chamber below the flare. The loaded shoes would trap it and the turnover yoke extends into the cantilevers. Keep the existing chamber fingers on four open legs instead. The short finger opens an extra 15 degrees because its old tip grazes the assembled upper band on withdrawal. Keep the turning collar at its bench.
