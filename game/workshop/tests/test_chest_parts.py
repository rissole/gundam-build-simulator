"""The chest's generated parts data against the design: every piece of the stage is in it or
named as waiting for its model, in an order that can be followed, and the files are current."""
import csv
import json
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path

GAME = Path(__file__).resolve().parents[1]
DESIGN = GAME.parents[1] / "design" / "torso" / "chest" / "parts"
sys.path.insert(0, str(GAME / "tools"))
from glb_io import read  # noqa: E402

UNITS = {"mounts": 4}            # mounts.csv lists one of the four


class ChestParts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((GAME / "assets/chest/chest-parts.json").read_text())

    def test_files_are_current(self):
        done = subprocess.run([sys.executable, str(GAME / "tools/author_chest_parts.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_every_piece_is_there_or_named_as_waiting(self):
        pages = {(o["sub"], o["page"]) for o in self.data["order"]}
        want = Counter()
        for sub in {o["sub"] for o in self.data["order"]}:
            with open(DESIGN / f"{sub}.csv", encoding="utf-8") as rows:
                for row in csv.DictReader(rows):
                    if row["part_no"].startswith("E-"): continue  # lifting eyes: workshop gear, used again, never a piece of the chest
                    if row["part_no"] and (sub, row["page"]) in pages: want[row["part_no"].split("@")[0]] += int(row["count"]) * UNITS.get(sub, 1)
        have = Counter(i["part_id"] for i in self.data["items"])
        self.assertEqual({k: (want[k], have[k]) for k in want.keys() | have.keys() if want[k] != have[k]}, {})
        plain = Counter(s["family"] for s in self.data["sources"].values() if s["model"] == "standins")
        self.assertEqual(plain, {w["number"]: w["count"] for w in self.data["waiting"]}, "a stand-in for each number without a model, and for no other")

    def test_every_item_has_a_kind_a_model_and_one_seat(self):
        data = self.data
        nodes = {name: {n["name"] for n in read(GAME / path.removeprefix("res://"))[0]["nodes"]} for name, path in data["models"].items()}
        seated = [uid for page in data["order"] for uid in page["slots"]]
        self.assertEqual(sorted(seated), sorted(data["sources"]))
        self.assertEqual(sorted(i["instance_id"] for i in data["items"]), sorted(seated))
        for item in data["items"]:
            source = data["sources"][item["source_id"]]
            self.assertIn(source["node"], nodes[source["model"]])
            self.assertTrue(item["kind"] in data["parts"] or data["shared_kinds"].get(item["part_id"]) == item["kind"], item)
        # Only models the stage uses are in the game's files: the rest of the chest isn't loaded for nothing.
        used = {s["model"] for s in data["sources"].values()}
        self.assertEqual(used, set(data["models"]))
        self.assertEqual({p.name for p in (GAME / "assets/chest").glob("*.glb")}, {Path(p).name for p in data["models"].values()})

    def test_the_order_obeys_what_each_page_waits_for(self):
        done = set()
        for page in self.data["order"]:
            for unit in page.get("unit", [0]):
                for wait in page["waits"]: self.assertTrue((page["sub"], wait, unit) in done, (page["sub"], page["page"], unit, wait))
            done |= {(page["sub"], page["page"], unit) for unit in page.get("unit", [0])}

    def test_what_nobody_lifts_is_marked_for_a_machine(self):
        for name, part in self.data["parts"].items():
            self.assertEqual(part["carry_class"] == "equipment", part["carry"] in ("trolley", "hoist", "crane"), name)
            self.assertTrue(part["kg"] > 0, name)
            if part["carry_class"] != "equipment": self.assertLessEqual(part["kg"], 60, name)


if __name__ == "__main__":
    unittest.main()
