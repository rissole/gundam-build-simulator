"""The power core's generated files against the design: every piece in
core-components.csv has a model or is a named gap, and the files are current."""
import csv
import json
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path

GAME = Path(__file__).resolve().parents[1]
ROOT = GAME.parents[1]
sys.path.insert(0, str(GAME / "tools"))
import core_hole_check  # noqa: E402
import core_passage  # noqa: E402
from glb_io import read  # noqa: E402
from part_numbers import PART_NUMBERS  # noqa: E402

DESIGN = ROOT / "design" / "torso" / "core"
# In the design's words but in no parts table: raw stock the winding steps draw.
NAMED_GAPS = {"copper strip and its reel"}
# breakdown.md, "Taking it apart again": each of these comes off only once those are off.
COMES_OFF_AFTER = {"panel_near": ["lid"], "nose_cover": ["panel_near"], "lead_1": ["nose_cover"], "contact": ["coil_1", "coil_4"], "coil_1": ["heart", "lead_1"],
                   "door": ["heart"], "hinge_quarter": ["door", "contact"], "quarter_top": ["door", "contact"], "panel_far": ["hinge_quarter"],
                   "PC-203__001": ["coil_1", "panel_far"], "lid": ["pad_near", "pad_far"]}


class CoreParts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((GAME / "assets/power-core/core-parts.json").read_text())
        cls.rows = {r["part_id"]: r for r in csv.DictReader((DESIGN / "core-components.csv").read_text().splitlines())}

    def test_every_piece_has_its_own_model_and_seat(self):
        nodes = {}
        for model, path in self.data["models"].items():
            glb, _ = read(GAME / path.removeprefix("res://"))
            nodes[model] = {n["extras"]["instance_id"]: n["extras"]["part_id"] for n in glb["nodes"] if "instance_id" in n.get("extras", {})}
        for uid, source in self.data["sources"].items():
            part = nodes[source["model"]].get(source["node"])  # the screws' models keep their working names
            self.assertEqual(PART_NUMBERS.get(part, part), source["family"], uid)
        self.assertEqual(Counter(s["family"] for s in self.data["sources"].values()), Counter({p: int(r["qty"]) for p, r in self.rows.items()}))
        used = {(s["model"], s["node"]) for s in self.data["sources"].values()}
        self.assertEqual({(m, n) for m in nodes for n in nodes[m]}, used, "a model nobody uses")
        seats = [uid for b in self.data["builds"] for uid in b["seats"].values()]
        self.assertEqual(sorted(seats), sorted(self.data["sources"]), "each piece has one seat in one sub-assembly")

    def test_gaps_are_still_named_in_the_design(self):
        text = (DESIGN / "for-the-game.md").read_text()
        for gap in NAMED_GAPS: self.assertIn(gap, text)

    def test_every_screw_lies_in_its_holes(self):
        self.assertEqual(core_hole_check.centred(), [])

    def test_the_way_into_the_chest_is_judged_by_the_models(self):
        near, core, mark = core_passage.inputs()
        self.assertEqual(json.loads(core_passage.OUT.read_text())["inputs"], mark, "run core_passage.py")
        rail, drum = near["CH-166__001"], core["PC-203__001"]
        reach = {"core": core_passage.reached(core_passage.placed(drum, drum["file"]))}
        self.assertEqual(core_passage.met(rail, reach), {})
        self.assertGreater(core_passage.met(rail, reach, (0, .004)).get("core", 0), 1, "a rail 4 mm over stands in the drum's way")

    def test_order_matches_taking_it_apart(self):
        slots = self.data["assemblies"]["power_core"]["slots"]

        def under(slot):
            found, look = set(), [slot]
            while look:
                new = set(slots[look.pop()]["requires"]) - found
                found |= new; look += new
            return found
        for piece, above in COMES_OFF_AFTER.items():
            for later in above: self.assertIn(piece, under(later), f"{later} must wait for {piece}")

    def test_nothing_but_place_waits_for_the_layout(self):
        self.assertEqual(set(self.data["place"]), {"rig", "benches", "storage"})

    def test_generated_files_are_current(self):
        done = subprocess.run([sys.executable, str(GAME / "tools/author_core_parts.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)


if __name__ == "__main__":
    unittest.main()
