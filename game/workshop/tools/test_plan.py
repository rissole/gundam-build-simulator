"""Short edit loop. A plan samples shared behavior and lists deferred integration work."""
from collections import defaultdict
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[3]
PREFIX = "game/workshop/"
# Representative tests for production code with many indirect consumers.
BEHAVIOR = {
    "head_hoist": ("test_pages", "head_motion_test", "head_fan_input_test"),
    "head_motion": ("test_pages", "head_motion_test"),
    "head_hands": ("test_pages", "head_hub_input_test", "head_braces_input_test"),
    "build_stages": ("stage_contract_test", "stage_picker_test", "test_pages"),
    "stage_picker": ("stage_picker_test",),
    "stage_diagram": ("stage_picker_test",),
    "hand_motion": ("hand_motion_test", "chest_pages_test"),
    "seat_work": ("hand_motion_test", "chest_pages_test", "seat_reel_test"),
    "pedal_bench": ("hand_motion_test", "chest_pages_test", "pedal_stomp_test"),
    "assembly_model": ("assembly_model_test", "pockets_model_test"),
    "crane_ride": ("crane_ride_test", "crane_ride_clearance_test"),
    "service_crane": ("crane_ride_test", "crane_ride_clearance_test"),
    "targeting": ("forgiving_aim_input_test", "placement_approach_test"),
    "desktop_input": ("wrong_part_input_test", "hand_motion_test"),
    "manual_progress": ("manual_progress_test", "test_pages"),
    "manual_objectives": ("manual_objectives_test", "test_pages"),
    "manual_placement_guidance": ("manual_placement_guidance_test", "manual_pickup_cue_test"),
    "geometry_review": ("test_geometry_review",),
    "stage_recipes": ("runner_contracts", "stage_contract_test"),
    "ci_result": ("runner_contracts",),
    "trip_clearance": ("test_pages", "trips_foot"),
    "stage_fixtures": ("runner_contracts", "manual_pickup_cue_test"),
    "harness": ("runner_contracts", "stage_contract_test"),
    "build-stages": ("stage_contract_test", "stage_picker_test", "test_pages", "test_play_command"),
    "manual-chapters": ("test_pages", "manual_progress_test"),
    "chest-build": ("test_pages", "chest_pages_test"),
    "workshop-layout": ("test_workshop_layout", "placement_approach_test"),
}


def changed_files(base):
    def git(*args):
        return set(subprocess.check_output(["git", *args], cwd=ROOT, text=True).split("\0")) - {""}
    return sorted(git("diff", "--name-only", "--no-renames", "-z", base, "--") |
                  git("ls-files", "--others", "--exclude-standard", "-z"))


def select(paths, cases, seconds):
    from test_inventory import SECTIONS
    selected, deferred, unmatched = {}, set(), []
    remaining = []
    for path in paths:
        item = Path(path)
        key = item.stem
        rel = path.removeprefix(PREFIX)
        if item.suffix in (".uid", ".md"):
            continue
        names = []
        if rel.startswith("tests/") and key in cases:
            names = list(SECTIONS.get(key, [key]))
        elif key in BEHAVIOR:
            names = BEHAVIOR[key]
        elif key in ("test_runner", "regression_support", "test_inventory", "test_plan",
                     "run_regressions", "case_seconds", "tests") or key.startswith("cases_"):
            names = ["runner_contracts"]
        elif key in ("run_review", "review_rules", "player_text"):
            names = ["test_review_rules"]
        elif path == "play.command":
            names = ["test_play_command", "workshop_smoke_test"]
        elif rel.startswith("tests/"):
            names = {"test_source_assets": ["source_assets"]}.get(key, [])
        elif rel.startswith("assets/") and item.suffix == ".json" and (
                key.endswith(("-definitions", "-build", "-content")) or key == "assembly-definitions"):
            names = ["test_pages"]
        if not names and (path.startswith(PREFIX) or path.startswith("models/")):
            if not (ROOT / path).exists():
                names = ["runner_contracts"] if rel.startswith("tests/") else ["workshop_smoke_test"]
            else:
                remaining.append(path)
                continue
        for name in names:
            selected.setdefault(name, path)
    if remaining:
        from run_review import select_cases
        readers = defaultdict(list)
        direct, broad, _, _ = select_cases(remaining, readers)
        deferred.update(direct + broad)
        for path in remaining:
            item = Path(path)
            def rank(name):
                case = cases[name]
                args = case.arguments
                source = (ROOT / PREFIX / args[args.index("--script")+1]).read_text() if "--script" in args else ""
                return (item.stem not in name and item.name not in source, bool(case.stage), seconds.get(name, 40), name)
            hits = readers[path.removeprefix(PREFIX).removesuffix(".import")]
            if not hits:
                unmatched.append(path)
                hits = ["workshop_smoke_test"] if path.startswith((PREFIX + "scripts/", PREFIX + "scenes/")) or "/assets/" in path else ["runner_contracts"]
            for name in sorted(hits, key=rank)[:2]:
                selected.setdefault(name, path)
    return selected, sorted(deferred - selected.keys()), unmatched
