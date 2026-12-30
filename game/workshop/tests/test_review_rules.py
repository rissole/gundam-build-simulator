"""Tier-1 review rules (tools/review_rules.py) on the shipped data, and the
rules themselves catching what they exist to catch.

- Every manual page has a goal and an objective the game can show, and names
  existing slots, parts, assemblies and machines; the stages, chapters and
  build_stages.gd name existing things.
- The player-text rules pass against tests/player_text_exceptions.json: a new
  hit fails, and so does an exception no longer hit (drop it), so the file
  only shrinks. Axis words have their own zero-tolerance test
  (test_player_text_axes).
"""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from generated_text import same_text  # noqa: E402
import player_text  # noqa: E402
import review_rules as rules  # noqa: E402


def hits(text, instruction=True, file="scripts/x.gd"):
    return sorted({f.rule for f in rules.text_findings(player_text.Text(file, "1", text, instruction))})


def errors(text):
    """The rules an error breaks, with the warning for a long one."""
    error = player_text.Text("scripts/x.gd", "1", text, False, True)
    return sorted({f.rule for f in rules.text_findings(error) + [rules.long_error(error)] if f})


class ShippedData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = rules.Source()
        cls.content = rules.compose(cls.source)

    def test_pages(self):
        found = rules.check_pages(self.source, self.content)
        self.assertEqual([f.line() for f in found], [])

    def test_stages(self):
        found = rules.check_stages(self.source, self.content)
        self.assertEqual([f.line() for f in found], [])

    def test_player_text_against_the_exceptions(self):
        new, stale = rules.ratchet_text(rules.check_text(), rules.load_exceptions())
        self.assertEqual([f.line() for f in new], [], "new wording hits: reword (with the user's approval) "
                         "or, if a false positive, add it to tests/player_text_exceptions.json with an owner")
        self.assertEqual([json.dumps(e) for e in stale], [], "no longer hit: drop from player_text_exceptions.json")

    def test_every_exception_names_an_owner(self):
        for entry in rules.load_exceptions():
            self.assertTrue(entry.get("owner"), entry)
            self.assertTrue(entry["rule"].startswith("text."), entry)


class PagesCatch(unittest.TestCase):
    def setUp(self):
        self.source = rules.Source()
        self.content = copy.deepcopy(rules.compose(self.source))
        self.foot = self.content.definitions["assemblies"]["foot"]

    def lines(self):
        return "\n".join(f.line() for f in rules.check_pages(self.source, self.content))

    def test_a_page_without_objectives_or_goal(self):
        self.foot["manual"][0]["objectives"] = []
        self.foot["manual"][0]["goal"] = ""
        found = self.lines()
        self.assertIn("nothing for the game to ghost or cue", found)
        self.assertIn("page has no goal", found)

    def test_unknown_slot_part_and_machine(self):
        page = self.foot["manual"][0]
        page["objectives"] = [{"op": "fit", "slots": ["FA-999__001"]},
                              {"op": "operate", "machine": "foot_jigg", "command": "clamps:close"},
                              {"op": "operate", "machine": "foot_jig", "command": "clamps:fly"}]
        self.foot["slots"]["FA-100__001"]["accepts"] = "fa-999-z"
        found = self.lines()
        for expected in ("FA-999__001", "unknown machine", "no such command", "unknown part"):
            self.assertIn(expected, found)


    def test_completed_by_self_names_the_pages_own_build(self):
        page = self.foot["manual"][0]
        slot = next(iter(self.foot["slots"]))
        page["completed_by"] = {"owner": "@self", "slot": slot}
        self.assertNotIn("completed_by names", self.lines())
        page["completed_by"] = {"owner": "@self", "slot": "FA-999__001"}
        self.assertIn("completed_by names an unknown slot", self.lines())


class StagesCatch(unittest.TestCase):
    def test_unknown_group_module_and_chapter_step(self):
        source = rules.Source()
        content = copy.deepcopy(rules.compose(source))
        content.stages["stages"][1]["group"] = "nowhere"
        content.stages["stages"][1]["modules"] = ["left_tail"]
        content.chapters[3]["steps"].append(["foot", 999])
        content.chapters[3]["steps"].append(["no_such_build", 0])
        found = "\n".join(f.line() for f in rules.check_stages(source, content))
        for expected in ("unknown group", "left_tail", "page index past", "no_such_build"):
            self.assertIn(expected, found)


class TextCatch(unittest.TestCase):
    def test_the_users_examples(self):
        # 2026-12-23: "Blocked. Pull it clear first." and the S14 status line.
        self.assertIn("text.pronoun", hits("Blocked. Pull it clear first."))
        self.assertIn("text.verb", hits("The foot cradle holds the joined part."))
        self.assertIn("text.verb", hits("Blocked."))
        self.assertEqual(hits("Restock the outer strip first."), [])
        self.assertEqual(hits("Crimp each pair of valve leads."), [])
        self.assertEqual(hits("Stretch the wrist boot over the ball pins."), [])
        self.assertEqual(hits("Vent both valves and release the shaft lock."), [])
        self.assertIn("text.verb", hits("The outer strip needs restocking."))
        self.assertEqual(hits("Open the toe clamp to take off the forefoot frame."), [])
        self.assertEqual(hits("The rail hits the rear clamp. Try from another side."), [])

    def test_errors_are_short_and_need_no_verb(self):
        # 2026-12-29: two or three words, a verb only where they would leave the player guessing.
        for good in ("Hands full", "Wrong side", "Washer first", "Blocked by the {}", "Move the parts trolley"):
            self.assertEqual(errors(good), [], good)
        self.assertEqual(errors("Set down the carried component before you pick up the bolt."), ["text.long"])
        self.assertEqual(errors("Move the {} off stand %s first."), ["text.long"])
        self.assertIn("text.pronoun", errors("Move it."))
        self.assertEqual(errors("Unknown leg rig control for that stand and lane."), [])

    def test_errors_are_told_from_instructions(self):
        source = ('func action_error(a):\n\tif a:return "Hands full"\n\treturn _first("Open the clamps","clamps")\n'
                  'func f():\n\tblocked_reason = "Still moving"\n\treturn "Rear rail"\n')
        self.assertEqual([(t.text, t.error) for t in player_text.file_texts("scripts/x.gd", source)],
                         [("Hands full", True), ("Open the clamps", True), ("Still moving", True), ("Rear rail", False)])
        shared = list(player_text.file_texts("scripts/refusal.gd", 'const HANDS_FULL = "Hands full"\n'))
        self.assertTrue(shared[0].error)
        page = json.dumps({"goal": "Fit the rail.", "state_refusal": "Rail first", "refusal": "Clamps first"})
        self.assertEqual([(t.instruction, t.error) for t in player_text.file_texts("assets/x.json", page)],
                         [(True, False), (False, True), (False, True)])

    def test_each_rule(self):
        self.assertIn("text.jig", hits("Roll the jig to 90°."))
        self.assertIn("text.jargon", hits("Park the tailstock."))
        self.assertIn("text.jargon", hits("Move the bogie home."))
        self.assertIn("text.fore-aft", hits("Fit the aft connector."))
        self.assertIn("text.fore-aft", hits("Slide the bar fore and aft."))
        self.assertIn("text.internal-id", hits("Seat the hip_frame on the rig."))
        self.assertIn("text.internal-id", hits("Fit cyl_1 to the hip."))
        self.assertIn("text.internal-id", hits("Fit FA-100__001 first."))
        self.assertIn("text.axes", hits("Turn the rail to +X."))
        self.assertIn("text.pronoun", hits("Use handling equipment for this."))

    def test_plain_words_pass(self):
        for good in ("Hang FA-300 on its spigots and bolt it up into the rails.", "Fit the forefoot rail.",
                     "Collect this small piece into your pockets.", "Put the {} on a workbench stand first.",
                     "Both hands are occupied. Set down the carried component first.",
                     "Engage the magnets first."):
            self.assertEqual(hits(good), [], good)
        # Names and labels are not instructions: no verb needed.
        self.assertEqual(hits("Outer rear rail", instruction=False), [])
        self.assertEqual(hits("Rear rail with ledge", instruction=False), [])
        # Developer diagnostics are not the player's reading.
        self.assertEqual(hits("Unknown foot jig control."), [])
        self.assertEqual(hits("leg_rail lever: {}"), [])

    def test_script_templates_join_concatenation(self):
        source = 'func f():\n\tgame.hud.toast("Close the "+name+" first.")  # a comment "x"\n\tget_node("Body")\n'
        texts = [(n, t) for n, t, before, _ in player_text.script_templates(source) if not player_text._dev_context(before)]
        self.assertEqual(texts, [(2, "Close the {} first.")])

    def test_diagnostics_and_questions_are_skipped(self):
        # Save validation and asserts never reach a player; a question asks for a choice.
        source = ('func validate(data):\n\treturn ["Idle crane has motion progress."]\n'
                  'const X = "Stop the crane."\n'
                  'func f():\n\tassert(ok,"Small items stay in drawers.")\n\treturn "The rig is stopped."\n')
        texts = [t.text for t in player_text.file_texts("scripts/x.gd", source)]
        self.assertEqual(texts, ["Stop the crane.", "The rig is stopped."])
        self.assertEqual(hits("Restart this build from the beginning?"), [])

    def test_camel_case_node_names_are_not_prose(self):
        self.assertFalse(player_text.prose("TailstockFace"))
        self.assertTrue(player_text.prose("Tailstock"))


class Ratchets(unittest.TestCase):
    class Fake(rules.Source):
        def __init__(self, files):
            super().__init__()
            self.files = files

        def text(self, rel):
            value = self.files.get(rel)
            return value if value is None or isinstance(value, str) else json.dumps(value)

    def test_text_exceptions_only_shrink(self):
        finding = rules.Finding("text.verb", "scripts/x.gd", "1", "The clamps are closed.")
        listed = {"rule": "text.verb", "file": "scripts/x.gd", "text": "Gone now.", "owner": "lead"}
        new, stale = rules.ratchet_text([finding], [listed])
        self.assertEqual([f.text for f in new], ["The clamps are closed."])
        self.assertEqual(stale, [listed])

    def test_known_lists_may_not_grow(self):
        base = self.Fake({"tests/layout_limits.json": {"islands": 97, "narrow_gaps": 1, "gaps": ["a"]},
                          "tests/player_text_exceptions.json": {"exceptions": []},
                          "tests/equipment_clearance_deferred.json": {}})
        head = self.Fake({"tests/layout_limits.json": {"islands": 98, "narrow_gaps": 2, "gaps": ["a", "b"]},
                          "tests/player_text_exceptions.json": {"exceptions": [
                              {"rule": "text.verb", "file": "f", "text": "t", "owner": "o"}]},
                          "tests/equipment_clearance_deferred.json": {"P1": [1]}})
        found = "\n".join(f.line() for f in rules.check_ratchets(base, head))
        for expected in ("islands", "narrow_gaps", "new text exception", "clearance ratchet grew"):
            self.assertIn(expected, found)
        self.assertEqual(rules.check_ratchets(base, base), [])

    def test_a_machines_island_allowance_may_not_grow(self):
        limits = lambda machines: self.Fake({"tests/layout_limits.json": {"islands": 74, "narrow_gaps": 1, "machines": machines},
                                             "tests/player_text_exceptions.json": {"exceptions": []}})
        grown = lambda new: [f.where for f in rules.check_ratchets(limits({"chest_lift": 2}), limits(new))]
        self.assertEqual(grown({"chest_lift": 2}), [])
        self.assertEqual(grown({"chest_lift": 3, "other": 1}), ["chest_lift", "other"])

    def test_known_geometry_findings_may_not_grow(self):
        known = lambda stages: self.Fake({"tests/geometry_review_known.json": {"about": "x", **stages},
                                          "tests/player_text_exceptions.json": {"exceptions": []}})
        grown = lambda base, head: [f.text for f in rules.check_ratchets(known(base), known(head))]
        self.assertEqual(grown({}, {"backpack": {"reach|a": "why"}}), [])  # the one list allowed to start
        self.assertEqual(grown({}, {"foot": {"reach|a": "why"}}), ["reach|a"])
        self.assertEqual(grown({"backpack": {"reach|a": "why"}}, {"backpack": {"reach|a": "why", "reach|b": "why"}}), ["reach|b"])
        self.assertEqual(grown({"backpack": {"reach|a": "why", "reach|b": "why"}}, {"backpack": {"reach|a": "why"}}), [])


class RunReviewPlan(unittest.TestCase):
    """run_review.py's selection: which routine cases and stages a diff reaches."""

    @classmethod
    def setUpClass(cls):
        import run_review
        cls.review = run_review

    def test_a_gantry_script_reaches_its_suites_not_the_model_ones(self):
        direct, broad, _, _ = self.review.select_cases(["game/workshop/scripts/workshop_access.gd"])
        for name in ("gantry_fronts_test", "workshop_smoke_test", "test_review_rules"):
            self.assertIn(name, direct)
        self.assertIn("crane_ride_test", broad)  # boots the workshop: read only through it
        self.assertNotIn("assembly_model_test", direct + broad)  # never loads the workshop

    def test_a_changed_suite_runs_alone(self):
        direct, broad, _, _ = self.review.select_cases(["game/workshop/tests/rig_target_test.gd"])
        # (Python suites that name the file, like this one, may come along: they take a second.)
        self.assertEqual(([n for n in direct if n.endswith("_test")], broad), (["rig_target_test"], []))

    def test_a_machine_script_maps_to_the_pages_that_work_it(self):
        source = rules.Source()
        content = rules.compose(source)
        stages, _, pages, worked = self.review.affected(["game/workshop/scripts/workshop_access.gd"], source, content,
                                                        content)
        self.assertEqual(pages, [])
        self.assertTrue(worked["workshop_access"])
        self.assertIn("pelvis", stages)
        self.assertTrue(all(":" in page for page in stages["pelvis"]))  # "<build>:<page index>"

    def test_a_widely_read_script_narrows_to_its_namers_the_stage_cases_and_the_smoke(self):
        changed = ["game/workshop/scripts/solid_handling.gd"]
        direct, _, _, _ = self.review.select_cases(changed)
        words = {"solid_handling.gd", "SolidHandling", "approach_contact", "seat_contact", "_drops"}
        kept, rest = self.review.narrow(direct, changed, {"foot": set()}, words)
        import regression_support
        cases = regression_support.cases()
        godot = [n for n in kept if cases[n].kind != "python"]
        self.assertLessEqual(len(godot), self.review.CAP)
        self.assertTrue(rest)
        for name in ("placement_approach_test", "workshop_smoke_test"):
            self.assertIn(name, kept)
        self.assertNotIn("crane_ride_hip_waist_test", kept)  # neither names it nor is staged at foot
        self.assertEqual(sorted(kept + rest), sorted(direct))

    def test_every_manual_page_of_a_walked_stage_has_its_walk(self):
        content = rules.compose(rules.Source())
        walks = self.review.page_walks(content)
        from test_inventory import CUE_CASES, CUE_WALKS
        walked = {walk.split(":")[0] for walk in CUE_WALKS.values()}
        missing = [page for page, stages in rules.page_stages(content).items() if walked & set(stages) and page not in walks]
        self.assertEqual(missing, [])
        self.assertEqual({name for names in walks.values() for name in names}, set(CUE_CASES))

    def test_shared_code_takes_the_foot_canary_or_with_broad_the_demo_stages(self):
        source = rules.Source()
        content = rules.compose(source)
        stages, _, _, _ = self.review.affected(["game/workshop/scripts/solid_handling.gd"], source, content, content)
        self.assertEqual(sorted(stages), ["foot"])
        stages, why, _, _ = self.review.affected(["game/workshop/scripts/solid_handling.gd"], source, content, content, True)
        ids = [s["id"] for s in content.stages["stages"]]
        self.assertEqual(sorted(stages), sorted(ids[ids.index("foot"):ids.index("chest")]))
        self.assertTrue(all(pages == set() for pages in stages.values()))  # whole stages
        self.assertNotIn("orientation", stages)
        self.assertNotIn("head_sensors", stages)

    def test_geometry_review_is_called_per_stage_with_its_pages(self):
        with tempfile.TemporaryDirectory() as folder:
            fake = Path(folder) / "geometry_review.py"
            fake.write_text("import sys\nprint('ARGS', sys.argv[1:])\nif 'foot' in sys.argv:\n"
                            "    print('FAIL F01 seat unreachable'); sys.exit(1)\n")
            saved = self.review.GEOMETRY
            self.review.GEOMETRY = fake
            try:
                original = self.review.geometry_command
                self.review.geometry_command = lambda stage, pages: [sys.executable, str(fake), "--stage", stage,
                                                                     *(["--pages", *sorted(pages)] if pages else [])]
                result = self.review.run_geometry({"foot": {"foot:0"}, "pelvis": set()}, Path(folder) / "log")
            finally:
                self.review.GEOMETRY = saved
                self.review.geometry_command = original
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual([f["name"] for f in result["failed"]], ["foot"])
        self.assertIn("--pages foot:0", result["failed"][0]["repro"])

    def test_a_walk_passes_only_when_the_runner_reported_it(self):
        saved = self.review.TOOLS
        with tempfile.TemporaryDirectory() as folder:
            self.review.TOOLS = Path(folder)
            try:
                runner = Path(folder) / "run_regressions.py"
                runner.write_text("raise SystemExit('no such display')\n")
                crashed = self.review.run_regressions(["a_walk"], Path(folder) / "log")
                cases = [{"name": "a_walk", "passed": True}, {"name": "b_walk", "passed": False}]
                (Path(folder) / "results.json").write_text(json.dumps({"cases": cases}))
                runner.write_text(f"print('REGRESSION_OUTPUT', {folder!r})\nraise SystemExit(1)\n")
                partial = self.review.run_regressions(["a_walk", "b_walk", "c_walk"], Path(folder) / "log")
            finally:
                self.review.TOOLS = saved
        self.assertEqual(crashed["status"], "FAIL")
        self.assertEqual(self.review.walk_result("a_walk", crashed), "not run")
        self.assertEqual([self.review.walk_result(n, partial) for n in ("a_walk", "b_walk", "c_walk")],
                         ["pass", "FAIL", "not run"])
        self.assertEqual(self.review.walk_result("a_walk", {"status": "SKIP"}), "not run")


class GeneratedText(unittest.TestCase):
    """A generator's --check gives the same answer on macOS and Linux."""

    def test_only_the_last_digits_may_differ(self):
        written = '<rect x="0.48261802582889113" y="2"/>'
        self.assertTrue(same_text(written, '<rect x="0.4826180258288911" y="2"/>'))
        for changed in ('<rect x="0.48261902582889113" y="2"/>', '<rect x="0.48261802582889113" y="3"/>',
                        '<circ x="0.48261802582889113" y="2"/>', '<rect x="0.48261802582889113" y="2" z="0.1"/>'):
            self.assertFalse(same_text(written, changed), changed)


class StageParts(unittest.TestCase):
    def test_every_stage_lands_in_exactly_one_part(self):
        from run_review import stage_shard
        for size in (0, 1, 7):
            stages = {f"stage_{i}": {str(i)} for i in range(size)}
            parts = [stage_shard(stages, f"{i}/2") for i in (1, 2)]
            self.assertEqual(sorted(name for part in parts for name in part), sorted(stages))
            self.assertLessEqual(len(parts[0]) - len(parts[1]), 1)


if __name__ == "__main__":
    unittest.main()
