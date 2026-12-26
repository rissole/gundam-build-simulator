"""The calf engine's generated parts data against the design: every piece of both engines is in it,
with a model and a kind, on the design's pages, and the files are current. The author script itself
refuses a model more than 5 mm off the design."""
import csv
import json
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path

GAME = Path(__file__).resolve().parents[1]
DESIGN = GAME.parents[1] / "design" / "legs" / "engine"
sys.path.insert(0, str(GAME / "tools"))
from glb_io import read  # noqa: E402


class LegEngineParts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((GAME / "assets/leg-engine/engine-parts.json").read_text())
        with open(DESIGN / "engine.csv", encoding="utf-8") as rows: cls.rows = [r for r in csv.DictReader(rows)]

    def test_files_are_current(self):
        done = subprocess.run([sys.executable, str(GAME / "tools/author_leg_engine.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_the_count_of_every_number(self):
        want, by_page = Counter(), Counter()
        for row in self.rows:
            if row["part_no"]: want[row["part_no"].split("@")[0]] += int(row["count"]); by_page[row["page"]] += int(row["count"])
        self.assertEqual((len(want), sum(want.values())), (75, 203))
        for engine in "AB":
            self.assertEqual(Counter(i["part_id"] for i in self.data["items"] if f"__E{engine}" in i["instance_id"]), want)
        self.assertEqual(len(self.data["items"]), 2 * 203)
        self.assertEqual({o["page"]: len(o["slots"]) for o in self.data["order"] if o["slots"]}, dict(by_page))
        self.assertEqual([o["page"] for o in self.data["order"]], list(dict.fromkeys(r["page"] for r in self.rows)))

    def test_every_item_has_a_kind_a_model_and_one_seat(self):
        data = self.data; models = {}
        for name, path in data["models"].items():
            glb = read(GAME / path.removeprefix("res://"))[0]
            models[name] = {n["extras"]["instance_id"]: n["extras"]["part_id"] for n in glb["nodes"]}
        seated = [uid for page in data["order"] for uid in page["slots"]]
        self.assertEqual(sorted(seated + [u.replace("__EA", "__EB") for u in seated]), sorted(data["sources"]))
        self.assertEqual(sorted(i["instance_id"] for i in data["items"]), sorted(data["sources"]))
        for item in data["items"]:
            source = data["sources"][item["source_id"]]
            self.assertEqual(models[source["model"]][source["node"]], item["part_id"])
            self.assertTrue((item["kind"] in data["parts"]) != (data["shared_kinds"].get(item["part_id"]) == item["kind"]), item)
        for kind in data["parts"].values(): self.assertTrue(kind["kg"] > 0 and kind["short_title"], kind)
        self.assertEqual({Path(p).name for n, p in data["models"].items() if n != "chest_hardware"}, {p.name for p in (GAME / "assets/leg-engine").glob("*.glb")})

    def test_the_kinds_it_shares_are_the_games(self):
        chest = json.loads((GAME / "assets/chest/chest-parts.json").read_text())["parts"]
        pitch = json.loads((GAME / "assets/pitch-actuator-definitions.json").read_text())["parts"]
        self.assertEqual(set(self.data["shared_kinds"].values()) - set(chest) - set(pitch), set())
        self.assertEqual(set(self.data["parts"]) & (set(chest) | set(pitch)), set())

    def test_the_order_obeys_what_each_page_waits_for(self):
        done = set()
        for page in self.data["order"]:
            self.assertLessEqual(set(page["waits"]), done, page["page"]); done.add(page["page"])

    def test_the_pages_of_the_build(self):
        """engine-build.json is current, its pages are the design's first ones in order, and each piece only waits for ones before it."""
        done = subprocess.run([sys.executable, str(GAME / "tools/author_engine_build.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        made = json.loads((GAME / "assets/leg-engine/engine-build.json").read_text()); engine = made["assemblies"]["leg_engine"]; on = [engine["root_slot"]]
        for page, planned in zip(engine["manual"], self.data["order"]):
            self.assertEqual((page["title"], sorted(on[:1] * (page is engine["manual"][0]) + page["slots"])), (planned["title"], sorted(planned["slots"])))
            self.assertEqual([sid for o in page["objectives"] for sid in o.get("slots", [])], page["slots"])
            for sid in page["slots"]:
                self.assertTrue(engine["slots"][sid]["requires"] and set(engine["slots"][sid]["requires"]) <= set(on), sid); on.append(sid)
        self.assertEqual(sorted(on), sorted(engine["slots"]))
        self.assertEqual(sorted(i["instance_id"] for i in made["items"]), sorted(on + [u.replace("__EA", "__EB") for u in on]))


if __name__ == "__main__":
    unittest.main()
