"""The workshop layout guardrails that need no Godot (organisation strategy rules 4 and 5).

- tools/workshop_zones.py on the generated layout: zones, aisles, the boarding
  strip, crane corridors, flow and narrow gaps between units, against its
  shrinking KNOWN list.
- Deep aisles: with every aisle deep, the generator leaves no wall in a
  neighbour's shelving and no piece without a width.
- Fixed bin slots: the foot and hip kit tables are append-only, so a family
  that leaves or joins a kit never moves another bin.
"""
import sys
import json
import math
import unittest
from bisect import bisect_left, bisect_right
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import workshop_zones  # noqa: E402
import author_workshop_blockout as blockout  # noqa: E402
import author_hip_build as hip  # noqa: E402
import leg_engine_storage  # noqa: E402
import bell_lip_storage  # noqa: E402


class LayoutCheck(unittest.TestCase):
    def test_generated_layout_passes_the_zone_check(self):
        workshop_zones.audit(quiet=True)

    def test_backpack_jaws_stay_on_guides(self):
        workshop = workshop_zones.load()[0]["workshop"]
        solids = {s["id"]: s for s in workshop["solids"]}
        travel = workshop["bulky_fixture"]["jaw_travel"]
        self.assertEqual((travel[0], travel[2]), (0, 0))

        def bounds(part):
            return workshop_zones.world_box(part, workshop["groups"])

        guides = [s for s in solids.values() if s["id"].startswith("bulky_backpack_guide_")]
        backs = [s for s in solids.values() if s["id"].startswith("bulky_jaw_backpack_") and s["id"].endswith("_back")]
        self.assertEqual(len(backs), 4)
        for back in backs:
            lo, hi = bounds(back)
            guide, = [g for g in guides if math.isclose(bounds(g)[0][0], lo[0])
                      and math.isclose(max(bounds(g)[0][2]-hi[2], lo[2]-bounds(g)[1][2]), 0, abs_tol=1e-6)]
            guides.remove(guide)
            self.assertEqual(guide["parent"], "bulky_insert_backpack")
            a, b = bounds(guide)
            self.assertAlmostEqual(b[0], hi[0])
            # The faces slide vertically. If both stroke ends bear, so does every point between.
            for lift in (0, travel[1]):
                self.assertGreater(min(b[1], hi[1]+lift)-max(a[1], lo[1]+lift), 0)
            beam, = [s for s in solids.values() if s["id"].startswith("bulky_backpack_crossbeam_")
                     and math.isclose(bounds(s)[1][1], a[1])
                     and all(min(bounds(s)[1][i], b[i]) > max(bounds(s)[0][i], a[i]) for i in (0, 2))]
            self.assertEqual(beam["parent"], guide["parent"])
        self.assertFalse(guides)

    def test_bell_skid_and_platform(self):
        layout, hip_data = workshop_zones.load()
        workshop = layout["workshop"]
        registry = json.loads((workshop_zones.ASSETS / "boosters/rest/booster-rest.json").read_text())
        bell = json.loads((workshop_zones.ASSETS / "boosters/bell.json").read_text())
        expected = [uid for page in registry["order"] if page["sub"] == "bell" for uid in page["slots"]]
        items = {item["instance_id"]: item for item in bell["items"]}
        self.assertEqual(len(items), len(bell["items"]))
        self.assertCountEqual(items.keys(), expected)
        self.assertEqual(bell["table"], bell_lip_storage.TURN)
        # The complete playable inventory gets one home each before the first pickup.
        homes = [f for bay in workshop["parts_hall"]["columns"] if bay["section"] == "booster_bells"
                 for f in bay["families"] if f]
        rings = {"BP-251", "BP-256", "BP-267"}
        families = {item["part_id"] for item in bell["items"] if item["kind"] in bell["parts"]}
        self.assertCountEqual(homes, families-rings)
        hall = workshop["parts_hall"]
        drawers = [d["family"] for d in hall["fasteners"]["drawers"]]
        all_homes = drawers+[f for bay in hall["columns"] for f in bay["families"]]
        for family in {item["part_id"] for item in items.values()}-rings:
            self.assertEqual(all_homes.count(family), 1, family)
        self.assertEqual({uid for uid, item in items.items() if item["location"] != "bin"},
                         set(bell["crane_parts"]))
        solids = {s["id"]: s for s in workshop["solids"]}
        crane = layout["crane"]
        trips = []
        pads = []
        for unit in (1, 2):
            for role, family in (("neck", "BP-251"), ("upper", "BP-256"), ("lower", "BP-267")):
                task = f"bell_{role}_{unit}"
                trips.append(task)
                uid = f"{family}__{unit:03d}"
                owner = f"booster_bell_{unit}"
                lift = crane["tasks"][task]
                self.assertEqual(lift["owner"], owner)
                pad, = lift["level_contact"]["rests"]
                pads.append(pad)
                lo, hi = workshop_zones.world_box(solids[pad], workshop["groups"])
                shape, = registry["parts"][family.lower()]["collision_shapes"]
                x, y, z = lift["source_pose"]["position"]
                self.assertEqual(lift["source_pose"]["rotation_degrees"], [180, 0, 0])
                self.assertEqual(lift["receiver_pose"]["position"][::2], bell["table"][::2])
                self.assertAlmostEqual(y-shape["position"][1]-shape["size"][1]/2, hi[1], places=4)
                for axis in [0, 2]:
                    centre = x if axis == 0 else z
                    self.assertGreaterEqual(min(centre-lo[axis], hi[axis]-centre), shape["size"][axis]/2)
                support = lift["source_support"]
                if role == "neck":
                    parent, = [a for a in bell["parents"] if a["id"] == owner]
                    self.assertEqual(parent["base"], uid)
                    self.assertEqual(parent["home"], [x, y, z])
                    self.assertEqual(parent["location"], "support:"+support)
                    self.assertEqual(bell["supports"][support]["assembly_ids"], [owner])
                else:
                    self.assertEqual(lift["load_uid"], uid)
                    self.assertEqual(items[uid]["location"], "support:"+support)
                    self.assertEqual(bell["supports"][support]["item_ids"], [uid])
                    part = bell["crane_parts"][uid]
                    self.assertEqual((part["owner"], part["slot"], part["support"]), (owner, uid, support))
                    self.assertEqual(part["stock_position"], [x, y, z])
            trips.append(f"bell_over_{unit}")
        self.assertCountEqual(pads, [name for name in solids if name.startswith("bell_pad_")])
        self.assertEqual([key for key in crane["order"] if key in trips], trips)
        self.assertCountEqual(bell["supports"]["bell_table_1"]["assembly_ids"], bell["assemblies"].keys())
        # The rear wall holds the chest armour. The loaded skid must leave
        # room to approach that stock, including before the first pickup.
        units = workshop_zones.units(layout, hip_data)
        rear = units["armour_backs"].rects
        skid = units["bell_rack"].rects
        self.assertGreaterEqual(min(workshop_zones.gap(a, b) for a in rear for b in skid), workshop_zones.WALKWAY)
        # Approach east of the bell, then back along the north side, gate east.
        width, length = workshop["mobile_platform"]["size"]
        for x, z, yaw in [*bell_lip_storage.STOPS, bell_lip_storage.TURNOVER_PARK]:
            self.assertEqual(yaw, 90)
            platform = workshop_zones.rect(x, z, length, width)
            for unit in units.values():
                self.assertGreater(min(workshop_zones.gap(platform, q) for q in unit.rects), .05, unit.id)
        # At the lower ring's seat the rider's floor passes over the lowered basket.
        for task in ("bell_lower_1", "bell_lower_2"):
            lower = crane["tasks"][task]
            rider = crane["ride"]["routes"][task]
            top = lower["receiver_pose"]["position"][1] - min(p[1] for p in lower["magnetic_points"].values())
            floor = top + lower["rig_clearance"] + rider["deck_y"] - .03
            self.assertGreater(floor - (workshop["mobile_platform"]["heights"][0] + 1.10), .10)

    def test_bell_turnover(self):
        from glb_io import read

        layout, _ = workshop_zones.load()
        crane = layout["crane"]
        bed, _ = read(workshop_zones.ASSETS/"rig-kit/bell-bed.glb")
        nodes = {n["name"]: n for n in bed["nodes"]}
        for unit, side in ((1, "R"), (2, "L")):
            task = f"bell_over_{unit}"
            trip = crane["tasks"][task]
            neck = crane["tasks"][f"bell_neck_{unit}"]
            self.assertEqual(trip["source_pose"], neck["receiver_pose"])
            self.assertEqual(trip["source_support"], neck["receiver_support"])
            self.assertEqual(trip["load_uid"], neck["load_uid"])
            self.assertEqual(trip["receiver_support"], f"bell_bed_{unit}")
            self.assertFalse(crane["ride"]["routes"][task]["seat_holds"])
            self.check_mouth(trip, nodes, side)

    def check_mouth(self, trip, nodes, side):
        from foot_sources import quat_matrix

        # The neck moves around the fixed pivot during the turn. The next
        # stroke must start from that pivot, then approach the bed vertically.
        path = trip["pivot_route"]
        for p, neck, angles in zip(path, trip["route_positions"], trip["route_rotations"], strict=True):
            basis = workshop_zones.euler_basis(angles)
            at = [n+sum(a*b for a,b in zip(row, trip["pivot_local"])) for row,n in zip(basis, neck)]
            self.assertLess(math.dist(p, at), 1e-6)
        self.assertEqual(path[1], path[2])
        self.assertAlmostEqual(path[1][1], trip["up_y"])
        self.assertTrue(all(p[::2] == path[-1][::2] for p in path[-3:]))
        # The full 875 mm from trunnion to lip must meet the actual inclined
        # mouth in the game's pinned bed. Its ancestors are at the workshop origin.
        for name in ("Foundation", "Lift", "Saddle_"+side, "Carriage_"+side):
            self.assertFalse(nodes[name].keys() & {"matrix","rotation","scale","translation"})
        seat = nodes["Mouth_"+side]
        self.assertLess(math.dist([p-.875*row[1] for p,row in zip(path[-1], basis)], seat["translation"]), 2e-6)
        for row, expected in zip(basis, quat_matrix(seat["rotation"])):
            self.assertLess(math.dist(row, expected), 1e-6)

    def test_bell_seal_shelf(self):
        # Use the installed decks and cap. The nominal L shelf dimensions
        # give the top deck 60 mm more room than the fitted bay.
        hall = workshop_zones.load()[0]["workshop"]["parts_hall"]
        bell = json.loads((workshop_zones.ASSETS / "boosters/bell.json").read_text())
        bay, = [c for c in hall["columns"] if "BP-276" in c["families"]]
        levels = bay.get("levels", hall["furniture"]["shelves"][bay["type"]])
        for family, across, pitch in (("BP-274", 3, .030), ("BP-276", 1, .190)):
            row = bay["families"].index(family)
            ceiling = levels[row+1]-.06 if row+1 < len(levels) else 1.95
            rotation = workshop_zones.euler_basis(hall["rotations"][family])
            points = {tuple(p) for face in leg_engine_storage.triangles(family, bell) for p in face}
            drawn = [tuple(sum(a*b for a, b in zip(axis, p)) for axis in rotation) for p in points]
            width, height, depth = (max(axis)-min(axis) for axis in zip(*drawn))
            self.assertLess(levels[row]+height, ceiling, family)
            copies = sum(item["part_id"] == family and item["location"] == "bin" for item in bell["items"])
            self.assertGreater(copies, 0)
            if family == "BP-276":
                self.assertEqual(copies, len(bell["parents"]))
            rear = hall["furniture"]["forward"].get(family, 0)
            self.assertLess(width*across+(across-1)*.015, bay["x1"]-bay["x0"]-.01, family)
            self.assertLess(depth, pitch, family)
            self.assertGreater(rear-depth/2, -.288, family)
            self.assertLess(rear+depth/2+pitch*(math.ceil(copies/across)-1), .25, family)

    def test_nested_wall_stock(self):
        hall = workshop_zones.load()[0]["workshop"]["parts_hall"]
        bell = json.loads((workshop_zones.ASSETS / "boosters/bell.json").read_text())
        aisle, = [a for a in hall["sections"] if a["id"] == "booster_bells"]
        # A panel, its seam and its brazed tube bank for every sector.
        sectors = sum(item["part_id"] == "BP-259" for item in bell["items"])
        self.assertGreater(sectors, 0)
        # Two halves of each hoop stand on their lugs in a tall bay.
        halves = 2*len(bell["parents"])
        for family, across, pitch, required in [
            ("BP-259", 3, .040, sectors), ("BP-260", 4, .040, sectors), ("BP-262", 4, .055, sectors),
            ("BP-263", 1, .065, halves), ("BP-264", 1, .065, halves), ("BP-265", 1, .065, halves),
            ("BP-271", 3, .055, sectors//2), ("BP-272", 3, .055, sectors//2),
        ]:
            bay, = [c for c in hall["columns"] if family in c["families"]]
            tall = across == 1
            self.assertEqual((bay["section"], bay["type"]), (aisle["id"], "T" if tall else "P"))
            copies = sum(item["part_id"] == family for item in bell["items"])
            self.assertEqual(copies, required, family)
            # Look at the drawn surfaces in the actual rack pose. At each
            # height a copy must end before the next, even across the folds.
            basis = workshop_zones.euler_basis(hall["rotations"][family])
            faces = [[tuple(sum(a*b for a, b in zip(row, v)) for row in basis)
                      for v in face] for face in leg_engine_storage.triangles(family, bell)]
            points = set(p for face in faces for p in face)
            # Slice extrema between vertex heights follow straight edges.
            # Visit only the planes crossed by each edge of the tube mesh.
            slices = {}
            for _, y, z in points:
                slices.setdefault(y, []).append(z)
            heights = sorted(slices)
            edges = {(a, b) if a[1] < b[1] else (b, a) for face in faces
                     for a, b in zip(face, face[1:]+face[:1]) if a[1] != b[1]}
            for a, b in edges:
                for y in heights[bisect_right(heights, a[1]):bisect_left(heights, b[1])]:
                    slices[y].append(a[2]+(y-a[1])*(b[2]-a[2])/(b[1]-a[1]))
            for depths in slices.values():
                self.assertLess(max(depths)-min(depths)+.010, pitch, family)
            width, height, depth = (max(axis)-min(axis) for axis in zip(*points))
            margin = .01 if tall else .05
            self.assertLess((width+.01)*across, bay["z1"]-bay["z0"]-margin, family)
            self.assertLess(height, 1.70 if tall else 1.74, family)
            rear = hall["furniture"]["forward"].get(family, 0)
            self.assertGreater(rear-depth/2, -.28, family)
            self.assertLess(rear+depth/2+pitch*(math.ceil(copies/across)-1), .25, family)
            self.assertGreater(hall["rails"][family][1]-.035, -.288, family)
            # An upright hand part turns about the eye, its box centred
            # on the camera axis. Even a pitched turn fits mid-aisle.
            part = bell["parts"][family.lower()]
            # SolidHandling.carry_offset uses the rotated loose box and
            # suspends wide parts farther out, including the upright hoops.
            handling = part.get("handling", {})
            box = part["collision_shapes"][0]["size"]
            grip = workshop_zones.euler_basis(handling.get("rotation_degrees", [0, 0, 0]))
            w, h, d = [sum(abs(a)*b for a, b in zip(row, box)) for row in grip]
            reach = handling.get("distance", 1.1) + .65*max(0., max(w, d)-.8)
            radius = math.hypot(w/2, h/2, reach+d/2)
            self.assertLess(radius, aisle["width"]/2)
            self.assertLess(1.64+radius, hall["header"][0])

    def test_a_new_violation_fails(self):
        layout, hip_data = workshop_zones.load()
        # A crate dropped in the middle of the hall's front aisle.
        layout["workshop"]["solids"].append(dict(id="bulky_test_crate", parent="", position=[0, .5, 0], size=[1, 1, 1],
                                                 material="steel", solid=True))
        with self.assertRaises(AssertionError) as caught:
            workshop_zones.audit(layout, hip_data, quiet=True)
        self.assertIn("NEW  in aisle hall_front: heavy_module_rig", str(caught.exception))


class DeepAisles(unittest.TestCase):
    """The parts hall with every combination that matters: today's, and all six deep."""

    def every_aisle(self):
        deep = dict(blockout.DEEP_AISLES)
        for section in blockout.SECTIONS:
            deep.setdefault(section["id"], dict(id=section["id"] + "_deep", title="Room", codes="", colour="#808080", west=[], east=[]))
        return deep

    def build(self, deep):
        before = blockout.DEEP_AISLES
        blockout.DEEP_AISLES = deep
        try:
            return blockout.contract()
        finally:
            blockout.DEEP_AISLES = before

    def check(self, data):
        hall = data["parts_hall"]
        solids = [s for s in data["solids"] if s["id"].startswith(("wall_", "floor", "roof"))]
        for s in solids:
            self.assertGreater(min(s["size"]), 0, s["id"])
        self.assertEqual(len({s["id"] for s in solids}), len(solids))
        walls = [s for s in solids if s["id"].startswith("wall_") and s["position"][1] - s["size"][1] / 2 < 2]
        for unit in hall["units"]:
            for s in walls:
                (x, _, z), (w, _, d) = s["position"], s["size"]
                over = (min(x + w / 2, unit["x1"]) - max(x - w / 2, unit["x0"]), min(z + d / 2, unit["z1"]) - max(z - d / 2, unit["z0"]))
                self.assertFalse(min(over) > 1e-3, (s["id"], "stands in", unit["id"], over))
        # Each deep aisle is shelved along both sides and across its end.
        for room in hall["deep"]:
            front = next(s for s in hall["sections"] if s["id"] == room["aisle"])
            # The standalone aisles have no shallow half. One pitch clears the opening.
            offset = blockout.COL if "corner_posts" in room else 0
            start = round(blockout.WALL_Z + blockout.UNIT - offset, 3)
            if offset:
                # The two blind corners of the freestanding aisle are
                # structural posts. Its three cabinet runs end flush.
                width = room["corner_posts"]
                runs = {u["id"]:u for u in hall["units"]}
                back = runs[room["aisle"]+"_back"]
                self.assertAlmostEqual(room["z0"]+width, back["z1"])
                self.assertAlmostEqual(room["x0"]+width, back["x0"])
                self.assertAlmostEqual(room["x1"]-width, back["x1"])
                for side in ["west","east"]:
                    run = runs[room["aisle"]+"_"+side]
                    self.assertAlmostEqual(run["z0"], back["z1"])
                    self.assertAlmostEqual(run["x1"]-run["x0"], width)
            for x0 in (room["x0"], front["x1"]):
                run = sum(c["z1"] - c["z0"] for c in hall["columns"] if c["x0"] == x0 and c["z1"] <= start and c["face"] != "back")
                self.assertAlmostEqual(run, blockout.DEEP_LENGTH - offset, 3, (room["aisle"], x0))
            end = [c for c in hall["columns"] if c["z0"] == room["z0"] and front["x0"] < c["x0"] < front["x1"]]
            self.assertAlmostEqual(sum(c["x1"] - c["x0"] for c in end), 2.4, 3, room["aisle"])

    def test_today(self):
        self.check(self.build(blockout.DEEP_AISLES))

    def test_every_aisle_deep(self):
        data = self.build(self.every_aisle())
        self.check(data)
        rooms = sorted(data["parts_hall"]["deep"], key=lambda r: r["x0"])
        self.assertEqual([r["walls"] for r in rooms], [["west"], [], [], [], [], ["east"], ["west"], ["east"]])
        stocked = lambda d: {f: (c["x0"], c["z0"]) for c in d["parts_hall"]["columns"] for f in c["families"] if f}
        today, then = stocked(self.build(blockout.DEEP_AISLES)), stocked(data)
        self.assertEqual(set(today), set(then))
        moved = {f for f in today if today[f] != then[f]}
        # Only what stood on the old end walls moves; a deep aisle's own end wall is behind them.
        walls = {f for c in self.build(blockout.DEEP_AISLES)["parts_hall"]["columns"] if c["face"] == "back" and c["z1"] > blockout.WALL_Z for f in c["families"] if f}
        self.assertEqual(moved, walls)

    def test_the_chest_stands_where_the_plan_puts_it(self):
        import chest_storage
        plan = chest_storage.plan_with_eye()["bays"]
        for side, column, index, family in chest_storage.head_places():
            plan[side][column]["families"][index] = family
        hall = json.loads(blockout.PATH.read_text())["workshop"]["parts_hall"]
        # Check each shared bin exactly, then compare the underlying kits to their plans.
        shared = {chest_storage.bay_key(c): c for c in hall["columns"]}
        for key, numbers in chest_storage.ADDITIONS.items():
            row = shared[key]["families"]
            self.assertEqual(len(numbers.split()), len(row))
            for i, number in enumerate(numbers.split()):
                if number != "-":
                    self.assertEqual(row[i], number)
                    row[i] = None
        columns = [c for c in hall["columns"] if c["section"] == "chest"]
        at = {f: (c["face"], c["z1"] if c["face"] != "back" else "end wall", c["type"], i) for c in columns for i, f in enumerate(c["families"]) if f}
        want = {f: (side, b["z"], b["kind"], i) for side, bays in plan.items() for b in bays for i, f in enumerate(b["families"]) if f in at}
        # chest_storage.py's own three: two the plan has elsewhere, and a low screw that came after it, beside its like.
        self.assertEqual({f: (at[f], want.get(f)) for f in at if at[f] != want.get(f) and f not in ("N-36", "CH-139", "CH-282", "L-12016")}, {})
        side, z, _, drawer = at["L-12016"]
        self.assertEqual(next(b for b in json.loads(chest_storage.PLAN.read_text())["bays"][side] if b["z"] == z)["families"][drawer:drawer + 2], [None, "L-06012"])
        cockpit = [c for c in hall["columns"]
                   if c["section"] == "cockpit" and c["face"] == "west"]
        wanted = chest_storage.cockpit()
        self.assertEqual([(c["type"], c["families"]) for c in cockpit[:len(wanted)]], wanted)
        shoulders = [c for c in hall["columns"]
                     if c["section"] == "core_shell" and c["face"] == "east"]
        wanted = chest_storage.shoulder_bays()
        self.assertEqual([(c["type"], c["families"]) for c in shoulders[:len(wanted)]], wanted)
        placed = list(at) + [f for c in cockpit + shoulders for f in c["families"] if f]
        for aisle, face, wanted, start in [
            ("cockpit", "east", chest_storage.EAST, 0),
            ("cockpit", "back", chest_storage.BACK, 0),
            ("core_works", "west", chest_storage.WEST_2, 12),
            ("core_works", "east", chest_storage.EAST_2, 0),
            ("core_shell", "west", chest_storage.WEST_3, 10),
            ("core_shell", "back", chest_storage.BACK_3, 0),
            ("leg_drives", "back", chest_storage.BACK_1, 1),
            ("booster_engines", "east", chest_storage.ENGINE_END, -len(chest_storage.ENGINE_END)),
        ]:
            rows = [(c["type"], c["families"]) for c in hall["columns"]
                    if c["section"] == aisle and c["face"] == face]
            self.assertEqual(rows[start:][:len(wanted)], wanted, (aisle, face))
            placed.extend(f for _, row in wanted for f in row if f)
        self.assertCountEqual(placed, chest_storage.stocked())


def slots_of(modules):
    return {f: (i, j) for i, (_, fams) in enumerate(modules) for j, f in enumerate(fams) if f}


class FootKitSlots(unittest.TestCase):
    def setUp(self):
        self.families = [f for _, fams in blockout.FOOT_KIT_SLOTS for f in fams]

    def test_the_table_reproduces_itself(self):
        self.assertEqual(blockout.kit_modules(self.families), [(t, list(f)) for t, f in blockout.FOOT_KIT_SLOTS])

    def test_a_family_that_leaves_keeps_every_other_bin(self):
        before = slots_of(blockout.kit_modules(self.families))
        gone = self.families[3]
        after = slots_of(blockout.kit_modules([f for f in self.families if f != gone]))
        self.assertNotIn(gone, after)
        self.assertEqual({f: s for f, s in before.items() if f != gone}, after)

    def test_a_new_family_goes_after_every_other_bin(self):
        before = slots_of(blockout.kit_modules(self.families))
        after = slots_of(blockout.kit_modules(["FA-999"] + self.families))
        self.assertEqual({f: s for f, s in after.items() if f != "FA-999"}, before)
        self.assertEqual(after["FA-999"][0], len(blockout.FOOT_KIT_SLOTS) - 1)


class HipKitSlots(unittest.TestCase):
    def setUp(self):
        carry = {"d": "pocket", "c": "hand", "s": "hand", "t": "two_hand", "L": "two_hand", "X": "two_hand", "T": "two_hand", "P": "two_hand"}
        self.parts = {hip.key_of(f): dict(carry_class=carry[t]) for t, fams in hip.HIP_KIT_SLOTS for f in fams if f}
        self.families = [f for _, fams in hip.HIP_KIT_SLOTS for f in fams if f and f not in (*hip.LEG_STOCK, *hip.RESTS)]

    def test_the_table_reproduces_itself(self):
        self.assertEqual(hip.kit_modules(self.parts, self.families), [[t, list(f)] for t, f in hip.HIP_KIT_SLOTS])

    def test_new_and_leaving_families_move_no_other_bin(self):
        before = slots_of(hip.kit_modules(self.parts, self.families))
        self.parts[hip.key_of("PV-998")] = dict(carry_class="two_hand")
        self.parts[hip.key_of("PV-997")] = dict(carry_class="hand")
        changed = [f for f in self.families if f != "PV-104"] + ["PV-998", "PV-997"]
        after = slots_of(hip.kit_modules(self.parts, changed))
        self.assertEqual({f: s for f, s in after.items() if f not in ("PV-998", "PV-997")},
                         {f: s for f, s in before.items() if f != "PV-104"})
        # The hand part fills the last shelf module's free slot; the large one
        # starts a new deck at the end of the line.
        self.assertEqual(after["PV-997"], (7, 2))
        self.assertEqual(after["PV-998"][0], len(hip.HIP_KIT_SLOTS))


if __name__ == "__main__":
    unittest.main()
