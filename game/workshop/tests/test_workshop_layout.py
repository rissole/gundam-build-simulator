"""The workshop layout guardrails that need no Godot (organisation strategy rules 4 and 5).

- tools/workshop_zones.py on the generated layout: zones, aisles, the boarding
  strip, crane corridors, flow and narrow gaps between units, against its
  shrinking KNOWN list.
- Fixed bin slots: the foot and hip kit tables are append-only, so a family
  that leaves or joins a kit never moves another bin.
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import workshop_zones  # noqa: E402
import author_workshop_blockout as blockout  # noqa: E402
import author_hip_build as hip  # noqa: E402


class LayoutCheck(unittest.TestCase):
    def test_generated_layout_passes_the_zone_check(self):
        workshop_zones.audit(quiet=True)

    def test_a_new_violation_fails(self):
        layout, hip_data = workshop_zones.load()
        # A crate dropped in the middle of the hall's front aisle.
        layout["workshop"]["solids"].append(dict(id="bulky_test_crate", parent="", position=[0, .5, 0], size=[1, 1, 1],
                                                 material="steel", solid=True))
        with self.assertRaises(AssertionError) as caught:
            workshop_zones.audit(layout, hip_data, quiet=True)
        self.assertIn("NEW  in aisle hall_front: heavy_module_rig", str(caught.exception))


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
        self.parts = {}
        for line, table in hip.HIP_KIT_SLOTS.items():
            for t, fams in table:
                for f in fams:
                    if f:
                        self.parts[hip.key_of(f)] = dict(carry_class={"d": "pocket", "s": "hand", "L": "two_hand"}[t])
        self.families = {line: [f for _, fams in table for f in fams if f] for line, table in hip.HIP_KIT_SLOTS.items()}

    def test_the_table_reproduces_itself(self):
        for line, table in hip.HIP_KIT_SLOTS.items():
            self.assertEqual(hip.kit_modules(self.parts, self.families, line), [(t, list(f)) for t, f in table])

    def test_new_and_leaving_families_move_no_other_bin(self):
        before = slots_of(hip.kit_modules(self.parts, self.families, "rig"))
        self.parts[hip.key_of("PV-998")] = dict(carry_class="two_hand")
        self.parts[hip.key_of("PV-997")] = dict(carry_class="pocket")
        changed = dict(self.families, rig=[f for f in self.families["rig"] if f != "PV-104"] + ["PV-998", "PV-997"])
        after = slots_of(hip.kit_modules(self.parts, changed, "rig"))
        self.assertEqual({f: s for f, s in after.items() if f not in ("PV-998", "PV-997")},
                         {f: s for f, s in before.items() if f != "PV-104"})
        # The pocket part fills the last drawer module's free slot; the large
        # one starts a new deck at the end of the line.
        self.assertEqual(after["PV-997"], (1, 1))
        self.assertEqual(after["PV-998"][0], len(hip.HIP_KIT_SLOTS["rig"]))


if __name__ == "__main__":
    unittest.main()
