"""Workshop verification infrastructure. Routine tests warn above 60 seconds;
expensive diagnostics require explicit case names through run_diagnostics.py.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass, field, replace
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import select
import shutil
import subprocess
import sys
import time
import tempfile

PROJECT = Path(__file__).resolve().parents[1]
ROOT = PROJECT.parents[1]
CHECK_SUMMARY = re.compile(r"\b(?:PASS|FAIL)\s+\d+\s+checks")
PYTHON_SUMMARY = re.compile(r"^Ran \d+ tests? in |^(?:OK|FAILED)\b", re.MULTILINE)
SCRIPT_ERROR = "SCRIPT ERROR:"
JOLT_STALL = "Waiting for jobs to become available"
# A finished suite prints its summary and should exit immediately. Longer than
# this means quit() never ran; the case's time cap covers a suite still working.
SUMMARY_GRACE = 5.0
# The arm section, the foot-build desktop journeys in the full hangar and the
# suites that script the whole build have longer caps.
# Fail-fast engine checks still apply.
CASE_TIMEOUTS = {"arm_delivery_test": 600.0, "orientation_playthrough_test": 420.0, "pitch_desktop_test": 600.0, "pitch_swapped_desktop_test": 600.0,
                 "save_roundtrip_stages_test": 420.0,
                 "hangar_shell_stages_test": 1500.0,  # All 25 stages, booted one after another.
                 **{name: 360.0 for name in ("stage_sequence_test", "pauldron_delivery_test", "pauldron_preflight_test")}}


def is_scene_tree(path: Path, visited: frozenset[Path] = frozenset()) -> bool:
    """Include runnable suites that inherit another test's SceneTree harness."""
    path = path.resolve()
    if path in visited or not path.is_file():
        return False
    declaration = re.search(r'^extends\s+(SceneTree|"(res://[^"]+)")\s*(?:#.*)?$',
                            path.read_text(), re.MULTILINE)
    if not declaration:
        return False
    if declaration.group(1) == "SceneTree":
        return True
    return is_scene_tree(PROJECT / declaration.group(2).removeprefix("res://"), visited | {path})


@dataclass(frozen=True)
class Case:
    arguments: list[str]
    kind: str = "godot"
    timeout: float = 180.0
    # The stage boundary whose staged-save fixture this case waits for.
    stage: str = ""
    # Skip merged meshes' render-only LODs and shadow meshes (GUNDAM_LEAN_MESHES).
    lean: bool = False


def discovered_cases() -> dict[str, Case]:
    result = {}
    for path in sorted((PROJECT / "tests").glob("*_test.gd")):
        if is_scene_tree(path):
            result[path.stem] = Case(["--script", "tests/" + path.name],
                                     timeout=CASE_TIMEOUTS.get(path.stem, 180.0))
    launches = {
        "stage_launch": ["--stage=pelvis"],
    }
    for name, arguments in launches.items():
        result[name] = Case(["--quit-after", "5", "--", *arguments], "launch")
    from test_inventory import ARM_LIFTS, CUE_WALKS, TRIPS, TRIP_GROUPS
    from test_inventory import SECTIONS
    for source, parts in SECTIONS.items():
        original = result[source]
        for name, part in parts.items():
            if name != source and name in result:
                raise ValueError(f"Duplicate case {name}")
            result[name] = replace(original, arguments=[*original.arguments, "--", "--part=" + part])
    from review_rules import CHAPTER_STAGES
    for name, group in TRIPS.items():
        result[name] = Case(["--script", "tests/kit/trip_clearance.gd", "--", group[0], group[-1],
                             json.dumps(TRIP_GROUPS), json.dumps(CHAPTER_STAGES)])
    for name, route in ARM_LIFTS.items():
        result[name] = Case(["--script", "tests/kit/arm_lift_sweep.gd", "--", route])
    from test_inventory import CUE_CASES
    for name, (base, first, stop) in CUE_CASES.items():
        rows = [] if (first, stop) == (0, 9999) else [f"--rows={first}:{stop}"]
        result[name] = Case(["--script", "tests/kit/cue_walk_run.gd", "--", *rows, "--walk=" + CUE_WALKS[base]])
    python_names = {"test_source_assets": "source_assets", "test_runner": "runner_contracts"}
    for path in sorted((PROJECT / "tests").glob("test_*.py")):
        name = python_names.get(path.stem, path.stem)
        result[name] = Case(
            ["-B", "-m", "unittest", "discover", "-s", str(PROJECT / "tests"),
             "-p", path.name], "python")
    return result


def cases(diagnostic: bool = False) -> dict[str, Case]:
    from test_inventory import ROUTINE, DIAGNOSTIC
    available = discovered_cases()
    overlap = set(ROUTINE) & set(DIAGNOSTIC)
    unknown = available.keys() - set(ROUTINE) - set(DIAGNOSTIC)
    missing = (set(ROUTINE) | set(DIAGNOSTIC)) - available.keys()
    if overlap or unknown or missing:
        raise ValueError(f"Test inventory mismatch: overlap={sorted(overlap)}, unclassified={sorted(unknown)}, missing={sorted(missing)}")
    if diagnostic:
        return {name: available[name] for name in DIAGNOSTIC}
    from test_inventory import STAGED, FULL_MESHES
    unknown_staged = set(STAGED) - set(ROUTINE)
    if unknown_staged:
        raise ValueError(f"Staged cases must be routine: {sorted(unknown_staged)}")
    unknown_full = set(FULL_MESHES) - set(ROUTINE)
    if unknown_full:
        raise ValueError(f"Full-mesh cases must be routine: {sorted(unknown_full)}")
    return {name: replace(available[name], stage=STAGED.get(name, ""), lean=name not in FULL_MESHES) for name in ROUTINE}


INPUT_SUFFIXES = {".gd", ".gdshader", ".json", ".glb", ".py", ".png", ".svg", ".tscn", ".tres", ".import"}


def fingerprints() -> dict[str, str]:
    paths = [PROJECT / "project.godot", ROOT / "play.command"]
    for folder in [PROJECT / "scripts", PROJECT / "scenes", PROJECT / "tests", PROJECT / "assets", PROJECT / "tools",
                   ROOT / "models/foot-fa01/src", ROOT / "models/foot-fa01/output"]:
        paths.extend(p for p in folder.rglob("*") if p.suffix in INPUT_SUFFIXES)
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(paths)}


FIXTURE_ENV = "GUNDAM_STAGE_FIXTURES"
# Headless cases that never draw skip merged meshes' LODs and shadow meshes
# (assembly_render_group.gd `lean`); FULL_MESHES in test_inventory.py keep them.
LEAN_ENV = "GUNDAM_LEAN_MESHES"
FIXTURE_STAGES_ENV = "GUNDAM_STAGE_FIXTURE_STAGES"
FIXTURE_SCRIPT = "tests/kit/stage_fixtures.gd"
FIXTURE_JOB = "stage_fixtures"
UNPROVEN = "unproven.list"
# The stage walk is split at stage boundaries so none nears the case time limit on a
# slow machine: each later one, named here, carries on from its boundary's save.
# Each mid-stage state is a job of its own, from its boundary's save.
FIXTURE_HANDOVERS = {
    "left_leg_build": FIXTURE_JOB + "_leg",
    "left_leg_dock": FIXTURE_JOB + "_late",
    "chest_base": FIXTURE_JOB + "_chest",
    "chest_neck": FIXTURE_JOB + "_neck",
    "chest_frame_sides": FIXTURE_JOB + "_sides",
    "cockpit_cage": FIXTURE_JOB + "_cockpit",
    "cockpit_ride": FIXTURE_JOB + "_ride",
    "belly_rails": FIXTURE_JOB + "_armour",
    "chest_front_on": FIXTURE_JOB + "_fitted",
    "core_shell": FIXTURE_JOB + "_core",
    "booster_bands": FIXTURE_JOB + "_boosters",
    "booster_turnover": FIXTURE_JOB + "_turnover",
    "backpack": FIXTURE_JOB + "_last",
    "head_frame": FIXTURE_JOB + "_head",
    "head_arms": FIXTURE_JOB + "_top",
    "head_bridge": FIXTURE_JOB + "_finish_head",
}


def stage_order() -> list[str]:
    return [stage["id"] for stage in json.loads((PROJECT / "assets" / "build-stages.json").read_text())["stages"] if not stage.get("standalone")]


def recipe_bases() -> dict[str, str]:
    """Mid-stage state -> its boundary, as tests/kit/stage_recipes.gd lists them."""
    text = (PROJECT / "tests" / "kit" / "stage_recipes.gd").read_text()
    table = re.search(r"const BASES = \{(.*?)\}", text, re.DOTALL)
    return dict(re.findall(r'"(\w+)":\s*"(\w+)"', table.group(1) if table else ""))


def engine_version() -> str:
    """The Godot build play.command runs; part of the staged saves' key."""
    try:
        result = subprocess.run([str(ROOT / "play.command"), "--headless", "--version"], cwd=ROOT, capture_output=True,
                                text=True, timeout=30, env={**os.environ, "GUNDAM_SKIP_REFRESH": "1"})
        return result.stdout.strip().splitlines()[-1] if result.stdout.strip() else "unknown"
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def fixture_key(hashes: dict[str, str], engine: str = "") -> str:
    """Shared world state. Unknown runtime files invalidate conservatively."""
    visual = {"stage_diagram.gd", "stage_picker.gd", "loading_screen.gd", "shader_warmup.gd",
              "manual_diagram.gd"}
    runtime = {"engine": engine}
    for path, digest in hashes.items():
        rel = path.removeprefix("game/workshop/")
        if not path.startswith("game/workshop/") or rel.startswith("tools/"):
            continue
        if rel.startswith("tests/") and rel not in {
                FIXTURE_SCRIPT, "tests/kit/harness.gd", "tests/kit/lift_ground.gd",
                "tests/kit/crane_ride_check.gd", "tests/kit/save_roundtrip.gd",
                "tests/kit/player_driver.gd", "tests/kit/stage_section.gd", "tests/kit/rig_input_section.gd"}:
            continue
        if rel.startswith("scripts/") and Path(rel).name in visual:
            continue
        if rel.removesuffix(".import").endswith((".png", ".svg", ".gdshader")):
            continue
        runtime[rel] = digest
    return hashlib.sha256(json.dumps(runtime, sort_keys=True).encode()).hexdigest()[:16]


def boundary_keys(hashes, engine):
    """Each boundary depends on the shared world and the sequence through arrival.
    Save snapshots include all stock and equipment, even future builds. Only
    chapter order and recipe inputs can be scoped independently of that state."""
    from review_rules import chapter_stage
    scoped = ("assets/manual-chapters.json", "assets/build-stages.json", "tests/kit/stage_recipes.gd")
    shared = fixture_key({k: v for k, v in hashes.items() if k.removeprefix("game/workshop/") not in scoped}, engine)
    stages = json.loads((PROJECT / scoped[1]).read_text())["stages"]
    chapters = json.loads((PROJECT / scoped[0]).read_text())["chapters"]
    digest = hashlib.sha256(shared.encode())
    keys = {}
    for stage in stages:
        if stage.get("standalone"):
            continue
        name = stage["id"]
        rows = [(i, row) for i, row in enumerate(chapters) if chapter_stage(row["id"]) == name]
        digest.update(json.dumps([name, stage["group"], rows], sort_keys=True).encode())
        keys[name] = digest.hexdigest()
    for recipe, base in recipe_bases().items():
        keys[recipe] = keys[base] + hashes["game/workshop/" + scoped[2]]
        if recipe in {"left_leg_plated", "left_leg_lugged"}:
            keys[recipe] += "".join(v for k, v in sorted(hashes.items()) if k.startswith("game/workshop/tests/kit/"))
    return keys


def save_generation(keys):
    return hashlib.sha256(json.dumps(keys, sort_keys=True).encode()).hexdigest()[:16]


def recipe_job(recipe, bases):
    # Head snapshots advance along one shared stand, in page order.
    return FIXTURE_JOB + "_" + (bases[recipe] if recipe.startswith("head_") else recipe)


@dataclass
class StageFixtures:
    """One folder per generation. Concurrent runs may still use earlier folders.
    A missing save is made by a setup job before the cases that wait for it."""
    folder: Path
    stages: list[str]

    @classmethod
    def prepare(cls, root: Path, key: str, stages: list[str], keys=None) -> "StageFixtures":
        folder = root / key
        folder.mkdir(parents=True, exist_ok=True)
        if keys is not None:
            # Saves are atomically replaced. Sharing an immutable file between
            # generations never changes the source, even during parallel runs.
            missing = {stage for stage in keys if not (folder / (stage + ".json")).exists()}
            for manifest in sorted(root.glob("*/keys.json"), key=lambda f: f.stat().st_mtime, reverse=True):
                if not missing:
                    break
                if manifest.parent == folder:
                    continue
                try:
                    prior = json.loads(manifest.read_text())
                except (OSError, ValueError):
                    continue
                for stage in list(missing):
                    if prior.get(stage) != keys[stage]:
                        continue
                    try:
                        os.link(manifest.parent / (stage + ".json"), folder / (stage + ".json"))
                    except FileNotFoundError:
                        continue
                    except FileExistsError:
                        pass
                    missing.remove(stage)
            with tempfile.NamedTemporaryFile(mode="w", dir=folder, delete=False) as out:
                json.dump(keys, out)
            os.replace(out.name, folder / "keys.json")
        return cls(folder, stages)

    def ready(self, stage: str) -> bool:
        return (self.folder / (stage + ".json")).is_file()

    def missing(self) -> list[str]:
        return [stage for stage in self.stages if not self.ready(stage)]

    def case(self) -> Case:
        return Case(["--script", FIXTURE_SCRIPT], lean=True)

    def jobs(self) -> list[tuple[str, str, list[str]]]:
        """The setup jobs for the missing saves, in order: each one's name, the
        boundary save it waits for ("" for none) and the states it makes."""
        missing, bases, order = self.missing(), recipe_bases(), stage_order()
        recipes = [stage for stage in missing if stage in bases]
        boundaries = [stage for stage in missing if stage not in bases]
        boundaries += [base for base in dict.fromkeys(bases[r] for r in recipes)
                       if base not in boundaries and not self.ready(base)]
        # A later crane trip test starts at the beginning of its group.
        # When a booster walk passes that boundary, declare one extra save
        # so the same setup job proves it and a failed job's trim drops it.
        # Never rewind past a cached boundary or handover to get it.
        from test_inventory import TRIP_GROUPS
        for group in TRIP_GROUPS:
            first = group[0]
            if not first.startswith("booster_") or first in boundaries:
                continue
            for stage in group:
                if stage in boundaries:
                    boundaries.append(first)
                    break
                if stage in FIXTURE_HANDOVERS or self.ready(stage):
                    break
        # From the last job back, so that each asks the one before for its handover.
        result = []
        for handover, name in reversed(FIXTURE_HANDOVERS.items()):
            made = [stage for stage in boundaries if order.index(stage) > order.index(handover)]
            if not made:
                continue
            boundaries = [stage for stage in boundaries if stage not in made]
            if not self.ready(handover) and handover not in boundaries:
                boundaries.append(handover)
            result.insert(0, (name, "" if self.ready(handover) else handover, made))
        if boundaries:
            result.insert(0, (FIXTURE_JOB, "", boundaries))
        grouped = {}
        for recipe in recipes:
            grouped.setdefault(recipe_job(recipe, bases), []).append(recipe)
        for name, batch in grouped.items():
            base = bases[batch[0]]
            if len(batch) > 1:
                batch.sort(key=lambda r: int(r.rsplit("_p", 1)[1]))
            # The late stand already passes these pages on the way to the
            # next stage. Write their snapshots there instead of restoring
            # the entire workshop and repeating each chapter. Cached
            # boundaries still need the independent recipe job below.
            if base in {"head_skull", "head_power", "head_face", "head_crest"}:
                producer = next((made for _, _, made in result if base in made), None)
                if producer is not None:
                    producer.extend(batch)
                    continue
            result.append((name, "" if self.ready(base) else base, batch))
        return result

    def environment(self) -> dict[str, str]:
        return {FIXTURE_ENV: str(self.folder), FIXTURE_STAGES_ENV: ",".join(self.missing())}

    def unproven(self, stages: list[str]) -> None:
        """Lists the saves whose setup job hasn't passed. A job writes its saves before its last checks."""
        (self.folder / UNPROVEN).write_text(json.dumps(stages))


def trim_saves(root: Path) -> tuple[str, int]:
    """Leaves what GitHub keeps for its next run: the folder the last --make-saves
    filled, without any save whose setup job didn't pass. A kept one would skip
    that job next time and hide its failure. Local runs keep every folder."""
    made = root / "made.txt"
    folder = root / made.read_text().strip() if made.is_file() else root / "none"
    if not folder.is_dir():
        return "none", 0
    for other in root.iterdir():
        if other.is_dir() and other != folder:
            shutil.rmtree(other)
    listed = folder / UNPROVEN
    for stage in json.loads(listed.read_text()) if listed.is_file() else []:
        (folder / (stage + ".json")).unlink(missing_ok=True)
    listed.unlink(missing_ok=True)
    return folder.name, sum(1 for save in folder.glob("*.json") if save.name != "keys.json")


def command_for(case: Case, engine_log: Path) -> list[str]:
    if case.kind == "python":
        return [sys.executable, *case.arguments]
    return [str(ROOT / "play.command"), "--headless", "--fixed-fps", "60",
            "--log-file", str(engine_log), *case.arguments]


def completion_summary(kind: str, text: str) -> bool:
    """True once a case has printed the line that means its work is done."""
    if kind == "launch":
        return False
    if kind == "python":
        return PYTHON_SUMMARY.search(text) is not None
    return CHECK_SUMMARY.search(text) is not None


def assess(case: Case, text: str, code: int | None, timed_out: bool) -> tuple[bool, list[str], list[str]]:
    # macOS's certificate-store diagnostic is unrelated to these offline
    # tests. Every other engine/script error must be investigated.
    errors = [line for line in text.splitlines()
              if ("SCRIPT ERROR:" in line or "ERROR:" in line)
              and 'Condition "ret != noErr"' not in line]
    summaries = [line for line in text.splitlines() if CHECK_SUMMARY.search(line)]
    # Every case shares timeout/log/error/unchanged-input gates. Python's
    # unittest summary is required just as Godot suites require check counts.
    if case.kind == "python":
        summaries = [line for line in text.splitlines()
                     if re.search(r"^Ran \d+ tests? in ", line) or line == "OK"]
        evidence = any(re.match(r"^Ran [1-9]\d* tests? in ", line) for line in summaries) and "OK" in summaries
    else:
        evidence = (case.kind == "launch" or
                    bool(summaries) and all(re.search(r"\bPASS [1-9]\d* checks", line) for line in summaries))
    passed = (code == 0 and not timed_out and not errors and evidence
              and not any("FAIL" in summary for summary in summaries))
    return passed, summaries, errors


@dataclass
class Job:
    name: str
    case: Case
    command: list[str]
    log_path: Path
    log_file: object
    process: subprocess.Popen
    started: float
    output: bytearray = field(default_factory=bytearray)
    summary_at: float | None = None
    phase: str = "startup"
    phase_started: float = 0
    durations: dict = field(default_factory=dict)
    pending: bytes = b""

    def enter(self, phase):
        now = time.monotonic()
        elapsed = now - (self.phase_started or self.started)
        self.durations[self.phase] = round(self.durations.get(self.phase, 0) + elapsed, 3)
        self.phase_started, self.phase = now, phase

    def __post_init__(self):
        if self.case.kind == "python":
            self.phase = "python"

    def drain(self) -> None:
        stream = self.process.stdout
        if stream is None or stream.closed:
            return
        while True:
            try:
                chunk = os.read(stream.fileno(), 1 << 16)
            except BlockingIOError:
                break
            if not chunk:
                break
            *lines, self.pending = (self.pending + chunk).split(b"\n")
            for line in lines:
                if line.startswith(b"TEST_PHASE "):
                    self.enter(line.decode(errors="replace").split()[-1])
                elif line.startswith(b"STAGE_START "):
                    self.enter(line.decode(errors="replace").strip())
            self.output.extend(chunk)
            self.log_file.write(chunk)
        self.log_file.flush()

    def text(self) -> str:
        return self.output.decode("utf-8", "replace")

    def stop_reason(self, now: float, timeout: float) -> str | None:
        """Why a still-running process should be killed, if it should."""
        text = self.text()
        if "Stage fixture " in text and "did not restore to its boundary" in text:
            return "invalid_fixture"
        if SCRIPT_ERROR in text:
            return "script_error"
        if JOLT_STALL in text:
            return "jolt_stall"
        if completion_summary(self.case.kind, text):
            if self.summary_at is None:
                self.summary_at = now
                self.enter("exit")
            elif now - self.summary_at >= SUMMARY_GRACE:
                return "summary_stall"
        if now - self.started >= timeout:
            return "timeout"
        return None

    def result(self, code: int | None, timed_out: bool, reason=None) -> dict:
        if self.process.stdout is not None and not self.process.stdout.closed:
            self.process.stdout.close()
        self.log_file.close()
        passed, summaries, errors = assess(self.case, self.text(), code, timed_out)
        last_phase = self.phase
        self.enter("done")
        if not passed and self.case.kind == "python":
            errors.extend(line for line in self.text().splitlines() if line.startswith(("FAIL:", "AssertionError:")))
        if reason:
            errors.append(f"{reason} during {last_phase}")
        return {"phases": self.durations, "stop_reason": reason, "name": self.name, "passed": passed, "exit_code": code, "timed_out": timed_out,
                "seconds": round(time.monotonic() - self.started, 3), "command": self.command,
                "summaries": summaries, "errors": errors, "log": str(self.log_path)}


def start_job(name: str, case: Case, output: Path, environment: dict[str, str] | None = None) -> Job:
    log_path = output / (name + ".log")
    log_file = log_path.open("wb")
    command = command_for(case, output / (name + ".engine.log"))
    process = subprocess.Popen(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               env={**os.environ, "GUNDAM_SKIP_REFRESH": "1", LEAN_ENV: "1" if case.lean else "0",
                                    **(environment or {})})
    assert process.stdout is not None
    os.set_blocking(process.stdout.fileno(), False)
    return Job(name, case, command, log_path, log_file, process, time.monotonic())


def settle_job(job: Job, now: float, timeout: float) -> dict | None:
    """Return a result when the process has exited or must be killed."""
    if job.process.poll() is not None:
        job.drain()
        return job.result(job.process.returncode, False)
    reason = job.stop_reason(now, timeout)
    if reason is None:
        return None
    if job.process.poll() is None:
        job.process.kill()
        job.process.wait(timeout=10)
    job.drain()
    timed_out = reason == "timeout"
    # A timeout used to report no exit code. Fail-fast kills keep the signal
    # status so a stalled PASS is still a failed process.
    code = None if timed_out else job.process.returncode
    return job.result(code, timed_out, reason)


def expected_seconds(root: Path, runs: int = 20) -> dict[str, float]:
    """Each case's newest time across the last `runs` finished runs (empty
    without one). Merged per case, so an `--only` run doesn't hide the other
    cases' times from the next full run."""
    times: dict[str, float] = {}
    seen = 0
    for path in sorted(root.glob("regressions-*/results.json"), reverse=True):
        if seen >= runs:
            break
        try:
            report = json.loads(path.read_text())
        except (OSError, ValueError):
            continue
        if "seconds" not in report:
            continue
        seen += 1
        for case in report.get("cases", []):
            if "seconds" in case and "blocked_by" not in case:
                times.setdefault(case["name"], float(case["seconds"]))
    return times


def run_pool(chosen: list[str], available: dict[str, Case], output: Path, jobs: int, timeout: float | None, budget=None,
             fixtures: StageFixtures | None = None, expected: dict[str, float] | None = None, saves_made: bool = False) -> list[dict]:
    """Staged cases wait for their fixture's save (or for its setup job to end,
    after which missing prerequisites block their dependents); every other case starts in order, the
    longest first when `expected` has their last times (unknown cases first),
    so no long case starts last. Results keep the chosen order. With `saves_made`
    another job made the saves: a case without its save fails at once."""
    queue = list(chosen)
    if expected:
        queue.sort(key=lambda name: -expected.get(name, float("inf")))
    active: list[Job] = []
    finished: dict[str, dict] = {}
    available = dict(available)
    environment: dict[str, str] = {}
    setups: dict[str, list[str]] = {}
    if fixtures is not None:
        environment = {FIXTURE_ENV: str(fixtures.folder)}
        for name, waits_for, makes in [] if saves_made else fixtures.jobs():
            available[name] = replace(fixtures.case(), stage=waits_for)
            setups[name] = makes
        if setups:
            fixtures.unproven([stage for makes in setups.values() for stage in makes])
        queue[:0] = setups
        chosen = [*setups, *chosen]

    def publish() -> None:
        ordered = [finished[name] for name in chosen if name in finished]
        (output / "results.json").write_text(json.dumps({"rendered": False, "cases": ordered}, indent=2) + "\n")

    producers = {stage: job for job, stages in setups.items() for stage in stages}

    ready_stages = {""}

    def startable(name):
        return fixtures is None or available[name].stage in ready_stages

    waiting = {available[name].stage for name in queue} - ready_stages
    while queue or active:
        # Many cases share a boundary. Stat each missing file once per poll.
        if fixtures is not None:
            ready_stages.update(stage for stage in waiting if fixtures.ready(stage))
            waiting.difference_update(ready_stages)
        # A failed producer must never turn into a fresh run_to() in every
        # downstream process. Preserve unrelated work and earlier valid saves.
        for name in queue.copy():
            if startable(name):
                continue
            stage = available[name].stage
            producer = producers.get(stage)
            if producer and producer not in finished:
                continue
            cause = finished[producer].get("blocked_by", producer) if producer else "missing shared save"
            queue.remove(name)
            finished[name] = {"name": name, "passed": False, "blocked_by": cause, "seconds": 0.0,
                              "summaries": [], "errors": [f"No save of {stage} from {cause}"], "log": ""}
        if not queue and not active:
            break
        while len(active) < jobs:
            # A staged case whose save is ready goes first: they are the long ones.
            name = next((name for name in queue if available[name].stage and startable(name)), None) \
                or next((name for name in queue if startable(name)), None)
            if name is None:
                break
            queue.remove(name)
            extra = {**environment, FIXTURE_STAGES_ENV: ",".join(setups[name])} if name in setups else environment
            active.append(start_job(name, available[name], output, extra))
        if not active:
            raise ValueError(f"Unresolved fixture dependencies: {queue}")
        streams = [job.process.stdout for job in active if job.process.stdout is not None]
        ready, _, _ = select.select(streams, [], [], 0.05)
        ready_ids = {id(stream) for stream in ready}
        now = time.monotonic()
        if budget is not None:budget.check(now)
        still: list[Job] = []
        for job in active:
            if job.process.stdout is not None and id(job.process.stdout) in ready_ids:
                job.drain()
            result = settle_job(job, now, job.case.timeout if timeout is None else timeout)
            if result is None:
                still.append(job)
                continue
            if result["passed"] and job.name in setups:
                absent = [stage for stage in setups[job.name] if not fixtures.ready(stage)]
                if absent:
                    result["passed"] = False
                    result["errors"].append(f"Setup omitted {absent}")
            finished[job.name] = result
            if job.name in setups:
                fixtures.unproven([stage for name, makes in setups.items() for stage in makes
                                   if not finished.get(name, {}).get("passed")])
            print(("PASS " if result["passed"] else "FAIL ") + f"{job.name} {result['seconds']:.1f}s " + "; ".join(result["summaries"]), flush=True)
            if not result["passed"]:
                print("  " + next(iter(result["errors"]), "No passing summary or clean exit"), result["phases"], flush=True)
                print("  " + result["log"], flush=True)
            publish()
        active = still
    blocked = [row for row in finished.values() if "blocked_by" in row]
    for cause in dict.fromkeys(row["blocked_by"] for row in blocked):
        names = [row["name"] for row in blocked if row["blocked_by"] == cause]
        print(f"NOT RUN {len(names)} waiting on {cause}: {', '.join(names[:5])}", flush=True)
    publish()
    return [finished[name] for name in chosen]


class RuntimeBudget:
    """A performance warning, never a timeout or correctness failure."""
    def __init__(self, started: float, seconds: float = 60.0):
        self.started, self.seconds, self.warned = started, seconds, False

    def check(self, now: float) -> bool:
        if not self.warned and now - self.started > self.seconds:
            self.warned = True
            print(f"WARNING: routine verification exceeded {self.seconds:g} seconds. Improve slow tests; do not raise the performance budget. Checks will finish normally.", flush=True)
            return True
        return False


def case_seconds() -> dict[str, float]:
    """Each case's and setup job's seconds on GitHub (tools/ci_seconds.py writes them)."""
    path = PROJECT / "tests" / "case_seconds.json"
    return json.loads(path.read_text()) if path.is_file() else {}


def shard_of(chosen: list[str], available: dict[str, Case], shard: str, seconds: dict[str, float] | None = None,
             saves_made: bool = False) -> list[str]:
    """Part INDEX/COUNT of the cases, including the cost of each part's saves."""
    index, count = (int(part) for part in shard.split("/"))
    if not 1 <= index <= count:
        raise ValueError(shard)
    return dealt(chosen, available, count, seconds, saves_made)[index - 1][0]


def dealt(chosen: list[str], available: dict[str, Case], count: int, seconds: dict[str, float] | None = None,
          saves_made: bool = False) -> list[tuple[list[str], float]]:
    """Every part's cases, and the seconds of those and of the staged saves it makes for them."""
    seconds = case_seconds() if seconds is None else seconds
    order, bases = stage_order(), recipe_bases()
    weigh = lambda name: seconds.get(name, 40.0 if name not in available or available[name].stage else 5.0)

    def setups(stage: str) -> set[str]:
        if not stage or saves_made:
            return set()
        jobs = {FIXTURE_JOB} | ({recipe_job(stage, bases)} if stage in bases else set())
        at = order.index(bases.get(stage, stage))
        return jobs | {name for handover, name in FIXTURE_HANDOVERS.items() if at > order.index(handover)}

    # Deal deeper fixtures first. A shard can run early cases while it
    # builds its later saves. Keep batches of the same save together.
    groups: dict[str, list[str]] = {}
    for name in sorted(chosen, key=lambda name: (-weigh(name), name)):
        groups.setdefault(available[name].stage, []).append(name)
    parts: list[tuple[list[str], set[str], float]] = [([], set(), 0.0) for _ in range(count)]
    # About three long cases. Use smaller batches for small named runs.
    batch_size = min(200, sum(map(weigh, chosen)) / count)
    for stage in sorted(groups, key=lambda stage: -len(setups(stage))):
        needs = setups(stage)
        batch = []
        weight = 0.0
        for name in groups[stage]:
            batch.append(name)
            weight += weigh(name)
            if name != groups[stage][-1] and stage and weight < batch_size:
                continue
            # An unbuilt save can also leave workers waiting. Prefer reuse
            # when loads are close, but charge the real setup cost only once.
            setup = [sum(weigh(job) for job in sorted(needs - jobs)) for _, jobs, _ in parts]
            i = min(range(count), key=lambda j: parts[j][2] + 1.5 * setup[j])
            names, jobs, load = parts[i]
            names.extend(batch)
            parts[i] = names, jobs | needs, load + setup[i] + weight
            batch = []
            weight = 0.0
    # Number shards by the first requested case they contain.
    rank = {name: i for i, name in enumerate(chosen)}
    parts.sort(key=lambda part: min(map(rank.get, part[0]), default=len(rank)))
    return [(names, load) for names, _, load in parts]


def main(diagnostic: bool = False) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true")
    selection = parser.add_mutually_exclusive_group()
    if not diagnostic:
        selection.add_argument("--full", action="store_true", help="Entire routine inventory (merge or scheduled run)")
        selection.add_argument("--since", metavar="REF", help="Plan changes against REF (default HEAD)")
        parser.add_argument("--plan", action="store_true", help="Explain selection without starting Godot")
    selection.add_argument("--only", nargs="+", help="Case names from --list")
    parser.add_argument("--jobs", type=int, default=1 if diagnostic else 3, help="Independent cases to run at once")
    parser.add_argument("--shard", metavar="INDEX/COUNT", help="Run one part of the chosen cases, e.g. 2/5 (GitHub Actions runs the parts side by side)")
    saves = parser.add_mutually_exclusive_group()
    saves.add_argument("--make-saves", action="store_true", help="Only make the staged saves the chosen cases start from")
    saves.add_argument("--saves-made", action="store_true", help="Another job made the staged saves: a case whose save is missing fails at once")
    saves.add_argument("--trim-saves", action="store_true", help="After --make-saves on GitHub: drop other folders and every save whose setup job didn't pass")
    parser.add_argument("--timeout", type=float,
                        help="Override every case's timeout in seconds (default 180)")
    args = parser.parse_args()
    if args.timeout is not None and args.timeout <= 0:
        parser.error("--timeout must be positive")
    if args.jobs < 1:
        parser.error("--jobs must be at least 1")
    if args.trim_saves:
        print("{}-{}".format(*trim_saves(PROJECT / "verification" / "stage-fixtures")))
        return 0
    try:
        available = cases(diagnostic)
    except ValueError as error:
        parser.error(str(error))
    if args.list:
        print("\n".join(available))
        return 0
    if diagnostic and not args.only:
        parser.error("Diagnostics require --only NAME ...; there is no run-all mode. Use --list.")
    plan = {}
    if not diagnostic and not args.only and not args.full:
        import test_plan
        paths = test_plan.changed_files(args.since or "HEAD")
        selected, deferred, unmatched = test_plan.select(paths, available, case_seconds())
        plan = {"selected": selected, "deferred": deferred, "unmatched": unmatched}
        chosen = list(selected)
        for path in unmatched:
            print("NO DIRECT COVERAGE", path)
        print(f"EDIT CHECK {len(chosen)} selected, {len(deferred)} other consumers deferred")
        if not chosen:
            print("NOT RUN No workshop changes selected. Use --since REF or --only NAME.")
            return 0
    else:
        chosen = list(dict.fromkeys(args.only or list(available)))
    unknown = set(chosen) - available.keys()
    if unknown:
        parser.error("Unknown cases: " + ", ".join(sorted(unknown)))
    if getattr(args, "plan", False):
        for name in chosen:
            print(name, available[name].stage or "-", plan.get("selected", {}).get(name, "explicit"))
        if plan.get("deferred"):
            print("DEFERRED sample", " ".join(plan["deferred"][:10]))
        return 0
    if args.shard:
        try:
            chosen = shard_of(chosen, available, args.shard, saves_made=args.saves_made)
        except ValueError:
            parser.error("--shard needs INDEX/COUNT, e.g. 2/5")
        if not chosen:
            print(f"REGRESSIONS none in part {args.shard}")
            return 0
    if any(available[name].kind != "python" for name in chosen) and not (PROJECT / ".godot/imported").is_dir():
        parser.error("Assets need importing before verification. Run ./play.command --headless --editor --import --quit separately; import time is not test time.")
    refresh = "not needed"
    before = None
    if any(available[name].kind != "python" for name in chosen):
        # Keep engine logs, temporary saves and launch smoke away from the player's profile.
        binary = Path.home() / ".cache/gundam-tools/Godot-4.7.2/Godot.app/Contents/MacOS/Godot"
        if binary.is_file():
            os.environ.setdefault("GODOT_BIN", str(binary))
        profile = tempfile.TemporaryDirectory(prefix="workshop-tests-")
        os.environ.update(HOME=profile.name, XDG_DATA_HOME=profile.name, XDG_CONFIG_HOME=profile.name)
        # Reuse a successful editor scan until an import or script changes.
        # Editor state lives in the project, independent of the test profile.
        before = fingerprints()
        engine = engine_version()
        marker = PROJECT / ".godot" / "regression-refresh"
        def scan_key(hashes):
            files = {k: v for k, v in hashes.items() if k.startswith("game/workshop/")
                     and not k.endswith((".py", ".json"))}
            return hashlib.sha256(json.dumps([engine, files], sort_keys=True).encode()).hexdigest()
        if engine != "unknown" and marker.is_file() and marker.read_text() == scan_key(before):
            refresh = "reused"
        else:
            refresh_started = time.monotonic()
            scan = subprocess.run([str(ROOT / "play.command"), "--headless", "--editor", "--import"],
                                  cwd=ROOT, capture_output=True, text=True)
            if scan.returncode:
                parser.error("Godot import failed: " + (scan.stdout + scan.stderr)[-1500:])
            before = fingerprints()
            marker.write_text(scan_key(before))
            refresh = f"{time.monotonic() - refresh_started:.1f}s"
        print("REFRESH", refresh, flush=True)
    started = time.monotonic()
    budget = None if diagnostic else RuntimeBudget(started)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    expected = case_seconds() if args.shard else expected_seconds(PROJECT / "verification")
    output = PROJECT / "verification" / (("diagnostics-" if diagnostic else "regressions-") + stamp)
    output.mkdir(parents=True)
    if before is None:
        before = fingerprints()
    print("REGRESSION_OUTPUT " + str(output), flush=True)
    fixtures = None
    staged = [available[name].stage for name in chosen if available[name].stage]
    if staged:
        keys = boundary_keys(before, engine)
        key = save_generation(keys)
        fixtures = StageFixtures.prepare(PROJECT / "verification" / "stage-fixtures", key,
                                         list(dict.fromkeys(staged)), keys)
        print(f"STAGE_FIXTURES {fixtures.folder.name}: " + (f"making {', '.join(fixtures.missing())}" if fixtures.missing() else "reused"), flush=True)
    if args.make_saves:
        chosen = []
        (PROJECT / "verification" / "stage-fixtures").mkdir(parents=True, exist_ok=True)
        (PROJECT / "verification" / "stage-fixtures" / "made.txt").write_text(fixtures.folder.name + "\n" if fixtures else "none\n")
    results = run_pool(chosen, available, output, args.jobs, args.timeout, budget, fixtures,
                       None if diagnostic else expected, args.saves_made)
    unchanged = fingerprints() == before
    passed = all(case["passed"] for case in results) and unchanged
    elapsed = time.monotonic() - started
    if budget is not None:budget.check(time.monotonic())
    report = {"plan": plan, "seconds": round(elapsed, 3), "performance_warning": bool(budget and budget.warned), "diagnostic": diagnostic, "asset_import": refresh, "passed": passed, "rendered": False, "inputs_unchanged": unchanged,
              "input_hashes": before, "cases": results}
    (output / "results.json").write_text(json.dumps(report, indent=2) + "\n")
    print("SLOWEST " + "; ".join(f"{case['name']} {case['seconds']:.3f}s {case.get('phases', {})}" for case in sorted(results, key=lambda case: case["seconds"], reverse=True)[:5]))
    print(f"TOTAL {elapsed:.3f}s (includes fingerprinting and process startup; asset import is separate setup)")
    print(("DIAGNOSTICS " if diagnostic else "REGRESSIONS ") + ("PASS" if passed else "FAIL") + f" {sum('blocked_by' not in r for r in results)} ran, {sum('blocked_by' in r for r in results)} blocked; inputs unchanged={unchanged}")
    return 0 if passed else 1

