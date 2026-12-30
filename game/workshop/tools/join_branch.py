"""Join a trusted branch. Run from the repository root with GODOT_BIN set.

    python3 game/workshop/tools/join_branch.py BRANCH
    # Resolve and git add the named files, then
    python3 game/workshop/tools/join_branch.py --continue

Use git merge --abort to abandon the merge. Requires Pillow, the project's
Godot and a Git with merge-tree --write-tree. The index is the merge state.
"""
import argparse
import os
from pathlib import Path
import subprocess
import sys

from join_lists import join

PROJECT = Path("game/workshop")
TOOLS = PROJECT / "tools"
PROBE = Path(__file__).with_name("join_outputs.py").resolve()
LISTS = {"design/game/robot-workshop-playtest-checklist.md", str(TOOLS / "test_inventory.py"),
         str(TOOLS / "look_places.json"), str(PROJECT / "tests/case_seconds.json")}
LISTS.update(str(path) for path in TOOLS.glob("cases_*.py"))
STOCK = "foot_sources core_parts chest_parts leg_engine head_parts arm_parts finger booster_parts band pump chamber thrust".split()
LAYOUT = "workshop_blockout pitch_actuator leg_prototype foot_build hip_build leg_wiring leg_armour knee_cylinders engine_fit orientation core_build chest_build engine_build".split()
BAKE = ["visual_models", "render_part_images", "lettering"]


def git(*args):
    return subprocess.check_output(["git", *args], text=True)


def recipe(name):
    return TOOLS / ((name if name == "render_part_images" else "author_" + name) + ".py")


def run(*args):
    result = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if result.returncode:
        print(result.stdout[-2000:])
        raise SystemExit(f"Failed: {' '.join(map(str, args))}")
    return result.stdout


def refresh():
    run("./play.command", "--headless", "--import")


def ownership(candidates):
    # Chapters are patched in place, the stage picker is authored, and
    # import settings belong to the editor. None is a whole recipe output.
    pending = {p for p in candidates if p.startswith(str(PROJECT / "assets/"))
               and Path(p).name not in {"manual-chapters.json", "build-stages.json"}
               and not p.endswith(".import")}
    if not pending:
        return set()
    found = set()
    # Prefer the scripts naming a conflicted file. Only --check comparisons
    # are evidence, including for dynamically named sheets and pictures.
    names = [n for n in BAKE + LAYOUT + STOCK if recipe(n).exists() and "--check" in recipe(n).read_text()]
    def likely(n):
        code = recipe(n).read_text()
        return min(0 if Path(p).name in code else 1 if Path(p).parent.name in code else 2 for p in pending)
    for name in sorted(names, key=likely):
        if not pending:
            break
        print("Checking ownership with", name, flush=True)
        output = run(sys.executable, PROBE, recipe(name))
        paths = {line[8:] for line in output.splitlines() if line.startswith("CHECKED ")}
        found.update(paths & pending)
        pending -= paths
    return found


def conflicts():
    return set(git("diff", "--name-only", "--diff-filter=U", "-z").split("\0")) - {""}


def begin(branch):
    if git("status", "--porcelain") or Path(git("rev-parse", "--git-path", "MERGE_HEAD").strip()).exists():
        raise SystemExit("Commit or stash local changes first.")
    target = git("rev-parse", "--verify", "--end-of-options", branch + "^{commit}").strip()
    preview = subprocess.run(["git", "merge-tree", "--write-tree", "--name-only", "HEAD", target],
                             text=True, stdout=subprocess.PIPE)
    if preview.returncode not in (0, 1):
        raise SystemExit("Cannot preview merge")
    refresh()
    # Git can silently combine two edits to a generated JSON document.
    # Discard such combinations too, before any recipe can read them.
    base = git("merge-base", "HEAD", target).strip()
    def assets(ref):
        return set(git("diff", "--name-only", "--diff-filter=M", base, ref, "--",
                       str(PROJECT / "assets")).splitlines())
    contested = set(preview.stdout.partition("\n\n")[0].splitlines()[1:])
    owned = ownership(contested | (assets("HEAD") & assets(target)))
    if git("status", "--porcelain"):
        raise SystemExit("Import changed the starting tree. Review before merging.")
    result = subprocess.run(["git", "merge", "--no-ff", "--no-commit", target])
    if not Path(git("rev-parse", "--git-path", "MERGE_HEAD").strip()).exists():
        raise SystemExit(result.returncode)
    if owned:
        git("restore", "--source=HEAD", "--worktree", "--staged", "--", *sorted(owned))
    for path in conflicts():
        if path in LISTS:
            try:
                text = join(path, *(git("show", f":{i}:{path}") for i in (1, 2, 3)))
            except (ValueError, KeyError, SyntaxError, TypeError, subprocess.CalledProcessError):
                continue
            Path(path).write_text(text)
            git("add", "--", path)


def generate():
    def bake(names, *flags):
        for name in names:
            path = recipe(name)
            if path.exists() and (name != "finger" or "--check" in path.read_text()):
                print(path.stem, *flags, flush=True)
                run(sys.executable, path, *flags)
    bake(STOCK)
    refresh()
    bake(LAYOUT)
    # Layout reads the kit and the kit reads layout.
    bake(LAYOUT[:5])
    refresh()
    bake(["visual_models"])
    refresh()
    bake(BAKE)
    refresh()
    bake(STOCK + LAYOUT + BAKE, "--check")


def check_markers():
    markers = subprocess.run(["git", "grep", "--cached", "-IlE", "^(<<<<<<< |>>>>>>> |=======$)"])
    if markers.returncode != 1:
        raise SystemExit("Check conflict markers.")


def finish():
    if not Path(git("rev-parse", "--git-path", "MERGE_HEAD").strip()).exists():
        raise SystemExit("No merge to continue.")
    other = git("rev-parse", "--verify", "MERGE_HEAD").strip()
    if conflicts():
        raise SystemExit(f"Resolve and stage {len(conflicts())} files, then --continue:\n" +
                         "\n".join(sorted(conflicts())))
    if git("diff", "--name-only", "--", ".", ":(exclude)game/workshop/assets"):
        raise SystemExit("Stage your resolutions first.")
    # Refuse leftover conflict markers before executing any merged Python.
    check_markers()
    generate()
    git("add", "-A", "--", str(PROJECT / "assets"), ":(glob)game/workshop/**/*.uid")
    files = set(git("ls-files", "-z", str(PROJECT)).split("\0"))
    missing = sorted(p for p in files if p.endswith((".gd", ".gdshader")) and p + ".uid" not in files)
    if missing:
        raise SystemExit("Missing UIDs: " + ", ".join(missing))
    check_markers()
    sys.path.insert(0, str(TOOLS.resolve()))
    import run_review
    rules = run_review.review_rules.run(base="HEAD")
    for findings in rules.findings.values():
        for finding in findings:
            print(finding.line())
    if not rules.passed:
        raise SystemExit("Data or text rules failed.")
    base = git("merge-base", "HEAD", other).strip()
    def touched(ref):
        changes = git("diff", "--name-only", base, ref).splitlines()
        return set(run_review.select_cases(changes)[0]) - {"stage_launch"}
    print("Cases touched by both:", ", ".join(sorted(touched("HEAD") & touched(other))) or "none")
    git("commit", "-m", "Merge " + other[:12] + " and rebuild workshop assets")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("branch", nargs="?")
    group.add_argument("--continue", action="store_true", dest="resume")
    args = parser.parse_args()
    if not (TOOLS / "run_review.py").is_file() or not git("branch", "--show-current").strip():
        parser.error("Run from the root of a checked-out branch.")
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    if not os.environ.get("GODOT_BIN"):
        import shutil
        binary = shutil.which("godot")
        if not binary:
            binary = next(Path.home().glob(".cache/gundam-tools/Godot-4.7.2/Godot.app/Contents/MacOS/Godot"), None)
        if not binary:
            parser.error("Set GODOT_BIN to the project Godot executable.")
        os.environ["GODOT_BIN"] = str(binary)
    if not args.resume:
        begin(args.branch)
    finish()
