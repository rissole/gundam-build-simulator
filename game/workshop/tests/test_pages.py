"""Production page and stage contracts. No Godot boot or supplied progress."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import review_rules as rules


class PageContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = rules.Source()
        cls.content = rules.compose(cls.source)

    def test_pages(self):
        found = rules.check_pages(self.source, self.content)
        self.assertEqual([f.line() for f in found], [])

    def test_stages(self):
        found = rules.check_stages(self.source, self.content)
        self.assertEqual([f.line() for f in found], [])

    def test_standalone_manuals(self):
        standalone = {row["id"] for row in self.content.stages["stages"] if row.get("standalone")}
        books = json.loads(self.source.text("assets/manual-chapters.json"))["standalone"]
        self.assertEqual(set(books), standalone)
        pages = 0
        for stage, book in books.items():
            self.assertTrue(book["pages"], stage)
            for number, page in enumerate(book["pages"], 1):
                with self.subTest(stage=stage, page=number):
                    self.assertTrue(page["title"].strip() and page["goal"].strip())
                    self.assertIsInstance(page["cues"], list)
                    self.assertTrue(page["cues"] and all(page["cues"]))
                pages += 1
        self.assertGreater(pages, 0)
        print(f"STANDALONE {len(books)} manuals, {pages} pages (data only)")

    def test_head_actions_and_slots(self):
        head = self.content.definitions["assemblies"]["head_frame"]
        slots, commands = [], []
        for page in head["manual"]:
            actions = page["objectives"]
            placed = [sid for row in actions for sid in row.get("slots", [])]
            self.assertEqual(placed, page["slots"], page["title"])
            slots.extend(placed)
            commands.extend(row["command"] for row in actions if row["op"] == "operate")
        self.assertCountEqual(slots, list(head["slots"]))
        # The controller offers the first unfinished stroke in declaration order.
        self.assertEqual(commands, list(head["strokes"]))
        for name, stroke in head["strokes"].items():
            if stroke["after"]:
                self.assertIn(stroke["after"], head["slots"], name)
            self.assertTrue(stroke["label"].strip(), name)
            self.assertEqual(len(stroke["axis"]), 3, name)
            self.assertTrue(all(component in (-1, 0, 1) for component in stroke["axis"]), name)

    def test_bell_stock_and_order(self):
        registry = self.source.json("assets/boosters/rest/booster-rest.json")
        bell = self.source.json("assets/boosters/bell.json")
        for unit, parent in enumerate(bell["parents"], 1):
            owner = parent["id"]
            assembly = self.content.definitions["assemblies"][owner]
            root, slots = assembly["root_slot"], assembly["slots"]
            pages = [p for p in registry["order"] if p["sub"] == "bell" and p["unit"] == unit]
            # Stock is always a whole prefix of the design, even when one
            # design page has separate crane and assembly steps in the manual.
            planned = []
            for page in pages:
                planned.extend(page["slots"])
                if len(planned) >= len(slots):
                    break
            self.assertCountEqual(planned, list(slots))
            self.assertEqual(root, parent["base"])
            seen = [root]
            for page in assembly["manual"]:
                fired = []
                for step in page["objectives"]:
                    if step["op"] in ("fit", "seat"):
                        fired.extend(step.get("slots", [step.get("slot")]))
                self.assertCountEqual(fired, page["slots"], page["title"])
                for sid in fired:
                    self.assertLessEqual(set(slots[sid]["requires"]), set(seen), sid)
                    seen.append(sid)
            self.assertCountEqual(seen, planned)
            for sid in planned:
                self.assertEqual(slots[sid]["pose_source"], sid)
                model = registry["sources"][sid]
                self.assertEqual(slots[sid]["accepts"], model["family"].lower())
                for field in ("node", "position", "quaternion"):
                    self.assertEqual(bell["sources"][sid][field], model[field], sid)
        self.assertCountEqual([item["instance_id"] for item in bell["items"]],
                              [sid for build in bell["assemblies"].values() for sid in build["slots"]])

    def test_pickups_have_a_trip_check(self):
        from test_inventory import TRIP_GROUPS
        places = rules.page_places(self.content)
        registered = [stage for group in TRIP_GROUPS for stage in group]
        trips = 0
        for owner, index, page in self.content.pages():
            slots = self.content.definitions["assemblies"][owner]["slots"]
            crane = any(row.get("command") == "ride_call" for row in page.get("objectives", []))
            hoist = any("floor_hoist" in slots.get(sid, {}).get("source_supports", [])
                        for sid in page.get("slots", []))
            if not crane and not hoist:
                continue
            for chapter, _ in places.get((owner, index), []):
                stage = rules.chapter_stage(chapter)
                self.assertEqual(registered.count(stage), 1, (owner, index, stage))
                trips += 1
        self.assertGreater(trips, 0)
