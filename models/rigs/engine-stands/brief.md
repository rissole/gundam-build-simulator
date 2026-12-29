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

The docked cart is centred at (−.65,0,18.50). Both modules of the bed rise together. The service centre is 140 mm east of the WB3 suggestion. The rear foundations begin at Z 20.11. Use the paired pit covers, flush when stowed. Keep it closed until the machine is called and clear before sinking. The two towers install only for chamber work. Pin the unfolded forks before the final 30 mm. Load on the rim, never on bolt tips.

## Lifting

Run the sheet with `-- lifts`. Join 201.png and axle.png over 212.png and transfer.png as lifting-frame.jpg. All heads take the same lift_bridge at the identical origin. Fit one at a time. Bolt lands and magnet pattern come from the chamber frame builder. The two flat loads share the expanding head. The journal needs a transverse pivot and a clamp that can back off past the plate. The expander would be trapped against the air way after turning the axle. Neither grip has a measured load rating.

The fourth view is the chamber ride. The earlier hoop encircles the chamber below the flare. The loaded shoes would trap it and the turnover yoke extends into the cantilevers. Keep the existing chamber fingers on four open legs instead. The short finger opens an extra 15 degrees because its old tip grazes the assembled upper band on withdrawal. Keep the turning collar at its bench.

## Pit and test scope

Use bed_pit.glb at the bed origin. Cut out the floor for local X −.86 to .86 at Z −.74 to 1.95 and X −3.18 to .86 at Z 1.95 to 2.65. Allow cover pockets beyond each end and six below-floor hydraulic wells down to Y −6.14. Move both covers out before raising Platen with the empty service_bed and axle_block. The plate is flush when raised. The covers are flush when lowered. The builder owns the floor opening, collision and travel interlock.

The default check runs all mesh cases, ending with seals. Append `-- sink sliding pickup transfer turnover lifts pockets site deck stations` for the equipment or `-- seals` for the purchased stock alone. The purchased stock case fails on OR-080. Both registered fuel faces are flat at A −.900. A 2.6 mm seal centred on this plane enters each face by 1.3 mm. Keep the loose seal available. Resolve the port seat before showing an installed fit.

Use `python3 -B design/game/rig-redesign/engine_cart.py` for the companion design checks. Its paths and controls are envelopes. Mesh tests use triangle intersections, point samples and 3 µm shared-face precision. They do not establish strength, positive retention under acceleration, full hand access or continuous clearance.
