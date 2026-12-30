"""From the root run blender -b -P game/workshop/tools/author_arm_oil.py."""
import sys
from pathlib import Path

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from author_arm_elbow import export
import tray
import cooler

export("valve-tray.json", slice(210, 231), ["tray", "tray_simple"], {"tray": tray})
bpy.ops.wm.read_factory_settings(use_empty=True)
export("oil-cooler.json", slice(231, 272), ["cooler_core", "cooler_pump", "cooler_simple"], {"cooler": cooler})
