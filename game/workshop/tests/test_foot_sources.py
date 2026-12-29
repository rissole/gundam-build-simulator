"""FA-02 foot identity contracts (design/game/fa02-identity-switch-plan.md §8).

Runs fa02_identity_map.py --check (the pending-id contract since Phase 5:
the GLBs' ids keep their identity-map rows, and only the listed leg-owned
ids are still pending) and author_foot_sources.py --check, then checks
sources.json against the GLBs on its own: every frame origin lies inside its
part's bounds, frame · node_offset gives back the GLB node, every FA-02
instance is exactly one source, and pending.glb holds exactly the pending ids
no model GLB supplies yet. Continuity pins hold the build homes
(the kit-table three as moved with the table in Phase 4), the C01 cradle
receiver and the leg's foot dock within 5 mm of their FA-01 values, and the
bench actuators resting on their worktops. The pitch drive's clevis and pin
bores (08a) line up with the actuator's eyes, pins, keepers and bolts.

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

    def test_identity_contract_holds(self):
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


ASSETS = TOOLS.parent / 'assets'
MM5 = .005


class Continuity(unittest.TestCase):
    """The identity switch keeps the foot where the workshop expects it
    (plan §9 Phase 1): every value below is the pre-switch (FA-01) one, and the
    FA-02 data must stay within 5 mm of it."""
    # Build homes (world, m) and their turns, from main before the switch. The
    # ring, forefoot and adapter start on the kit table: Phase 4 moved them
    # 1.70 m with it (Revision 3.2 had left them off the table's moved end).
    # Phase 2 (08a) rests the ring and adapter on its top (0.86 -> 0.958 and
    # 1.12 -> 1.13 m; the ring had sunk 97 mm into it) and moves the adapter
    # 0.15 m along it (4.9 -> 4.75), its clevis D bracket clear of C01's empty
    # spreader bar as the ride steps down beside the jig. The forefoot's first
    # rail rests there too (0.86 -> 0.921 m; it had sunk 60 mm into the top).
    # The bench builds follow their benches into the Foot Bay (reorganise 2026-12-22).
    # The kit table and what rests on it stand 0.08 m further west (11.75 ->
    # 11.67): a walkway past the west clamp beam cylinder's horn (2026-12-23).
    HOMES = {'ring': ([11.67, 0.958, 2.75], None), 'forefoot': ([11.67, 0.921, 3.85], [0, 0, 0]),
             'adapter': ([11.67, 1.13, 4.75], None),
             'pitch': ([20.35, 0.86177, 4.3], [0, 0, 90])}
    # Preserve the FA-01 offsets from each working span when the row moves.
    # The extra top beyond stand H does not move the span centre.
    SPAN_HOMES = {'roll_drive': ('bench_3', 0, .86177, 0, [0, 0, 90]),
                  'toe_drive': ('bench_4', 0, .86177, 0, [0, 0, 90]),
                  'junction_box': ('bench_3', 1.12, .86, -.22, None)}
    # FA-01 source origins (foot-fa01.glb, the pitch pose overlay for FA-513__001)
    # of the frames that place the foot on its equipment: the build roots, the
    # C01 cradle and the adapter the leg docks on.
    FA01 = {'FA-200__001': [0, .9091, 0], 'FA-104__001': [-.44, .32, -1.76], 'FA-600__001': [.3, .535, -.8],
            'FA-201__001': [0, 1.085, 0], 'FA-103__001': [-.03, .77, -.37375],
            'FA-513__001': [-.54, .62536, -.748], 'FA-513__002': [.45686, .91625, .45]}
    CRADLE_RECEIVER = [14.07, 1.32, 4.92625]
    FOOT_DOCK = {'snap_position': [0, .8, -.7], 'receiver': [14.1, 3.05, 10.2]}

    @classmethod
    def setUpClass(cls):
        cls.sources = json.loads(authoring.SOURCES_JSON.read_text())['sources']
        cls.builds = {b['id']: b for name in ('foot-build-content.json', 'pitch-workshop.json')
                      for b in json.loads((ASSETS / name).read_text())['builds']}

    def test_build_homes_hold(self):
        layout = json.loads((ASSETS / 'workshop-layout.json').read_text())
        spans = {b['id']: b['span'] for b in layout['workshop']['parts_hall']['benches']}
        homes = self.HOMES.copy()
        for build, (bench, dx, y, dz, turn) in self.SPAN_HOMES.items():
            homes[build] = ([spans[bench]['x'] + dx, y, spans[bench]['z'] + dz], turn)
        for build, (home, turn) in homes.items():
            entry = self.builds[build]
            self.assertLess(authoring.dist(entry['home'], home), MM5, build)
            self.assertEqual(entry.get('home_rotation_degrees'), turn, build)
            self.assertIn(entry['base'], self.sources, build)

    def test_placing_frames_are_the_fa01_origins(self):
        for uid, origin in self.FA01.items():
            self.assertLess(authoring.dist(self.sources[uid]['frame']['position'], origin), MM5, uid)

    def test_c01_cradle_receiver_and_leg_foot_dock_hold(self):
        layout = json.loads((ASSETS / 'workshop-layout.json').read_text())
        receiver = layout['crane']['tasks']['foot_cradle']['receiver_pose']
        self.assertLess(authoring.dist(receiver['position'], self.CRADLE_RECEIVER), MM5)
        self.assertEqual(receiver['rotation_degrees'], [0, 0, 0])
        self.assertLess(authoring.dist(layout['foot_carrier']['receiver_pose']['position'], self.FOOT_DOCK['receiver']), MM5)
        slot = json.loads((ASSETS / 'leg-prototype-definitions.json').read_text())['assemblies']['left_leg']['slots']['foot']
        self.assertEqual(slot['pose_source'], 'FA-201__001')
        self.assertLess(authoring.dist(slot['snap_position'], self.FOOT_DOCK['snap_position']), MM5)

    def test_ring_and_adapter_rest_on_the_kit_table(self):
        """The 08a ring and adapter start on the kit table's 0.80 m top (they
        keep their frames, so their homes take their FA-02 undersides)."""
        layout = json.loads((ASSETS / 'workshop-layout.json').read_text())['foot_jig']['kit_table']
        top = layout['center'][1] + layout['size'][1] / 2
        for build in ('ring', 'adapter'):
            entry = self.builds[build]
            lo, hi = self.sources[entry['base']]['bounds']['local']
            bottom = entry['home'][1] + lo[1]
            self.assertTrue(top - 1e-4 <= bottom <= top + .005, f'{build}: bottom {bottom:.4f}')
            for k in (0, 2):
                half = layout['size'][k] / 2
                self.assertTrue(layout['center'][k] - half <= entry['home'][k] + lo[k] and
                                entry['home'][k] + hi[k] <= layout['center'][k] + half, f'{build} off the table')

    def test_bench_actuators_rest_on_their_worktops(self):
        """Each actuator root, placed at its home turned 90° about Z (local X
        up), rests on the 0.80 m worktop: never below it, at most 25 mm over."""
        for build in ('roll_drive', 'toe_drive', 'pitch'):
            entry = self.builds[build]
            lo, _ = self.sources[entry['base']]['bounds']['local']
            bottom = entry['home'][1] + lo[0]
            self.assertTrue(.8 - 1e-4 <= bottom <= .825, f'{build}: bottom {bottom:.4f}')


class HeelPadTargets(unittest.TestCase):
    """The heel pad's sleeve aim points (assembly-definitions.json, mirrored
    into right_heel_pad) sit on their own FA-02 sleeves' bores, in the pad's
    part frame, 11 mm under the pad."""

    def test_sleeve_targets_follow_their_fa02_sleeves(self):
        sys.path.insert(0, str(TOOLS))
        import foot_sources as fs
        slots = json.loads((ASSETS / 'assembly-definitions.json').read_text())['assemblies']['heel_pad']['slots']
        for sid, slot in slots.items():
            if not sid.startswith('sleeve_'):
                continue
            at = fs.to_frame('FA-302__001', fs.position(slot['pose_source']))
            self.assertLess(abs(slot['target'][0] - at[0]) + abs(slot['target'][2] - at[2]), .001, sid)


class PitchMountBores(unittest.TestCase):
    """The 08a clevises and pins carry the pitch actuator's eyes (plan §2,
    Phase 2; it replaces the retired FA-01 pitch_interface_test): each
    clevis's two Ø50 ear bores and its eye pin share one line through the
    actuator's eye, the pin's shank runs in them with under 0.5 mm of play,
    and the keeper screw and clevis bolts sit on their taps and holes, B's
    bolts on its ring taps too. Foot mm; 0.1 mm."""
    TOL = .1

    @classmethod
    def setUpClass(cls):
        import foot_sources as fs
        cls.fs = fs

    def holes(self, uid):
        """[(point, unit axis, diameter)] in foot mm."""
        return [(idmap.foot_mm(h[:3]), idmap.unit(idmap.foot_mm(h[3:6])), h[6] * 1000) for h in self.fs.record(uid)['holes']]

    def off_line(self, point, origin, axis):
        d = idmap.sub(point, origin)
        along = idmap.dot(d, axis)
        return idmap.length(idmap.sub(d, idmap.mul(axis, along)))

    def assert_on_hole(self, fastener, holes, what):
        seat, axis = idmap.foot_mm(self.fs.seat(fastener)), idmap.unit(idmap.foot_mm(self.fs.axis(fastener)))
        hits = [h for h in holes if self.off_line(seat, h[0], h[1]) < self.TOL and abs(abs(idmap.dot(axis, h[1])) - 1) < 1e-6]
        self.assertEqual(len(hits), 1, f'{fastener} on {what}: {hits}')

    def test_clevis_bores_carry_the_eyes_pins_keepers_and_bolts(self):
        fs = self.fs
        eyes = {1: fs.ACTUATORS['P']['base_eye'], 2: fs.ACTUATORS['P']['rod_eye']}
        for n, eye in eyes.items():
            clevis, pin, keeper = f'FA-220__{n:03d}', f'FA-221__{n:03d}', f'FA-222__{n:03d}'
            holes = self.holes(clevis)
            bores = [h for h in holes if abs(h[2] - 50) < .01]
            self.assertEqual(len(bores), 2, clevis)
            line, axis = bores[0][0], bores[0][1]
            self.assertLess(self.off_line(bores[1][0], line, axis), self.TOL, clevis)
            self.assertLess(self.off_line(idmap.foot_mm(eye), line, axis), self.TOL, f'{clevis} off the eye')
            # The pin lies along its frame's X axis, through the bores.
            pin_x = idmap.unit(idmap.foot_mm(fs.rotate(fs.quaternion(pin), [1, 0, 0])))
            self.assertAlmostEqual(abs(idmap.dot(pin_x, axis)), 1, 6, pin)
            self.assertLess(self.off_line(idmap.foot_mm(fs.position(pin)), line, axis), self.TOL, pin)
            # Its shank (the vertices past the head, towards the far end).
            lo, hi = fs.bounds_local(pin)
            shank = max((p[1] ** 2 + p[2] ** 2) ** .5 for t in fs.frame_triangles(pin) for p in t if p[0] > lo[0] + .01) * 1000
            self.assertTrue(25 - .5 < shank <= 25, f'{pin} shank r {shank:.2f} in a Ø50 bore')
            # The keeper screw on the clevis's keeper tap, through the keeper.
            (screw, washer), = fs.stacks(keeper)
            self.assert_on_hole(screw, [h for h in holes if abs(h[2] - 12.4) < .01], clevis + ' keeper tap')
            self.assert_on_hole(screw, self.holes(keeper), keeper)
            for bolt, _ in fs.stacks(clevis):
                self.assert_on_hole(bolt, [h for h in holes if abs(h[2] - 26) < .01], clevis + ' bolt holes')
        for bolt, _ in fs.stacks('FA-220__002'):
            self.assert_on_hole(bolt, [h for h in self.holes('FA-200__001') if abs(h[2] - 24) < .01], 'FA-200 ring taps')


class PendingIdContract(unittest.TestCase):
    """After Phase 5 (every model GLB accepted) the identity map is the id
    contract (plan §1): a model id can't change, appear or vanish without a
    deliberate map change, and the ids still pending are listed."""

    @classmethod
    def setUpClass(cls):
        cls.rows = idmap.read_map()
        cls.fa02 = idmap.load_fa02()

    def test_only_the_leg_owned_flange_set_is_still_pending(self):
        self.assertEqual(idmap.STILL_PENDING, {f'H-36090__{n:03d}' for n in range(1, 5)} | {f'W-36__{n:03d}' for n in range(21, 25)})
        self.assertEqual(set(idmap.ACCEPTED_MODEL_GLBS), set(idmap.MODEL_GLBS))
        self.assertEqual(set(authoring.Glb(authoring.PENDING_GLB).nodes), idmap.STILL_PENDING)

    def test_the_contract_refuses_a_changed_id(self):
        idmap.contract(self.rows, self.fa02)
        renamed = dict(self.fa02)
        renamed['FA-230__007'] = dict(renamed.pop('FA-230__006'), id='FA-230__007')
        dropped = {u: r for u, r in self.fa02.items() if u != 'FA-220__003'}
        modelled = dict(self.fa02, **{'W-36__021': dict(self.fa02['W-24__011'], id='W-36__021', glb='foot-fa02-hardware.glb')})
        moved = dict(self.fa02, **{'FA-230__001': dict(self.fa02['FA-230__001'], glb='foot-fa02-core.glb')})
        for case, fa02 in (('renamed', renamed), ('dropped', dropped), ('newly modelled', modelled), ('moved', moved)):
            with self.assertRaises(AssertionError, msg=case):
                idmap.contract(self.rows, fa02)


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
