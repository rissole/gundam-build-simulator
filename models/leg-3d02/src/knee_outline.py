"""Measure the new joint in both fixed calibrations, including the fitted neighbours."""

import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root.parent / "reference/src"))
import outline_check

outline_check.WORK = root / "work"
out = root / "output/knee" / f"round-{int(sys.argv[1])}" / "outlines"
out.mkdir(parents=True, exist_ok=False)
for group in ("leg", "robot"):
    sys.argv = [
        "outline_check.py",
        "--blend",
        str(root / "leg-3d02.blend"),
        "--collection",
        "thigh_armour",
        "--collection",
        "knee",
        "--collection",
        "context",
        "--views",
        *[group + "_" + face for face in ("front", "side", "back")],
        "--band",
        "knee",
        "--out",
        str(out / group),
    ]
    if group == "robot":
        sys.argv.append("--left-leg")
    outline_check.main()
