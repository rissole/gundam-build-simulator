"""Both playable screw and wedge ring sets against the registered c1–2 build."""
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
import unittest

GAME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GAME / "tools"))
from glb_io import read  # noqa: E402


class ChamberParts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = json.loads((GAME / "assets/boosters/chamber.json").read_text())
        cls.reg = json.loads((GAME / "assets/boosters/rest/booster-rest.json").read_text())

    def test_current(self):
        proc = subprocess.run([sys.executable, str(GAME / "tools/author_chamber.py"), "--check"],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_stock_and_seats(self):
        stock = {i["instance_id"]: i for i in self.doc["items"]}
        self.assertEqual(len(stock), 26)
        self.assertEqual(len(self.doc["items"]), 26)
        self.assertEqual(len(self.doc["parts"]), 8)
        self.assertEqual({i["kind"] for i in stock.values()}-self.doc["parts"].keys(), {"h-06016"})
        fitted = set()
        for unit, build in enumerate(self.doc["builds"], 1):
            assembly = self.doc["assemblies"][build["definition"]]
            self.assertEqual(assembly["only_station"], f"prep{8+unit}")
            self.assertEqual(assembly["slots"].keys(), set(assembly["milestones"]["ready"]))
            self.assertEqual(len(assembly["slots"]), 13)
            pages = [p for p in self.reg["order"] if p["sub"]=="chamber" and p["unit"]==unit and p["page"] in ("c1","c2")]
            self.assertEqual(len(assembly["manual"]), 2)
            for index, (step, planned) in enumerate(zip(assembly["manual"], pages)):
                seats = step["slots"] if index else [build["base"]] + step["slots"]
                self.assertEqual(Counter(seats), Counter(planned["slots"]))
                for uid in seats:
                    spec = assembly["slots"][uid]
                    self.assertEqual(spec["accepts"], stock[uid]["kind"])
                    self.assertEqual(spec["pose_source"], uid)
                    self.assertLessEqual(set(spec["requires"]), fitted)
                    self.assertNotIn(uid, fitted)
                    fitted.add(uid)
            root = assembly["slots"][build["base"]]
            uid = f"BP-156__{unit:03d}"
            wedge = assembly["slots"][uid]
            self.assertEqual(len(root["collision_shapes"]), 20)
            self.assertEqual(len(wedge["collision_shapes"]), 26)
            self.assertEqual(wedge["collision_shapes"], self.doc["parts"]["bp-156"]["collision_shapes"])
            self.assertEqual(stock[uid]["location"], f"support:wedge_stand_{unit}")
            self.assertTrue(wedge["support_required"])
        self.assertEqual(fitted, stock.keys())

    def test_sources(self):
        nodes = {}
        for model, filename in self.doc["models"].items():
            glb, _ = read(GAME / filename.removeprefix("res://"))
            nodes[model] = {n.get("extras", {}).get("instance_id") for n in glb["nodes"]}
        self.assertEqual(len(self.doc["sources"]), 26)
        for uid, source in self.doc["sources"].items():
            self.assertEqual(source, self.reg["sources"][uid])
            self.assertIn(source["node"], nodes[source["model"]])


if __name__ == "__main__":
    unittest.main()
