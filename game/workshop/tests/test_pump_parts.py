"""Join each physical pump item to its seat, assembled view and source model."""
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
import unittest

GAME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GAME / "tools"))
from glb_io import read  # noqa: E402


class PumpParts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = json.loads((GAME / "assets/boosters/pump.json").read_text())
        cls.reg = json.loads((GAME / "assets/boosters/rest/booster-rest.json").read_text())

    def test_current(self):
        proc = subprocess.run([sys.executable, str(GAME / "tools/author_pump.py"), "--check"],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_installation_order(self):
        stock = {i["instance_id"]: i for i in self.doc["items"]}
        self.assertEqual(len(stock), 216)
        self.assertEqual(len(self.doc["items"]), 216)
        self.assertEqual(len(self.doc["parts"]), 39)
        self.assertEqual({i["kind"] for i in stock.values()}-self.doc["parts"].keys(), {"h-06016", "h-08025"})
        fitted = set()
        for unit, build in enumerate(self.doc["builds"], 1):
            definition = self.doc["assemblies"][build["definition"]]
            self.assertEqual(definition["only_station"], f"prep{6+unit}")
            self.assertEqual(definition["slots"].keys(), set(definition["milestones"]["ready"]))
            self.assertEqual(len(definition["slots"]), 108)
            pages = [p for p in self.reg["order"] if p["sub"]=="pump" and p["unit"]==unit]
            self.assertEqual(len(definition["manual"]), 14)
            for index, (step, planned) in enumerate(zip(definition["manual"], pages)):
                physically_added = step["slots"] if index else [build["base"]] + step["slots"]
                self.assertEqual(Counter(physically_added), Counter(planned["slots"]))
                self.assertEqual([uid for op in step["objectives"] for uid in op.get("slots", [])], step["slots"])
                for uid in physically_added:
                    self.assertNotIn(uid, fitted)
                    slot = definition["slots"][uid]
                    self.assertEqual(slot["accepts"], stock[uid]["kind"])
                    self.assertTrue(set(slot["requires"]) <= (fitted & definition["slots"].keys()))
                    fitted.add(uid)
            self.assertEqual([op["command"] for page in definition["manual"] for op in page["objectives"]
                              if op["op"]=="operate"], ["spin","lock","invert"])
            groups = definition["pump"]["groups"]
            self.assertIn(groups["BP-118"][0], definition["slots"][groups["BP-117"][1]]["requires"])
            self.assertIn(groups["BP-117"][0], definition["slots"][groups["BP-118"][0]]["requires"])
        self.assertEqual(fitted, stock.keys())

    def test_fitted_views(self):
        nodes = {}
        for model, location in self.doc["models"].items():
            glb, _ = read(GAME / location.removeprefix("res://"))
            nodes[model] = {n.get("extras", {}).get("instance_id") for n in glb["nodes"]}
        self.assertEqual(len(self.doc["sources"]), 222)
        for source in self.doc["sources"].values():
            self.assertIn(source["node"], nodes[source["model"]])
        for item in self.doc["items"]:
            uid = item["instance_id"]
            source = self.reg["sources"][uid]
            self.assertEqual(self.doc["sources"][uid], source)
            hand = self.doc["sources"][item["source_id"]]
            self.assertEqual(hand["node"], source.get("stock_node",source["node"]))
            self.assertEqual(hand["family"], item["part_id"])
            if source["family"]=="R-62":
                self.assertEqual(self.doc["sources"][uid+"__insertion"]["node"], "R-62__squeezed")


if __name__ == "__main__":
    unittest.main()
