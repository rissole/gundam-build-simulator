"""One command for a branch review (design/game/review-process.md).

    python3 game/workshop/tools/run_review.py                 # main...HEAD
    python3 game/workshop/tools/run_review.py d642585^..d6af20f
    python3 game/workshop/tools/run_review.py --no-regressions # data rules and the plan only

From a git range it works out what changed and runs, in order:
  (a) the data and text rules (tools/review_rules.py, seconds, no Godot), with
      the known-issue ratchets against the range's base;
  (b) the routine regression cases whose inputs the diff touches, through
      run_regressions.py --only (a case's inputs: its script's res:// and
      class_name closure, the staged-save fixture for staged cases, and for
      Python suites their tools imports and the files they name). By default
      only the cases that read a changed file themselves, plus the startup
      smoke; --broad adds those that read it only through the workshop boot
      (the author's routine run already covers them);
  (c) tools/geometry_review.py for the stages and pages the diff affects, when
      that tool exists (changed pages, pages that operate a changed machine,
      and for shared code or layout the foot stage as a canary, or with
      --broad every demo stage, foot to right_leg_dock);
  (d) the one scripted real-input check it recommends per changed page
      (tier 3: listed, never run here).
It ends with a one-screen summary: pass/fail per tier, failures with a repro,
and what a person still has to judge. Tests run on the working tree: check out
the range's head first. Headless only; it never opens a window.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
PROJECT = TOOLS.parent
ROOT = PROJECT.parents[1]
PREFIX = "game/workshop/"
sys.path.insert(0, str(TOOLS))
import player_text  # noqa: E402
import review_rules  # noqa: E402

GEOMETRY = TOOLS / "geometry_review.py"
# Scripts that only draw panels and menus: no stage's geometry depends on them.
UI_ONLY = {"hud.gd", "manual_panel.gd", "manual_browser.gd", "pause_menu.gd", "stage_picker.gd", "loading_screen.gd",
           "action_bar.gd", "manual_diagram.gd", "stage_diagram.gd", "manual_progress.gd", "manual_objectives.gd",
           "manual_cue_marker.gd", "player_names.gd", "shader_warmup.gd"}
# Content assets whose changes stay inside some stages (the rest touch every stage).
ASSET_STAGES = {
    "foot-build-content.json": ("foot", "actuator", "foot_drives", "foot_sole"),
    "orientation-content.json": ("orientation",), "orientation-cog-sources.json": ("orientation",),
    "orientation-lights.json": ("orientation",), "orientation-wreck.json": ("orientation",),
    "manual-chapters.json": (), "build-stages.json": (),
}
# Shared code or layout reaches every stage. The geometry review then takes the
# stages whose own pages or machines changed plus the foot stage as a canary;
# --broad takes the demo's stages: from the foot to the right leg docked under
# the hip (the stages before the chest). Later stages are not played and some
# do not stage (TESTING.md).
DEMO_FIRST, DEMO_END = "foot", "chest"
# Machines whose parts ride a build beyond the pages that work them: the
# braces stay on each leg through its dock (their handles are swept, and
# their refusals read, only where the leg is fitted and moved).
MACHINE_STAGES = {"joint_restraints": ("left_leg_dock", "right_leg_dock")}
CANARY = "foot"
DEFINITIONS = {"assembly-definitions.json", "pitch-actuator-definitions.json", "leg-prototype-definitions.json",
               "robot-definitions.json", "foot-build-definitions.json", "leg-armour.json", "leg-wiring.json", "knee-cylinders.json", "core-build.json", "chest-build.json", "engine-build.json", "engine-fit.json", "band.json", "pump.json", "chamber.json", "thrust.json", "bell.json", "eye-build.json"}


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def resolve(spec: str) -> tuple[str, str]:
    """(base, head) commits of a range: A...B uses the merge base, A..B uses A, X means X..HEAD."""
    if "..." in spec:
        a, b = spec.split("...", 1)
        head = git("rev-parse", b or "HEAD").strip()
        return git("merge-base", a or "HEAD", head).strip(), head
    if ".." in spec:
        a, b = spec.split("..", 1)
        return git("rev-parse", a).strip(), git("rev-parse", b or "HEAD").strip()
    return git("rev-parse", spec).strip(), git("rev-parse", "HEAD").strip()


# --------------------------------------------------------------------------
# (b) Which routine cases read the changed files.

RES = re.compile(r"res://([^\"'\s)\]]+)")
TEXT_SUFFIXES = {".gd", ".tscn", ".tres", ".gdshader", ".json", ".godot", ".cfg"}


# A test-kit helper that load()s a file at run time inside one function (the
# harness's workshop boot) passes it on only to suites that call the function.
LAZY_KIT = "tests/kit/"


class Graph:
    """res:// and class_name references between the project's files. Edges from
    a test-kit `load("res://...")` are lazy: they count for a suite only when
    something in its closure calls the function that holds them."""

    def __init__(self):
        self.edges: dict[str, set[str]] = defaultdict(set)
        self.lazy: dict[str, list[tuple[str, str]]] = defaultdict(list)  # kit file -> [(function, target)]
        self.texts: dict[str, str] = {}
        classes: dict[str, str] = {}
        files = [p for p in PROJECT.rglob("*") if p.is_file() and p.suffix in TEXT_SUFFIXES
                 and ".godot" not in p.relative_to(PROJECT).parts[:1] and "verification" not in p.parts]
        texts = {}
        for path in files:
            rel = str(path.relative_to(PROJECT))
            try:
                texts[rel] = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            if rel.startswith(LAZY_KIT) and rel.endswith(".gd"):
                function = ""
                for line in texts[rel].splitlines():
                    header = re.match(r"^(?:static )?func (\w+)", line)
                    if header:
                        function = header.group(1)
                    for target in RES.findall(line):
                        if function and re.search(r'\bload\(\s*"res://' + re.escape(target), line):
                            self.lazy[rel].append((function, target))
                        else:
                            self.edges[rel].add(target)
            else:
                for target in RES.findall(texts[rel]):
                    self.edges[rel].add(target)
            if path.suffix == ".gd":
                match = re.search(r"^class_name\s+(\w+)", texts[rel], re.M)
                if match:
                    classes[match.group(1)] = rel
        self.texts = texts
        # The functions each script calls, for the lazy kit edges.
        self.calls = {rel: set(re.findall(r"\b(\w+)\(", text)) for rel, text in texts.items() if rel.endswith(".gd")}
        self._callers: dict[tuple[str, str], set[str]] = {}
        if classes:
            pattern = re.compile(r"\b(" + "|".join(sorted(classes, key=len, reverse=True)) + r")\b")
            for rel, text in texts.items():
                if rel.endswith(".gd"):
                    for name in set(pattern.findall(text)):
                        if classes[name] != rel:
                            self.edges[rel].add(classes[name])

    def callers(self, kit: str, function: str) -> set[str]:
        """The function and every function of the kit file that calls it, transitively."""
        if (kit, function) in self._callers:
            return self._callers[kit, function]
        bodies = dict(re.findall(r"^(?:static )?func (\w+)\(.*?\n(.*?)(?=^(?:static )?func |\Z)",
                                 self.texts.get(kit, ""), re.S | re.M))
        names, grown = {function}, True
        while grown:
            grown = False
            for name, body in bodies.items():
                if name not in names and any(re.search(r"\b" + n + r"\(", body) for n in names):
                    names.add(name)
                    grown = True
        self._callers[kit, function] = names
        return names

    def closure(self, roots, opaque: frozenset = frozenset()) -> set[str]:
        """Files reachable from roots; an opaque file is reached but not followed."""
        seen: set[str] = set()
        stack = list(roots)
        while True:
            while stack:
                node = stack.pop()
                if node in seen:
                    continue
                seen.add(node)
                if node not in opaque:
                    stack.extend(self.edges.get(node, ()))
            # Lazy kit loads whose function (or a kit function calling it) a file in the closure calls.
            for kit, entries in self.lazy.items():
                if kit not in seen:
                    continue
                for function, target in entries:
                    if target not in seen and any(
                            not self.callers(kit, function).isdisjoint(self.calls[f])
                            for f in seen if f != kit and f in self.calls):
                        stack.append(target)
            if not stack:
                return seen


def python_closure(test_file: Path) -> tuple[set[str], str]:
    """(project files a Python suite imports, all of their source text)."""
    seen: set[Path] = set()
    stack = [test_file]
    while stack:
        path = stack.pop()
        if path in seen or not path.is_file():
            continue
        seen.add(path)
        for module in re.findall(r"^\s*(?:from|import)\s+(\w+)", path.read_text(encoding="utf-8"), re.M):
            for folder in (TOOLS, PROJECT / "tests"):
                if (folder / (module + ".py")).is_file():
                    stack.append(folder / (module + ".py"))
    source = "\n".join(p.read_text(encoding="utf-8") for p in seen)
    return {str(p.relative_to(PROJECT)) for p in seen}, source


# The whole workshop: a suite that boots it reads every runtime file through it.
WORKSHOP_SCENE = frozenset({"scenes/workshop.tscn"})
SMOKE = "workshop_smoke_test"
# Reads the machines only through the boot, but judges every solid they build:
# it always runs when a changed script builds solids or the layout changes.
CLEARANCE = "equipment_clearance_test"
SOLIDS = re.compile(r"StaticBody3D|AnimatableBody3D|CollisionShape3D|\bbox\(.*\btrue\)")


def builds_solids(rel: str) -> bool:
    if rel == "assets/workshop-layout.json":
        return True
    path = PROJECT / rel
    return (rel.startswith("scripts/") and rel.endswith(".gd") and path.is_file()
            and bool(SOLIDS.search(path.read_text(errors="replace"))))


def select_cases(changed: list[str], readers=None) -> tuple[list[str], list[str], dict[str, str], list[str]]:
    """(direct cases, broad cases, case -> the changed file that selects it, changed inputs no case reads).
    Direct cases read a changed file themselves (or are Python suites, or the
    one startup smoke, or the clearance suite when solids may have changed);
    broad cases read it only through the workshop boot."""
    import regression_support
    from test_inventory import STAGED
    cases = regression_support.cases()
    inputs = []
    for path in changed:
        if path == "play.command":
            inputs.append(path)
        elif path.startswith(PREFIX):
            rel = path[len(PREFIX):]
            if Path(rel).suffix in regression_support.INPUT_SUFFIXES and not rel.startswith("verification/"):
                inputs.append(rel.removesuffix(".import"))
        elif path.startswith("models/foot-fa01/"):
            inputs.append(path)
    graph = Graph()
    global_inputs = {"project.godot", "play.command"}
    fixture = graph.closure([regression_support.FIXTURE_SCRIPT])
    fixture_direct = graph.closure([regression_support.FIXTURE_SCRIPT], WORKSHOP_SCENE)
    chosen: dict[str, str] = {}
    direct: set[str] = set()
    read_by_some = set()
    for name, case in cases.items():
        if case.kind == "python":
            test_file = Path(case.arguments[case.arguments.index("-p") + 1])
            files, source = python_closure(PROJECT / "tests" / test_file)
            all_assets = bool(re.search(r'"assets"\)?\.glob\(|/ "assets"\)\.glob', source))
            all_scripts = bool(re.search(r'"scripts"\)?\.glob\(|/ "scripts"\)\.glob', source))
            for rel in inputs:
                hit = (rel in files or Path(rel).name in source
                       or (all_assets and rel.startswith("assets/")) or (all_scripts and rel.startswith("scripts/"))
                       or (rel.startswith("models/") and "models" in source))
                if hit:
                    chosen.setdefault(name, rel)
                    direct.add(name)
                    if readers is not None:readers[rel].append(name)
                    read_by_some.add(rel)
            continue
        roots = [case.arguments[case.arguments.index("--script") + 1]] if "--script" in case.arguments else []
        staged = name in STAGED
        closure = graph.closure(roots) | (fixture if staged else set())
        near = graph.closure(roots, WORKSHOP_SCENE) | (fixture_direct if staged else set())
        for rel in inputs:
            if rel in closure or rel in global_inputs:
                chosen.setdefault(name, rel)
                read_by_some.add(rel)
                if rel in near or rel in global_inputs or name == SMOKE or (name == CLEARANCE and builds_solids(rel)):
                    direct.add(name)
                    if readers is not None:readers[rel].append(name)
    unread = [rel for rel in inputs if rel not in read_by_some]
    ordered = [name for name in cases if name in chosen]
    return ([n for n in ordered if n in direct], [n for n in ordered if n not in direct], chosen, unread)


# Above this many Godot cases, (b) narrows to the cases that name what changed,
# the cases staged at the stages geometry chose, and the startup smoke; the
# rest are listed for --broad.
CAP = 15
# Quick suites that walk every manual page with their own list of machines: a
# changed manual, or a machine new to it, always runs them, above the cap.
MANUALS = ("manual_completion_test", "manual_objectives_test", "manual_walk_test", "robot_content_test")
# What either leg draws comes from this registry: changed, its suite always runs.
LOOKS = ("visual_models_test",)


def touched_names(changed: list[str], base: str, head: str | None) -> set[str]:
    """Words a suite would use for what the diff touched: each changed file's
    name and class_name, and the functions whose bodies or signatures changed."""
    words: set[str] = set()
    for path in changed:
        if not path.startswith(PREFIX):
            continue
        rel = path[len(PREFIX):]
        words.add(Path(rel).name)
        if not rel.endswith(".gd"):
            continue
        text = (PROJECT / rel).read_text(errors="replace") if (PROJECT / rel).is_file() else ""
        declared = re.search(r"^class_name\s+(\w+)", text, re.M)
        if declared:
            words.add(declared.group(1))
        diff = git("diff", "-U0", base, *([head] if head else []), "--", path)
        for line in diff.splitlines():
            if line.startswith("@@") or (line[:1] in "+-" and not line.startswith(("+++", "---"))):
                words.update(re.findall(r"\bfunc\s+(\w+)", line))
    return words


def page_walks(content: review_rules.Content) -> dict[tuple[str, int], list[str]]:
    """(definition, page index) -> the cue walks (CUE_WALKS) that look at the
    page. A walk's from:to counts its stage's pages in the manual's order."""
    from test_inventory import CUE_WALKS, CUE_CASES
    steps: dict[str, list[tuple[str, int]]] = {}
    for chapter in content.chapters:
        order = steps.setdefault(review_rules.chapter_stage(chapter["id"]), [])
        for step in chapter.get("steps", []):
            if isinstance(step, list) and len(step) == 2 and tuple(step) not in order:
                order.append(tuple(step))
    result: dict[tuple[str, int], list[str]] = {}
    for name, (base, _, _) in CUE_CASES.items():
        walk = CUE_WALKS[base]
        stage, first, last = (walk.split(":") + ["1", "9999"])[:3] if ":" in walk else (walk, "1", "9999")
        for owner, index in steps.get(stage, [])[int(first) - 1:int(last)]:
            found = result.setdefault((content.instances.get(owner, owner), int(index)), [])
            if name not in found:
                found.append(name)
    return result


def narrow(direct: list[str], changed: list[str], stages: dict, words: set[str]) -> tuple[list[str], list[str]]:
    """(cases to run, cases left for --broad) when more than CAP Godot cases
    read the diff: changed suites, suites naming a touched file, class or
    function, the cases staged at the geometry stages, and the smoke."""
    import regression_support
    from test_inventory import STAGED
    cases = regression_support.cases()
    godot = [n for n in direct if cases[n].kind != "python"]
    if len(godot) <= CAP:
        return direct, []
    changed_suites = {Path(p).stem for p in changed if p.startswith(PREFIX + "tests/")}

    @lru_cache(None)
    def names_it(name: str) -> int:
        """How often: the suite about the file comes before one that calls it once."""
        case = cases[name]
        if "--script" not in case.arguments:
            return 0
        text = (PROJECT / case.arguments[case.arguments.index("--script") + 1]).read_text(errors="replace")
        # One pass over the suite, not one per word: a large branch touches thousands of names.
        called, named = Counter(re.findall(r"\b(\w+)\(", text)), Counter(re.findall(r"\w+", text))
        return sum((called if word[:1].islower() else named)[word] if re.fullmatch(r"\w+", word)
                   else len(re.findall(r"\b" + re.escape(word) + (r"\(" if "." not in word and word[:1].islower() else r"\b"), text)) if word in text else 0
                   for word in words)

    ranked = ([n for n in godot if n in changed_suites] + [n for n in godot if n == SMOKE]
              + sorted(filter(names_it, godot), key=names_it, reverse=True) + [n for n in godot if STAGED.get(n, "").split("_flight")[0] in stages])
    keep = list(dict.fromkeys(ranked))[:CAP]
    for must in (CLEARANCE, SMOKE):
        if must in godot and must not in keep:
            keep = keep[:CAP - 1] if len(keep) >= CAP else keep
            keep.insert(0, must)
    if any(Path(p).name in DEFINITIONS for p in changed):
        keep += [n for n in MANUALS if n in godot and n not in keep]
    if any(Path(p).name == "visual-models.json" for p in changed):
        keep += [n for n in LOOKS if n in godot and n not in keep]
    kept = [n for n in direct if n in keep or cases[n].kind == "python"]
    return kept, [n for n in godot if n not in keep]


def run_regressions(names: list[str], log: Path) -> dict:
    """Run the chosen cases through run_regressions.py; its own report decides."""
    if not names:
        return {"status": "SKIP", "note": "no routine case reads a changed file"}
    started = time.monotonic()
    command = [sys.executable, str(TOOLS / "run_regressions.py"), "--only", *names]
    with log.open("w") as out:
        process = subprocess.run(command, cwd=ROOT, stdout=out, stderr=subprocess.STDOUT)
    text = log.read_text(errors="replace")
    output = re.search(r"^REGRESSION_OUTPUT (.+)$", text, re.M)
    results = {}
    if output and (Path(output.group(1)) / "results.json").is_file():
        results = json.loads((Path(output.group(1)) / "results.json").read_text())
    failed = [c for c in results.get("cases", []) if not c.get("passed") and not c.get("blocked_by")]
    warning = "WARNING: routine verification exceeded" in text
    notes = []
    blocked = [c["name"] for c in results.get("cases", []) if c.get("blocked_by")]
    if blocked:
        notes.append(f"{len(blocked)} blocked by missing prerequisites")
    if warning:
        notes.append("the runner's 60 s warning fired (a speed note, not a pass)")
    if results and not results.get("inputs_unchanged", True):
        notes.append("inputs changed during the run")
    if not results:
        tail = "\n".join(text.splitlines()[-8:])
        failed = [{"name": "run_regressions.py", "log": str(log), "errors": [tail]}]
    return {"status": "PASS" if process.returncode == 0 and not failed else "FAIL",
            "seconds": round(time.monotonic() - started, 1), "cases": len(names), "failed": failed,
            "passed": [c["name"] for c in results.get("cases", []) if c.get("passed")],
            "log": str(log), "notes": notes, "blocked": blocked}


def walk_result(name: str, tier: dict) -> str:
    """A cue walk's result: only a case the runner reported on has one."""
    if name in tier.get("passed", []):
        return "pass"
    return "FAIL" if name in {item["name"] for item in tier.get("failed", [])} else "not run"


# --------------------------------------------------------------------------
# (a) Generated data stays byte-identical to its generator (README order).

GENERATORS = ("author_foot_sources", "author_workshop_blockout", "author_pitch_actuator", "author_leg_prototype",
              "author_foot_build", "author_hip_build", "author_orientation", "author_visual_models",
              "core_passage", "author_core_build", "author_chest_build", "author_engine_build", "author_booster_parts", "author_band", "author_pump", "author_chamber", "author_thrust", "author_bell")


def code_strings(path: Path) -> str:
    """The string literals of a Python file's code, without its docstrings."""
    import ast
    tree = ast.parse(path.read_text(encoding="utf-8"))
    docs = {id(node.body[0].value) for node in ast.walk(tree)
            if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)) and node.body
            and isinstance(node.body[0], ast.Expr) and isinstance(node.body[0].value, ast.Constant)}
    return "\n".join(node.value for node in ast.walk(tree)
                     if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docs)


def generators_to_check(changed: list[str]) -> list[str]:
    """Generators whose source or tools imports changed, or whose code names a
    changed asset or model folder in a string."""
    chosen = []
    for name in GENERATORS:
        files, _ = python_closure(TOOLS / (name + ".py"))
        named = code_strings(TOOLS / (name + ".py"))
        for path in changed:
            rel = path[len(PREFIX):] if path.startswith(PREFIX) else path
            folder = path.split("/")[1] if path.startswith("models/") and path.count("/") > 1 else ""
            if (rel in files or (rel.startswith("assets/") and Path(rel).name in named)
                    or (folder and folder in named)):
                chosen.append(name)
                break
    return chosen


def start_generators(names: list[str], out: Path) -> list[dict]:
    """Start each generator's --check; a thread notes when it ends."""
    import threading
    jobs = []
    for name in names:
        log = out / f"{name}-check.log"
        process = subprocess.Popen([sys.executable, str(TOOLS / (name + ".py")), "--check"], cwd=ROOT,
                                   stdout=log.open("w"), stderr=subprocess.STDOUT)
        job = {"name": name, "process": process, "log": log, "started": time.monotonic()}

        def wait(job=job) -> None:
            job["process"].wait()
            job["ended"] = time.monotonic()
        job["thread"] = threading.Thread(target=wait, daemon=True)
        job["thread"].start()
        jobs.append(job)
    return jobs


def finish_generators(jobs: list[dict]) -> list[dict]:
    results = []
    for job in jobs:
        job["thread"].join()
        code = job["process"].returncode
        results.append({"name": job["name"], "passed": code == 0, "seconds": round(job["ended"] - job["started"], 1),
                        "log": str(job["log"]),
                        "errors": job["log"].read_text(errors="replace").splitlines()[-3:] if code else []})
    return results


# --------------------------------------------------------------------------
# (c) Which stages and pages the diff affects.

def changed_pages(base: review_rules.Content, head: review_rules.Content) -> set[tuple[str, int]]:
    """(definition, page index) whose page, or a slot it names, differs between base and head."""
    pages = set()
    for aid, definition in head.definitions["assemblies"].items():
        old = base.definitions["assemblies"].get(aid, {})
        old_pages, new_pages = old.get("manual", []), definition.get("manual", [])
        old_slots, new_slots = old.get("slots", {}), definition.get("slots", {})
        changed_slots = {sid for sid in set(old_slots) | set(new_slots) if old_slots.get(sid) != new_slots.get(sid)}
        for index, page in enumerate(new_pages):
            named = set(page.get("slots", []))
            for objective in page.get("objectives", []) or []:
                named |= set(objective.get("slots", []) or []) | {objective.get("slot", "")}
            if index >= len(old_pages) or old_pages[index] != page or named & changed_slots:
                pages.add((aid, index))
    return pages


def operating(content: review_rules.Content, machines: set[str]) -> set[tuple[str, int]]:
    """Pages with an objective that works one of the machines."""
    pages = set()
    for aid, index, page in content.pages():
        for objective in page.get("objectives", []) or []:
            via = objective.get("via") if isinstance(objective.get("via"), dict) else {}
            if objective.get("machine") in machines or via.get("machine") in machines:
                pages.add((aid, index))
    return pages


def affected(changed: list[str], head_src: review_rules.Source, head: review_rules.Content,
             base: review_rules.Content, broad: bool = False):
    """({stage: page ids}, {stage: why}, changed pages, {machine: pages that work it}).
    An empty page set means the whole stage."""
    stage_ids = [s["id"] for s in head.stages["stages"]]
    first = stage_ids.index(DEMO_FIRST) if DEMO_FIRST in stage_ids else 0
    demo = stage_ids[first:stage_ids.index(DEMO_END)] if DEMO_END in stage_ids[first:] else stage_ids[first:]
    stages: dict[str, set[str]] = {}
    why: dict[str, str] = {}
    pages: set[tuple[str, int]] = set()
    worked: dict[str, set[tuple[str, int]]] = {}
    loaders: dict[str, str] | None = None  # the scripts and data that can load a model or picture, read once

    def work(machines: set[str]) -> set[tuple[str, int]]:
        found = set()
        for machine in machines:
            worked[machine] = operating(head, {machine})
            found |= worked[machine]
        return found

    def whole(reason: str, only=None) -> None:
        shared = demo if broad else [s for s in demo if s == CANARY]
        for stage in (only if only is not None else shared):
            stages.setdefault(stage, set())
            why.setdefault(stage, reason)

    rels = [p[len(PREFIX):] for p in changed if p.startswith(PREFIX)]
    if any(Path(rel).name in DEFINITIONS or rel == "assets/hip-workshop.json" for rel in rels):
        pages |= changed_pages(base, head)
    direct = set(pages)
    for rel in rels:
        name = Path(rel).name
        if rel.startswith("scripts/") and rel.endswith(".gd"):
            if name in UI_ONLY:
                continue
            text = head_src.text(rel) or ""
            machines = set(re.findall(r'equipment_id\s*=\s*"(\w+)"', text))
            if machines:
                found = work(machines)
                pages |= found
                if not found:
                    whole(f"{name}: equipment no page operates")
                for machine in sorted(machines):
                    if machine in MACHINE_STAGES:
                        whole(f"{name}: {machine} rides the build to its dock", MACHINE_STAGES[machine])
            else:
                whole(f"{name}: shared code")
        elif rel.startswith("assets/") and name.endswith(".json"):
            if name in DEFINITIONS or name == "hip-workshop.json":
                if name == "hip-workshop.json":
                    whole("hip-workshop.json: hip rig and stores",
                          [s for s in stage_ids if s.startswith("hip") or s == "pelvis"])
                continue
            if name in ASSET_STAGES:
                whole(f"{name}", ASSET_STAGES[name])
            else:
                whole(f"{name}: layout or shared content")
        elif rel.startswith(("scenes/", "project.godot")) or rel.endswith((".gdshader", ".tres")):
            whole(f"{name}: shared scene or material")
        elif rel.startswith("assets/") and name.endswith((".glb", ".glb.import", ".png", ".png.import")):
            asset = rel.removesuffix(".import")
            # The scripts and data that load it carry the change to their stages.
            if loaders is None:
                files = [str(p.relative_to(PROJECT)) for p in [*(PROJECT / "scripts").glob("*.gd"), *(PROJECT / "assets").glob("*.json")]]
                loaders = {file: head_src.text(file) or "" for file in files}
            users = [file for file, text in loaders.items() if asset in text]
            for user in users:
                if user.startswith("scripts/") and Path(user).name not in UI_ONLY:
                    machines = set(re.findall(r'equipment_id\s*=\s*"(\w+)"', head_src.text(user) or ""))
                    pages |= work(machines) if machines else set()
                    if not machines:
                        whole(f"{name}: loaded by {Path(user).name}")
                elif user.startswith("assets/"):
                    whole(f"{name}: named by {Path(user).name}", ASSET_STAGES.get(Path(user).name))
    # Pages go to geometry_review as "<build instance>:<page index>", the
    # manual chapters' own [owner, index] (scripts/manual_progress.gd).
    places = review_rules.page_places(head)
    for aid, index in sorted(pages):
        for stage, instance in places.get((aid, index), []):
            if stage in stages and not stages[stage] and stage in why:
                continue  # already the whole stage
            stages.setdefault(stage, set()).add(f"{instance}:{index}")
            why.setdefault(stage, "changed pages")
    return stages, why, sorted(direct), worked


def run_geometry(stages: dict[str, set[str]], log: Path) -> dict:
    if not stages:
        return {"status": "SKIP", "note": "no stage affected"}
    if not GEOMETRY.is_file():
        return {"status": "SKIP", "note": "tools/geometry_review.py is not on this branch",
                "planned": [geometry_command(s, p) for s, p in stages.items()]}
    started = time.monotonic()
    failed, outputs, blocked = [], [], []
    with log.open("w") as out:
        for stage, pages in stages.items():
            command = geometry_command(stage, pages)
            out.write("$ " + " ".join(command) + "\n")
            out.flush()
            process = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            out.write(process.stdout)
            outputs.append(process.stdout)
            if process.returncode != 0:
                lines = [line for line in process.stdout.splitlines() if "FAIL" in line][:5]
                failed.append({"name": stage, "repro": " ".join(command), "errors": lines or process.stdout.splitlines()[-5:]})
                if "GEOMETRY_REVIEW cannot make" in process.stdout:
                    blocked = list(stages)[len(outputs):]
                    out.write("NOT RUN after fixture failure " + ", ".join(blocked) + "\n")
                    break
    return {"status": "FAIL" if failed else "PASS", "seconds": round(time.monotonic() - started, 1),
            "stages": len(outputs), "blocked": blocked, "failed": failed, "log": str(log)}


def stage_shard(stages: dict[str, set[str]], shard: str) -> dict[str, set[str]]:
    """Part INDEX/COUNT of the stages, dealt out in turn: neighbours in the build
    order take about as long, and every stage lands in exactly one part."""
    index, count = (int(part) for part in shard.split("/"))
    if not 1 <= index <= count:
        raise ValueError(shard)
    return dict(list(stages.items())[index - 1::count])


def geometry_command(stage: str, pages: set[str]) -> list[str]:
    command = [sys.executable, str(GEOMETRY.relative_to(ROOT)), "--stage", stage]
    if pages:
        command += ["--pages", *sorted(pages)]
    return command


# --------------------------------------------------------------------------
# (d) One scripted real-input check per changed page (tier 3: listed only).

# Failures known to come from machine load, not the change (BRIEF-BUILD, TESTING.md).
LOAD_NOISE = {"workshop_surfaces_test": "complete within 5 seconds"}

RIG_MACHINES = {"leg_rail", "foot_carrier", "joint_restraints", "captive_controls"}
ROUTINE = "python3 game/workshop/tools/run_regressions.py --only "


def machine_name(machine: str) -> str:
    """The player's name for a machine (scripts/player_names.gd EQUIPMENT)."""
    text = (PROJECT / "scripts/player_names.gd").read_text(encoding="utf-8")
    match = re.search(r'"' + re.escape(machine) + r'":"([^"]+)"', text)
    return match.group(1) if match else machine


def recommend(content: review_rules.Content, aid: str, index: int, stages: list[str], machine: str = "") -> str:
    """The one scripted real-input check for a page (or for a machine at that page)."""
    page = content.definitions["assemblies"][aid]["manual"][index]
    objectives = page.get("objectives", []) or []
    machines = {machine} if machine else {o.get("machine") or (o.get("via") or {}).get("machine") for o in objectives} - {None}
    commands = {str(o.get("command", "")) for o in objectives if not machine or o.get("machine") == machine}
    fits = not machine and any(o.get("op") in ("fit", "seat") for o in objectives)
    stage = stages[0] if stages else ""
    if aid == "booster_bell_2":
        if "booster_bell_turn_second" in stages:
            return ROUTINE + ("bell_seal_second_test" if fits or "lap" in commands else "bell_turnover_second_test")
        if "home" in commands and "booster_bell_second" in stages:
            return ROUTINE + "bell_table_second_test bell_ride_second_test"
        if "swap" in commands:
            return ROUTINE + "bell_swap_test bell_swap_hand_test"
        if "service_crane" in machines:
            return ROUTINE + ("bell_lower_ride_second_test" if "booster_bell_mouth_second" in stages else "bell_ride_second_test")
        # The paired hand groups use the original table, tools and slot dependencies.
        stages = [key.removesuffix("_second") for key in stages]
        aid = "booster_bell_1"
    if aid == "booster_bell_1":
        if "booster_bell_turn" in stages:
            return ROUTINE + ("bell_seal_test" if fits or "lap" in commands else "bell_turnover_test")
        if "booster_bell_lip" in stages:
            return ROUTINE + "bell_lip_test"
        if "booster_bell_shield" in stages:
            return ROUTINE + "bell_shield_test"
        if "booster_bell_fill" in stages:
            return ROUTINE + "bell_fill_test"
        if "booster_bell_mouth" in stages:
            return ROUTINE + "bell_mouth_test" + (" bell_lower_ride_test" if "service_crane" in machines else "")
        if "booster_bell_hoops" in stages:
            return ROUTINE + "bell_hoops_test deep_aisles_input_hoops_test"
        if "booster_bell_tubes" in stages:
            return ROUTINE + "bell_tubes_test"
        if "booster_bell_wall" in stages:
            return ROUTINE + "bell_driver_test"
        if "service_crane" in machines:
            return ROUTINE + "bell_ride_test" + (" bell_table_test" if "bell_table" in machines else "")
        return ROUTINE + "bell_fittings_test"
    if aid in ("booster_ring_1", "booster_ring_2"):
        return ROUTINE + ("chamber_carry_test chamber_catch_test" if index == 0 else "chamber_ride_test chamber_wedge_test")
    if aid in ("booster_pump_1", "booster_pump_2"):
        if aid == "booster_pump_2" and index == 0:
            return ROUTINE + "pump_carry_test pump_swap_test swap_hands_test pump_sweep_test"
        check = ("pump_wheel_test", "pump_bearings_test", "pump_spin_test", "pump_volute_test",
                 "pump_elbow_test", "pump_hot_test")
        return ROUTINE + check[sum(index >= first for first in (2, 4, 7, 10, 11))]
    if aid in ("booster_band_1", "booster_band_2"):
        if aid == "booster_band_2" and index == 0:
            return ROUTINE + "band_carry_test band_swap_test swap_hands_test"
        check = ("band_shoes_test", "band_link_test", "band_link_test", "band_grip_test", "band_grip_test")[index]
        return ROUTINE + check + "  (same parts on the first band)"
    if aid == "seat_back":
        return ROUTINE + ("seat_back_test" if index < 3 else "chest_pages_test hand_motion_test" if index < 6 else "seat_reel_test")
    if aid in ("seat_reel", "seat_struts"):
        return ROUTINE + aid + "_test"
    if aid == "pilot_seat":
        return ROUTINE + ("seat_sit_test" if "sit" in commands else "chest_pages_test hand_motion_test")
    if aid == "chest_mount":
        return ROUTINE + ("mount_bench_test" if index < 4 else "mount_latch_test")
    if aid == "chest_base" and any(slot.startswith("mount_") for slot in page.get("slots", [])):
        return ROUTINE + "mount_deck_test swap_hands_mount_test"
    if stage == "chest_ribs":
        title = page.get("title", "")
        by = "crane" if "service_crane" in machines else "trolley" if title == "Leaning ribs" or title.endswith("column side") else "hoist"
        hand = "chest_spine_hand_input_test" if title.startswith("Spine") or "olumn" in title else "chest_ribs_hand_input_test"
        return ROUTINE + ("chest_forks_crane_input_test" if by == "crane" and "eader" not in title else f"chest_ribs_{by}_input_test") + f" {hand}"
    if stage == "cockpit_wheels":return ROUTINE + "cockpit_drive_input_test cockpit_press_input_test cockpit_brake_input_test"
    if stage == "cockpit_cage":return ROUTINE + "cockpit_light_input_test"
    if stage == "cockpit_floor":return ROUTINE + "cockpit_roll_input_test cockpit_stud_input_test cockpit_floor_hold_test"
    socket = {"chest_trial": ("trial","ringoff","dustcap"), "chest_rack": ("peg","hang"),
              "chest_spine": ("shoe","spine","foot","lead","bridge"), "chest_forks": ("clevis","bushes","pins"),
              "chest_plugs": ("leads","plugs","armplug")}
    if stage in socket:
        return ROUTINE + "chest_" + socket[stage][index] + "_input_test"
    if stage == "chest_halves":
        part = ("first","second","keys","keys","lips","lips")[index]
        return ROUTINE + "chest_half_" + part + "_input_test" + (" chest_half_liners_input_test" if index < 2 else "")
    if stage == "chest_bearing":
        return ROUTINE + "chest_" + ("liners","spring","ports","pump","bleed","ball")[index] + "_input_test"
    if stage == "chest_cup":
        if index == 5:return ROUTINE + "chest_cup_bolts_input_test"
        if index == 6:return ROUTINE + "chest_cup_cable_input_test"
        if index == 7:return ROUTINE + "chest_cup_lead_input_test"
        if index == 8:return ROUTINE + "chest_cup_lid_input_test"
        if index == 9:return ROUTINE + "chest_cup_saddle_input_test"
        if index == 10:return ROUTINE + "chest_cup_marry_input_test"
        if index == 11:return ROUTINE + "chest_cup_inside_input_test"
        if index >= 4:
            return ROUTINE + "chest_cup_box_input_test"
        return ROUTINE + ("chest_cup_rim_input_test" if index == 0 else
                          "chest_cup_petal_input_test chest_cup_side_1_input_test chest_cup_side_2_input_test chest_cup_side_3_input_test"
                          if index == 1 else "chest_cup_crown_input_test")
    if stage == "chest_turn":
        tests = ("chest_turn_input_test", "chest_turn_drum_input_test chest_turn_drum_hoist_input_test", "chest_turn_race_input_test",
                 "chest_turn_stops_input_test", "chest_turn_planets_input_test", "chest_turn_tongue_input_test chest_turn_plate_hoist_input_test",
                 "chest_turn_brake_input_test")
        return ROUTINE + tests[sum(index >= first for first in (2, 4, 8, 10, 13, 15))]
    if stage.startswith("intake_"):
        label = next(name for end, name in ((3, "frame"), (6, "rails"), (10, "vanes"), (12, "duct"),
                     (15, "rods"), (18, "motor"), (21, "hub"), (24, "fan"), (28, "filter")) if index < end)
        section = stage.split("_")[1] + "_" + label
        return ROUTINE + ("intake_input_test" if section == "right_frame" else "intake_input_" + section + "_test")
    if stage == "chest_hub_motor":
        return ROUTINE + ("chest_hub_input_test" if index < 4 else "chest_hub_brake_input_test" if index < 7 else "chest_hub_power_input_test")
    if stage == "chest_beam":
        title = page.get("title", "")
        hoisted = {"Shoulder blocks": "hoist", "Neck pad": "pad"}.get(title) or ("back" if "plate" in title else "second_rail" if title.startswith("Second") else "rails" if "rail" in title else "")
        by = "crane" if "service_crane" in machines else hoisted
        return ROUTINE + ("chest_stands_input_test " if index == 0 and aid == "chest_beam" else "") + (f"chest_beam_{by}_input_test " if by else "") + ("chest_beam_hand_input_test" if aid == "chest_beam" else "chest_beam_fixings_input_test")
    if stage == "chest_neck":
        title = page.get("title", "")
        by = {"Long webs": "neck_hoist", "Cross webs": "cross_webs_hoist", "Spoke carrier": "neck_carrier", "Bottom plate": "neck_carrier", "End plates": "neck_trolley"}.get(title, "neck_crane" if "service_crane" in machines else "")
        return ROUTINE + (f"chest_{by}_input_test " if by else "") + ("chest_ring_nut_input_test " if title == "Ring nut" else "") + ("chest_neck" if title in ("Trestles", "Spoke carrier") else "chest_nest") + "_hand_input_test"
    if stage == "chest_neck_walls":
        title = page.get("title", "")
        by = {"First side plate": "chest_walls_hoist", "Second side plate": "chest_second_wall_hoist"}[title] if title.endswith("side plate") else "chest_neck_cover" if title == "Underside cover" else ""
        return ROUTINE + (by + "_input_test " if by else "") + ("chest_walls" if title in ("Cable tray", "First side plate", "Second side plate") else "chest_window") + "_hand_input_test"
    if stage == "chest_frame_on" and page.get("title")=="Lower right clamp":
        return ROUTINE + "chest_frame_hooks_input_test"
    if stage == "chest_frame_sides":
        side, name = page["title"].split(" ",1)
        i = ["side skin","ribs and posts","side plate screws","hanger and foot","corner buffer"].index(name)
        return ROUTINE + f"chest_frame_side_{i+(1 if side=='Right' else 6)}_input_test"
    if stage == "chest_dock_power":
        case = {'Switch, lamp and earth': 'service', 'Junction box': 'box', 'Copper bars': 'bars', 'Breakers': 'breakers', 'Box lid': 'lid', 'First light': 'light'}[page["title"]]
        return ROUTINE + "chest_power_" + case + "_input_test"
    if stage == "chest_dock_rails":
        cases = {'Rail chairs': ['chairs'], 'Narrow rail': ['narrow'], 'Wide rail': ['wide'], 'Rails in': ['insert', 'start_left', 'start_right'], 'Contacts': ['contacts'], 'Shutter': ['shutter'], 'Nose arms': ['arms', 'arm_screws'], 'Nose socket': ['nose'], 'The round gauge': ['gauge'], 'Tighten by the gauge': ['tight','tight_front','tight_rear','tight_ring'], 'Wear strips': ['wear']}[page["title"]]
        return ROUTINE + " ".join("chest_rails_"+part+"_input_test" for part in cases)
    if stage == "chest_dock_cage":
        cases = {"Shoes":"shoes", "Cradles":"front rear", "Bows":"trolley bows bow_screws", "Tie rods":"rods push_rods nuts",
                 "Short tubes":"tubes", "Rear ring":"ring laps", "Bosses":"bosses",
                 "Bumpers and seal":"bumpers seal", "Hang the ring":"hang draw"}[page["title"]]
        return ROUTINE + " ".join("chest_cage_"+part+"_input_test" for part in cases.split())
    if stage == "chest_dock_cables":
        part = {"Neck cable": "plug", "The first plug": "plug", "Backpack sockets": "sockets",
                "Shoulder cables": "shoulder", "Front sockets": "front", "Front cables": "runs",
                "Branches": "branches", "Cockpit coils": "coils"}[page["title"]]
        extra = {"plug":"pull","front":"far route","branches":"jaws knobs","sockets":"sleeves","shoulder":"across","runs":"plugs front_ends"}
        return ROUTINE + " ".join("chest_dock_"+name+"_input_test" for name in [part, *extra.get(part,"").split()])
    if stage == "chest_neck_on":
        by = {"Foot on": "chest_foot_crane_input_test ", "Neck on": "chest_neck_on_crane_input_test "}.get(page.get("title", ""), "")
        return ROUTINE + by + ("" if by.startswith("chest_foot") else "chest_foot_hand_input_test")
    if stage == "chest_covers":
        title = page.get("title", "")
        by = ("chest_posts" if title[:5] in ("First", "Secon") else "chest_rear_posts") if "service_crane" in machines else {"Upper pads": "chest_pads_hoist", "Rail covers": "chest_covers_trolley"}.get(title, "")
        hand = "covers" if title in ("Rib covers", "Rail blocks", "Rail covers", "Lower pads") else "lids"
        return ROUTINE + (by + "_input_test " if by else "") + f"chest_{hand}_hand_input_test"
    if stage == "chest_frame":
        title = page.get("title", "")
        by = "chest_rail_hoist" if title == "Front rail" else "chest_frame_hoist" if title == "Front brackets" else "chest_rear_hoist" if title == "Rear brackets" else ("chest_rail" if title == "Rail on" else "chest_bands" if "band" in title and "floor" not in title else "chest_frame") + "_crane" if "service_crane" in machines else ""
        return ROUTINE + (by + "_input_test " if by else "") + ("" if title.endswith("band floor") else "chest_rail_hand_input_test" if "ail" in title else "chest_frame_hand_input_test")
    if machines & RIG_MACHINES and stage == "left_leg_build":
        return ROUTINE + "leg_rig_input_test leg_rig_dock_input_test  (every leg and foot rig control by desktop input)"
    if machines & RIG_MACHINES and stage == "right_leg_build":
        return "leg_rig_input_right_test is a diagnostic (the user's request only); else by hand from --stage=right_leg_build"
    if not machine and "FA-100__001" in page.get("slots", []):
        return ROUTINE + "placement_approach_test  (the rail from its shelf to its seat from three stands)"
    if "service_crane" in machines and any(c.startswith("ride_") for c in commands):
        from test_inventory import STAGED
        rides = [n for n, s in STAGED.items() if n.startswith("crane_ride") and s == stage]
        if rides:
            return ROUTINE + rides[0] + "  (the ridden trip, swept; not desktop input)"
    if fits and stage in ("foot", "hip_frame", "left_leg_build"):
        return ROUTINE + "manual_pickup_cue_test  (pickup by desktop input; placement itself by hand)"
    where = f"./play.command -- --stage={stage}" if stage else "the game"
    what = f"work the {machine_name(machine)} there" if machine else "this page only"
    return f"none scripted: by hand from {where}, {what} (about 2 min)"


# --------------------------------------------------------------------------
# What changed in the player's words.

def changed_strings(changed: list[str], base: str, head_src: review_rules.Source) -> list[tuple[str, str, str]]:
    """(file, removed text, added text) for player strings in changed assets and scripts."""
    result = []
    for path in changed:
        rel = path[len(PREFIX):] if path.startswith(PREFIX) else ""
        if not (rel.startswith("assets/") and rel.endswith(".json") or rel.startswith("scripts/") and rel.endswith(".gd")):
            continue
        old_text = review_rules.Source(base).text(rel)
        new_text = head_src.text(rel)
        old = {t.text for t in player_text.file_texts(rel, old_text)} if old_text else set()
        new = {t.text for t in player_text.file_texts(rel, new_text)} if new_text else set()
        for text in sorted(old - new):
            result.append((rel, text, ""))
        for text in sorted(new - old):
            result.append((rel, "", text))
    return result


# --------------------------------------------------------------------------

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("range", nargs="?", default="main...HEAD", help="git range (default main...HEAD)")
    parser.add_argument("--no-regressions", action="store_true", help="skip tier (b)")
    parser.add_argument("--broad", action="store_true",
                        help="(b) also runs the cases that read the diff only through the workshop boot")
    parser.add_argument("--no-geometry", action="store_true", help="skip tier (c)")
    parser.add_argument("--shard", metavar="INDEX/COUNT",
                        help="(c) takes one part of the affected stages, e.g. 1/2 (GitHub Actions runs the parts side by side)")
    parser.add_argument("--json", help="also write the report here")
    args = parser.parse_args(argv)
    started = time.monotonic()
    base, head = resolve(args.range)
    changed = [line for line in git("diff", "--name-only", base, head).splitlines() if line]
    dirty = [line[3:].split(" -> ")[-1] for line in git("status", "--porcelain").splitlines()
             if line[3:].startswith(PREFIX) and "/verification/" not in line]
    on_head = git("rev-parse", "HEAD").strip() == head
    if on_head:
        # Uncommitted work on the head is reviewed with it.
        changed += [path for path in dirty if path not in changed]
    head_src = review_rules.Source() if on_head else review_rules.Source(head)
    stamp = time.strftime("%Y%m%dT%H%M%S")
    out = PROJECT / "verification" / f"review-{stamp}"
    out.mkdir(parents=True, exist_ok=True)
    print(f"REVIEW {args.range}: base {base[:8]}, head {head[:8]}; {len(changed)} files changed; output {out}", flush=True)
    report: dict = {"range": args.range, "base": base, "head": head, "changed": changed, "tiers": {}, "output": str(out)}

    # (a)
    t0 = time.monotonic()
    rules = review_rules.run(base=base, head_revision=None if on_head else head)
    a = {"status": "PASS" if rules.passed else "FAIL", "seconds": round(time.monotonic() - t0, 1),
         "notes": [f"{rule}: {note}" for rule, note in rules.notes.items()],
         "failed": [{"name": f.rule, "errors": [f.line()]} for items in rules.findings.values() for f in items]}
    report["tiers"]["a"] = a
    print(f"(a) data rules {a['status']} in {a['seconds']} s", flush=True)
    # Generator checks run beside the regressions; they join tier (a).
    generators = start_generators(generators_to_check(changed), out)

    # (b)
    head_content = review_rules.compose(head_src)
    base_content = review_rules.compose(review_rules.Source(base))
    stages, why_stage, pages, worked = affected(changed, head_src, head_content, base_content, args.broad)
    direct, broad, why_case, unread = select_cases(changed)
    narrowed: list[str] = []
    if not args.broad:
        direct, narrowed = narrow(direct, changed, stages, touched_names(changed, base, None if on_head else head))
    # A changed page's own walk always runs, whatever the cap; the affected
    # stages' other walks are named when they don't.
    from test_inventory import CUE_WALKS
    walks = page_walks(head_content)
    needed = list(dict.fromkeys(name for page in pages for name in walks.get(page, [])))
    direct += [name for name in needed if name not in direct]
    broad, narrowed = [n for n in broad if n not in needed], [n for n in narrowed if n not in needed]
    if not args.broad:
        # The rules already ran in (a). Only repeat their unit tests for
        # implementation changes. Always keep changed pages' live walks.
        if not any(Path(path).name in {"test_review_rules.py", "review_rules.py", "player_text.py",
                                       "run_review.py"} for path in changed):
            direct = [name for name in direct if name != "test_review_rules"]
    names = direct + broad + narrowed if args.broad else direct
    if args.no_regressions:
        b = {"status": "SKIP", "note": "--no-regressions", "selected": names}
    else:
        print(f"(b) running {len(names)} routine cases ...", flush=True)
        b = run_regressions(names, out / "regressions.log")
        b["selected"] = names
    b["broad"] = [] if args.broad else broad
    b["narrowed"] = narrowed
    b["walks_left"] = [] if args.broad else [n for n in broad + narrowed if CUE_WALKS.get(n, "").split(":")[0] in stages]
    b["pages"] = [{"page": review_rules.page_id(aid, index, head_content.definitions["assemblies"][aid]["manual"][index]),
                   "title": head_content.definitions["assemblies"][aid]["manual"][index].get("title", ""),
                   "walks": {n: walk_result(n, b) for n in walks.get((aid, index), [])}} for aid, index in pages]
    from test_inventory import DIAGNOSTIC
    b["unread"] = [rel for rel in unread if Path(rel).stem not in DIAGNOSTIC]
    b["diagnostics"] = [Path(rel).stem for rel in unread if Path(rel).stem in DIAGNOSTIC]
    report["tiers"]["b"] = b
    print(f"(b) regressions {b['status']}", flush=True)
    a["generators"] = finish_generators(generators)
    for job in a["generators"]:
        if not job["passed"]:
            a["status"] = "FAIL"
            a["failed"].append({"name": job["name"], "errors": [f"{job['name']} --check failed: python3 game/workshop/"
                                                                f"tools/{job['name']}.py --check  (log {job['log']})"]})

    # (c)
    if args.shard:
        stages = stage_shard(stages, args.shard)
    if args.no_geometry:
        c = {"status": "SKIP", "note": "--no-geometry"}
    elif any(case["name"].startswith("stage_fixtures") for case in b.get("failed", [])):
        c = {"status": "SKIP", "note": "blocked by fixture failure", "blocked": list(stages)}
    else:
        c = run_geometry(stages, out / "geometry.log")
    c["stages"] = {s: {"pages": sorted(p), "why": why_stage.get(s, "")} for s, p in stages.items()}
    report["tiers"]["c"] = c

    # (d)
    # One check per changed page, and one per changed machine at the first page that works it.
    page_stage = review_rules.page_stages(head_content)
    order = {s["id"]: i for i, s in enumerate(head_content.stages["stages"])}
    targets = [(page, "") for page in pages]
    for machine, machine_pages in sorted(worked.items()):
        staged = [p for p in machine_pages if page_stage.get(p)]
        if staged:
            first = min(staged, key=lambda p: (min(order.get(s, 99) for s in page_stage[p]), p))
            if first not in pages:
                targets.append((first, machine))
    checks = defaultdict(list)
    for (aid, index), machine in targets:
        page = head_content.definitions["assemblies"][aid]["manual"][index]
        label = review_rules.page_id(aid, index, page) + f" {page.get('title', '')}"
        if machine:
            label = f"{machine} (first worked on {label})"
        stage = page_stage.get((aid, index), [])
        try:
            check = recommend(head_content, aid, index, stage, machine)
        except (LookupError, ValueError, StopIteration):
            # A page that no rule above names yet: its stage's cue cases work every page.
            check = ROUTINE + "--only the cue_" + (stage[0] if stage else aid) + "_* cases"
        checks[check].append(label)
    report["tiers"]["d"] = {"status": "LIST", "checks": checks}
    strings = changed_strings(changed, base, head_src)
    report["strings"] = strings
    added = {(rel, new) for rel, _, new in strings if new}
    report["long_errors"] = [f.line() for f in rules.warnings if (f.file, f.text) in added]
    report["seconds"] = round(time.monotonic() - started, 1)
    if args.json:
        Path(args.json).write_text(json.dumps(report, indent=1, default=list) + "\n")
    (out / "review.json").write_text(json.dumps(report, indent=1, default=list) + "\n")
    summary(report, why_case, not on_head, dirty if on_head else [])
    return 0 if all(t.get("status") in ("PASS", "SKIP", "LIST") for t in report["tiers"].values()) else 1


def summary(report: dict, why_case: dict, off_head: bool, dirty: list[str]) -> None:
    tiers = report["tiers"]
    print("\n" + "=" * 78)
    print(f"REVIEW SUMMARY  {report['range']}  ({len(report['changed'])} files, {report['seconds']} s)")
    if off_head:
        print("  NOTE: HEAD is not the range's head: rules (a) and tests (b) ran on the working tree;"
              " the plan (c, d) and strings come from the head.")
    if dirty:
        print(f"  NOTE: {len(dirty)} uncommitted file(s) are reviewed with the head.")
    a, b, c, d = tiers["a"], tiers["b"], tiers["c"], tiers["d"]
    gens = a.get("generators", [])
    print(f"(a) data rules   {a['status']:5s} {a['seconds']:>6} s  " + "; ".join(n.split(':')[0] for n in a["notes"])
          + (f"; {len(gens)} generator --check (longest {max(g['seconds'] for g in gens)} s, beside (b))" if gens else ""))
    for item in a["failed"][:8]:
        print("      " + item["errors"][0][:150])
    if len(a["failed"]) > 8:
        print(f"      ... {len(a['failed']) - 8} more: python3 game/workshop/tools/review_rules.py --base {report['base'][:8]}")
    if b["status"] == "SKIP":
        print(f"(b) regressions  SKIP           {b.get('note', '')}; {len(b.get('selected', []))} cases would run")
    else:
        print(f"(b) regressions  {b['status']:5s} {b['seconds']:>6} s  {b['cases']} cases read the diff"
              + ("; " + "; ".join(b["notes"]) if b.get("notes") else ""))
    if b.get("narrowed"):
        print(f"      not run: {len(b['narrowed'])} more cases read a shared file; `--broad` runs them")
    if b.get("walks_left"):
        print("      deferred to the full run: " + ", ".join(b["walks_left"]))
    if b.get("pages"):
        print(f"      changed pages, by the walk that looks for each page's lit target ({len(b['pages'])}):")
        # The failed and unwalked first, so the cut never hides one.
        ranked = sorted(b["pages"], key=lambda row: bool(row["walks"]) and set(row["walks"].values()) == {"pass"})
        for row in ranked[:12]:
            print(f"        {row['page']} {row['title']}: "
                  + (", ".join(f"{n} {v}" for n, v in row["walks"].items()) or "NO WALK"))
        if len(ranked) > 12:
            print(f"        ... {len(ranked) - 12} more in review.json")
    if b.get("broad"):
        print(f"      not run: {len(b['broad'])} cases that read the diff only through the workshop boot"
              " (--broad includes them)")
    for item in b.get("failed", [])[:6]:
        noise = LOAD_NOISE.get(item["name"], "")
        log_text = Path(item["log"]).read_text(errors="replace") if item.get("log") and Path(item["log"]).is_file() else ""
        fails = [line for line in log_text.splitlines() if line.startswith("CHECK FAIL")]
        if noise and fails and all(noise in line for line in fails):
            item["load_noise"] = True
            print(f"      {item['name']}: known load noise ({fails[0][11:90]}); rerun it alone, not a pass")
            continue
        print(f"      {item['name']}: python3 game/workshop/tools/run_regressions.py --only {item['name']}"
              f"  (log {item.get('log', '')})")
        for error in item.get("errors", [])[:2]:
            print("        " + str(error)[:150])
    if b.get("unread"):
        print(f"      changed inputs no routine case reads: {', '.join(b['unread'][:6])}")
    if b.get("diagnostics"):
        print(f"      changed diagnostics (not run: the user's request only): {', '.join(b['diagnostics'][:6])}")
    stage_list = ", ".join(f"{s}" + (f" [{len(v['pages'])} pages]" if v["pages"] else "") for s, v in c["stages"].items())
    if c["status"] == "SKIP":
        print(f"(c) geometry     SKIP           {c.get('note', '')}" + (f"; stages: {stage_list}" if stage_list else ""))
    else:
        print(f"(c) geometry     {c['status']:5s} {c['seconds']:>6} s  {stage_list}")
        if c.get("blocked"):
            print(f"      NOT RUN after fixture failure: {len(c['blocked'])} stages")
        for item in c["failed"][:6]:
            print(f"      {item['name']}: {item['repro']}")
            for error in item["errors"][:2]:
                print("        " + error[:150])
    print(f"(d) tier 3       not run; one check per changed page ({sum(len(v) for v in d['checks'].values())} pages):")
    for check, labels in list(d["checks"].items())[:6]:
        print(f"      {check}")
        print(f"        for {', '.join(labels[:3])}" + (f" and {len(labels) - 3} more" if len(labels) > 3 else ""))
    strings = report["strings"]
    print(f"For a person: look (the author's screenshots; none made here), feel, design intent,")
    print(f"  and the wording of {sum(1 for s in strings if s[2])} new or changed player strings against AGENTS.md:")
    for line in report["long_errors"][:8]:
        print(f"      WARN {line[:150]}")
    for rel, old, new in [s for s in strings if s[2]][:8]:
        print(f"      {Path(rel).name}: {new[:110]!r}")
    print(f"Full report: {report['output']}/review.json")
    print("=" * 78)
    passed = all(t.get("status") in ("PASS", "SKIP", "LIST") for t in tiers.values())
    print("REVIEW " + ("PASS" if passed else "FAIL") + " (automated tiers only; tier 3 and the person's judgement remain)")


if __name__ == "__main__":
    raise SystemExit(main())
