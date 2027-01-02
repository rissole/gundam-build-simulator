"""Production page and stage contracts. No Godot boot or supplied progress."""
import json
import math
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

    def test_head_begins_on_stand_after_pauldrons(self):
        stages = [stage["id"] for stage in self.content.stages["stages"]]
        chapters = {chapter["id"]: chapter for chapter in self.content.chapters}
        self.assertEqual(stages[stages.index("pauldrons") + 1], "head_frame")
        self.assertEqual(chapters["head_frame"]["after"], ["pauldrons"])
        self.assertFalse({"head", "head_sensors", "face"} & (set(stages) | set(chapters)))

        # A removed page must not leave a pickup, a carrier or an invisible store.
        old = {"head_baseplate", "head_left", "head_right", "head_top", "head_crown",
               "head_sensors", "head_faceplate", "head_mask"}
        layout = self.source.json("assets/workshop-layout.json")
        crane, workshop = layout["crane"], layout["workshop"]
        self.assertFalse(old.intersection(self.content.instances))
        self.assertFalse(old.intersection(self.content.definitions["assemblies"]["chest_base"]["slots"]))
        self.assertFalse(old.intersection(workshop["bulky_fixture"]["templates"]))
        self.assertFalse({f"{uid}_receiver" for uid in old}.intersection(self.content.receivers))
        routes = old | {f"{uid}_to_fixture" for uid in old}
        self.assertFalse(routes.intersection(crane["tasks"]))
        self.assertFalse(routes.intersection(crane["ride"]["routes"]))
        stores = tuple(f"{uid}_store" for uid in old)
        self.assertFalse([s["id"] for s in workshop["solids"] if s["id"].startswith(stores)])
        stock = self.source.json("assets/robot-content.json")["parts"]
        removed = {"hd-mask", "hd-faceplate", "hd-sensors", "hd-loom", "hd-sensor-loom", "hd-w24",
                   "hd-m24-160", "hd-m12-100", "hd-m12-160", "hd-m8", "hd-m10-80", "hd-m10-160"}
        self.assertFalse(removed.intersection(item["kind"] for item in stock))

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

    def test_bell_wall_seams_and_screws(self):
        bell = self.content.definitions["assemblies"]["booster_bell_1"]
        slots = bell["slots"]
        panels = [sid for sid, slot in slots.items() if slot["accepts"] == "bp-259"]
        seams = [sid for sid, slot in slots.items() if slot["accepts"] == "bp-260"]
        screws = [slots[panel]["driver"] for panel in panels]
        self.assertTrue(panels)
        self.assertEqual(len(seams), len(panels))
        self.assertEqual(len(screws), len(set(screws)))
        for i, (panel, screw, seam) in enumerate(zip(panels, screws, seams)):
            self.assertEqual(slots[screw]["requires"], [panel])
            self.assertEqual(slots[screw]["accepts"], "h-08016")
            # Each strip bridges two secured feet, including the closing seam.
            self.assertCountEqual(slots[seam]["requires"], [screws[i-1], screw])
            for sid in (panel, seam):
                self.assertTrue(any(shape["type"] == "convex" for shape in slots[sid]["collision_shapes"]))
        for page in bell["manual"]:
            if set(panels).intersection(page["slots"]):
                self.assertEqual(page["fasten_first"], dict(zip(panels, screws)))
            elif not any(slots[sid]["accepts"] in {"bp-262", "bp-271", "bp-272", "bp-275"} for sid in page["slots"]):
                self.assertNotIn("fasten_first", page)
        pairs = [step["slots"] for page in bell["manual"] for step in page["objectives"]
                 if step.get("op") == "fit" and set(step["slots"]).intersection(panels)]
        self.assertEqual(pairs, [[panel, screw] for panel, screw in zip(panels, screws)])

    def test_bell_banks(self):
        bell = self.source.json("assets/boosters/bell.json")
        assembly = bell["assemblies"]["booster_bell_1"]
        slots = assembly["slots"]
        seams = [sid for sid, slot in slots.items() if slot["accepts"] == "bp-260"]
        banks = [sid for sid, slot in slots.items() if slot["accepts"] == "bp-262"]
        screws = [sid for sid in assembly["milestones"]["tubed"] if slots[sid]["accepts"] == "h-08025"]
        self.assertEqual(len(banks), len(seams))
        self.assertEqual(len(banks), len(screws))
        for bank, screw in zip(banks, screws):
            self.assertCountEqual(slots[bank]["requires"], seams)
            self.assertEqual(slots[screw]["requires"], [bank])
            self.assertEqual(bell["sources"][screw]["model"], "engine_hardware")
            self.assertTrue(all(s["type"] == "convex" for s in slots[bank]["collision_shapes"]))
        pages = [page for page in assembly["manual"] if set(page["slots"]).intersection(banks)]
        self.assertEqual(len(pages), 2)
        for page in pages:
            self.assertEqual(page["fasten_first"], dict(zip(banks, screws)))
            self.assertEqual(len(page["objectives"]), len(banks) // 2)
            for step in page["objectives"]:
                bank, screw = step["slots"]
                self.assertEqual(page["fasten_first"][bank], screw)
        self.assertCountEqual(assembly["milestones"]["tubed"], assembly["milestones"]["walled"] + banks + screws)

    def test_bell_hoops(self):
        bell = self.source.json("assets/boosters/bell.json")
        assembly = bell["assemblies"]["booster_bell_1"]
        slots = assembly["slots"]
        before = [sid for sid in assembly["milestones"]["tubed"] if slots[sid]["accepts"] == "h-08025"]
        added = set(assembly["milestones"]["hooped"]) - set(assembly["milestones"]["tubed"])
        pages = [page for page in assembly["manual"] if added.intersection(page["slots"])]
        self.assertEqual(len(pages), 3)
        for page in pages:
            grips, first, opposite = [step["slots"] for step in page["objectives"]]
            self.assertEqual(len(grips), 2)
            self.assertEqual(slots[grips[0]]["accepts"], slots[grips[1]]["accepts"])
            for half in grips:
                self.assertCountEqual(slots[half]["requires"], before)
                self.assertTrue(any(s["type"] == "convex" for s in slots[half]["collision_shapes"]))
            before = []
            for end in (first, opposite):
                washer, bolt, nut = end
                self.assertEqual([slots[sid]["accepts"] for sid in end], ["w-10", "h-10050", "n-10"])
                self.assertTrue(all(bell["sources"][sid]["model"] == "hardware" for sid in end))
                self.assertCountEqual(slots[washer]["requires"], grips)
                self.assertEqual(slots[bolt]["requires"], [washer])
                self.assertEqual(slots[nut]["requires"], [bolt])
                before.append(nut)

    def test_bell_mouth(self):
        bell = self.source.json("assets/boosters/bell.json")
        assembly = bell["assemblies"]["booster_bell_1"]
        slots, stages = assembly["slots"], assembly["milestones"]
        seal, ring, *wedges = [sid for sid in stages["wedged"] if sid not in stages["hooped"]]
        self.assertCountEqual(slots[seal]["requires"], [sid for sid in stages["hooped"] if slots[sid]["accepts"] == "n-10"])
        self.assertEqual(stages["gasket"], stages["hooped"] + [seal])
        self.assertEqual(slots[ring]["requires"], [seal])
        self.assertEqual(slots[ring]["source_supports"], ["crane_rigging"])
        self.assertEqual(bell["crane_parts"][ring]["slot"], ring)
        for sid in (seal, ring):
            self.assertTrue(all(s["type"] == "ring" and s["bore"] > .75 for s in slots[sid]["collision_shapes"]))
        drive = assembly["engine"]["moves"]["wedges"]
        self.assertEqual(drive["how"], "tap")
        self.assertEqual(drive["pieces"], wedges)
        self.assertAlmostEqual(drive["far"], .12)
        tongues = [sid for sid in slots if slots[sid]["accepts"] == "bp-259"]
        self.assertEqual(len(wedges), len(tongues))
        for sid in wedges:
            self.assertEqual(slots[sid]["requires"], [ring])
            x, _, z = bell["sources"][sid]["position"]
            a, b, c = drive["outs"][sid]
            self.assertAlmostEqual(a*x+c*z, -.7767, delta=.0002)
            self.assertAlmostEqual(a*z-c*x, 0., delta=.0001)
            self.assertEqual(b, 0.)

    def test_bell_fill(self):
        bell = self.source.json("assets/boosters/bell.json")
        assembly = bell["assemblies"]["booster_bell_1"]
        slots, stages = assembly["slots"], assembly["milestones"]
        plugs = [sid for sid in stages["closed"] if slots[sid]["accepts"] == "bp-269"]
        valve, = [sid for sid in stages["closed"] if slots[sid]["accepts"] == "bp-270"]
        self.assertCountEqual(slots[valve]["requires"], assembly["engine"]["moves"]["wedges"]["pieces"])
        page, = [page for page in assembly["manual"] if valve in page["slots"]]
        fit, proof, close = page["objectives"]
        self.assertEqual(fit["slots"], [valve])
        self.assertEqual(proof["command"], "fill")
        self.assertEqual(proof["completed_by"], {"machine": "bell_table", "state": {"filled": True}})
        self.assertCountEqual(close["slots"], plugs)
        for sid in plugs:
            self.assertEqual(slots[sid]["requires"], [valve])
            self.assertEqual(slots[sid]["requires_state"], proof["completed_by"])
        self.assertCountEqual(stages["closed"], stages["wedged"] + plugs + [valve])

    def test_bell_shield(self):
        bell = self.source.json("assets/boosters/bell.json")
        build = bell["assemblies"]["booster_bell_1"]
        slots, stages = build["slots"], build["milestones"]
        petals = {spec["stud"]: sid for sid, spec in slots.items() if "stud" in spec}
        studs = [sid for sid in slots if slots[sid]["accepts"] == "bp-273"]
        plugs = [sid for sid in stages["closed"] if slots[sid]["accepts"] == "bp-269"]
        self.assertCountEqual(petals, studs)
        self.assertCountEqual(stages["shielded"], [*stages["closed"], *petals.values(), *studs])
        for index, sid in enumerate(studs):
            petal = petals[sid]
            self.assertEqual(slots[sid]["requires"], [petal])
            spec = slots[petal]
            self.assertEqual(spec["accepts"], "bp-272" if index%2 else "bp-271")
            before = [studs[index-1], studs[(index+1)%len(studs)]] if index%2 else plugs
            self.assertCountEqual(spec["requires"], before)
            x, y, z = bell["sources"][sid]["position"]
            a, b, c = spec["outward"]
            self.assertAlmostEqual(a*z-c*x, 0, delta=.0012)
            self.assertAlmostEqual(a*x+c*z, .624, delta=.001)
            self.assertAlmostEqual(y, -.700)
            dx, dy, dz = spec["approach"]["start"]
            self.assertAlmostEqual(dy, -.4)
            self.assertAlmostEqual(a*dx+c*dz, 0 if index%2 else -.012, delta=.00001)
        for n, name in enumerate(("outer", "inner")):
            self.assertEqual(stages[name+"_locked"], studs[n::2])
            page, = [page for page in build["manual"] if studs[n] in page["slots"]]
            self.assertEqual(page["fasten_first"], {v: k for k, v in petals.items()})
            detail = page["diagram_views"][1]
            self.assertEqual(detail["title"], "BP-273")
            self.assertTrue(set(detail["sources"]) <= bell["sources"].keys())
            *pairs, lock = page["objectives"]
            self.assertEqual([p["slots"] for p in pairs], [[petals[sid], sid] for sid in studs[n::2]])
            self.assertEqual(lock["command"], "lock_"+name)
            self.assertEqual(lock["prioritize_when"], {"machine": "bell_table", "state": {"stud": True}})

    def test_bell_lip(self):
        bell = self.source.json("assets/boosters/bell.json")
        build = bell["assemblies"]["booster_bell_1"]
        slots, stages = build["slots"], build["milestones"]
        studs = [sid for sid, spec in slots.items() if spec["accepts"] == "bp-273"]
        ribs = [sid for sid, spec in slots.items() if spec["accepts"] == "bp-274"]
        lips = [sid for sid, spec in slots.items() if spec["accepts"] == "bp-275"]
        self.assertEqual(len(ribs), len(studs))
        self.assertEqual(len(ribs), 2*len(lips))
        for sid in ribs:
            self.assertCountEqual(slots[sid]["requires"], studs)
            for key, expected in (("start", (.12, -.025)), ("above", (.001, -.025)), ("hook", (.001, -.004))):
                x, y, z = slots[sid]["approach"][key]
                self.assertAlmostEqual(math.hypot(x, z), expected[0], delta=.000001)
                self.assertAlmostEqual(y, expected[1])
        groups = [row["slots"] for page in build["manual"] for row in page["objectives"]
                  if row.get("slots") and row["slots"][0] in lips]
        self.assertEqual([g[0] for g in groups], lips)
        for page in build["manual"]:
            if not set(lips).intersection(page["slots"]):
                continue
            self.assertEqual(page["fasten_first"], {g[0]: g[1:] for g in groups})
            detail = page["diagram_views"][1]
            self.assertEqual(detail["title"], "H-08025")
            self.assertTrue(set(detail["sources"]) <= bell["sources"].keys())
        for i, (lid, *screws) in enumerate(groups):
            self.assertEqual(len(screws), 3)
            self.assertCountEqual(slots[lid]["requires"], ribs)
            for k, sid in enumerate(screws):
                self.assertEqual(slots[sid]["requires"], [lid])
                self.assertEqual(slots[sid]["accepts"], "h-08025")
                self.assertEqual(bell["sources"][sid]["model"], "engine_hardware")
                x, y, z = bell["sources"][sid]["position"]
                angle = math.radians(7.5 + 15*k + 60*i)
                self.assertAlmostEqual(x, .814*math.cos(angle), delta=.000001)
                self.assertAlmostEqual(z, -.814*math.sin(angle), delta=.000001)
                self.assertAlmostEqual(.295-y+slots[sid]["target_offset"][1], 1.825)
        self.assertCountEqual(stages["lipped"], stages["shielded"] + ribs + sum(groups, []))

    def test_bell_turnover(self):
        bell = self.source.json("assets/boosters/bell.json")
        build = bell["assemblies"]["booster_bell_1"]
        slots, stages = build["slots"], build["milestones"]
        seal, = [sid for sid, spec in slots.items() if spec["accepts"] == "bp-276"]
        self.assertCountEqual(stages["ready"], stages["lipped"] + [seal])
        self.assertCountEqual(stages["ready"], slots.keys())
        self.assertCountEqual([item["instance_id"] for item in bell["items"]],
                              [sid for assembly in bell["assemblies"].values() for sid in assembly["slots"]])
        lip_screws = [sid for sid, spec in slots.items()
                      if any(slots[req]["accepts"] == "bp-275" for req in spec["requires"])]
        self.assertTrue(lip_screws)
        self.assertCountEqual(slots[seal]["requires"], lip_screws)
        self.assertEqual(slots[seal]["requires_state"], {"machine": "bell_turnover", "state": {"clear": True}})
        self.assertEqual(slots[seal]["render"], "separate")
        self.assertEqual(slots[seal]["approach"]["start"], [0, .20, 0])
        self.assertEqual(slots[seal]["approach"]["extension"], .006)
        ring, = slots[seal]["collision_shapes"]
        self.assertEqual((ring["type"], ring["bore"], ring["radius"]), ("ring", .415, .437))
        self.assertEqual(bell["supports"]["bell_bed_1"]["assembly_ids"], ["booster_bell_1"])
        start = next(i for i, page in enumerate(build["manual"]) if page["title"] == "Bell cradle")
        pages = build["manual"][start:]
        self.assertTrue(all(not page["slots"] for page in pages[:-1]))
        self.assertEqual(pages[-1]["slots"], [seal])
        self.assertEqual([o.get("command", o["op"]) for page in pages for o in page["objectives"]],
                         ["home", "rise", "pin", "ride_call", "ride_pickup", "grip", "ride_engage",
                          "roll", "slew", "rake", "ride_carry", "ride_land", "lock", "ride_release", "clear", "fit", "lap"])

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
