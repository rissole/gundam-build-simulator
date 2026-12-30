"""Run from the root with blender -b -P game/workshop/tools/author_arm_wrist_power.py."""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from author_arm_elbow import export
import cooler
import lines
import shells
import wrist

export("wrist-power.json", slice(340, 356), ["wrist_joint", "shells_upper"],
       {"lines": lines, "cooler": cooler, "wrist": wrist, "shells": shells})
