"""Head A, including the missing drawings, the ready stand and the parked nut."""
import csv
import json
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path

GAME = Path(__file__).resolve().parents[1]
DESIGN = GAME.parents[1] / "design/head/parts"
REST = GAME / "assets/head/rest"
sys.path.insert(0, str(GAME / "tools"))
from glb_io import read


def load(path):
    def unique(pairs):
        if len(dict(pairs)) != len(pairs):
            raise ValueError(f"Duplicate key in {path}")
        return dict(pairs)
    return json.loads(path.read_text(), object_pairs_hook=unique)


from part_numbers import PART_NUMBERS

class HeadParts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rest = load(REST / "head-rest.json")
        cls.eye = load(REST.parent / "head-parts.json")
        cls.doc = dict(cls.rest, stand=cls.eye["stand"], motions=cls.eye["motions"])
        cls.doc["order"] = cls.eye["order"]+cls.rest["order"]
        for field in ("parts", "sources", "ways", "shared_kinds"):
            cls.doc[field] = cls.rest[field] | cls.eye[field]
        cls.records = cls.doc["sources"] | cls.doc["missing"]

    def test_current_and_incomplete_until_last_model(self):
        # This also compares every exported mesh in its actual pose with the
        # live drawing. A screw's installed box can be diagonal (L-08070).
        done = subprocess.run([sys.executable, str(GAME/"tools/author_head_parts.py"),
                               "--check", "--complete"], capture_output=True, text=True)
        self.assertEqual(done.returncode, int(bool(self.doc["missing"])), done.stdout+done.stderr)
        if self.doc["missing"]:
            self.assertIn("INCOMPLETE ", done.stdout, done.stderr)
            self.assertEqual(set(done.stdout.split("INCOMPLETE ")[1].split()),
                             {r["family"] for r in self.doc["missing"].values()})

    def test_all_slots_once_in_drawing_order(self):
        d = self.doc
        self.assertFalse(d["sources"].keys() & d["missing"].keys())
        self.assertEqual(len(d["order"]), 113)
        self.assertEqual(len(self.records), 1322)
        done, slots = set(), []
        for section in ("order", "stand", "parked"):
            for page in d[section]:
                sub = page["sub"]
                for wait in page["waits"]:
                    self.assertIn((sub, wait), done)
                self.assertNotIn((sub, page["page"]), done)
                done.add((sub, page["page"]))
                slots.extend(page["slots"])
                for uid in page["slots"]:
                    self.assertEqual(self.records[uid]["sub"], sub)
        self.assertCountEqual(slots, list(self.records))
        self.assertTrue(d["ways"].keys() <= self.records.keys())
        with open(DESIGN/"build.csv") as stream:
            for i, (row, page) in enumerate(zip(csv.DictReader(stream), d["order"], strict=True), 1):
                self.assertEqual([str(i), page["sub"], page["page"], page["title"], str(len(page["slots"]))],
                                 [row[k] for k in ("step", "file", "page", "title", "pieces")])
                self.assertEqual([self.records[u]["family"] for u in page["slots"]],
                                 [n for token in row["parts"].split() for n, count in [token.split("x")] for _ in range(int(count))])
        stand = Counter(self.records[u]["family"] for p in d["stand"] for u in p["slots"])
        with open(DESIGN/"stand.csv") as stream:
            self.assertEqual(stand, {r["part_no"]: int(r["count"]) for r in csv.DictReader(stream) if r["part_no"]})
        self.assertEqual([self.records[u]["family"] for p in d["parked"] for u in p["slots"]], ["HD-413"])

    def test_kinds_and_titles(self):
        d = self.doc
        shared = {"washer", "h-12050"}
        for path in ("chest/chest-parts", "chest/rest/chest-rest", "leg-engine/engine-parts",
                     "boosters/band", "boosters/pump", "boosters/chamber", "boosters/rest/booster-rest"):
            shared.update(json.loads((GAME/f"assets/{path}.json").read_text())["parts"])
        shared -= {"n-16", "n-20", "l-06020", "l-06016", "l-06012",
                   "r-16", "h-10100", "c-12030", "w-08", "l-08020", "h-06012", "l-08040"}  # Now live in the eye drawers.
        self.assertFalse(shared.intersection(d["parts"]))
        families = {r["family"] for r in self.records.values()}
        self.assertEqual(len(families), 416)
        for number in families:
            key = d["shared_kinds"].get(number, number.lower())
            if key in shared:
                self.assertNotIn(number, ("OR-150", "H-10020"))
                continue
            part = d["parts"][key]
            shown = PART_NUMBERS.get(number, number)
            self.assertEqual(part["family"], shown)
            self.assertEqual(part["title"], shown+" · "+part["short_title"])
            self.assertIn(len(part["short_title"].split()), (1, 2, 3))
            self.assertNotIn("@", part["title"])
            self.assertGreater(part["kg"], 0)
            self.assertGreater(min(part["collision_shapes"][0]["size"]), 0)
            self.assertEqual(part["carry_class"] == "equipment", part["carry"] in ("hoist", "crane"))
        for record in self.records.values():
            self.assertGreater(record["kg"], 0)
            self.assertIn(record["carry"], ("pocket", "hand", "two-hand", "hoist", "crane"))
        for number in ("HD-101", "HD-302", "HD-312", "HD-313", "HD-665"):
            self.assertTrue({number+"-R", number+"-L"} <= families)

    def test_model_files(self):
        # Every designed build page is live. The temporary pin and stud
        # trials borrow their final pieces without adding inventory.
        self.assertFalse(self.rest["order"])
        build = [uid for page in self.eye["order"] for uid in page["slots"]]
        stand = [uid for page in self.eye["stand"] for uid in page["slots"]]
        parked = [uid for page in self.rest["parked"] for uid in page["slots"]]
        self.assertCountEqual(self.eye["sources"], build + stand)
        self.assertCountEqual(self.rest["sources"], parked)
        self.assertCountEqual([item["instance_id"] for item in self.eye["items"]], build)
        self.assertFalse(self.eye["missing"])
        kinds = {item["kind"] for item in self.eye["items"]}
        self.assertEqual(self.eye["parts"].keys(), kinds - set(self.eye["shared_kinds"].values()))
        for item in self.eye["items"]:
            self.assertEqual(item["source_id"], item["instance_id"])
            number = self.eye["sources"][item["source_id"]]["family"]
            self.assertEqual(item["kind"], self.eye["shared_kinds"].get(number, number.lower()))
            self.assertEqual(item["part_id"], PART_NUMBERS.get(number, number))
        self.check_models(self.eye, REST.parent)
        self.check_models(self.rest, REST)
        d = self.rest
        self.assertNotIn("items", d)
        self.assertIn("assets/head/rest/*", (GAME/"export_presets.cfg").read_text())

    def test_final_stand_pages_follow_the_drawing(self):
        frame = load(REST.parent / "eye-build.json")["assemblies"]["head_frame"]
        for reference, page in zip(self.eye["order"][98:], frame["manual"][65:], strict=True):
            self.assertEqual(page["title"], reference["title"])
            self.assertCountEqual(page["slots"], reference["slots"], page["title"])
        self.assertCountEqual(frame["milestones"]["ready"], frame["slots"])

    def check_models(self, d, folder):
        self.assertEqual({GAME/path[6:] for path in d["models"].values()}, set(folder.glob("*.glb")))
        for model, path in d["models"].items():
            glb = GAME/path[6:]
            self.assertTrue(Path(str(glb)+".import").exists())
            nodes = {n["extras"]["instance_id"]: n for n in read(glb)[0]["nodes"]}
            used = {s["node"] for s in d["sources"].values() if s["model"] == model}
            self.assertEqual(set(nodes), used)
            for r in d["sources"].values():
                if r["model"] == model:
                    number = nodes[r["node"]]["extras"]["part_id"]
                    self.assertEqual({"HD-693-M":"HD-693", "HD-693-C":"HD-693"}.get(number,number), r["family"])
        self.assertEqual(set(d["models"]), {r["model"] for r in d["sources"].values()})
        for r in d["missing"].values():
            self.assertNotIn("model", r)
            self.assertTrue(all(a < b for a, b in zip(r["low"], r["high"])))

    def test_motions_and_camera_copies(self):
        d = self.doc
        motions = d["motions"]
        self.assertEqual(d["robot_y"], 15.40)
        # Both halves use the same screw families. Follow the installation
        # page, so each screw swings with just the half it fastens.
        for key, pages in (("faceplate", {"door", "strap", "hangf"}), ("mask", {"mask", "cheeks", "hangm"})):
            fitted = [uid for page in d["order"] if page["sub"] == "face" and page["page"] in pages
                      for uid in page["slots"]]
            self.assertCountEqual(motions[key]["sources"], fitted)
            self.assertEqual(motions[key]["pivot"], [.77, 0, -.47])
            self.assertEqual(motions[key]["limits"], [-95, 0])
        self.assertEqual(motions["finder"]["pivot"], [0, .83, -.60])
        self.assertEqual(motions["roof"]["unit"], "m")
        moved = [uid for m in motions.values() for uid in m["sources"]]
        self.assertEqual(len(moved), len(set(moved)))
        self.assertTrue(set(moved) <= self.records.keys())
        for i, pages in enumerate((16, 6), 1):
            eye = [p for p in d["order"] if p.get("unit") == [i]]
            self.assertEqual(len(eye), pages)
            slots = [uid for p in eye for uid in p["slots"]]
            self.assertEqual(len(slots), 139)
            joint = motions[f"camera_{i}"]
            self.assertEqual(joint["limits"], [-30, 30])
            self.assertTrue(set(joint["sources"]) < set(slots))
            if i == 1:
                first = Counter(self.records[u]["family"] for u in slots)
            else:
                self.assertEqual(first, Counter(self.records[u]["family"] for u in slots))
                for uid in slots:
                    if uid in d["sources"]:
                        other = d["sources"][uid.replace("_camera_2_", "_camera_1_")]
                        self.assertEqual(other["node"], d["sources"][uid]["node"])
                        self.assertAlmostEqual(other["position"][0]-d["sources"][uid]["position"][0], .6)
