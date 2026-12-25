#!/usr/bin/env python3
"""Pictures of the running game from named places, for look reviews.

    look_shots.py shoot --out DIR [--shard I/N] [--only ID ...] [--renderer desktop|web] [--check]
    look_shots.py sheets --shots DIR [--before DIR]

`shoot` starts the game once per stage (tools/look_shots.gd) and saves one picture and one
row of counts per place in look_places.json. `sheets` writes index.md and contact sheets
and, with --before, side-by-side sheets. .github/workflows/look.yml runs both; on a Mac only
`shoot --check` is allowed: it opens no window and draws nothing."""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
MAC_GODOT = Path.home() / ".cache/gundam-tools/Godot-4.7.2/Godot.app/Contents/MacOS/Godot"
# Relative cost of a stage's preparation, in pictures: keeps shards even.
STAGE_COST = {"orientation": 1, "foot": 2}

# The desktop game's renderer, and the browser build's.
RENDERERS = {"desktop": ("forward_plus", "vulkan"), "web": ("gl_compatibility", "opengl3")}


def load_places(only=None):
    places = json.loads((PROJECT / "tools/look_places.json").read_text())["places"]
    ids = [place["id"] for place in places]
    assert len(ids) == len(set(ids)), "Two places share an id."
    unknown = set(only or []) - set(ids)
    if unknown:
        sys.exit(f"Unknown place: {', '.join(sorted(unknown))}")
    return [place for place in places if not only or place["id"] in only]


def shard_of(places, index, count):
    """Deals whole runs of one stage out so each shard starts as few stages as it can."""
    order = sorted(range(len(places)), key=lambda at: (places[at]["stage"], at))
    size = len(places) / count
    return [places[at] for number, at in enumerate(order) if int(number / size) == index - 1]


def shoot(args):
    if sys.platform == "darwin" and not args.check:
        sys.exit("Pictures are made on GitHub (gh workflow run look.yml --ref <branch>). Use --check here.")
    places = load_places(args.only)
    if args.shard:
        index, count = map(int, args.shard.split("/"))
        places = shard_of(places, index, count)
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    godot = os.environ.get("GODOT_BIN", str(MAC_GODOT))
    failed = False
    for stage in sorted({place["stage"] for place in places}):
        ids = ",".join(place["id"] for place in places if place["stage"] == stage)
        command = [godot, "--path", str(PROJECT), "--script", "res://tools/look_shots.gd", "--audio-driver", "Dummy"]
        if args.check:
            command.append("--headless")
        else:
            method, driver = RENDERERS[args.renderer]
            command += ["--windowed", "--resolution", "1600x900", "--rendering-method", method,
                        "--rendering-driver", driver, "--disable-vsync"]
        command += ["--", f"--stage={stage}", f"--places={ids}", f"--out={out}"]
        if args.check:
            command.append("--check")
        if args.light:
            command.append(f"--light={args.light}")
        if args.hall:
            command.append(f"--hall={args.hall}")
        result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        (out / f"log-{stage}-{ids.split(',')[0]}.txt").write_text(result.stdout)
        shown = [line for line in result.stdout.splitlines()
                 if line.startswith(("SHOT", "CHECK", "LOOK_", "Vulkan", "ERROR", "SCRIPT ERROR"))]
        print("\n".join(shown[:200]), flush=True)
        if result.returncode or "LOOK_OK" not in result.stdout:
            failed = True
            print(f"FAILED {stage}: exit {result.returncode}\n" + "\n".join(result.stdout.splitlines()[-30:]))
    sys.exit(1 if failed else 0)


def rows_in(folder):
    rows, about = {}, {}
    for path in sorted(Path(folder).rglob("shots-*.json")):
        data = json.loads(path.read_text())
        about = {key: data[key] for key in ("renderer", "driver", "adapter", "engine")}
        rows.update({row["id"]: row for row in data["shots"]})
    return rows, about


def sheets(args):
    from PIL import Image, ImageDraw, ImageFont
    shots = Path(args.shots)
    rows, about = rows_in(shots)
    before = Path(args.before) if args.before else None
    old_rows = rows_in(before)[0] if before else {}
    font = ImageFont.load_default(22)
    places = [place for place in load_places() if place["id"] in rows]

    def tile(folder, place, size, caption):
        cell = Image.new("RGB", (size[0], size[1] + 34), "#14181c")
        path = next(iter(sorted(Path(folder).rglob(place["id"] + ".png"))), None)
        if path:
            cell.paste(Image.open(path).convert("RGB").resize(size, Image.LANCZOS), (0, 34))
        ImageDraw.Draw(cell).text((8, 4), caption if path else caption + " (no picture)", font=font, fill="white")
        return cell

    def grid(tiles, columns, path):
        width, height = tiles[0].size
        sheet = Image.new("RGB", (width * columns, height * -(-len(tiles) // columns)), "#14181c")
        for number, cell in enumerate(tiles):
            sheet.paste(cell, (number % columns * width, number // columns * height))
        sheet.save(path, quality=88)

    for number in range(0, len(places), 9):
        grid([tile(shots, place, (800, 450), place["id"]) for place in places[number:number + 9]], 3,
             shots / f"sheet-{number // 9 + 1:02}.jpg")
    if before:
        for number in range(0, len(places), 4):
            pairs = []
            for place in places[number:number + 4]:
                pairs += [tile(before, place, (1000, 562), place["id"] + "  main"),
                          tile(shots, place, (1000, 562), place["id"] + "  this branch")]
            grid(pairs, 2, shots / f"compare-{number // 4 + 1:02}.jpg")

    def counts(row):
        view, shadow = row["view"], row["shadow"]
        return f"{view['draws']} + {shadow['draws']}", f"{view['triangles'] / 1e6:.2f} + {shadow['triangles'] / 1e6:.2f}"

    lines = ["# Pictures of the running game", "",
             f"{about.get('engine')}, {about.get('renderer')} on {about.get('adapter')}. 1600x900, the game's field of view.",
             "Counts are the camera view + shadow maps. They hold on any machine; frame time doesn't, so none is given.", "",
             "| File | Place | Stage | Eye (x, y, z) | Draw calls | Triangles (M) |" + (" Draw calls, main |" if before else ""),
             "| --- | --- | --- | --- | --- | --- |" + (" --- |" if before else "")]
    for place in places:
        row = rows[place["id"]]
        draws, triangles = counts(row)
        note = "" if row["standing"] == "yes" else f" (not a place to stand: {row['standing']})"
        line = f"| {place['id']}.png | {place['title']}{note} | {row['stage']} | {', '.join(map(str, row['eye']))} | {draws} | {triangles} |"
        if before:
            line += f" {counts(old_rows[place['id']])[0] if place['id'] in old_rows else '-'} |"
        lines.append(line)
    (shots / "index.md").write_text("\n".join(lines) + "\n")
    print(f"{len(places)} places in {shots}")


parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
commands = parser.add_subparsers(dest="command", required=True)
one = commands.add_parser("shoot")
one.add_argument("--out", required=True)
one.add_argument("--shard")
one.add_argument("--only", nargs="*")
one.add_argument("--hall", help="the hall's colours, a name in hangar_dressing.gd SHADES")
one.add_argument("--light")
one.add_argument("--renderer", choices=sorted(RENDERERS), default="desktop")
one.add_argument("--check", action="store_true")
two = commands.add_parser("sheets")
two.add_argument("--shots", required=True)
two.add_argument("--before")
if __name__ == "__main__":
    options = parser.parse_args()
    {"shoot": shoot, "sheets": sheets}[options.command](options)
