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
