"""Run the repository checker with scratch confined to the pilot directory."""

import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root.parent / "reference/src"))
import outline_check

outline_check.WORK = root / "work"
round_number = int(sys.argv[1])
assert 1 <= round_number <= 3
out = root / "output/silhouette" / f"round-{round_number}"
assert not out.exists()
sys.argv = [
    "outline_check.py",
    "--blend",
    str(root / "leg-3d02.blend"),
    "--collection",
    "thigh_armour",
    "--collection",
    "context",
    "--views",
    "leg_side",
    "leg_front",
    "leg_back",
    "--z",
    "5.9",
    "9.3",
    "--out",
    str(out),
]
outline_check.main()
