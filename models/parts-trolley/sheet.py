"""One sheet of output/parts_trolley.glb, 1600 wide: at the deck side, the rack side and behind a bar from the player's eye with loads; from above; a rack arm; a caster.

    blender -b --factory-startup --python-exit-code 1 --python models/parts-trolley/sheet.py [-- output/start.jpg]
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
kit = {"__file__": str(HERE.parent/"rig-kit"/"render.py"), "__name__": "kit_render"}
exec(compile(Path(kit["__file__"]).read_text().split("\nTILES = [", 1)[0], "render", "exec"), kit)
kit["OUT"] = HERE/"output"
import bpy
import numpy as np
W, H = 533, 420
EYES = [((.75, 1.63, -1.95), (0, .52, -.05), 44, True), ((-.85, 1.63, 2.0), (0, .52, .05), 44, True), ((2.1, 1.63, -.45), (.1, .55, 0), 44, True),
        ((0, 3.3, -.75), (0, .5, -.08), 32, False), ((.74, .98, .66), (.45, .66, .26), 34, False), ((1.02, .42, -.80), (.54, .13, -.31), 34, False)]
rows = []
for eye, at, fov, loaded in EYES:
    kit["reset"]()
    kit["place"]("parts_trolley")
    if loaded:
        kit["block"]((-.45, .30, -.27), (.45, .68, .07), "8d9498")                  # 0.9 x 0.38 x 0.34 on the lower deck
        kit["block"]((-1.05, .20, .25), (1.05, .53, .59), "8d9498")                # 2.1 x 0.33 x 0.34 on the lowest arms
    kit["camera"](eye, at, fov, (W, H))
    path = Path(bpy.app.tempdir)/f"{len(rows)}.png"
    kit["render"](path)
    im = bpy.data.images.load(str(path)); a = np.empty(W*H*4, np.float32); im.pixels.foreach_get(a)
    rows.append(a.reshape(H, W, 4).copy())
board = np.vstack([np.hstack(rows[3:]), np.hstack(rows[:3])])                       # Blender counts rows from below
out = Path(sys.argv[sys.argv.index("--")+1]) if "--" in sys.argv else HERE/"output"/"sheet.jpg"
im = bpy.data.images.new("sheet", 3*W, 2*H); im.pixels.foreach_set(board.ravel()); im.file_format = "JPEG"; im.filepath_raw = str(out if out.is_absolute() else HERE/out); im.save()
print("sheet", im.filepath_raw)
