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
    def test_arm(self):
        data = json.loads((ASSETS/"rest/arm-rest.json").read_text())
        with (DESIGN/"whole-stock.csv").open() as f:
            stock = {r["part_no"]:int(r["count"]) for r in csv.DictReader(f)}
        self.assertEqual(len(data["pieces"]),2431)
        self.assertEqual(stock["AR-557"],4)
        stock.update({"AR-557":2,"AR-569":2})
        self.assertEqual(len(stock),521)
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
