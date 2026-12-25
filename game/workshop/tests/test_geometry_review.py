"""The tier-2 geometry review's checks (tools/geometry_review.py) over small
hand-made snapshots: each rule fails what it should and passes what it should.
The real proofs (F01 at 18bafc0, the hip galleries before 1a8d91c) run the
snapshot on those commits; see tests/TESTING.md "Geometry review"."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import geometry_review as review  # noqa: E402

PLAYER = {"radius": 0.26, "height": 1.7, "capsule_y": 0.86, "eye": 1.63, "crouch_eye": 0.93, "reach": 2.35,
          "floor_max_angle_deg": 45.0, "step": 0.076, "floor_snap": 0.1}


def grid(cells, decks=()):
    """cells: [(x, y, z, reachable, ny)]."""
    return {"cell": 0.25, "origin": [-10.0, -10.0], "dims": [80, 80], "spawn": [0, 0, 0], "spawn_cell": 0,
            "x": [c[0] for c in cells], "y": [c[1] for c in cells], "z": [c[2] for c in cells],
            "ny": [c[4] if len(c) > 4 else 1.0 for c in cells], "body": [-1] * len(cells),
            "reachable": [c[3] for c in cells], "decks": list(decks), "rides": []}


def snapshot(**parts):
    snap = {"version": 1, "stage": "foot", "player": PLAYER, "bodies": [], "seats": [], "controls": [], "used_controls": [],
            "mechanisms": [], "structure": {"available": False, "reason": "test"}, "walk": grid([(0, 0, 0, 1)])}
    snap.update(parts)
    return snap


def seat(samples=None, passing=4, platform=None, page="F01", sid="FA-100__001"):
    out = {"owner": "foot", "sid": sid, "page": page, "kind": "FA-100-A", "title": "FA-100-A · Outer rear rail",
           "carry": "hands" if samples is not None else "pocket", "point": [1.0, 1.0, 1.0],
           "reach": {"tested": 10, "passing": passing, "nearest": 0.5, "stands": [], "blockers": [["pelvis", 3]]}}
    if platform is not None:
        out["reach"]["platform"] = platform
    if samples is not None:
        out["placement"] = {"samples": samples, "candidates": len(samples)}
    return out


def samples(accepted, total, ghost_on_refused="hidden"):
    return [{"stand": [i * 0.25, 0, 0], "arrival": "walk", "accepted": i < accepted, "targeted": True,
             "ghost": "ready" if i < accepted else ghost_on_refused,
             "refusal": "" if i < accepted else "Blocked. Pull it clear first."} for i in range(total)]


def levels(findings, level):
    return [f for f in findings if f["level"] == level]


def ramp_body(name, slope_deg, foot_x, run, width=0.9, z=0.0):
    """A ramp slab like platform_kit.stair(): top face from (foot_x, 0) up `slope_deg`."""
    import math
    pitch = math.radians(slope_deg)
    rise = run * math.tan(pitch)
    length = math.hypot(run, rise)
    c, s = math.cos(pitch), math.sin(pitch)
    # Basis(Vector3.BACK, pitch): x -> (c, s, 0), y -> (-s, c, 0), z -> (0, 0, 1).
    centre = [foot_x + run / 2 + s * 0.05, rise / 2 - c * 0.05, z]
    xf = [c, -s, 0, centre[0], s, c, 0, centre[1], 0, 0, 1, centre[2]]
    return {"id": "Galleries/" + name, "owner": {"type": "equipment", "id": "hip_rig"}, "shapes": [{"type": "box", "size": [length, 0.1, width], "xf": xf}]}, rise


class Placement(unittest.TestCase):
    def test_f01_at_18bafc0_shape_fails(self):
        # The historical F01: 8 of 61 stand samples accepted ("Blocked. Pull it clear first.").
        found = review.check_placement(snapshot(seats=[seat(samples(8, 61))]))
        self.assertEqual(len(levels(found, "fail")), 1)
        self.assertIn("8 of 61", levels(found, "fail")[0]["message"])

    def test_main_shape_passes(self):
        found = review.check_placement(snapshot(seats=[seat(samples(59, 60))]))
        self.assertFalse(levels(found, "fail"))
        self.assertTrue(levels(found, "pass"))

    def test_refused_everywhere_fails_even_with_few_samples(self):
        found = review.check_placement(snapshot(seats=[seat(samples(0, 3))]))
        self.assertIn("every stand", levels(found, "fail")[0]["message"])

    def test_green_ghost_the_click_refuses_fails(self):
        found = review.check_placement(snapshot(seats=[seat(samples(55, 60, ghost_on_refused="ready"))]))
        self.assertTrue(any("ghost shows green" in f["message"] for f in levels(found, "fail")))

    def test_some_refusals_warn(self):
        found = review.check_placement(snapshot(seats=[seat(samples(40, 60))]))
        self.assertFalse(levels(found, "fail"))
        self.assertEqual(len(levels(found, "warn")), 1)

    def test_skipped_samples_do_not_count(self):
        judged = samples(10, 10) + [{"stand": [9, 0, 9], "arrival": "aim", "accepted": False, "skipped": "no room"}] * 30
        found = review.check_placement(snapshot(seats=[seat(judged)]))
        self.assertFalse(levels(found, "fail"))

    def raised(self, on, floor):
        """A page that raises a walkway: samples up on it, then samples from the floor."""
        page = seat(on + [dict(s, off_deck=True) for s in floor])
        page["placement"]["deck"] = "GalleryL"
        return review.check_placement(snapshot(seats=[page]))

    def test_a_raised_walkways_page_is_judged_from_up_there(self):
        self.assertFalse(levels(self.raised(samples(15, 16), samples(2, 14)), "fail"))
        self.assertIn("4 of 16", levels(self.raised(samples(4, 16), samples(14, 14)), "fail")[0]["message"])
        self.assertIn("every stand", levels(self.raised(samples(0, 16), samples(14, 14)), "fail")[0]["message"])

    def test_a_raised_walkway_with_no_place_on_it_fails(self):
        self.assertIn("nowhere to fit it", levels(self.raised([], samples(14, 14)), "fail")[0]["message"])

    def test_a_green_ghost_off_the_walkway_still_fails(self):
        found = self.raised(samples(16, 16), samples(10, 14, ghost_on_refused="ready"))
        self.assertTrue(any("ghost shows green" in f["message"] for f in levels(found, "fail")))


class Reach(unittest.TestCase):
    def test_unreached_seat_fails_and_names_the_blocker(self):
        found = review.check_reach(snapshot(seats=[seat(passing=0)]))
        self.assertIn("pelvis", levels(found, "fail")[0]["message"])

    def test_mobile_platform_only_warns(self):
        found = review.check_reach(snapshot(seats=[seat(passing=0, platform=[[1, 0.9, 1, 1.63]])]))
        self.assertFalse(levels(found, "fail"))
        self.assertEqual(len(levels(found, "warn")), 1)

    def test_a_rope_that_serves_it_passes(self):
        hung = seat(passing=0)
        hung["reach"]["ropes"] = ["rear_11.0"]
        self.assertEqual(levels(review.check_reach(snapshot(seats=[hung])), "fail"), [])
        used = {"machine": "backpack_hinge", "action": "strut:0", "label": "Strut", "when": "before use", "point": [0, 0, 0],
                "reach": {"passing": 0, "nearest": 3.1, "ropes": ["rear_11.0"]}}
        self.assertEqual(levels(review.check_reach(snapshot(used_controls=[used])), "fail"), [])

    def test_used_control_out_of_reach_fails_but_refused_kit_control_is_not_judged(self):
        used = {"machine": "foot_jig", "action": "clamps", "label": "Rear clamps", "point": [0, 1, 0], "when": "before use",
                "reach": {"passing": 0, "nearest": 3.1}}
        refused = {"machine": "foot_jig", "action": "kit:toe", "label": "Toe clamp", "point": [0, 3, 0], "when": "stage start",
                   "stand": [0, 0, 0], "stand_walkable": True, "refusal": "Roll the foot upright first.", "reach": {"passing": 0, "nearest": 2.4}}
        found = review.check_reach(snapshot(used_controls=[used], controls=[refused]))
        self.assertEqual([f["key"] for f in levels(found, "fail")], ["reach|foot_jig|clamps|before use"])

    def test_kit_stand_off_the_walkable_floor_fails(self):
        control = {"machine": "foot_carrier", "action": "kit:up", "label": "Foot rig", "point": [0, 1, 0], "when": "stage start",
                   "stand": [0, 0, 0], "stand_walkable": False, "reach": {"passing": 3, "nearest": 0.8}}
        found = review.check_reach(snapshot(controls=[control]))
        self.assertTrue(any(f["key"].endswith("|stand") for f in levels(found, "fail")))


class Walk(unittest.TestCase):
    def deck(self, reachable, aim_near=True):
        cells = [(0, 0, 0, 1)] + [(5 + i * 0.25, 1.2, 0, reachable) for i in range(3)]
        deck = {"id": "Galleries/hip_gallery_e_Deck", "source": "named", "footprint": [4.9, 5.7, -0.5, 0.5], "top": 1.2}
        seats = [seat(passing=1, sid="bolt", page="Pedestal")]
        seats[0]["point"] = [5.2, 2.0, 0.6] if aim_near else [20, 2, 20]
        return snapshot(walk=grid(cells, [deck]), seats=seats)

    def test_unreached_deck_used_by_the_pages_fails(self):
        found = review.check_walk(self.deck(0))
        self.assertIn("hip_gallery_e_Deck", levels(found, "fail")[0]["message"])

    def test_unreached_deck_beside_a_walked_place_in_reach_warns(self):
        snap = self.deck(0)
        beside = snapshot(walk=grid([(0, 0, 0, 1), (5.2, 0, 1.2, 1)] + [(5 + i * 0.25, 1.2, 0, 0) for i in range(3)], snap["walk"]["decks"]), seats=snap["seats"])
        self.assertFalse(levels(review.check_walk(beside), "fail"))
        self.assertEqual(len(levels(review.check_walk(beside), "warn")), 1)

    def test_unreached_deck_nothing_uses_warns(self):
        found = review.check_walk(self.deck(0, aim_near=False))
        self.assertFalse(levels(found, "fail"))
        self.assertEqual(len(levels(found, "warn")), 1)

    def test_reached_deck_passes(self):
        self.assertFalse(levels(review.check_walk(self.deck(1)), "fail"))

    def ramp(self, slope, top_offset=0.0):
        body, rise = ramp_body("hip_gallery_w_stair0_StairRamp", slope, 0.0, 2.0)
        cells = [(-0.2, 0.0, 0.0, 1), (2.2, rise + top_offset, 0.0, 1)]
        return review.check_walk(snapshot(bodies=[body], walk=grid(cells)))

    def test_flush_30_degree_ramp_passes(self):
        found = self.ramp(30)
        self.assertFalse(levels(found, "fail"), found)

    def test_steep_ramp_fails(self):
        self.assertIn("steeper", levels(self.ramp(44), "fail")[0]["message"])

    def test_ramp_top_off_the_deck_fails(self):
        # The leg walkways before the platform kit: a ram stub 0.2 m up through the stair head.
        self.assertIn("20 cm off", levels(self.ramp(41, 0.2), "fail")[0]["message"])

    def test_put_away_ramp_is_not_judged(self):
        body, rise = ramp_body("hip_gallery_w_stair0_StairRamp", 30, 0.0, 2.0)
        body["layer"] = 0
        found = review.check_walk(snapshot(bodies=[body], walk=grid([(-0.2, 0.0, 0.0, 1)])))
        self.assertFalse([f for f in found if "ramp" in f["key"]])

    def test_ramp_geometry_matches_its_slab(self):
        body, rise = ramp_body("StairRamp", 30, 1.0, 2.0)
        g = review.ramp_geometry(body["shapes"][0])
        self.assertAlmostEqual(g["slope"], 30, places=3)
        self.assertAlmostEqual(g["low"][0], 1.0, places=3)
        self.assertAlmostEqual(g["low"][1], 0.0, places=3)
        self.assertAlmostEqual(g["high"][1], rise, places=3)


class MechanismAndStructure(unittest.TestCase):
    def test_handle_through_a_solid_fails(self):
        mechanism = {"machine": "foot_jig", "id": "roll", "type": "jog", "samples": 9,
                     "hits": [{"part": "Shaft", "collider": "Node/PostCollision", "name": "foot cradle", "ts": [0.5, 0.62]}]}
        found = review.check_mechanism(snapshot(mechanisms=[mechanism]))
        self.assertIn("foot cradle", levels(found, "fail")[0]["message"])

    def test_clear_handle_passes(self):
        mechanism = {"machine": "foot_jig", "id": "roll", "type": "jog", "samples": 9, "hits": [], "axis_hits": []}
        self.assertTrue(levels(review.check_mechanism(snapshot(mechanisms=[mechanism])), "pass"))

    def test_support_chain_failures_fail(self):
        structure = {"available": True, "checks": [{"check": "foot_jig kit pieces are each carried down to the floor", "passed": False}]}
        self.assertEqual(len(levels(review.check_structure(snapshot(structure=structure)), "fail")), 1)


class Known(unittest.TestCase):
    def test_known_findings_hold_and_only_shrink(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "known.json"
            path.write_text(json.dumps({"foot": {"placement|foot|FA-100__001": "waiting on a fix"}}))
            saved = review.KNOWN_PATH
            review.KNOWN_PATH = path
            try:
                failing = review.check_placement(snapshot(seats=[seat(samples(8, 61))]))
                held = review.apply_known("foot", copy.deepcopy(failing), full=True)
                self.assertEqual([f["level"] for f in held if f["check"] == "placement"], ["known"])
                fixed = review.check_placement(snapshot(seats=[seat(samples(59, 60))]))
                stale = review.apply_known("foot", fixed, full=True)
                self.assertTrue(any("no longer found" in f["message"] for f in levels(stale, "fail")))
                # On some pages only, what they judge still counts; the rest stays quiet.
                judged = review.apply_known("foot", review.check_placement(snapshot(seats=[seat(samples(59, 60))])), full=False)
                self.assertTrue(any("no longer found" in f["message"] for f in levels(judged, "fail")))
                self.assertFalse(levels(review.apply_known("foot", [], full=False), "fail"))
                # Another stage's same finding is not excused.
                self.assertTrue(levels(review.apply_known("actuator", copy.deepcopy(failing), full=False), "fail"))
            finally:
                review.KNOWN_PATH = saved


if __name__ == "__main__":
    unittest.main()
