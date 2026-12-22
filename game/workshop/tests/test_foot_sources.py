"""FA-02 foot identity contracts (design/game/fa02-identity-switch-plan.md §8).

Runs fa02_identity_map.py --check and author_foot_sources.py --check, then
checks sources.json against the GLBs on its own: every frame origin lies
inside its part's bounds, frame · node_offset gives back the GLB node, every
FA-02 instance is exactly one source, and pending.glb holds exactly the
pending ids no model GLB supplies yet.

Run: python3 -B -m unittest discover -s game/workshop/tests -p test_foot_sources.py
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1] / 'tools'
sys.path.insert(0, str(TOOLS))
import author_foot_sources as authoring  # noqa: E402
import fa02_identity_map as idmap  # noqa: E402

IDENTITY = [0.0, 0.0, 0.0, 1.0]


class AuthorChecks(unittest.TestCase):
    def run_check(self, script):
        result = subprocess.run([sys.executable, '-B', str(TOOLS / script), '--check'], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_identity_map_is_current(self):
        self.run_check('fa02_identity_map.py')

    def test_sources_and_placeholders_are_current(self):
        self.run_check('author_foot_sources.py')


class Sources(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources = json.loads(authoring.SOURCES_JSON.read_text())['sources']
        cls.rows = idmap.read_map()
        cls.glbs = {g.name: g for g in authoring.present_glbs()}
        cls.glbs[authoring.PENDING_GLB.name] = authoring.Glb(authoring.PENDING_GLB)

    def frame_box(self, uid, record):
        """The mesh's bounds in its part frame, measured from the GLB."""
        glb = self.glbs[record['glb']]
        t, q = record['node_offset']['position'], record['node_offset']['quaternion']
        if q == IDENTITY:
            lo, hi = glb.bounds(uid)
            return authoring.add(lo, t), authoring.add(hi, t)
        return authoring.box_of([authoring.add(authoring.q_rot(q, v), t) for v in glb.vertices(uid)])

    def test_every_frame_origin_lies_inside_its_part(self):
        for uid, record in self.sources.items():
            lo, hi = self.frame_box(uid, record)
            self.assertTrue(authoring.inside([0, 0, 0], lo, hi), f'{uid}: origin outside {lo} .. {hi}')
            for got, want in zip(record['bounds']['local'], (lo, hi)):
                self.assertLess(authoring.dist(got, want), 1e-6, uid)

    def test_frames_give_back_the_glb_nodes(self):
        for uid, record in self.sources.items():
            q_node, t_node = self.glbs[record['glb']].pose(uid)
            q_frame, t_frame = record['frame']['quaternion'], record['frame']['position']
            q_offset, t_offset = record['node_offset']['quaternion'], record['node_offset']['position']
            self.assertLess(authoring.dist(authoring.add(authoring.q_rot(q_frame, t_offset), t_frame), t_node), 1e-6, uid)
            q = authoring.q_unit(authoring.q_mul(q_frame, q_offset))   # stored to 7 decimals
            self.assertGreater(abs(sum(x * y for x, y in zip(q, q_node))), 1 - 1e-12, uid)

    def test_only_the_bench_roots_turn_their_mesh(self):
        for uid, q in authoring.BENCH_BASES.items():
            self.assertEqual(self.sources[uid]['frame']['quaternion'], q, uid)
        turned = {u for u, r in self.sources.items() if r['node_offset']['quaternion'] != IDENTITY}
        self.assertEqual(turned, set(authoring.BENCH_BASES))

    def test_sources_are_the_fa02_instances_and_pending_ids(self):
        seen = {}
        for name, glb in self.glbs.items():
            for uid in glb.nodes:
                self.assertNotIn(uid, seen, f'{uid} is in {seen.get(uid)} and {name}')
                seen[uid] = name
        self.assertEqual(set(self.sources), set(seen))
        self.assertEqual(set(self.sources), {r['fa02_id'] for r in self.rows.values()})
        for uid, name in seen.items():
            self.assertEqual(self.sources[uid]['glb'], name, uid)
            self.assertEqual(self.sources[uid]['pending'], self.rows[self.sources[uid]['fa01']]['rule'] == 'pending', uid)

    def test_pending_glb_holds_the_pending_ids_no_model_supplies(self):
        pending = {u for u, r in self.rows.items() if r['rule'] == 'pending'}
        modelled = {u for name in idmap.MODEL_GLBS if name in self.glbs for u in self.glbs[name].nodes}
        self.assertEqual(set(self.glbs[authoring.PENDING_GLB.name].nodes), pending - modelled)
        for name in idmap.ACCEPTED_GLBS:
            self.assertFalse(set(self.glbs[name].nodes) & pending, name)

    def test_placeholders_bake_their_pose(self):
        poses = authoring.pending_members(self.rows)
        for uid, node in self.glbs[authoring.PENDING_GLB.name].nodes.items():
            extras = node['extras']
            self.assertEqual(extras['pose'], poses[uid] or 'fa01', uid)
            shift = authoring.godot_m(authoring.POSES[poses[uid]]) if poses[uid] else [0, 0, 0]
            self.assertLess(authoring.dist(node['translation'], authoring.add(extras['fa01_translation'], shift)), 1e-7, uid)
        self.assertEqual(sorted(u for u, p in poses.items() if p == 'pitch-eye'),
                         ['FA-220__001', 'FA-221__001', 'FA-222__001', 'H-12030__029', 'H-24070__013', 'H-24070__014',
                          'W-12__053', 'W-24__023', 'W-24__024'])
        self.assertEqual(sum(p == 'forefoot' for p in poses.values()), 28)

    def test_clips_keep_three_three_five_one(self):
        clips = {}
        for uid, record in self.sources.items():
            if idmap.fam(uid) == 'FA-607':
                clips.setdefault(record['harness'], []).append(idmap.num(uid))
        self.assertEqual({h: sorted(n) for h, n in clips.items()},
                         {'FA-606__001': [1, 2, 3], 'FA-606__002': [4, 5, 6],
                          'FA-605__001': [7, 8, 9, 10, 11], 'FA-606__003': [12]})


class AcceptedModels(unittest.TestCase):
    """A model GLB counts only once a reviewed commit lists it in
    ACCEPTED_MODEL_GLBS; until then every check ignores it."""

    def test_listed_models_are_model_glbs(self):
        self.assertLessEqual(set(idmap.ACCEPTED_MODEL_GLBS), set(idmap.MODEL_GLBS))

    def test_an_unlisted_model_glb_is_ignored(self):
        with tempfile.TemporaryDirectory() as folder:
            for name in idmap.FOOT_GLBS:
                os.symlink(idmap.FA02_OUTPUT / name, Path(folder) / name)
            os.symlink(authoring.PENDING_GLB, Path(folder) / 'foot-fa02-unaccepted.glb')
            self.assertEqual(idmap.ignored_glbs(folder), ['foot-fa02-unaccepted.glb'])
            self.assertIn('foot-fa02-unaccepted.glb', idmap.ignored_note(folder))
            self.assertEqual(set(idmap.load_fa02(output=folder)), set(idmap.load_fa02()))
            self.assertEqual([g.name for g in authoring.present_glbs(folder)], idmap.FOOT_GLBS)


class HolePairing(unittest.TestCase):
    """A 4-bolt pattern FA-02 turned 45° pairs as one turn, not a split."""

    def test_turned_pattern_pairs_as_a_turn(self):
        old = {f'H__{i:03d}': p for i, p in enumerate([(44, 0, 0), (0, 44, 0), (-44, 0, 0), (0, -44, 0)], 1)}
        new = {f'N__{i:03d}': p for i, p in enumerate([(31.1, 31.1, 0), (-31.1, 31.1, 0), (-31.1, -31.1, 0), (31.1, -31.1, 0)], 1)}
        pairs = idmap.assign(list(old), list(new), lambda s, t: idmap.dist(old[s], new[t]))
        self.assertEqual(len({round(d, 1) for _, d in pairs.values()}), 1, pairs)


if __name__ == '__main__':
    unittest.main()
