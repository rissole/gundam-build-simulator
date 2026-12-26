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

# The game's own pages for what the design puts together loose at the head of its next page.
SEATED_ON_THE_NEXT = {("leg_engine_plug", 0), ("leg_engine_chamber", 0)}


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

    def test_the_knob_cannot_drive_an_unretained_rod(self):
        engine = json.loads((GAME / "assets/leg-engine/engine-build.json").read_text())["assemblies"]["leg_engine"]
        crank = engine["crank"]
        for missing in ("LG-611__EA001", "R-12__EA001", "R-12__EA002", "LG-614__EA001", "H-08025__EA001", "H-08025__EA002"):
            with self.subTest(missing=missing):
                self.assertIn(missing, crank["linkage"])
                # All other pieces and complete sub-assemblies are available, in assembly order.
                fitted = {engine["root_slot"]}
                for page in engine["manual"]:
                    for sid in page["slots"]:
                        if sid != missing and set(engine["slots"][sid]["requires"]) <= fitted:
                            fitted.add(sid)
                self.assertTrue(fitted.isdisjoint([crank["knob"][-1], crank["nut"], crank["cover"]]))

    def test_the_pages_of_the_build(self):
        """engine-build.json is current, its chapter goes through the design's pages in order, and each piece only waits for ones before it."""
        done = subprocess.run([sys.executable, str(GAME / "tools/author_engine_build.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        made = json.loads((GAME / "assets/leg-engine/engine-build.json").read_text()); defs = made["assemblies"]
        chapter = next(c for c in json.loads((GAME / "assets/manual-chapters.json").read_text())["chapters"] if c["id"] == "leg_engine")
        self.assertEqual(sorted(map(tuple, chapter["steps"])), sorted((d + "_1", n) for d in defs for n in range(len(defs[d]["manual"]))))
        design = iter(self.data["order"]); on = {}; since = []
        for build, number in chapter["steps"]:
            made_of = defs[build[:-2]]; page = made_of["manual"][number]
            if build not in on:
                on[build] = [made_of["root_slot"]]; since.append(made_of["root_slot"])
            self.assertEqual([sid for o in page["objectives"] for sid in o.get("slots", [o["slot"]] if "slot" in o else [])], page["slots"])
            for sid in page["slots"]:
                slot = made_of["slots"][sid]
                self.assertTrue(slot["requires"] and set(slot["requires"]) <= set(on[build]), sid); on[build].append(sid)
                if "assembly" in slot:  # set in once every piece of its own is on
                    self.assertEqual(sorted(on[slot["assembly"] + "_1"]), sorted(defs[slot["assembly"]]["slots"]), sid)
                else:
                    since.append(sid)
            if (build[:-2], number) in SEATED_ON_THE_NEXT:
                continue
            planned = next(design)
            self.assertEqual((page["title"], sorted(since)), (planned["title"], sorted(planned["slots"]))); since = []
        self.assertIsNone(next(design, None))
        pieces = [sid for d in defs.values() for sid, slot in d["slots"].items() if "assembly" not in slot]
        self.assertEqual(sorted(i["instance_id"] for i in made["items"]), sorted(pieces + [u.replace("__EA", "__EB") for u in pieces]))


if __name__ == "__main__":
    unittest.main()
