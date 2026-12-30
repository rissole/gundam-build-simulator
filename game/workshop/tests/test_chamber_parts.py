"""Both playable screw and wedge ring sets against the registered c1–2 build, and both
flares against c3–13."""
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

    def test_crane_goes_by_its_data(self):
        """Neither the crane nor its frames ask for a machine, a chamber or a part by name."""
        crane, frames = [(GAME / "scripts" / name).read_text() for name in ("service_crane.gd", "chamber_frames.gd")]
        self.assertNotIn("ring_catch", crane)
        for named in ('"booster_', '"BP-'):
            self.assertNotIn(named, frames)

    def test_stock_and_seats(self):
        stock = {i["instance_id"]: i for i in self.doc["items"]}
        self.assertEqual(len(stock), 318)
        self.assertEqual(len(self.doc["items"]), 318)
        self.assertEqual(len(self.doc["parts"]), 46)
        self.assertEqual({i["kind"] for i in stock.values()}-self.doc["parts"].keys(), {"h-06016", "h-08025"})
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
            self.assertEqual(assembly["slots"].keys(), set(assembly["milestones"].get("hung", assembly["milestones"]["ready"])))
            self.assertEqual(len(assembly["milestones"]["ready"]), 123)
            self.assertEqual(len(assembly["milestones"]["valved"]), 106)
            pages = [p for p in self.reg["order"] if p["sub"]=="chamber" and p["unit"]==unit and p["page"] in ("c3","c4","c5","c6","c7","c8","c9","c10","c11","c12","c13","c14","c15")]
            # The swirler of c7 is a build of its own, lowered in on c8's page.
            self.assertEqual([step["title"] for step in assembly["manual"]], [p["title"] for p in pages if p["page"]!="c7"]+["Chamber rings"]+(["Service bed", "Under the chamber"] if unit==1 else []))
            self.assertEqual(assembly["milestones"]["lined"], [parent["base"]]+[uid for step in assembly["manual"][:4] for uid in step["slots"]])
            # What goes in whole: the jacket and the liner with their seals on, then the swirler.
            for step, planned, name in zip(assembly["manual"][2:5], (pages[2:3], pages[3:4], pages[4:6]), ("jacket", "liner", "swirler")):
                build = next(b for b in lined if b["id"] == f"booster_{name}_{unit}")
                sub = self.doc["assemblies"][build["definition"]]
                self.assertEqual(assembly["slots"][name]["assembly"], build["definition"])
                self.assertEqual(step["slots"][0], name)
                kinds = Counter(slot["accepts"] for slot in sub["slots"].values())
                kinds.update(assembly["slots"][uid]["accepts"] for uid in step["slots"][1:])
                wanted = [uid for page in planned for uid in page["slots"]]
                self.assertEqual(kinds, Counter(stock[uid]["kind"] for uid in wanted))
                self.assertIn(build["base"], wanted)
                self.assertLessEqual(set(sum((assembly["slots"][uid]["requires"] for uid in step["slots"]), [])), set(assembly["slots"]))
                fitted.update(wanted)
            for closing, planned in zip(assembly["manual"][5:7], pages[6:8]):
                self.assertEqual(closing["slots"], planned["slots"])
                self.assertFalse(fitted & set(closing["slots"]))
                fitted.update(closing["slots"])
            # Two crossover pipes with their seals on, and a screw for each, from its own side.
            across, wanted = assembly["manual"][7], pages[8]["slots"]
            pipes = [b for b in lined if b["definition"]=="booster_crossover"][2*unit-2:2*unit]
            self.assertEqual([b["base"] for b in pipes], [uid for uid in wanted if stock[uid]["part_id"]=="BP-173"])
            sub = self.doc["assemblies"]["booster_crossover"]["slots"].values()
            kinds = Counter(slot["accepts"] for slot in sub for _ in pipes)
            for i in (1, 2):
                pipe, screw = across["slots"][2*i-2:2*i]
                self.assertEqual((pipe, assembly["slots"][pipe]["assembly"]), (f"crossover_{i}", "booster_crossover"))
                self.assertEqual(assembly["slots"][screw]["requires"], [pipe])
                ways = [self.doc["sources"][uid]["position"] for uid in (screw, pipes[i-1]["base"])]
                self.assertGreater(ways[0][0]*ways[1][0], 0)
                kinds[assembly["slots"][screw]["accepts"]] += 1
            self.assertEqual(kinds, Counter(stock[uid]["kind"] for uid in wanted))
            fitted.update(wanted)
            for closing, planned in zip(assembly["manual"][8:10], pages[9:11]):
                self.assertEqual(closing["slots"], planned["slots"])
                self.assertFalse(fitted & set(closing["slots"]))
                fitted.update(closing["slots"])
            # Two loose nuts for each pipe, and under each nut its own copper ring, on the same bearing.
            spots = {uid: self.doc["sources"][uid]["position"] for uid in assembly["manual"][9]["slots"]}
            self.assertEqual(sorted(Counter(assembly["chamber"]["nuts"].values()).values()), [2, 2])
            for nut, pipe in assembly["chamber"]["nuts"].items():
                self.assertIn(nut, assembly["slots"][pipe]["requires"])
                (seal,) = assembly["slots"][nut]["requires"]
                self.assertLess(sum((a-b)**2 for a, b in zip(spots[nut], spots[seal]))**.5, .012)
                self.assertGreater(spots[nut][0]*spots[pipe][0], 0)
            # The main valve goes on whole, its disc screwed to the spindle inside.
            top, wanted = assembly["manual"][10], pages[11]["slots"]
            valve = next(b for b in lined if b["id"] == f"booster_valve_{unit}")
            sub = self.doc["assemblies"]["booster_valve"]
            self.assertEqual((top["slots"][1], assembly["slots"]["valve"]["assembly"]), ("valve", "booster_valve"))
            self.assertEqual(stock[valve["base"]]["part_id"], "BP-185")
            kinds = Counter(slot["accepts"] for slot in sub["slots"].values())
            kinds.update(assembly["slots"][uid]["accepts"] for uid in top["slots"] if uid != "valve")
            self.assertEqual(kinds, Counter(stock[uid]["kind"] for uid in wanted))
            self.assertEqual(sub["valve"]["turns"], sub["manual"][0]["slots"])
            self.assertFalse(fitted & set(wanted))
            fitted.update(wanted)
            # Turned over whole, then its finished rings by crane and sixteen screws up into them.
            over, rings_on = assembly["manual"][11:13]
            self.assertEqual(over["slots"], [])
            self.assertEqual(rings_on["slots"], ["ring"]+pages[12]["slots"])
            self.assertEqual(assembly["slots"]["ring"]["assembly"], f"booster_ring_{unit}")
            self.assertEqual(len(pages[12]["slots"]), 16)
            self.assertTrue(all(assembly["slots"][uid]["requires"] == ["ring"] for uid in pages[12]["slots"]))
            self.assertFalse(fitted & set(pages[12]["slots"]))
            fitted.update(pages[12]["slots"])
            for trip in (f"chamber_over_{unit}", f"rings_over_{unit}"):
                self.assertIn(trip, json.loads((GAME/"assets/workshop-layout.json").read_text())["crane"]["order"])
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
        self.assertEqual(len(self.doc["sources"]), 318)
        for uid, source in self.doc["sources"].items():
            self.assertEqual(source, self.reg["sources"][uid])
            self.assertIn(source["node"], nodes[source["model"]])


if __name__ == "__main__":
    unittest.main()
