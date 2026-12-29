"""Both playable screw and wedge ring sets against the registered c1–2 build, and both
flares against c3–4."""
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
        self.assertEqual(len(stock), 96)
        self.assertEqual(len(self.doc["items"]), 96)
        self.assertEqual(len(self.doc["parts"]), 18)
        self.assertEqual({i["kind"] for i in stock.values()}-self.doc["parts"].keys(), {"h-06016"})
        fitted = set()
        rings, lined = self.doc["builds"][:2], self.doc["builds"][2:]
        for unit, build in enumerate(rings, 1):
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
        for unit, parent in enumerate(self.doc["parents"], 1):
            assembly = self.doc["assemblies"][parent["definition"]]
            self.assertEqual(parent["location"], f"support:chamber_bed_{unit}")
            self.assertEqual(self.doc["supports"][f"chamber_bed_{unit}"]["assembly_ids"], [parent["id"]])
            self.assertEqual(assembly["slots"].keys(), set(assembly["milestones"]["ready"]))
            self.assertEqual(len(assembly["slots"]), 32)
            pages = [p for p in self.reg["order"] if p["sub"]=="chamber" and p["unit"]==unit and p["page"] in ("c3","c4","c5","c6")]
            self.assertEqual([step["title"] for step in assembly["manual"]], [p["title"] for p in pages])
            # What goes in with its seals on: the jacket, then the liner, each a build of its own.
            for step, planned, name, own in zip(assembly["manual"][2:], pages[2:], ("jacket", "liner"), (2, 0)):
                build = next(b for b in lined if b["id"] == f"booster_{name}_{unit}")
                sub = self.doc["assemblies"][build["definition"]]
                self.assertEqual(assembly["slots"][name]["assembly"], build["definition"])
                self.assertEqual(step["slots"][0], name)
                self.assertEqual(len(step["slots"]), 1+own)
                kinds = Counter(slot["accepts"] for slot in sub["slots"].values())
                kinds.update(assembly["slots"][uid]["accepts"] for uid in step["slots"][1:])
                self.assertEqual(kinds, Counter(stock[uid]["kind"] for uid in planned["slots"]))
                self.assertIn(build["base"], planned["slots"])
                self.assertLessEqual(set(sum((assembly["slots"][uid]["requires"] for uid in step["slots"]), [])), set(assembly["slots"]))
                fitted.update(planned["slots"])
            pages = pages[:2]
            for index, (step, planned) in enumerate(zip(assembly["manual"], pages)):
                seats = step["slots"] if index else [parent["base"]] + step["slots"]
                self.assertEqual(seats, planned["slots"])
                self.assertEqual(sorted(sid for o in step["objectives"] for sid in o["slots"]), sorted(step["slots"]))
                for uid in seats:
                    spec = assembly["slots"][uid]
                    self.assertEqual((spec["accepts"], spec["pose_source"]), (stock[uid]["kind"], uid))
                    self.assertLessEqual(set(spec["requires"]), fitted)
                    self.assertNotIn(uid, fitted)
                    fitted.add(uid)
        self.assertEqual(fitted, stock.keys())

    def test_flares_stand_on_their_pads(self):
        """The wide end is the lowest of the flare, and its pads are under the lip."""
        layout = json.loads((GAME / "assets/workshop-layout.json").read_text())
        solids = {s["id"]: s for s in layout["workshop"]["solids"]}
        for unit, parent in enumerate(self.doc["parents"], 1):
            x, y, z = parent["home"]
            lip = min(solid["position"][1]-solid["height"]/2 for solid in self.doc["parts"]["bp-157"]["collision_shapes"])
            for j in range(6):
                seat = solids[f"chamber_seat_{unit}_{j+1}"]
                at, size = seat["position"], seat["size"]
                self.assertAlmostEqual(y+lip, at[1]+size[1]/2, 4)
                radius = ((at[0]-x)**2+(at[2]-z)**2)**.5
                self.assertLess(.376, radius-size[0])
                self.assertLess(radius+size[0], .478)

    def test_sources(self):
        nodes = {}
        for model, filename in self.doc["models"].items():
            glb, _ = read(GAME / filename.removeprefix("res://"))
            nodes[model] = {n.get("extras", {}).get("instance_id") for n in glb["nodes"]}
        self.assertEqual(len(self.doc["sources"]), 96)
        for uid, source in self.doc["sources"].items():
            self.assertEqual(source, self.reg["sources"][uid])
            self.assertIn(source["node"], nodes[source["model"]])


if __name__ == "__main__":
    unittest.main()
