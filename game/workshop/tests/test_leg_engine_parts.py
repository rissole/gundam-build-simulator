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

    def test_one_bench_build_and_two_installations(self):
        done = subprocess.run([sys.executable, str(GAME / "tools/author_engine_fit.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        engine = json.loads((GAME / "assets/leg-engine/engine-build.json").read_text())
        stock = json.loads((GAME / "assets/leg-engine/engine-fit.json").read_text())
        self.assertEqual(Counter(i["part_id"] for i in stock["items"]), Counter({"LG-444": 2, "LG-506-A": 1, "LG-506-B": 1, "W-24": 16, "LG-H24100": 12, "H-24090": 4}))
        prepared = []
        for build in engine["builds"]:
            if build["id"].endswith("_1"):
                self.assertNotIn("prepared", build)
                self.assertIn("home_shelf", build)
                continue
            self.assertNotIn("home_shelf", build)
            definition = engine["assemblies"][build["definition"]]
            self.assertEqual(set(build["prepared"]) | {definition["root_slot"]}, set(definition["slots"]))
            prepared.append(build["base"])
            for sid, uid in build["prepared"].items():
                kind = definition["slots"][sid].get("assembly")
                if kind:
                    self.assertEqual(uid, kind + "_2")
                else:
                    prepared.append(uid)
        self.assertEqual(sorted(prepared), sorted(s for s in self.data["sources"] if "__EB" in s))
        chapters = {c["id"]: c for c in json.loads((GAME / "assets/manual-chapters.json").read_text())["chapters"]}
        self.assertEqual(chapters["leg_engine"]["after"], ["left_leg_build"])
        self.assertNotIn("twins", chapters["leg_engine"])
        self.assertEqual(chapters["left_calf"]["after"], ["leg_engine"])
        added = stock["assembly_patches"]["left_leg"]
        self.assertEqual(sorted(added["add_slots"]), sorted(s for p in added["manual_append"] for s in p["slots"]))
        self.assertEqual(len(added["add_slots"]), 38)
        slots = added["add_slots"]
        self.assertIn("lower_feeds", slots["upper_engine"]["requires"])
        self.assertIn("upper_feeds", slots["lower_engine"]["requires"])
        self.assertEqual(slots["lower_engine"]["requires_state"]["all"][0]["state"], {"upper_igniter": 1})
        for i in range(1, 7):
            self.assertIn(f"upper_engine/bolt_{i}", slots["upper_feeds"]["requires"])
            self.assertIn(f"lower_engine/bolt_{i}", added["set"]["milestones"]["lower_engine_secured"])
        for i in (1, 2):
            self.assertEqual(slots[f"hanger_rail_{i}"]["requires_state"]["all"][0]["state"], {"lower_block": 1, "lower_igniter": 1})
        self.assertEqual([page["step_id"] for page in added["manual_append"]], ["V14", "E01", "E02", "E03", "E04", "E05", "E06", "C05a", "C05b"])
        lo = chapters["left_leg_build"]["steps"][-1][1]
        self.assertEqual(chapters["left_calf"]["steps"][:8], [["left_leg", i] for i in range(lo + 1, lo + 9)])
        models = json.loads((GAME / "assets/robot-look/visual-models.json").read_text())["attachments"]
        self.assertEqual([m["assembly"] for m in models if m["source"] == "calf-engine"], ["right_leg"])
        for body in (m for m in models if m["source"] == "cradle-left"):
            self.assertTrue(all(not k.startswith("LG-441") for k in body["nodes"]))

    def test_both_sloping_bores_their_holes_and_pickup(self):
        """Check the installed models, including the head band, fasteners and both ears.
        In each plane normal to the approach, the section stays the same throughout
        the straight stroke. The engine and all its hardware must fit past each land.
        """
        from math import cos, dist, hypot, pi, radians
        from author_engine_fit import ASSETS, PATH, SEATS, frame, turn
        from author_leg_armour import model
        from finished_engine import _read, rotated
        files, parts = {}, {}
        for key, source in self.data["sources"].items():
            if "__EB" in key:
                continue  # same meshes, turned half round in the second bore
            name = source["model"]
            if name not in files:
                files[name] = read(GAME / self.data["models"][name].removeprefix("res://"))
            data, binary = files[name]
            node = next(n for n in data["nodes"] if n.get("extras", {}).get("instance_id") == source["node"])
            parts[key] = [tuple(a + b for a, b in zip(rotated(source["quaternion"], p), source["position"]))
                          for pr in data["meshes"][node["mesh"]]["primitives"] for p in _read(data, binary, pr["attributes"]["POSITION"])[0]]
        profile = [(hypot(x, z), y) for piece in parts.values() for x, y, z in piece]
        nose = max(r for r, y in profile if y < .04999)
        self.assertAlmostEqual(nose, .318, places=5)
        rim = max(r for r, y in profile)
        self.assertAlmostEqual(rim, .430, places=5)
        stock = json.loads(PATH.read_text())
        self.assertGreater(stock["stand"]["inside"] / 2, nose + .0019)
        self.assertGreater(stock["stand"]["rim"] - .0515 + min(y for _, y in profile), .3)
        # Pad corners stay on the r349 shoulder, inboard of the r356 loose ring.
        self.assertLess(hypot(.346, .065), .356)
        self.assertLess(.346, max(hypot(x, z) for x, y, z in parts["LG-628__EA001"] if abs(y - .0515) < 1e-5))
        cradle = model(ASSETS / "robot-look/cradle-left.glb")["LG-440__001"][0]
        routes = json.loads((ASSETS / "workshop-layout.json").read_text())["crane"]["tasks"]
        for side in SEATS:
            task = routes[side + "_engine"]
            self.assertGreaterEqual(task["approach"]["distance"], .50)
            self.assertAlmostEqual(-task["approach"]["axis"][1], cos(radians(12)))
            basis, center = frame(side)
            into = lambda p: turn(list(zip(*basis)), [a - b for a, b in zip(p, center)])
            # Allow for machined facets (128-sided bore), including vertices
            # introduced at interruptions. The retaining ring stops on the land.
            wall = [(hypot(x, z), y) for triangle in cradle for p in triangle for x, y, z in [into(p)]]
            self.assertGreater(min(r for r, y in wall if -.33 < y < .05) * cos(pi / 128), nose + .0018)
            self.assertGreater(min(r for r, y in wall if .051 < y < 1.25) * cos(pi / 128), rim)
            for n in range(1, 7):
                slot = stock["assembly_patches"]["left_leg"]["add_slots"][f"{side}_engine/washer_{n}"]
                x, y, z = into(stock["sources"][slot["pose_source"]]["position"])
                self.assertAlmostEqual(y, .115, places=4)
                self.assertAlmostEqual(min(hypot(x - a, z - c) for a, b, c in parts["LG-441__EA001"] if b > .11499), .013, places=4)
            root_y = self.data["sources"]["LG-601__EA001"]["position"][1]
            for x, y, z in task["magnetic_points"].values():
                # The two 14 mm steel pads on the flange clamp meet the
                # tongue at w160.5. It retracts before passing the bands.
                contact = y + root_y - .5895
                self.assertAlmostEqual(contact, .1605, places=5)
                for ear in ("LG-453__EA001", "LG-453__EA002"):
                    top = [(round(a * (1 if x > 0 else -1), 5), round(abs(c-z), 5))
                           for a, b, c in parts[ear] if abs(b-contact) < .00001]
                    for end in (.006, .020):
                        self.assertIn((.372, end), top)
                        self.assertLess(min(a for a, c in top if a > .31 and c == end), .335)
                self.assertGreater(abs(x) - .0095, max(r for r, h in profile if h > contact + .00001))
                self.assertGreater(abs(x) - .0095 - .0885, max(r for r, h in profile if contact + .00001 < h < contact + .036))
                self.assertGreater(contact, max(b for a, b, c in parts["LG-441__EA001"]) + .045)
        self.assertGreater(dist(SEATS["upper"][0], SEATS["lower"][0]) * cos(radians(12)), 2 * rim)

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
