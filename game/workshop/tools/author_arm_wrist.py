"""From the root run blender -b -P game/workshop/tools/author_arm_wrist.py."""
import sys
from pathlib import Path

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from author_arm_elbow import export
import wrist
import wram

groups = ["wrist_drive", "wrist_joint", "wrist_simple"]
for name, start, end in [("wrist", 272, 291), ("wrist-ball", 291, 299), ("wrist-rams", 299, 340)]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    assets = groups if start < 299 else groups + ["wrist_ram", "wram_simple"]
    export(name + ".json", slice(start, end), assets,
           {"wrist": wrist, "wramRear": wram, "wramOuter": wram})
