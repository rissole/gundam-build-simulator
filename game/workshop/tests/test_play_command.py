"""play.command reads its stages from the data the in-game stage picker uses."""
import json
from pathlib import Path
import subprocess
import unittest

PROJECT = Path(__file__).resolve().parents[1]
PLAY = PROJECT.parents[1] / 'play.command'
DATA = json.loads((PROJECT / 'assets' / 'build-stages.json').read_text(encoding='utf-8'))


def play(*args):
    # Both paths exit before Godot is looked up, so this never starts the game.
    return subprocess.run([str(PLAY), *args], capture_output=True, text=True, timeout=10)


class PlayCommandTests(unittest.TestCase):
    def test_lists_every_stage_in_order(self):
        result = play('--stage')
        self.assertEqual(result.returncode, 0, result.stderr)
        positions = [result.stdout.index(f"  {stage['id']} ") for stage in DATA['stages']]
        self.assertEqual(positions, sorted(positions))
        for stage in DATA['stages']:
            self.assertIn(stage['title'], result.stdout)
        for group in DATA['groups']:
            self.assertIn(group['title'], result.stdout)

    def test_refuses_an_unknown_stage_before_godot(self):
        result = play('--', '--stage=not_a_stage')
        self.assertEqual(result.returncode, 2)
        self.assertIn("Unknown stage 'not_a_stage'", result.stderr)
        self.assertIn(DATA['stages'][0]['id'], result.stderr)


if __name__ == '__main__':
    unittest.main()
