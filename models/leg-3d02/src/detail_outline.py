"""One stage 2 round covers the same evaluated meshes in both frames."""

import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root.parent / "reference/src"))
import outline_check

outline_check.WORK = root / "work"
round_number = int(sys.argv[1])
assert 1 <= round_number <= 8
out = root / "output/detail" / f"round-{round_number}"
out = out / "outlines"
out.mkdir(parents=True, exist_ok=False)
for group in ("leg", "robot"):
    sys.argv = [
        "outline_check.py",
        "--blend",
        str(root / "leg-3d02.blend"),
        "--collection",
        "thigh_armour",
        "--collection",
        "context",
        *(["--collection", "knee"] if round_number == 8 else []),
        "--views",
        *[group + "_" + face for face in ("front", "side", "back")],
        "--z",
        "5.9",
        "9.3",
        "--out",
        str(out / group),
    ]
    if group == "robot":
        sys.argv.append("--left-leg")
    outline_check.main()
