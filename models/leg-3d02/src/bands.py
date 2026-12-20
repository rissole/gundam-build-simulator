"""Evaluate installed knee and thigh on LG-01 and the turnaround."""

import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root.parent / "reference/src"))
import outline_check

outline_check.WORK = root / "work"


# Redirect only the measurement subprocess to the square pixel worker.
class Worker:
    @staticmethod
    def run(args, **kwargs):
        import subprocess

        args[args.index(str(outline_check.ROOT / "src/render_masks.py"))] = str(
            root / "src/score_masks.py"
        )
        return subprocess.run(args, **kwargs)


outline_check.subprocess = Worker
scene = Path(sys.argv[1]).resolve()
folder = Path(sys.argv[2]).resolve()
for name, lo, hi in [("knee", 4.6, 5.9), ("detail", 5.9, 9.3)]:
    for group in ("leg", "robot"):
        sys.argv = [
            "outline_check.py",
            "--blend",
            str(scene),
            "--collection",
            "thigh_armour",
            "--collection",
            "knee",
            "--collection",
            "context",
            "--views",
            *[group + "_" + face for face in ("front", "side", "back")],
            "--z",
            str(lo),
            str(hi),
            "--out",
            str(folder / name / group),
        ]
        if group == "robot":
            sys.argv.append("--left-leg")
        outline_check.main()
