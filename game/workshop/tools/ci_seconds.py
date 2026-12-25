"""Writes tests/case_seconds.json from a finished GitHub test run, so the five
parts are dealt out by how long each case takes there (regression_support.shard_of).

    python3 game/workshop/tools/ci_seconds.py <run id>

Run it when the parts drift apart. A case missing from the run keeps its old time.
"""
from __future__ import annotations

import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
PATH = ROOT / "game/workshop/tests/case_seconds.json"


def main(run: str) -> int:
    log = subprocess.run(["gh", "run", "view", run, "--log"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    times: dict[str, list[float]] = {}
    for name, seconds in re.findall(r"Z (?:PASS|FAIL) (\w+) (\d+\.\d)s ", log):
        times.setdefault(name, []).append(float(seconds))
    if not times:
        print(f"Run {run} prints no case times.")
        return 1
    # A setup job runs in several parts: its mean.
    kept = json.loads(PATH.read_text()) if PATH.is_file() else {}
    kept.update({name: round(sum(all_) / len(all_), 1) for name, all_ in times.items()})
    sys.path.insert(0, str(ROOT / "game/workshop/tools"))
    from regression_support import FIXTURE_JOB, cases
    known = cases()
    kept = {name: seconds for name, seconds in sorted(kept.items()) if name in known or name.startswith(FIXTURE_JOB)}
    PATH.write_text(json.dumps(kept, indent=1) + "\n")
    print(f"{len(times)} times from run {run}; {len(kept)} kept in {PATH.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]) if len(sys.argv) == 2 else __doc__)
