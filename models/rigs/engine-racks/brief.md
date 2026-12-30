# Engine rack and pit build notes

Use the same kit and chamber lighting as the [stands](../engine-stands/brief.md).
The seat transforms are in seats.py. All exported equipment uses metres, Y up.
Keep the hand rack open along local +Z. The narrow edges of the beams and the
lower flange on each barrel have different bearing points. Check them against
both occurrences after any stock change. The four yellow arms on each movable
plate tier swing away only after its load clears. The bottom shoes are fixed.

Run from the repository root. For a single export append e.g. `-- engine_hand_rack`
to the first Blender command. The output goes directly into assets/rig-kit.

```sh
D=models/rigs/engine-racks
S="$SWARM_SCRATCH/WM6"
mkdir -p "$S"
export TMPDIR="$S/"
blender -b --factory-startup --python-exit-code 1 -P "$D/build.py"
blender -b --factory-startup --python-exit-code 1 -P "$D/sheet.py"
magick \( "$S"/plate?.png +append \) \( "$S"/hand?.png +append \) \( "$S"/pit?.png +append \) -append -quality 94 "$D/output/racks.jpg"
blender -b --factory-startup --python-exit-code 1 -P "$D/check.py"
python3 -B "$D/site.py"
```

Compare the sheet at eye 1.63 with the adjacent stands before running checks.
The mesh checks use WM5's 3 µm shared-face precision. site.py checks the
proposed rows in memory and uses WB3's obstacles for the crane. It assumes
the cart is empty for t4 and carries the frame through t7 for t8. The finished
engine must leave the station before the second flange. Keep the hook above
the pickup until the opening is clear. Never slew a plate among the pivots.

For the fresh boot measurement, import a scratch copy of the workshop headless
with a separate user directory. Use tools/layout_limits_report.gd's boot and
Limits.obstacles / Limits.measure before and after adding the two hall boxes
from the handoff as distinct static bodies. Subtract Limits.machine_islands in
each measurement and compare the gap records. The pit has no standing obstacle
at boot. For each RigKit.parts entry compare the colours of every vertex in
RigKit.mesh to RigKit.color of the imported surface name in source order,
allowing one 8-bit colour step. Check the folded material is RigKit.material().
