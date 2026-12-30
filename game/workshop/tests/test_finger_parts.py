"""Verify the arm ledger, the 11-page cut, and the stock/model boundary."""
import csv
from collections import Counter
import json
from pathlib import Path
import sys
import unittest

GAME = Path(__file__).resolve().parents[1]
ASSETS = GAME/"assets/arms"
DESIGN = GAME.parents[1]/"design/arms/parts"
sys.path.insert(0,str(GAME/"tools"))
from author_finger import build
from finger_storage import STOCK
from glb_io import read


class FingerParts(unittest.TestCase):
    def test_ring_instructions(self):
        with (DESIGN/"whole.csv").open() as source:
            spin = list(csv.DictReader(source))[82]
        book = json.loads((GAME/"assets/manual-chapters.json").read_text())["standalone"]["arm_ring"]
        with self.subTest("cradle"):
            self.assertEqual((spin["key"], spin["where"]), ("ring.18", "bench"))
        with self.subTest("collar"):
            self.assertEqual(book["pages"][9]["goal"],
                             "Slide on the thrust ring. Crouch and tighten the eight collar screws.")
        with self.subTest("flanks"):
            self.assertNotIn("push with W to the stop", book["pages"][14]["goal"])

    def test_arm(self):
        data = json.loads((ASSETS/"rest/arm-rest.json").read_text())
        with (DESIGN/"whole-stock.csv").open() as f:
            stock = {r["part_no"]:int(r["count"]) for r in csv.DictReader(f)}
        self.assertEqual(len(data["pieces"]),2447)
        self.assertEqual((stock["AR-557"],stock["AR-569"]),(2,2))
        self.assertEqual(len(stock),527)
        leads = {s["unit"]:s["family"] for s in data["pieces"].values() if s["family"] in ("AR-557","AR-569")}
        self.assertEqual(leads,{"finger+140":"AR-557","finger-140":"AR-557","finger+420":"AR-569","finger-420":"AR-569"})
        self.assertEqual(Counter(s["family"] for s in data["pieces"].values()),stock)
        self.assertEqual([sid for p in data["order"] for sid in p["slots"]],list(data["pieces"]))
        with (DESIGN/"whole.csv").open() as f:
            self.assertEqual([(r["key"],int(r["pieces"])) for r in csv.DictReader(f)],
                             [(p["key"],len(p["slots"])) for p in data["order"]])
        for seat in data["pieces"].values():
            self.assertEqual(seat["way"][-1],[0,0,0])
        self.assertIn("assets/arms/rest/*",(GAME/"export_presets.cfg").read_text())

    def test_seats_and_drawers(self):
        doc = json.loads((ASSETS/"finger-parts.json").read_text())
        plan = json.loads((ASSETS/"finger-build.json").read_text())
        self.assertEqual(plan,build(doc))
        finger = plan["assemblies"]["arm_finger"]
        self.assertEqual(len(finger["slots"]),105)
        self.assertEqual(set(finger["slots"]),set(doc["sources"]))
        self.assertEqual(set(STOCK),{p["family"] for p in doc["parts"].values()})
        self.assertEqual(len(STOCK),len(set(STOCK)))
        with (DESIGN/"finger.csv").open() as f:
            rows = list(csv.DictReader(f))
        for page,manual in zip(doc["order"],finger["manual"],strict=True):
            wanted = Counter()
            for r in rows:
                if r["page"]==page["page"] and r["part_no"]:
                    wanted[r["part_no"]] += int(r["count"])
            ids = list(manual["slots"])
            if page["page"]=="plates":ids.append(finger["root_slot"])
            self.assertCountEqual(ids,page["slots"])
            self.assertEqual(Counter(doc["sources"][uid]["family"] for uid in ids),wanted)
        self.assertEqual(len(finger["manual"]),11)
        self.assertEqual([p["page"] for p in doc["order"]][-1],"backs")
        for model,path in doc["models"].items():
            data,_ = read(GAME/path.removeprefix("res://"))
            self.assertCountEqual([n["name"] for n in data["nodes"]],
                                  [s["node"] for s in doc["sources"].values() if s["model"]==model])
        self.assertNotIn("drawings",doc["models"])
        self.assertEqual(len(doc["models"]),8)

    def test_motor_copies(self):
        from math import dist
        ledger = json.loads((ASSETS/"rest/arm-rest.json").read_text())
        motors = json.loads((ASSETS/"shoulder-motor.json").read_text())
        bone = json.loads((ASSETS/"bone.json").read_text())
        manual = json.loads((GAME/"assets/manual-chapters.json").read_text())["standalone"]["arm_bone"]
        self.assertEqual([r["uid"] for r in bone], [u for p in ledger["order"][:16] for u in p["slots"]])
        rows = motors["rows"]
        self.assertEqual(len(rows), 112)
        self.assertEqual(len({r["ids"][0].split("__")[0] for r in rows}), 61)
        self.assertEqual(len(motors["mounts"]), 3)
        for k, mount in enumerate(motors["mounts"]):
            pages = ledger["order"][20+14*k:34+14*k]
            self.assertEqual([p["key"] for p in pages],
                             [p["cues"][0] for p in manual["pages"][21+14*k:35+14*k]])
            self.assertEqual([(r["page"], r["ids"][k]) for r in rows],
                             [(i, u) for i, p in enumerate(pages, 1) for u in p["slots"]])
            for row in rows:
                seat = ledger["pieces"][row["ids"][k]]
                self.assertEqual((row["centre"], row["way"], row["name"]),
                                 (seat["centre"], seat["way"], seat["name"]))
            span = rows[111]["centre"][1] + mount["out"]
            self.assertAlmostEqual(span, .900898, places=6)
            lower = [a + span*d for a, d in zip(mount["at"], mount["axes"][1])]
            self.assertLess(dist(lower, bone[77+k]["centre"]), .000001)
            self.assertEqual([bone[j+k]["uid"].split("__")[0] for j in (77, 80, 83)],
                             ["AR-163", "R-40", "R-40"])

    def test_roll_ring(self):
        ledger = json.loads((ASSETS/"rest/arm-rest.json").read_text())
        order = ledger["order"][62:90]
        manual = json.loads((GAME/"assets/manual-chapters.json").read_text())["standalone"]["arm_ring"]
        self.assertEqual([p["cues"] for p in manual["pages"]], [[p["key"]] for p in order])
        rows = json.loads((ASSETS/"roll-ring.json").read_text())
        plug = rows.pop()
        self.assertEqual(plug["uid"], "centre_plug")
        profile = {(round(1000*(x-.330), 3), round(-y*1000)) for x, y, z in plug["points"]
                   if z == 0 and x > .330}
        self.assertEqual(profile, {(17.95, 1580), (17.95, 1544), (39.5, 1544),
                                   (39.5, 1140), (25, 1140), (25, 1100)})
        self.assertEqual(len(rows), 120)
        self.assertEqual([r["uid"] for r in rows], [u for p in order for u in p["slots"]])
        self.assertEqual(sum(r["page"] <= 21 for r in rows), 106)
        self.assertEqual({i for i, r in enumerate(rows) if r["moving"]},
                         set(range(20, 31)) | set(range(41, 65)))
        for row in rows:
            seat = ledger["pieces"][row["uid"]]
            self.assertTrue(row["faces"], row["uid"])
            for key in ("centre", "way", "name"):
                self.assertEqual(row[key], seat[key])

    def check_pages(self, stage, asset, pages):
        ledger = json.loads((ASSETS/"rest/arm-rest.json").read_text())
        book = json.loads((GAME/"assets/manual-chapters.json").read_text())["standalone"][stage]
        order = ledger["order"][pages]
        self.assertEqual([p["cues"] for p in book["pages"]], [[p["key"]] for p in order])
        rows = json.loads((ASSETS/asset).read_text())
        self.assertEqual([(r["page"], r["uid"]) for r in rows],
                         [(p["key"], u) for p in order for u in p["slots"]])
        for r in rows:
            seat = ledger["pieces"][r["uid"]]
            self.assertTrue(r["faces"], r["uid"])
            self.assertEqual(r["centre"], seat["centre"])
            self.assertEqual(r["way"], seat["way"][0])

    def test_elbow(self):
        self.check_pages("arm_elbow", "upper-elbow.json", slice(90, 98))

    def test_frame(self):
        self.check_pages("arm_frame", "forearm-frame.json", slice(98, 124))

    def test_joint(self):
        ledger = json.loads((ASSETS/"rest/arm-rest.json").read_text())
        pages = ledger["order"][124:137]
        book = json.loads((GAME/"assets/manual-chapters.json").read_text())["standalone"]["arm_joint"]
        machine = {"elbow.6": ["elbow.6", "in", "pump"],
                   "elbow.10": ["catch_top", "screw_top", "press_top", "catch_low", "screw_low", "press_low"],
                   "bear": ["draw", "close_R", "close_L", "release"], "elbow.14": ["bend", "level"],
                   "withdraw": ["out"], "lower": ["straight"]}
        self.assertEqual([p["cues"] for p in book["pages"]],
                         [machine.get(p["key"], [p["key"]]) for p in pages])
        rows = json.loads((ASSETS/"elbow-joint.json").read_text())
        self.assertEqual([(r["page"], r["uid"]) for r in rows],
                         [(p["key"], uid) for p in pages for uid in p["slots"]])
        for r in rows:
            seat = ledger["pieces"][r["uid"]]
            self.assertTrue(r["faces"], r["uid"])
            self.assertEqual(r["centre"], seat["centre"])
            self.assertEqual(r["way"], seat["way"][0])

    def test_elbow_rams(self):
        self.check_pages("arm_rams", "elbow-rams.json", slice(137, 173))

    def test_forearm_shells(self):
        self.check_pages("arm_shells", "forearm-shells.json", slice(199, 210))

    def test_elbow_lines(self):
        ledger = json.loads((ASSETS/"rest/arm-rest.json").read_text())
        book = json.loads((GAME/"assets/manual-chapters.json").read_text())["standalone"]["arm_lines"]
        pages = ledger["order"][173:199]
        self.assertEqual([p["cues"] for p in book["pages"]], [[p["key"]] for p in pages])
        rows = json.loads((ASSETS/"elbow-lines.json").read_text())
        self.assertEqual([(r["page"], r["uid"]) for r in rows],
                         [(p["key"], u) for p in pages for u in p["slots"]])
        for r in rows:
            self.assertEqual(r["centre"], ledger["pieces"][r["uid"]]["centre"])
        self.assertTrue(all(r["faces"] for r in rows[:42]))
        samples = json.loads((ASSETS/"elbow-travel.json").read_text())
        self.assertEqual(len(samples), 101)
        import math
        for sample in samples:
            self.assertEqual(len(sample["paths"]), 7)
            for path, length in zip(sample["paths"], [4.572,4.517,4.559,.664,.574,.664,.574]):
                self.assertAlmostEqual(sum(map(math.dist,path,path[1:])),length,delta=.001)
            for lane, pin in enumerate(sample["pins"]):
                self.assertAlmostEqual(max(p[0] for p in sample["paths"][[1,2,0][lane]])-.084,
                                       pin,delta=.0002)
    def test_wrist_power(self):
        self.check_pages("arm_wrist_power", "wrist-power.json", slice(340, 356))

    def test_arm_tray(self):
        self.check_pages("arm_tray", "valve-tray.json", slice(210, 231))

    def test_arm_cooler(self):
        self.check_pages("arm_cooler", "oil-cooler.json", slice(231, 272))

    def test_arm_wrist(self):
        self.check_pages("arm_wrist", "wrist.json", slice(272, 291))

    def test_arm_ball(self):
        self.check_pages("arm_ball", "wrist-ball.json", slice(291, 299))

    def test_arm_wrist_rams(self):
        self.check_pages("arm_wrist_rams", "wrist-rams.json", slice(299, 340))

    def test_arm_palm(self):
        self.check_pages("arm_palm", "palm.json", slice(356, 368))

    def test_arm_fingers(self):
        ledger = json.loads((ASSETS/"rest/arm-rest.json").read_text())
        order = ledger["order"]
        manual = json.loads((GAME/"assets/manual-chapters.json").read_text())["standalone"]["arm_fingers"]
        self.assertEqual([p["cues"] for p in manual["pages"]], [[p["key"]] for p in order[379:416]])
        for name, first in (("long", 368), ("short", 392)):
            rows = json.loads((ASSETS/f"finger-{name}.json").read_text())
            self.assertEqual(len(rows), 110)
            for side in (first, first+12):
                slots = [u for p in order[side:side+12] for u in p["slots"]]
                self.assertEqual(len(slots), len(rows))
                for r, uid in zip(rows, slots):
                    seat = ledger["pieces"][uid]
                    self.assertEqual(r["centre"], seat["centre"])
                    self.assertEqual(r["uid"].split("__")[0], seat["family"])
                    self.assertEqual(r["way"], seat["way"][0])
                    self.assertTrue(r["faces"])
                    self.assertIn(r["link"], range(4))

    def test_arm_grip(self):
        self.check_pages("arm_grip", "thumb-and-first-grip.json", slice(416, 434))
