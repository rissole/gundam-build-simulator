"""Check the pump register, two clamp bands and unstocked engine keepers."""
import csv
import json
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path

GAME = Path(__file__).resolve().parents[1]
DESIGN = GAME.parents[1] / "design/torso/backpack/parts"
sys.path.insert(0, str(GAME / "tools"))
from glb_io import read  # noqa: E402


class BandParts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((GAME / "assets/boosters/band.json").read_text())
        with (DESIGN / "band.csv").open(encoding="utf-8") as rows:
            cls.rows = list(csv.DictReader(rows))

    def test_files_are_current(self):
        for author in ["author_booster_parts", "author_band"]:
            done = subprocess.run([sys.executable, str(GAME / "tools" / (author+".py")), "--check"],
                                  capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_every_piece_and_page(self):
        want, keepers = Counter(), Counter()
        for row in self.rows:
            count = int(row["count"] or 0)
            if count:
                (want if row["where"] == "bench" else keepers)[row["part_no"]] += count
        self.assertEqual((sum(want.values()), sum(keepers.values())), (53, 16))
        stock = {item["instance_id"]:item for item in self.data["items"]}
        self.assertEqual(len(stock), len(self.data["items"]))
        self.assertEqual(Counter(i["part_id"] for i in stock.values()), want+want)
        self.assertEqual({i["kind"] for i in stock.values() if i["part_id"] in ("W-24","H-08025")},
                         {"washer", "h-08025"})
        seen = set()
        for build in self.data["builds"]:
            definition = self.data["assemblies"][build["definition"]]
            for index, page in enumerate(definition["manual"]):
                pieces = ([build["base"]] if not index else []) + page["slots"]
                ordered = [uid for op in page["objectives"] for uid in op.get("slots", [])]
                self.assertEqual(ordered, page["slots"])
                expected = Counter()
                for row in self.rows:
                    if row["page"] == "d"+str(index+1):
                        self.assertEqual(page["title"], row["title"])
                        expected[row["part_no"]] += int(row["count"])
                self.assertEqual(Counter(stock[uid]["part_id"] for uid in pieces), expected)
                for uid in pieces:
                    self.assertNotIn(uid, seen)
                    slot = definition["slots"][uid]
                    self.assertEqual(stock[uid]["kind"], slot["accepts"])
                    self.assertTrue(set(slot["requires"]).issubset(seen & definition["slots"].keys()))
                    seen.add(uid)
            self.assertEqual(set(definition["milestones"]["ready"]), definition["slots"].keys())
        self.assertEqual(seen, stock.keys())

    def test_stock_and_fitted_sources(self):
        nodes = {}
        for key, path in self.data["models"].items():
            doc, _ = read(GAME / path.removeprefix("res://"))
            nodes[key] = {node["name"] for node in doc["nodes"] if "mesh" in node}
        for source in self.data["sources"].values():
            self.assertIn(source["node"], nodes[source["model"]])
        for definition in self.data["assemblies"].values():
            for uid, slot in definition["slots"].items():
                before = self.data["sources"][uid]
                after = self.data["sources"][slot["pose_source"]]
                self.assertEqual(before["family"], after["family"])
                if slot["accepts"] == "p-03025":
                    self.assertNotEqual(before["node"], after["node"])

    def test_pump_register(self):
        data = json.loads((GAME / "assets/boosters/rest/booster-rest.json").read_text())
        with (DESIGN / "pump.csv").open(encoding="utf-8") as rows:
            design = list(csv.DictReader(rows))
        expected = Counter()
        for row in design:
            if row["part_no"]:
                expected[row["page"], row["part_no"]] += int(row["count"])
        seen = set()
        for unit in (1, 2):
            pages = [p for p in data["order"] if p["sub"] == "pump" and p["unit"] == unit]
            self.assertEqual([p["page"] for p in pages], [f"p{i}" for i in range(1, 15)])
            seats = Counter()
            for page in pages:
                for uid in page["slots"]:
                    self.assertNotIn(uid, seen)
                    seen.add(uid)
                    source = data["sources"][uid]
                    self.assertEqual((source["sub"], source["unit"]), ("pump", unit))
                    seats[page["page"], source["family"]] += 1
            self.assertEqual(seats, expected)
        self.assertEqual(len(seen), 216)
        self.assertEqual(seen, {uid for uid, s in data["sources"].items() if s["sub"] == "pump"})
        self.assertFalse(any(s["sub"] == "pump" for s in data["missing"].values()))

    def test_pump_hardware(self):
        data = json.loads((GAME / "assets/boosters/rest/booster-rest.json").read_text())
        pump = [s for s in data["sources"].values() if s["sub"] == "pump"]
        seals = {"OR-072@pipe": "OR-072__pipe", "OR-218@return": "OR-218__return"}
        shared = {"H-06016": "chest_hardware", "H-08025": "engine_hardware"}
        for source in pump:
            number = source["family"]
            if number in shared:
                self.assertEqual(data["shared_kinds"][number], number.lower())
                self.assertEqual((source["model"], source["node"]), (shared[number], number))
                self.assertNotIn(number.lower(), data["parts"])
            if number in ("OR-072", "OR-218", "OR-098", "B-30062", "R-62"):
                self.assertEqual(source["model"], "boosters_pump_hardware")
                self.assertEqual(source["node"], seals.get(source["seat"], number))
                self.assertEqual(source.get("stock_node", source["node"]), number)
                if number == "R-62":
                    self.assertEqual(source["insertion_node"], "R-62__squeezed")
        self.assertEqual(Counter(s["node"] for s in pump if "stock_node" in s),
                         {"OR-072__pipe": 2, "OR-218__return": 2})
