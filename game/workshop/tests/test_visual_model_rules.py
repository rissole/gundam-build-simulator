"""Unit checks for tools/author_visual_models.py's hip-frame and mirroring rules.

Synthetic rows, model boxes and bounds only; no Godot and no asset reads.
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import author_visual_models as authoring  # noqa: E402


def mapped(source, d=0.02):
    return {"part_id": source.split("__")[0], "owner": "", "motion": "pelvis", "status": "mapped", "source": source, "d": d,
            "family": source.split("__")[0]}


class StackedRule(unittest.TestCase):
    """STACKED: a bolt and washer on one hole map together or not at all."""

    def setUp(self):
        # Seats in robot axes (Z up); the washer's axis points the other way.
        self.models = {"BOLT__001": {"seat": [0.5, 0.2, 9.0], "axis": [0, 0, -1]},
                       "WASHER__001": {"seat": [0.5, 0.2, 9.01], "axis": [0, 0, 1]}}
        # Game space is [X, Z, -Y]: one hole is a vertical line at x 0.5, z -0.2.
        self.game = {"B__1": {"c": [0.5, 0.0, -0.2]}, "W__1": {"c": [0.5, -0.05, -0.2]}, "W__2": {"c": [0.6, -0.05, -0.2]}}

    def test_axis_sign_does_not_split_a_hole(self):
        self.assertEqual(authoring.stacks(self.models), [["BOLT__001", "WASHER__001"]])

    def test_whole_stack_on_one_game_hole_stays(self):
        rows = {"BOLT__001": mapped("B__1"), "WASHER__001": mapped("W__1")}
        used = {"B__1", "W__1"}
        authoring.unstack(rows, self.models, used, self.game)
        self.assertEqual([r["status"] for r in rows.values()], ["mapped", "mapped"])
        self.assertEqual(used, {"B__1", "W__1"})

    def test_partner_without_game_part_unmaps_the_bolt(self):
        rows = {"BOLT__001": mapped("B__1"), "WASHER__001": {"part_id": "WASHER", "owner": "", "motion": "pelvis", "status": "older"}}
        used = {"B__1"}
        authoring.unstack(rows, self.models, used, self.game)
        self.assertEqual(rows["BOLT__001"]["status"], "stack")
        self.assertEqual(rows["BOLT__001"]["partner"], "WASHER__001")
        self.assertEqual(used, set())

    def test_game_parts_on_different_holes_unmap_both(self):
        rows = {"BOLT__001": mapped("B__1"), "WASHER__001": mapped("W__2")}
        authoring.unstack(rows, self.models, {"B__1", "W__2"}, self.game)
        self.assertEqual({r["status"] for r in rows.values()}, {"stack"})
        self.assertIn("different holes", authoring.reason("hip-frame", "BOLT__001", rows["BOLT__001"], rows))


class ShelfRule(unittest.TestCase):
    """SHELF_CHECKED: a shelved part's model must stand on the 0.54 m shelf."""

    def hip(self, kit=(0, 0, 0), source=(0, 0, 0)):
        return {"parts": {"pv-9": {"family": "PV-9", "carry_class": "two_hand"}, "pv-8": {"family": "PV-8", "carry_class": "two_hand"}},
                "items": [{"kind": "pv-9", "location": "bin"}, {"kind": "pv-8", "location": "support:rig"}],
                "sources": {"PV-9__001": {"rotation_degrees": list(source)}}, "kit_rotations": {"PV-9": list(kit)}}

    def run_rule(self, size, **hip):
        rows = {"PV-9__001": mapped("PV-9__001"), "PV-8__001": mapped("PV-8__001")}
        models = {"PV-9__001": {"s": size}, "PV-8__001": {"s": [2, 2, 2]}}
        used = {"PV-9__001", "PV-8__001"}
        authoring.unshelve(rows, models, used, self.hip(**hip))
        return rows, used

    def test_shallow_model_stays(self):
        rows, _ = self.run_rule([1.0, 0.3, 0.3])
        self.assertEqual(rows["PV-9__001"]["status"], "mapped")

    def test_kit_rotation_turns_the_long_side_into_depth(self):
        rows, used = self.run_rule([1.0, 0.3, 0.3], kit=(0, 90, 0))
        self.assertEqual(rows["PV-9__001"]["status"], "shelf")
        self.assertAlmostEqual(rows["PV-9__001"]["depth"], 1.0)
        self.assertNotIn("PV-9__001", used)

    def test_source_rotation_is_undone_before_the_kit_rotation(self):
        # Measured in source space the part (turned 90° about Y there) is 1 m
        # deep; on its own axes, as the unturned shelf shows it, 0.3 m.
        rows, _ = self.run_rule([0.3, 0.3, 1.0], source=(0, 90, 0))
        self.assertEqual(rows["PV-9__001"]["status"], "mapped")

    def test_compound_source_rotation_is_inverted_not_negated(self):
        # Negated Euler angles don't undo a YXZ rotation about two axes; the
        # transposed basis does: the turned box's own depth comes back.
        turned = authoring.box_size(authoring.euler_basis((90, 90, 0)), [0.2, 0.5, 1.1])
        self.assertAlmostEqual(authoring.shelf_depth(turned, (90, 90, 0), (0, 0, 0)), 1.1)
        negated = authoring.box_size(authoring.euler_basis((-90, -90, 0)), turned)[2]
        self.assertNotAlmostEqual(negated, 1.1)

    def test_parts_not_on_shelves_are_ignored(self):
        rows, _ = self.run_rule([1.0, 0.3, 0.3], kit=(0, 90, 0))
        self.assertEqual(rows["PV-8__001"]["status"], "mapped")


class MirrorRule(unittest.TestCase):
    """R- sources mirror their original's model unless make_leg_context draws them."""

    def setUp(self):
        box = {"c": [-0.4, 1.0, 0.2], "s": [0.1, 0.2, 0.3]}
        mirror = {"c": [0.4, 1.0, 0.2], "s": [0.1, 0.2, 0.3]}
        self.bounds = {"mirrors": {"R-A__1": "A__1", "R-B__1": "B__1", "R-C__1": "C__1", "R-D__1": "D__1", "R-H__1": "H__1"},
                       "game": {"A__1": box, "R-A__1": mirror, "B__1": box, "R-B__1": mirror, "C__1": box, "R-C__1": mirror,
                                "D__1": box, "R-D__1": {"c": [0.5, 1.0, 0.2], "s": [0.1, 0.2, 0.3]}, "H__1": box, "R-H__1": mirror},
                       "context": ["R-B__1", "R-C__1"], "foot_context": ["R-C__1"]}
        self.instances = {uid: {"source": "m", "node": uid, "frame": "source"} for uid in ("A__1", "B__1", "C__1", "D__1", "H__1")}
        self.space = {"R-H__1": "hip"}

    def test_rules(self):
        entries, refused = authoring.mirrored(self.bounds, self.instances, self.space)
        self.assertEqual(entries["R-A__1"], {"source": "m", "node": "A__1", "frame": "source", "mirror": True})
        self.assertIn("make_leg_context", refused["R-B__1"])
        self.assertIn("R-C__1", entries, "a context source the prepared foot's mirrored context holds mirrors")
        self.assertIn("not D__1 mirrored", refused["R-D__1"])
        self.assertNotIn("R-H__1", entries, "hip R- sources pair directly, never by mirroring")

    def test_direct_pair_wins(self):
        instances = dict(self.instances, **{"R-A__1": {"source": "m", "node": "A-R__1", "frame": "source"}})
        entries, _ = authoring.mirrored(self.bounds, instances, self.space)
        self.assertNotIn("R-A__1", entries)


if __name__ == "__main__":
    unittest.main()
