#!/usr/bin/env python3
"""Pictures of the running game from named places, for look reviews.

From a worktree whose branch is pushed (nothing opens on this Mac; GitHub draws):

    look_shots.py photograph --out DIR                  the quick set, beside main's pictures
    look_shots.py photograph --out DIR --only ID ...    named places
    look_shots.py photograph --out DIR --only all       every place: 12 runners (6 once main's are kept), so once, at the end
    look_shots.py photograph --out DIR --alone          without main's
    look_shots.py photograph --out DIR --browser        as the browser build draws it
    look_shots.py check [ID ...]                        can a player stand there? (no window)

`photograph` waits for the run and downloads it into its own folder, DIR/<branch>-<run>.
Places and the quick set are in look_places.json. `plan`, `shoot` and `sheets` are the steps of
.github/workflows/look.yml."""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
MAC_GODOT = Path.home() / ".cache/gundam-tools/Godot-4.7.2/Godot.app/Contents/MacOS/Godot"
MAC = sys.platform == "darwin"
PER_JOB = 20  # Pictures one runner draws, 10 to 20 minutes. GitHub gives all branches 20 runners in total.


def load_places(only=()):
    """The named places, in the file's order. ["all"] is every place."""
    places = json.loads((PROJECT / "tools/look_places.json").read_text())["places"]
    ids = [place["id"] for place in places]
    assert len(ids) == len(set(ids)), "Two places share an id."
    if list(only) == ["all"]:
        return places
    unknown = set(only) - set(ids)
    if unknown:
        sys.exit(f"Unknown place: {', '.join(sorted(unknown))}. They are in game/workshop/tools/look_places.json.")
    return [place for place in places if place["id"] in only]


def quick_set():
    return json.loads((PROJECT / "tools/look_places.json").read_text())["quick"]


def rows_in(folder):
    """What each picture's own JSON file says, by place."""
    rows = {}
    for picture in sorted(Path(folder).glob("*.png")):
        if picture.with_suffix(".json").exists():
            rows[picture.stem] = json.loads(picture.with_suffix(".json").read_text())
    return rows


def jobs_for(version, places):
    """Splits places into runner jobs. Stages stay together: preparing one takes up to two minutes."""
    jobs = []
    for stage in dict.fromkeys(place["stage"] for place in places):
        ids = [place["id"] for place in places if place["stage"] == stage]
        count = -(-len(ids) // PER_JOB)
        # Deal them out in turn: neighbours in the file cost about the same to draw.
        jobs += [ids[number::count] for number in range(count)]
    small = [ids for ids in jobs if len(ids) < 4]
    if len(small) > 1:
        jobs = [ids for ids in jobs if len(ids) >= 4] + [[at for ids in small for at in ids]]
    return [{"version": version, "part": number, "places": " ".join(ids)} for number, ids in enumerate(jobs, 1)]


def plan(args):
    places = load_places(args.only.split() or quick_set())
    had = rows_in(args.have)
    missing = [place for place in places if had.get(place["id"], {}).get("place") != place]
    main = [] if args.alone else jobs_for("main", missing)
    print("jobs=" + json.dumps(([] if args.main else jobs_for("branch", places)) + main))
    print("main_drawn=" + str(bool(main)).lower())


def run_until_done(command, log):
    """The exit code and output. The software renderer can hang while quitting a heavy stage
    (core_coils, 25 Dec 2026) after every picture is saved, so it gets 30 seconds to leave."""
    with log.open("w") as sink:
        game = subprocess.Popen(command, stdout=sink, stderr=subprocess.STDOUT)
        while game.poll() is None:
            time.sleep(1)
            if "\nLOOK_OK" in log.read_text(errors="replace"):
                try:
                    game.wait(30)
                except subprocess.TimeoutExpired:
                    game.kill()
                    game.wait()
                    return 0, log.read_text(errors="replace")
    return game.returncode, log.read_text(errors="replace")


def run_godot(places, out, check):
    out.mkdir(parents=True, exist_ok=True)
    failed = False
    for stage in sorted({place["stage"] for place in places}):
        ids = ",".join(place["id"] for place in places if place["stage"] == stage)
        command = [os.environ.get("GODOT_BIN", str(MAC_GODOT)), "--path", str(PROJECT),
                   "--script", "res://tools/look_shots.gd", "--audio-driver", "Dummy"]
        command += ["--headless"] if check else [
            "--windowed", "--resolution", "1600x900", "--disable-vsync", *(
                ("--rendering-method", "gl_compatibility") if os.environ.get("LOOK_BROWSER") else
                ("--rendering-method", "forward_plus", "--rendering-driver", "metal" if MAC else "vulkan"))]
        command += ["--", f"--stage={stage}", f"--places={ids}", f"--out={out}"] + (["--check"] if check else [])
        code, log = run_until_done(command, out / f"log-{stage}-{ids.split(',')[0]}.txt")
        print("\n".join(line for line in log.splitlines()
                        if line.startswith(("SHOT", "PAYOFF", "SKIPPED", "CHECK", "LOOK_", "Vulkan", "Metal", "ERROR", "SCRIPT ERROR"))), flush=True)
        for row in (line.split("\t") for line in log.splitlines() if line.startswith(("SHOT\t", "CHECK\t"))):
            place = next(one for one in places if one["id"] == row[1])
            said = row[-1] if row[0] == "SHOT" else row[2]
            # A painted view (`eye`) is a camera only. The rest is what a player sees, so a player must fit there.
            if said.startswith("no") and "eye" not in place:
                failed = True
                print(f"FAILED {place['id']}: nobody can stand there: {said}", flush=True)
        if code or "LOOK_OK" not in log:
            failed = True
            print(f"FAILED {stage}: exit {code}\n" + "\n".join(log.splitlines()[-30:]))
    sys.exit(1 if failed else 0)


def shoot(args):
    if not os.environ.get("GITHUB_ACTIONS"):
        sys.exit("Pictures are drawn on GitHub: use `look_shots.py photograph`.")
    places = load_places(args.places.split())
    # look.yml checks out main at its own commit, then overlays the branch's
    # tool and places. Only the comparison checkout may lack a new stage.
    requested = os.environ.get("GITHUB_SHA")
    if requested and subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=PROJECT, text=True).strip() != requested:
        stages = {r["id"] for r in json.loads((PROJECT / "assets/build-stages.json").read_text())["stages"]}
        for stage in sorted({p["stage"] for p in places} - stages):
            print(f"SKIPPED main comparison for {stage}: no such stage on main.")
        places = [p for p in places if p["stage"] in stages]
    run_godot(places, Path(args.out).resolve(), False)


def check(args):
    with tempfile.TemporaryDirectory() as out:
        run_godot(load_places(args.places or ["all"]), Path(out), True)


def sheets(args):
    from PIL import Image, ImageDraw, ImageFont, ImageStat
    shots = Path(args.shots)
    rows = rows_in(shots)
    old = rows_in(args.before) if args.before else {}
    font = ImageFont.load_default(22)
    places = load_places(rows)
    if not places:
        sys.exit("No pictures were made.")

    def tile(folder, place, size, caption):
        cell = Image.new("RGB", (size[0], size[1] + 34), "#14181c")
        path = Path(folder) / (place["id"] + ".png")
        if path.exists():
            cell.paste(Image.open(path).convert("RGB").resize(size, Image.LANCZOS), (0, 34))
        ImageDraw.Draw(cell).text((8, 4), caption if path.exists() else caption + " (no picture)", font=font, fill="white")
        return cell

    def grid(tiles, columns, path):
        width, height = tiles[0].size
        sheet = Image.new("RGB", (width * columns, height * -(-len(tiles) // columns)), "#14181c")
        for number, cell in enumerate(tiles):
            sheet.paste(cell, (number % columns * width, number // columns * height))
        sheet.save(path, quality=88)

    if old:
        for number in range(0, len(places), 4):
            pairs = []
            for place in places[number:number + 4]:
                pairs += [tile(args.before, place, (1000, 562), place["id"] + "   MAIN"),
                          tile(shots, place, (1000, 562), place["id"] + "   THIS BRANCH")]
            grid(pairs, 2, shots / f"compare-{number // 4 + 1:02}.jpg")
        (shots / "main").mkdir(exist_ok=True)
        for place in places:
            if place["id"] in old:
                shutil.copy(Path(args.before) / (place["id"] + ".png"), shots / "main")
    for number in range(0, len(places), 9):
        grid([tile(shots, place, (800, 450), place["id"]) for place in places[number:number + 9]], 3,
             shots / f"sheet-{number // 9 + 1:02}.jpg")

    def median(folder, place):
        return ImageStat.Stat(Image.open(Path(folder) / (place["id"] + ".png")).convert("L")).median[0]

    def counts(row):
        return " | ".join(f"{row['view'][kind] / over:.{digits}f} + {row['shadow'][kind] / over:.{digits}f}"
                          for kind, over, digits in (("draws", 1, 0), ("triangles", 1e6, 2)))

    lines = ["# Pictures of the running game", "", f"{next(iter(rows.values()))['drawn_by']}. 1600x900.",
             "Median: the picture's middle brightness, 0 black to 255 white, HUD included where it shows.",
             "Counts are the camera's view + shadow maps. They hold on any machine. Frame time doesn't, so none is given.", "",
             "| File | Place | Stage | Eye (x, y, z) | Median | Draw calls | Triangles (M) |" + (" Median, main | Draw calls, main | Triangles, main |" if old else ""),
             "| --- | --- | --- | --- | --- | --- | --- |" + (" --- | --- | --- |" if old else "")]
    for place in places:
        row = rows[place["id"]]
        note = "" if row["standing"] == "yes" else " (camera only, no room to stand)"
        note += "" if row["settled"] else " (still changing when it was taken)"
        line = f"| {place['id']}.png | {place['title']}{note} | {row['stage']} | {', '.join(map(str, row['eye']))} | {median(shots, place)} | {counts(row)} |"
        if old:
            line += f" {median(args.before, place)} | {counts(old[place['id']])} |" if place["id"] in old else " - | - | - |"
        lines.append(line)
    for place in load_places(args.only.split() or quick_set()):
        for folder, whose, seen in ((shots, "", rows), (args.before, " of main", old)):
            if folder and place["id"] not in seen:
                note = Path(folder) / (place["id"] + ".json")
                reason = json.loads(note.read_text())["skipped"] if note.exists() else "Its runner failed: see the logs."
                lines += ["", f"**No picture{whose}: {place['id']}.** {reason}"]
    (shots / "index.md").write_text("\n".join(lines) + "\n")
    print(f"{len(places)} places")


def photograph(args):
    def text(*command):
        return subprocess.run(command, cwd=PROJECT, check=True, stdout=subprocess.PIPE, text=True).stdout.strip()

    load_places(args.only or quick_set())
    branch = text("git", "rev-parse", "--abbrev-ref", "HEAD")
    if text("git", "ls-remote", "origin", f"refs/heads/{branch}").split("\t")[0] != text("git", "rev-parse", "HEAD"):
        sys.exit(f"Push {branch} first: GitHub photographs what is pushed.")
    # A tag in the run's name finds this request among other branches' runs.
    tag = uuid.uuid4().hex[:8]
    text("gh", "workflow", "run", "look.yml", "--ref", branch, "-f", f"tag={tag}",
         "-f", f"only={' '.join(args.only or [])}", "-f", f"alone={str(args.alone).lower()}",
         "-f", f"browser={str(args.browser).lower()}")
    run = None
    for _ in range(30):
        time.sleep(4)
        runs = json.loads(text("gh", "run", "list", "--workflow", "look.yml", "--branch", branch, "--json", "databaseId,displayTitle"))
        run = next((str(row["databaseId"]) for row in runs if tag in row["displayTitle"]), None)
        if run:
            break
    if not run:
        sys.exit("GitHub didn't start the run. See `gh run list --workflow look.yml`.")
    print(f"Drawing: run {run}", flush=True)
    good = subprocess.run(["gh", "run", "watch", run, "--interval", "30", "--exit-status"], cwd=PROJECT,
                          stdout=subprocess.DEVNULL).returncode == 0
    folder = Path(args.out).resolve() / f"{branch.replace('/', '-')}-{run}"
    download = ["gh", "run", "download", run, "-n", "pictures", "--dir", str(folder)]
    if subprocess.run(download, cwd=PROJECT).returncode:
        sys.exit(f"Run {run} has no pictures yet: it was cancelled, failed or is still drawing. Look with `gh run view {run}`, "
                 f"then `{' '.join(download)}`.")
    print(f"{'Done' if good else 'Some pictures failed (see the logs)'}: {folder}/index.md")
    sys.exit(0 if good else 1)


parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
commands = parser.add_subparsers(dest="command", required=True)
sub = commands.add_parser("photograph")
sub.add_argument("--out", required=True)
sub.add_argument("--only", nargs="*")
sub.add_argument("--alone", action="store_true")
sub.add_argument("--browser", action="store_true")
sub = commands.add_parser("check")
sub.add_argument("places", nargs="*")
sub = commands.add_parser("plan")
sub.add_argument("--have", required=True)
sub.add_argument("--only", default="")
sub.add_argument("--alone", action="store_true")
sub.add_argument("--main", action="store_true")
sub = commands.add_parser("shoot")
sub.add_argument("--out", required=True)
sub.add_argument("--places", required=True)
sub = commands.add_parser("sheets")
sub.add_argument("--shots", required=True)
sub.add_argument("--before")
sub.add_argument("--only", default="")
if __name__ == "__main__":
    options = parser.parse_args()
    globals()[options.command](options)
