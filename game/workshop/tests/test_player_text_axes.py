"""No axis jargon in anything the player reads (playtest, 2026-12-23).

"Rear rail with positive-X ledge" reached the game as a part title. Players
know outer and inner, front and rear, left and right; they never see the
model's axes. This scans the player-facing strings of every content asset
(part and assembly titles, slot labels, manual page titles, goals, bodies and
refusals, signs) and every string literal in the game scripts (prompts,
refusals, toasts, signs), and fails on positive-X, negative-Z, +X, -Y, X+ and
the like.
"""
import json
import re
import unittest
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
# Keys whose string values are shown to the player.
PLAYER_KEYS = {"title", "short_title", "label", "goal", "text", "where", "body", "state_refusal",
               "you_do", "note", "notes", "caption", "prompt", "hint", "error", "message", "name_plate"}
JARGON = re.compile(
    r"\b(?:positive|negative|plus|minus)[\s-]?[XYZ]\b"      # positive-X, negative Z, minus-Y
    r"|(?<![\w.])[+\-−±][XYZ](?![\w])"                     # +X, -Y, −Z
    r"|(?<![\w.])[XYZ][+\-−](?![\w])"                       # X+, Z-
    r"|\b[XYZ][\s-]?axis\b",                               # X axis, Z-axis
    re.IGNORECASE)
# A string literal in GDScript, outside comments.
LITERAL = re.compile(r'"((?:[^"\\\n]|\\.)*)"')


def jargon(text):
    return [m.group(0) for m in JARGON.finditer(text) if not _code_token(text, m)]


def _code_token(text, match):
    """Signed single letters inside code-like tokens ("roll+", "x-") are not prose."""
    token = match.group(0)
    if re.fullmatch(r"[+\-−±][xyz]|[xyz][+\-−]", token):  # lower-case: code, never prose here
        return True
    return False


def player_strings(node, path=""):
    if isinstance(node, dict):
        for key, value in node.items():
            here = f"{path}.{key}"
            if isinstance(value, str) and key in PLAYER_KEYS:
                yield here, value
            elif isinstance(value, list) and key in PLAYER_KEYS:
                for i, item in enumerate(value):
                    if isinstance(item, str):
                        yield f"{here}[{i}]", item
            yield from player_strings(value, here)
    elif isinstance(node, list):
        for i, item in enumerate(node):
            yield from player_strings(item, f"{path}[{i}]")


def script_literals(source):
    for number, line in enumerate(source.splitlines(), 1):
        code = line.split("#", 1)[0] if '"' not in line.split("#", 1)[0] else _strip_comment(line)
        for match in LITERAL.finditer(code):
            yield number, match.group(1)


def _strip_comment(line):
    """Cut a trailing comment, keeping "#" inside string literals."""
    quoted = False
    for i, char in enumerate(line):
        if char == '"' and (i == 0 or line[i - 1] != "\\"):
            quoted = not quoted
        elif char == "#" and not quoted:
            return line[:i]
    return line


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
            for where, text in player_strings(data):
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
