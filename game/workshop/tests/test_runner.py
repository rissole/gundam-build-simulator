"""Runner contracts: tiny Python subprocesses, never recursive game suites."""
import contextlib
import heapq
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

TOOLS = Path(__file__).resolve().parents[1] / 'tools'
sys.path.insert(0, str(TOOLS))
import regression_support as runner
from test_inventory import ROUTINE, DIAGNOSTIC, CUE_WALKS


class RunnerTests(unittest.TestCase):
    def test_workflow_names_each_block_once(self):
        # A doubled block makes GitHub refuse the whole file, and the scheduled runs just stop.
        for path in (TOOLS.parents[2]/".github/workflows").glob("*.yml"):
            keys = [line for line in path.read_text().splitlines() if re.match(r" {0,2}[a-z_-]+:", line)]
            self.assertEqual(sorted(set(keys)), sorted(keys), path.name)

    def test_explicit_inventory_and_unclassified_failure(self):
        self.assertFalse(set(ROUTINE) & set(DIAGNOSTIC))
        self.assertEqual(set(runner.cases()), set(ROUTINE))
        self.assertEqual(set(runner.cases(True)), set(DIAGNOSTIC))
        cases = runner.discovered_cases()
        cases['unclassified_test'] = runner.Case([])
        with patch.object(runner, 'discovered_cases', return_value=cases):
            with self.assertRaisesRegex(ValueError, 'unclassified_test'):
                runner.cases()
        with patch.object(runner, 'discovered_cases', return_value={}):
            with self.assertRaisesRegex(ValueError, 'missing='):
                runner.cases()

    def test_every_section_runs_its_source_from_a_fresh_start(self):
        from test_inventory import SECTIONS
        available = runner.cases()
        self.assertEqual(len(ROUTINE), len(set(ROUTINE)))
        for source, sections in SECTIONS.items():
            self.assertIn(source, sections)
            self.assertGreater(len(sections), 1)
            self.assertEqual(len(sections), len(set(sections.values())))
            script = 'tests/' + source + '.gd'
            code = (runner.PROJECT / script).read_text()
            for name, section in sections.items():
                self.assertEqual(available[name].arguments, ['--script', script, '--', '--part=' + section])
                self.assertEqual(available[name].timeout, available[source].timeout)
                self.assertEqual(available[name].lean, available[source].lean)
                self.assertTrue('"' + section + '"' in code or 'section(' in code, name)

    def test_trip_groups_use_disjoint_picker_ranges(self):
        from test_inventory import TRIPS, TRIP_GROUPS
        order = list(runner.stage_order())
        self.assertTrue(TRIP_GROUPS)
        self.assertEqual(list(TRIPS.values()), list(TRIP_GROUPS))
        stages = [stage for group in TRIP_GROUPS for stage in group]
        self.assertEqual(stages, [stage for stage in order if stage in stages])
        cases = runner.cases()
        for name, group in TRIPS.items():
            self.assertEqual(cases[name].stage, group[0])
            self.assertEqual(cases[name].arguments[3:5], [group[0], group[-1]])

    def test_known_contacts_identify_one_trip_and_obstacle(self):
        from test_inventory import TRIP_GROUPS
        registered = {stage for group in TRIP_GROUPS for stage in group}
        rows = json.loads((runner.PROJECT / 'tests/trip_contacts.json').read_text())
        keys = set()
        for row in rows:
            key = tuple(row[field] for field in ('stage', 'trip', 'phase', 'obstacle'))
            self.assertIn(row['stage'], registered)
            self.assertTrue(all(key))
            self.assertNotIn(key, keys)
            self.assertGreaterEqual(row['depth_m'], 0)
            keys.add(key)

    def test_cue_sections_cover_every_objective(self):
        from test_inventory import CUE_CASES
        for name, (base, first, stop) in CUE_CASES.items():
            self.assertIn(base, CUE_WALKS)
            self.assertLess(first, stop)
            if name != base:
                self.assertTrue(any(b == base and previous == first for b, _, previous in CUE_CASES.values()))
            if stop != 9999:
                self.assertTrue(any(b == base and following == stop for b, following, _ in CUE_CASES.values()))

    def test_every_stage_has_its_pages_walked(self):
        """Orientation has its own manual and tests (orientation_test); `complete` has no pages.
        The left shoulder is written from the right one's pages, on the same stand: the right
        stage is walked in full, and one left stage shows that the copy works."""
        walked = {walk.split(':')[0] for walk in CUE_WALKS.values()}
        stages = set(runner.stage_order())
        copies = {stage for stage in stages if stage.startswith('left_chest_')}
        self.assertLessEqual({stage.removeprefix('left_') for stage in copies}, walked)
        self.assertTrue(copies & walked or not copies)
        self.assertEqual(stages - {'orientation', 'complete'}, walked | copies)
        for stage in walked:
            # A split page must cover every row once, including future
            # rows after the last split. Page numbers start at 1, rows at 0.
            spans = []
            for walk in CUE_WALKS.values():
                fields = walk.split(':')
                if fields[0] != stage:
                    continue
                self.assertIn(len(fields), (1, 3, 4, 6), walk)
                first, last = map(int, fields[1:3]) if len(fields) > 1 else (1, 9999)
                if len(fields) == 4:
                    self.assertEqual(runner.recipe_bases().get(fields[3]), stage, walk)
                start, end = 0, 9999
                if len(fields) == 6:
                    self.assertEqual(runner.recipe_bases().get(fields[3], fields[3]), stage, walk)
                    start, end = map(int, fields[4:])
                    self.assertTrue(0 <= start < end <= 9999, walk)
                    self.assertTrue(first == last or end == 9999, walk)
                self.assertLessEqual(first, last, walk)
                spans.append(((first, start), (last + 1, 0) if end == 9999 else (last, end)))
            spans.sort()
            self.assertEqual([lo for lo, _ in spans], [(1, 0)] + [hi for _, hi in spans[:-1]], stage)
            self.assertGreaterEqual(spans[-1][1], (10000, 0), stage)

    def test_diagnostics_require_names_and_cannot_enter_routine(self):
        for script, args in [('run_diagnostics.py', []),
                             ('run_regressions.py', ['--only', DIAGNOSTIC[0]]),
                             ('run_diagnostics.py', ['--all'])]:
            result = subprocess.run([sys.executable, '-B', str(TOOLS / script), *args],
                                    capture_output=True, text=True, timeout=5)
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
            self.assertNotIn('REGRESSION_OUTPUT', result.stdout)

    def test_warning_is_once_and_does_not_change_success(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            budget = runner.RuntimeBudget(100)
            self.assertFalse(budget.check(160))
            self.assertTrue(budget.check(161))
            self.assertFalse(budget.check(200))
        self.assertEqual(output.getvalue().count('WARNING:'), 1)
        self.assertIn('Improve slow tests', output.getvalue())
        self.assertTrue(runner.assess(runner.Case([]), 'PASS 1 checks', 0, False)[0])

    def test_missing_imports_do_not_trigger_implicit_editor_run(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(runner, 'PROJECT', Path(folder)), \
             patch.object(runner, 'cases', return_value={'scene': runner.Case([])}), \
             patch.object(runner, 'run_pool') as pool, \
             patch.object(sys, 'argv', ['run_regressions.py', '--full']), contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as error:
                runner.main()
            self.assertEqual(error.exception.code, 2)
            pool.assert_not_called()

    def test_failure_gates(self):
        case = runner.Case([])
        for output, code, timed_out in [('PASS 0 checks', 0, False), ('FAIL 1 checks', 0, False),
                                        ('SCRIPT ERROR: broken\nPASS 1 checks', 0, False),
                                        ('ERROR: broken\nPASS 1 checks', 0, False),
                                        ('PASS 1 checks', 1, False),
                                        ('PASS 1 checks', 0, True), ('', 0, False)]:
            self.assertFalse(runner.assess(case, output, code, timed_out)[0])

    def test_empty_python_discovery_is_not_success(self):
        self.assertFalse(runner.assess(runner.Case([], 'python'), 'Ran 0 tests in 0.001s\nOK', 0, False)[0])

    def test_pool_uses_real_exit_status_and_warns_without_killing(self):
        cases = {'okay': runner.Case(['-c', "print('Ran 1 test in 0.001s'); print('OK')"], 'python'),
                 'bad': runner.Case(['-c', "print('Ran 1 test in 0.001s'); print('OK'); raise SystemExit(1)"], 'python')}
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            budget = runner.RuntimeBudget(time.monotonic() - 61)
            results = runner.run_pool(list(cases), cases, Path(folder), 2, 3, budget)
            self.assertTrue(budget.warned)
            self.assertTrue(results[0]['passed'])
            self.assertFalse(results[1]['passed'])
            self.assertEqual(len(json.loads((Path(folder) / 'results.json').read_text())['cases']), 2)

    def test_stalled_pass_fails(self):
        case = runner.Case(['-c', "import time; print('Ran 1 test in 0.001s', flush=True); print('OK', flush=True); time.sleep(2)"], 'python')
        with tempfile.TemporaryDirectory() as folder, patch.object(runner, 'SUMMARY_GRACE', .05), contextlib.redirect_stdout(io.StringIO()):
            result = runner.run_pool(['stalled'], {'stalled': case}, Path(folder), 1, 3)[0]
        self.assertFalse(result['passed'])
        self.assertNotEqual(result['exit_code'], 0)

    def test_changed_inputs_fail_main(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(runner, 'PROJECT', Path(folder)), \
             patch.object(runner, 'cases', return_value={'fake': runner.Case([], 'python')}), \
             patch.object(runner, 'fingerprints', side_effect=[{'a': 'before'}, {'a': 'after'}]), \
             patch.object(runner, 'run_pool', return_value=[{'name': 'fake', 'seconds': 0, 'passed': True}]), \
             patch.object(sys, 'argv', ['run_regressions.py', '--full']), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(runner.main(), 1)
            report = json.loads(next((Path(folder) / 'verification').glob('*/results.json')).read_text())
            self.assertFalse(report['inputs_unchanged'])
            self.assertFalse(report['passed'])

    def test_shards_cover_every_case_once(self):
        available = runner.cases()
        names = list(available)
        parts = [runner.shard_of(names, available, f'{index}/5') for index in range(1, 6)]
        self.assertEqual(sorted(name for part in parts for name in part), sorted(names))
        # Dealt out by time, the staged saves a part makes counted: no part has more than one long case over another.
        seconds = runner.case_seconds()
        loads = [load for _, load in runner.dealt(names, available, 5)]
        self.assertLessEqual(max(loads) - min(loads), max(seconds[name] for name in names if name in seconds))
        for bad in ('0/5', '6/5', '5', 'a/b'):
            with self.assertRaises(ValueError):
                runner.shard_of(names, available, bad)

    def simulated(self, pending, seconds, workers=4):
        """The pool with shared saves: when the last job ends. Every save counts
        as published at the end of the job that writes it."""
        active, ready, now = [], {''}, 0.0
        while pending or active:
            while len(active) < workers:
                job = next((j for j in pending if j[1] and j[1] in ready), None) or next((j for j in pending if not j[1]), None)
                if not job:
                    break
                pending.remove(job)
                name, stage, makes = job
                heapq.heappush(active, (now + seconds.get(name, 40 if stage or makes else 5), name, makes))
            self.assertTrue(active, pending)
            now, _, made = heapq.heappop(active)
            ready.update(made)
        return now

    def test_parts_and_saves_fit_githubs_time(self):
        # tests.yml: one job makes the staged saves, 32 parts then start from them.
        available = runner.cases()
        seconds = runner.case_seconds()
        with tempfile.TemporaryDirectory() as empty:
            stages = list(dict.fromkeys(case.stage for case in available.values() if case.stage))
            self.assertLessEqual(self.simulated(runner.StageFixtures(Path(empty), stages).jobs(), seconds, workers=3), 13 * 60)
        for names, charged in runner.dealt(list(available), available, 32, saves_made=True):
            ordered = sorted(names, key=lambda n: -seconds.get(n, float('inf')))
            work = sum(seconds.get(n, 40 if available[n].stage else 5) for n in names)
            self.assertAlmostEqual(work, charged)
            self.assertLessEqual(self.simulated([(n, '', [n] if available[n].stage else []) for n in ordered], seconds), 13 * 60, names)

    def test_trimmed_saves_never_hide_a_failed_setup_job(self):
        # GitHub keeps these for its next run: a save from a failed or cut-off job would skip that job there.
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            root = Path(folder) / 'saves'
            self.assertEqual(runner.trim_saves(root), ('none', 0))
            fixtures = runner.StageFixtures.prepare(root, 'new', ['foot', 'pelvis', 'backpack'], {})
            (root / 'old').mkdir()
            (root / 'made.txt').write_text('new\n')
            write = lambda stage, code: runner.Case(['-c', f"open({str(fixtures.folder / (stage + '.json'))!r}, 'w').close(); "
                                                     f"print('Ran 1 test in 0.001s'); print('OK'); raise SystemExit({code})"], 'python')
            jobs = {'good': write('foot', 0), 'bad': write('pelvis', 1)}
            with patch.object(runner.StageFixtures, 'jobs', return_value=[('good', '', ['foot']), ('bad', '', ['pelvis'])]), \
                 patch.object(runner.StageFixtures, 'case', side_effect=lambda: jobs.pop(next(iter(jobs)))):
                results = runner.run_pool([], {}, Path(folder), 1, None, None, fixtures)
            self.assertEqual([row['passed'] for row in results], [True, False])
            self.assertTrue(fixtures.ready('pelvis'))
            self.assertEqual(runner.trim_saves(root), ('new', 1))
            self.assertEqual([fixtures.ready(stage) for stage in ('foot', 'pelvis')], [True, False])
            self.assertFalse((root / 'old').exists())
            self.assertEqual(runner.trim_saves(root), ('new', 1))
            # Cut off before any job ended: nothing it was making counts.
            fixtures.unproven(['foot'])
            self.assertEqual(runner.trim_saves(root), ('new', 0))

    def test_a_case_without_its_save_fails_at_once(self):
        with tempfile.TemporaryDirectory() as folder:
            available = {'late': runner.Case([], stage='backpack')}
            fixtures = runner.StageFixtures(Path(folder) / 'saves', ['backpack'])
            result, = runner.run_pool(['late'], available, Path(folder), 1, None, None, fixtures, saves_made=True)
            self.assertFalse(result['passed'])
            self.assertIn('backpack', result['errors'][0])

    def test_shards_keep_cases_of_one_staged_save_together(self):
        case = lambda stage='': runner.Case([], stage=stage)
        available = {'long': case(), 'late_a': case('right_leg_dock'), 'late_b': case('right_leg_dock')}
        seconds = {'long': 90.0, 'late_a': 20.0, 'late_b': 20.0, 'stage_fixtures': 40.0, 'stage_fixtures_late': 40.0}
        parts = [runner.shard_of(list(available), available, f'{index}/2', seconds) for index in (1, 2)]
        self.assertEqual(parts, [['long'], ['late_a', 'late_b']])

    def test_lean_meshes_except_full_mesh_cases(self):
        from test_inventory import FULL_MESHES
        routine = runner.cases()
        self.assertTrue(FULL_MESHES and all(not routine[name].lean for name in FULL_MESHES))
        self.assertTrue(all(case.lean for name, case in routine.items() if name not in FULL_MESHES))
        self.assertTrue(all(not case.lean for case in runner.cases(True).values()))
        self.assertTrue(runner.StageFixtures(Path('.'), []).case().lean)
        probe = "import os; print('Ran 1 test in 0.001s'); print('OK'); raise SystemExit(os.environ['%s'] != '%s')"
        cases = {'lean': runner.Case(['-c', probe % (runner.LEAN_ENV, '1')], 'python', lean=True),
                 'full': runner.Case(['-c', probe % (runner.LEAN_ENV, '0')], 'python')}
        with tempfile.TemporaryDirectory() as folder, patch.dict('os.environ', {runner.LEAN_ENV: '1'}), \
             contextlib.redirect_stdout(io.StringIO()):
            results = runner.run_pool(list(cases), cases, Path(folder), 2, 5)
        self.assertTrue(all(r['passed'] for r in results), results)

    def test_longest_cases_start_first_with_history(self):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            root = Path(folder)
            started = root / 'started.txt'
            probe = "open(%r, 'a').write('%s\\n'); print('Ran 1 test in 0.001s'); print('OK')"
            cases = {name: runner.Case(['-c', probe % (str(started), name)], 'python') for name in ['a', 'b', 'c', 'd']}
            for old, report in [('regressions-20260101T000000.000000Z', {'seconds': 9, 'cases': [{'name': 'a', 'seconds': 1}]}),
                                ('regressions-20260102T000000.000000Z', {'seconds': 9, 'cases': [{'name': 'a', 'seconds': 1}, {'name': 'b', 'seconds': 5}, {'name': 'c', 'seconds': 3}]}),
                                ('regressions-20260103T000000.000000Z', {'cases': []})]:
                (root / old).mkdir()
                (root / old / 'results.json').write_text(json.dumps(report))
            expected = runner.expected_seconds(root)
            self.assertEqual(expected, {'a': 1.0, 'b': 5.0, 'c': 3.0})
            results = runner.run_pool(list(cases), cases, root, 1, 5, None, None, expected)
            self.assertEqual(started.read_text().split(), ['d', 'b', 'c', 'a'])
            self.assertEqual([r['name'] for r in results], ['a', 'b', 'c', 'd'])

    def test_expected_times_merge_across_only_runs(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for old, report in [('regressions-20260101T000000.000000Z', {'seconds': 9, 'cases': [{'name': 'a', 'seconds': 1}, {'name': 'b', 'seconds': 5}, {'name': 'c', 'seconds': 3}]}),
                                ('regressions-20260102T000000.000000Z', {'seconds': 2, 'cases': [{'name': 'a', 'seconds': 7}]})]:
                (root / old).mkdir()
                (root / old / 'results.json').write_text(json.dumps(report))
            self.assertEqual(runner.expected_seconds(root), {'a': 7.0, 'b': 5.0, 'c': 3.0})
            self.assertEqual(runner.expected_seconds(root, runs=1), {'a': 7.0})

    def test_fixture_key_ignores_suites_and_tools(self):
        base = {'game/workshop/scripts/a.gd': '1', 'game/workshop/tests/kit/harness.gd': '2',
                'game/workshop/tests/b_test.gd': '3', 'game/workshop/tools/c.py': '4'}
        key = runner.fixture_key(base)
        self.assertEqual(key, runner.fixture_key({**base, 'game/workshop/tests/b_test.gd': 'x', 'game/workshop/tools/c.py': 'y'}))
        self.assertNotEqual(key, runner.fixture_key({**base, 'game/workshop/scripts/a.gd': 'x'}))
        self.assertNotEqual(key, runner.fixture_key({**base, 'game/workshop/tests/kit/harness.gd': 'x'}))
        self.assertNotEqual(key, runner.fixture_key(base, 'Godot 4.8'))
        self.assertNotEqual(key, runner.fixture_key({**base, 'game/workshop/scenes/workshop.tscn': '5'}))

    def test_stage_walk_is_shared_between_setup_jobs(self):
        with tempfile.TemporaryDirectory() as folder:
            fixtures = runner.StageFixtures(Path(folder), ['foot', 'right_leg_build', 'right_knee_axle'])
            self.assertEqual(fixtures.jobs(), [
                ('stage_fixtures', '', ['foot', 'left_leg_build']),
                ('stage_fixtures_leg', 'left_leg_build', ['left_leg_dock']),
                ('stage_fixtures_late', 'left_leg_dock', ['right_leg_build']),
                ('stage_fixtures_right_knee_axle', 'right_leg_build', ['right_knee_axle'])])
            # The last stages alone still need every walk before theirs.
            fixtures = runner.StageFixtures(Path(folder), ['complete'])
            jobs = fixtures.jobs()
            self.assertEqual(jobs[0][1], '')
            self.assertEqual(jobs[-1][2], ['complete'])
            for previous, current in zip(jobs, jobs[1:]):
                self.assertEqual(previous[2], [current[1]])
                self.assertEqual(runner.FIXTURE_HANDOVERS[current[1]], current[0])
            (Path(folder) / 'backpack.json').write_text('{}')
            self.assertEqual(fixtures.jobs(), [(runner.FIXTURE_HANDOVERS['backpack'], '', ['head_frame']),
                                              *[j for j in jobs if j[1] and runner.stage_order().index(j[1]) >= runner.stage_order().index('head_frame')]])
            fixtures = runner.StageFixtures(Path(folder), ['foot', 'right_leg_build', 'right_knee_axle'])
            for stage in ('foot', 'left_leg_dock', 'right_leg_build'):
                (Path(folder) / (stage + '.json')).write_text('{}')
            self.assertEqual(fixtures.jobs(), [('stage_fixtures_right_knee_axle', '', ['right_knee_axle'])])

    def test_staged_cases_wait_for_their_fixture(self):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            root = Path(folder)
            (root / 'fixtures' / 'stale').mkdir(parents=True)
            (root / 'fixtures' / 'stale' / 'pelvis.json').write_text('{}')
            fixtures = runner.StageFixtures.prepare(root / 'fixtures', 'key', ['pelvis'])
            self.assertTrue((root / 'fixtures' / 'stale').exists())
            self.assertEqual(fixtures.missing(), ['pelvis'])
            saved = fixtures.folder / 'pelvis.json'
            # The setup job writes the save after a pause; the staged case checks it exists when it starts.
            setup = runner.Case(['-c', f"import os, time; time.sleep(.3); os.makedirs({str(fixtures.folder)!r}, exist_ok=True); open({str(saved)!r}, 'w').write('{{}}'); print('Ran 1 test in 0.001s'); print('OK')"], 'python')
            staged = runner.Case(['-c', f"import os; assert os.path.exists({str(saved)!r}); assert os.environ['{runner.FIXTURE_ENV}'] == {str(fixtures.folder)!r}; print('Ran 1 test in 0.001s'); print('OK')"], 'python', stage='pelvis')
            plain = runner.Case(['-c', "print('Ran 1 test in 0.001s'); print('OK')"], 'python')
            with patch.object(runner.StageFixtures, 'case', return_value=setup):
                results = runner.run_pool(['staged', 'plain'], {'staged': staged, 'plain': plain}, root, 3, 5, None, fixtures)
            self.assertEqual([r['name'] for r in results], [runner.FIXTURE_JOB, 'staged', 'plain'])
            self.assertTrue(all(r['passed'] for r in results), results)
            # Saves that exist are reused: no setup job.
            with contextlib.redirect_stdout(io.StringIO()):
                again = runner.run_pool(['staged'], {'staged': staged}, root, 1, 5, None, runner.StageFixtures.prepare(root / 'fixtures', 'key', ['pelvis']))
            self.assertEqual([r['name'] for r in again], ['staged'])

    def test_failed_setup_blocks_chain_but_unrelated_work_runs(self):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            fixtures = runner.StageFixtures.prepare(Path(folder) / 'fixtures', 'key', ['complete'])
            failing = runner.Case(['-c', 'raise SystemExit(1)'], 'python')
            plain = runner.Case(['-c', "print('Ran 1 test in 0.001s'); print('OK')"], 'python')
            cases = {'late': runner.Case([], stage='complete'), 'plain': plain}
            with patch.object(runner.StageFixtures, 'case', return_value=failing):
                results = runner.run_pool(list(cases), cases, Path(folder), 2, 5, None, fixtures)
            self.assertFalse(results[0]['passed'])
            self.assertTrue(results[-1]['passed'])
            self.assertTrue(all(r['blocked_by'] == 'stage_fixtures' for r in results[1:-1]))
            self.assertFalse((Path(folder) / 'late.log').exists())

    def test_late_manual_change_preserves_earlier_keys(self):
        hashes = {"game/workshop/tests/kit/stage_recipes.gd": "x"}
        keys = runner.boundary_keys(hashes, "engine")
        read = Path.read_text
        def edit(path):
            text = read(path)
            if path.name != "manual-chapters.json":
                return text
            data = json.loads(text)
            next(row for row in data["chapters"] if row["id"] == "core")["steps"].reverse()
            return json.dumps(data)
        with patch.object(Path, "read_text", edit):
            changed = runner.boundary_keys(hashes, "engine")
        self.assertEqual(keys["pelvis"], changed["pelvis"])
        self.assertNotEqual(keys["core"], changed["core"])
        self.assertNotEqual(keys["complete"], changed["complete"])

    def test_booster_walk_saves_its_trip_start_without_rewinding(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'booster_turnover.json').touch()
            bell = runner.StageFixtures(root, ['booster_bell', 'booster_bell_wall'])
            job = runner.FIXTURE_HANDOVERS['booster_turnover']
            made = ['booster_bell', 'booster_bell_wall', 'booster_frame_second']
            self.assertEqual(bell.jobs(), [(job, '', made)])
            # An explicit trip request does not duplicate the extra save.
            self.assertEqual(runner.StageFixtures(root, made).jobs(), bell.jobs())
            # Resuming closer to the bell must never replay either engine.
            (root / 'booster_covers_second.json').touch()
            self.assertEqual(bell.jobs(), [(job, '', bell.stages)])
            (root / 'booster_frame_second.json').touch()
            self.assertEqual(runner.StageFixtures(root, ['booster_frame_second']).jobs(), [])
            self.assertEqual(bell.jobs(), [(job, '', bell.stages)])

    def test_head_snapshots_share_one_ordered_walk(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "head_frame.json").touch()
            saves = runner.StageFixtures(Path(folder), ["head_frame_p8", "head_frame_p5"])
            self.assertEqual(saves.jobs(), [("stage_fixtures_head_frame", "", ["head_frame_p5", "head_frame_p8"])])

    def test_late_stand_pages_use_the_boundary_walk(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "head_bridge.json").touch()
            saves = runner.StageFixtures(root, ["head_face_p8", "head_power_p3", "head_face_p2"])
            self.assertEqual(saves.jobs(), [("stage_fixtures_finish_head", "",
                              ["head_face", "head_power", "head_face_p2", "head_face_p8", "head_power_p3"])])
            (root / "head_face.json").touch()
            self.assertIn(("stage_fixtures_head_face", "", ["head_face_p2", "head_face_p8"]), saves.jobs())

    def test_missing_output_is_a_setup_failure(self):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            fixtures = runner.StageFixtures(Path(folder), ['foot'])
            empty = runner.Case(['-c', "print('Ran 1 test in 0.001s'); print('OK')"], 'python')
            with patch.object(runner.StageFixtures, 'case', return_value=empty):
                result, = runner.run_pool([], {}, Path(folder), 1, 5, fixtures=fixtures)
            self.assertFalse(result['passed'])
            self.assertIn('foot', result['errors'][0])

    def test_reuse_only_compatible_boundaries(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            old = runner.StageFixtures.prepare(root, 'old', [], {'foot':'1', 'pelvis':'2'})
            for stage in ('foot', 'pelvis'):
                (old.folder / (stage + '.json')).write_text('{}')
            new = runner.StageFixtures.prepare(root, 'new', ['foot','pelvis'], {'foot':'1','pelvis':'3'})
            self.assertEqual(new.missing(), ['pelvis'])
            self.assertTrue(old.ready('pelvis'))

    def test_recipe_changes_keep_boundaries_and_presentation_keeps_all(self):
        path = 'game/workshop/tests/kit/stage_recipes.gd'
        keys = runner.boundary_keys({path:'1'}, 'godot')
        edited = runner.boundary_keys({path:'2'}, 'godot')
        self.assertEqual(keys['pelvis'], edited['pelvis'])
        self.assertNotEqual(keys['pelvis_flight'], edited['pelvis_flight'])
        self.assertEqual(keys, runner.boundary_keys({path:'1', 'game/workshop/scripts/stage_picker.gd':'x'}, 'godot'))

    def test_edit_plan_keeps_page_and_mechanism_work_separate(self):
        import test_plan
        cases = runner.cases()
        for names in test_plan.BEHAVIOR.values():
            self.assertFalse(set(names) - cases.keys())
        plan, _, _ = test_plan.select(['game/workshop/assets/chest/chest-build.json'], cases, {})
        self.assertIn('test_pages', plan)
        self.assertFalse(any(cases[name].stage for name in plan))
        plan, _, _ = test_plan.select(['game/workshop/scripts/seat_work.gd'], cases, {})
        self.assertIn('hand_motion_test', plan)
        self.assertIn('seat_reel_test', plan)


class JoinTests(unittest.TestCase):
    def test_sources_only_need_no_ownership_probe(self):
        from join_branch import ownership
        self.assertEqual(ownership(["game/workshop/scripts/workshop.gd",
                                    "game/workshop/assets/manual-chapters.json"]), set())

    def test_identity_and_conflicting_additions(self):
        from join_lists import join
        path = "game/workshop/tools/look_places.json"
        empty = '{"places":[]}'
        first = '{"places":[{"id":"a"}]}'
        second = '{"places":[{"id":"b"}]}'
        self.assertEqual(json.loads(join(path, empty, first, first)), json.loads(first))
        self.assertEqual(len(json.loads(join(path, empty, first, second))["places"]), 2)
        with self.assertRaises(ValueError):
            join(path, empty, first, '{"places":[{"id":"a","title":"changed"}]}')

    def test_additions_to_one_group_and_one_mapping(self):
        from join_lists import join_inventory, inventory
        base = "ROUTINE = (\n    'a',\n)\nSTAGED = {\n}\n"
        def add(k):
            return base.replace("'a',", "'a', '"+k+"',").replace("}", "    '"+k+"': 'foot',\n}")
        joined = inventory(join_inventory(base, add("b"), add("c")))
        self.assertEqual(list(joined["ROUTINE"][1]), ["a", "b", "c"])
        self.assertEqual(joined["STAGED"][1], {"b": "foot", "c": "foot"})
        with self.assertRaises(ValueError):
            join_inventory(add("b"), add("c"), add("d"))

    def test_checklist_section_identity(self):
        from join_lists import join
        path = "design/game/robot-workshop-playtest-checklist.md"
        base = "# Review\n"
        first, second = "## Left\nA\n", "## Right\nB\n"
        self.assertEqual(join(path, base, base+first, base+second), base+first+second)
        with self.assertRaises(ValueError):
            join(path, base, base+first, base+first+"C\n")


if __name__ == '__main__':
    unittest.main()
