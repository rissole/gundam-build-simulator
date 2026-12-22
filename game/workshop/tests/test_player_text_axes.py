"""No axis jargon in anything the player reads (playtest, 2026-12-23).

"Rear rail with positive-X ledge" reached the game as a part title. Players
know outer and inner, front and rear, left and right; they never see the
model's axes. This scans the player-facing strings of every content asset
(part and assembly titles, slot labels, manual page titles, goals, bodies and
refusals, signs) and every string literal in the game scripts (prompts,
refusals, toasts, signs), and fails on positive-X, negative-Z, +X, -Y, X+ and
the like. The pattern and the string sources live in tools/player_text.py,
shared with the other wording rules (tools/review_rules.py,
tests/test_review_rules.py); axis words have no exceptions.
"""
import json
import sys
import unittest
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "tools"))
from player_text import asset_strings, axis_words as jargon, script_literals  # noqa: E402


class PlayerTextAxes(unittest.TestCase):
    def test_patterns(self):
        for bad in ("Rear rail with positive-X ledge", "negative Z face", "Turn to +X", "−Z end", "Y-axis", "the X+ side"):
            self.assertTrue(jargon(bad), bad)
        for good in ("Outer rear rail", "Roll the foot to 90°.", "FA-100-A · Outer rear rail", "roll+", "M12 x 30",
                     "res://assets/x.png", "Box X 0.2"):
            self.assertFalse(jargon(good), good)

    def test_content_assets(self):
        found = []
        for path in sorted((PROJECT / "assets").glob("*.json")):
            data = json.loads(path.read_text(encoding="utf-8"))
            for where, _key, text in asset_strings(data):
                if jargon(text):
                    found.append(f"{path.name}{where}: {text!r}")
        self.assertEqual(found, [], "axis jargon in player-facing content:\n" + "\n".join(found[:40]))

    def test_script_strings(self):
        found = []
        for path in sorted((PROJECT / "scripts").glob("*.gd")):
            for number, text in script_literals(path.read_text(encoding="utf-8")):
                if jargon(text):
                    found.append(f"{path.name}:{number}: {text!r}")
        self.assertEqual(found, [], "axis jargon in script strings:\n" + "\n".join(found[:40]))


if __name__ == "__main__":
    unittest.main()
