"""The thrust frame's playable pages against the registered build (thrust t1 to t18)."""
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
import unittest

GAME = Path(__file__).resolve().parents[1]


def family(uid):
    return uid.split("__")[0]


class ThrustParts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = json.loads((GAME / "assets/boosters/thrust.json").read_text())
        cls.reg = json.loads((GAME / "assets/boosters/rest/booster-rest.json").read_text())
        cls.bed = json.loads((GAME / "assets/workshop-layout.json").read_text())["workshop"]["engine_bed"]

    def test_current(self):
        proc = subprocess.run([sys.executable, str(GAME / "tools/author_thrust.py"), "--check"],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_every_registered_piece_goes_on_once(self):
        """Both engines consume their registered t1 to t18 stock, including both chambers at t12."""
        planned = Counter(family(uid) for page in self.reg["order"] if page["sub"] == "thrust"
                          for uid in page["slots"])
        built = Counter()
        for unit in (1, 2):
            chamber = json.loads((GAME / "assets/boosters/chamber.json").read_text())["assemblies"][f"booster_chamber_{unit}"]
            hung = [uid for uid in chamber["milestones"]["hung"] if uid not in chamber["milestones"]["ready"]]
            self.assertEqual(sorted(hung), sorted(chamber["manual"][-1]["slots"]))
            built.update(chamber["slots"][uid]["accepts"].upper() for uid in hung)
        for assembly in self.doc["assemblies"].values():
            slots, seen = assembly["slots"], {assembly["root_slot"]}
            for page in assembly["manual"]:
                fitted = [uid for step in page["objectives"] if step["op"] in ("fit", "seat") for uid in step.get("slots", [step.get("slot")])]
                self.assertEqual(sorted(fitted), sorted(uid for uid in page["slots"] if uid != assembly["root_slot"]))
                for uid in fitted:
                    self.assertLessEqual(set(slots[uid]["requires"]), seen, uid)
                    self.assertNotIn(uid, seen)
                    seen.add(uid)
            self.assertEqual(seen, set(slots))
            self.assertEqual(seen, set(assembly["milestones"]["ready"]))
            # A finished build that goes on whole brings its own pieces.
            built.update(spec["accepts"].upper() for spec in slots.values() if "assembly" not in spec)
        self.assertEqual(built, planned)
        self.assertEqual(Counter(item["kind"].upper() for item in self.doc["items"]), planned)

    def test_second_screw_stars(self):
        for name, build in self.doc["assemblies"].items():
            stars = build.get("screw_stars", [])
            if name not in ("booster_axle_3", "booster_axle_4", "booster_engine_2"):
                self.assertEqual(stars, [])
                continue
            groups = [row["slots"] for step in build["manual"] for row in step["objectives"]
                      if row["op"] == "fit" and len(row["slots"]) >= 3 and row["slots"][0].startswith("H-")]
            self.assertEqual(list(map(sorted, stars)), list(map(sorted, groups)))
            for holes, star in zip(groups, stars):
                if family(star[0]) == "H-16055":
                    self.assertEqual([holes.index(sid)+1 for sid in star], [1, 7, 4, 10, 2, 8, 5, 11, 3, 9, 6, 12])

    def test_frame_stands_as_drawn(self):
        """The crane lays the flange on the cart upside down, the engine's axes .640 over the floor."""
        engine = self.doc["assemblies"]["booster_engine_1"]
        flange = self.reg["sources"][engine["root_slot"]]["position"]
        layout = json.loads((GAME / "assets/workshop-layout.json").read_text())
        task, cart = layout["crane"]["tasks"]["flange_1"], layout["workshop"]["engine_cart"]
        self.assertEqual(task["receiver_pose"]["rotation_degrees"], [180, 0, 0])
        for got, want in zip(task["receiver_pose"]["position"], (cart["origin"][0]+flange[0], .640-flange[1], cart["origin"][2]-flange[2])):
            self.assertAlmostEqual(got, want, places=4)
        # Its pads carry it: the joint face lies on them.
        self.assertTrue(all(abs(pad[3]-(.640-.190)) < 1e-6 for pad in cart["pads"]))

    def test_chamber_stands_as_drawn(self):
        """The crane lands the chamber upside down on the service bed, its flare's rib on the four soles, and then on the pump."""
        layout = json.loads((GAME / "assets/workshop-layout.json").read_text())
        root = self.reg["sources"]["BP-157__001"]["position"]
        for trip, stand, axes in (("service_1", "engine_bed", .800), ("joined_1", "engine_cart", .640)):
            task, at = layout["crane"]["tasks"][trip], layout["workshop"][stand]["origin"]
            self.assertEqual(task["receiver_pose"]["rotation_degrees"], [180, 0, 0])
            for got, want in zip(task["receiver_pose"]["position"], (at[0]+root[0], axes-root[1], at[2]-root[2])):
                self.assertAlmostEqual(got, want, places=4)

    def test_axles_land_as_drawn(self):
        """The crane takes each axle off its shoulder and lays it where the drawing has it, its tongue outwards."""
        layout = json.loads((GAME / "assets/workshop-layout.json").read_text())
        cart = layout["workshop"]["engine_cart"]["origin"]
        for i, side in ((1, 1), (2, -1), (3, 1), (4, -1)):
            task, axle = layout["crane"]["tasks"][f"axle_{i}"], self.doc["assemblies"][f"booster_axle_{i}"]
            root = self.reg["sources"][f"BP-203__00{i}"]["position"]
            for got, want in zip(task["receiver_pose"]["position"], (cart[0]+root[0], .640-root[1], cart[2]-root[2])):
                self.assertAlmostEqual(got, want, places=4)
            self.assertEqual(task["source_pose"]["rotation_degrees"], axle["station_hold"]["rotation_degrees"])
            self.assertEqual(task["hanger"]["slew"], -90*side)

    def test_every_drawn_piece_is_registered(self):
        known = {uid for name in ("thrust", "pump", "chamber") for uid in json.loads((GAME / f"assets/boosters/{name}.json").read_text())["sources"]}
        for name, build in self.doc["assemblies"].items():
            for page in build["manual"]:
                for view in page["diagram_views"]:
                    self.assertLessEqual({*view["sources"], *view["context"], *view["offsets"]}, known, (name, page["title"]))

    def test_beams_go_down_their_slots(self):
        """What still has to go home once it is set in stands off its seat along the registered way."""
        engine = self.doc["assemblies"]["booster_engine_1"]
        for command, move in engine["engine"]["moves"].items():
            for uid in move["pieces"]:
                way = self.reg["ways"][uid][0]
                self.assertEqual(engine["slots"][uid]["render"], "separate")
                self.assertLessEqual(move["far"], sum(abs(v) for v in way))
                if "out" in move:
                    self.assertGreater(sum(a*b for a, b in zip(move["out"], way)), 0, command)

    def test_axles_stand_on_the_block(self):
        """Each has its own shoulder, and stands on its tongue with the engine's axis over it."""
        axles = [a for a in self.doc["assemblies"].values() if "axle" in a]
        self.assertEqual([a["only_station"] for a in axles], ["axle_1", "axle_2", "axle_3", "axle_4"])
        self.assertGreaterEqual(len(self.bed["shoulders"]), len(axles))
        shoulders = self.bed["shoulders"]
        self.assertTrue(all(b[0]-a[0] > .6 and a[1:] == b[1:] for a, b in zip(shoulders, shoulders[1:])))
        for axle in axles:
            self.assertEqual(axle["carry_class"], "two_hand")
            self.assertEqual(axle["axle"]["screws"], [uid for uid in axle["slots"] if uid.startswith("H-10040")])


if __name__ == "__main__":
    unittest.main()
