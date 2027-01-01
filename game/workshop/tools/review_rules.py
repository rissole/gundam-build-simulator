"""Tier-1 review rules: the build data and the player's words, checked in
seconds without Godot (design/game/review-process.md).

    python3 game/workshop/tools/review_rules.py            # every rule
    python3 game/workshop/tools/review_rules.py --rules text pages
    python3 game/workshop/tools/review_rules.py --base main # plus the ratchets against main

Rules:
- pages: every manual page has a title, a goal and an objective the game can
  show (a slot ghost for fit/seat, a control cue for operate), and every slot,
  part, assembly and machine it names exists.
- stages: build-stages.json, the manual chapters and build_stages.gd name
  existing stages, groups, diagram modules, builds, pages, steps and slots.
- text: the AGENTS.md "Player-facing text" rules on every player string
  (tools/player_text.py): axis words, "jig", machine-shop jargon, fore/aft,
  "it"/"this" without a noun, instructions without a verb, and internal ids.
  An error needs no verb (design/game/error-words.md); one over five words is
  listed as a warning, for a reviewer to judge. Reviewed hits live in tests/player_text_exceptions.json, which
  only shrinks: a new hit fails, and an entry no longer hit fails (drop it).
- zones: tools/workshop_zones.py's layout check (its KNOWN list ratchets).
- ratchets (with --base): tests/layout_limits.json, the equipment clearance
  ratchet, the known geometry findings, the text exceptions and
  workshop_zones.KNOWN may not grow.

Rewording a flagged string needs the user's approval: these rules find
strings, they never rewrite them.
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
PROJECT = TOOLS.parent
ROOT = PROJECT.parents[1]
sys.path.insert(0, str(TOOLS))
import player_text  # noqa: E402

EXCEPTIONS = PROJECT / "tests" / "player_text_exceptions.json"
RULES = ("pages", "stages", "text", "zones", "ratchets")


@dataclass(frozen=True)
class Finding:
    rule: str      # "pages", "stages", "text.verb", ...
    file: str      # project-relative
    where: str     # line, JSON path, page id
    text: str      # the offending string or reference
    detail: str = ""

    def key(self) -> tuple[str, str, str]:
        return (self.rule, self.file, self.text)

    def line(self) -> str:
        detail = f"  ({self.detail})" if self.detail else ""
        return f"{self.rule}  {self.file}:{self.where}  {self.text!r}{detail}"


# --------------------------------------------------------------------------
# Reading the project, from the working tree or a git revision.

class Source:
    """Project files from the working tree, or from `git show REV:path`."""

    def __init__(self, revision: str | None = None):
        self.revision = revision
        self._cache: dict[str, str | None] = {}

    def text(self, rel: str) -> str | None:
        """rel is relative to game/workshop; None when the file is absent."""
        if rel not in self._cache:
            if self.revision is None:
                path = PROJECT / rel
                self._cache[rel] = path.read_text(encoding="utf-8") if path.is_file() else None
            else:
                result = subprocess.run(["git", "show", f"{self.revision}:game/workshop/{rel}"], cwd=ROOT,
                                        capture_output=True, text=True)
                self._cache[rel] = result.stdout if result.returncode == 0 else None
        return self._cache[rel]

    def json(self, rel: str):
        text = self.text(rel)
        return None if text is None else json.loads(text)


def res(path: str) -> str:
    return path.removeprefix("res://")


# --------------------------------------------------------------------------
# Content: a port of scripts/workshop_content.gd load_workshop(), definitions
# and instances only.

def _apply_fields(destination: dict, patch: dict) -> None:
    for field in patch.get("remove", []):
        destination.pop(field, None)
    for field, value in patch.get("set", {}).items():
        destination[field] = json.loads(json.dumps(value))


def apply_definitions(data: dict, overlay: dict, problems: list[str]) -> None:
    for section in ("parts", "assemblies"):
        data[section].update(json.loads(json.dumps(overlay.get(section, {}))))
    for aid, patch in overlay.get("assembly_patches", {}).items():
        definition = data["assemblies"].get(aid)
        if definition is None:
            problems.append(f"patch names unknown assembly {aid}")
            continue
        _apply_fields(definition, patch)
        for sid, slot_patch in patch.get("slots", {}).items():
            if sid not in definition["slots"]:
                problems.append(f"patch names unknown slot {aid}/{sid}")
                continue
            _apply_fields(definition["slots"][sid], slot_patch)
        for sid, slot in patch.get("add_slots", {}).items():
            if sid in definition["slots"]:
                problems.append(f"patch adds an existing slot {aid}/{sid}")
            definition["slots"][sid] = json.loads(json.dumps(slot))
        for index, page in patch.get("manual_replace", {}).items():
            definition["manual"][int(index)] = json.loads(json.dumps(page))
        definition.setdefault("manual", []).extend(json.loads(json.dumps(patch.get("manual_append", []))))
    for aid, titles in overlay.get("manual_removals", {}).items():
        definition = data["assemblies"][aid]
        definition["manual"] = [page for page in definition.get("manual", []) if page.get("title", "") not in titles]


@dataclass
class Content:
    definitions: dict           # {"parts": {...}, "assemblies": {...}}
    instances: dict[str, str]   # build or parent id -> definition id
    receivers: dict
    chapters: list
    stages: dict
    problems: list[str]

    def pages(self):
        """(definition id, index, page) for every manual page."""
        for aid, definition in self.definitions["assemblies"].items():
            for index, page in enumerate(definition.get("manual", [])):
                yield aid, index, page


def compose(source: Source) -> Content:
    problems: list[str] = []
    config = source.json("assets/pitch-workshop.json")
    data = source.json("assets/assembly-definitions.json")
    apply_definitions(data, source.json(res(config["definitions"])), problems)
    apply_definitions(data, source.json("assets/leg-prototype-definitions.json"), problems)
    apply_definitions(data, source.json("assets/robot-definitions.json"), problems)
    apply_definitions(data, source.json("assets/foot-build-definitions.json"), problems)
    extension = source.json("assets/robot-content.json")
    room = source.json("assets/orientation-content.json")
    apply_definitions(data, room, problems)
    hip = source.json("assets/hip-workshop.json")
    for kind in hip.get("retire_kinds", []):
        data["parts"].pop(kind, None)
    apply_definitions(data, hip, problems)
    wiring = source.json("assets/leg-wiring.json")
    if wiring:  # absent on revisions before the shin's wiring
        apply_definitions(data, wiring, problems)
    armour = source.json("assets/leg-armour.json")
    if armour:  # absent on revisions before the leg armour
        apply_definitions(data, armour, problems)
    knee = source.json("assets/knee-cylinders.json") or {}  # absent on revisions before them
    apply_definitions(data, knee, problems)
    core = source.json("assets/power-core/core-build.json") or {}  # absent before the coils
    apply_definitions(data, core, problems)
    engine = source.json("assets/leg-engine/engine-build.json") or {}  # absent before the calf engine
    apply_definitions(data, engine, problems)
    fit = source.json("assets/leg-engine/engine-fit.json") or {}  # absent before it went into the leg
    apply_definitions(data, fit, problems)
    # The engine's shared screws are the chest's kinds, which the game stocks (scripts/core_parts.gd).
    for kind, part in ((source.json("assets/chest/chest-parts.json") or {}).get("parts", {}) if engine else {}).items():
        data["parts"].setdefault(kind, part)
    chest = source.json("assets/chest/chest-build.json") or {}  # absent before the chest's base
    apply_definitions(data, chest, problems)
    # Mirrors workshop_content._apply_chest: the connections go on the built chest, whose chapters
    # keep their own page numbers (manual_progress._bind_delivery).
    base, connections, delivery = data["assemblies"].get("chest_base"), None, 0
    if base and "flight" in base.get("milestones", {}):
        connections, delivery = data["assemblies"].pop("chest"), len(base["manual"])
        base["manual"] = base["manual"] + connections["manual"]
        for field in ("slots", "milestones"):
            base[field] = {**base[field], **connections[field]}
    eye = source.json("assets/head/eye-build.json") or {}
    apply_definitions(data, eye, problems)
    for key, part in (source.json("assets/head/head-parts.json") or {}).get("parts", {}).items():
        data["parts"].setdefault(key, part)
    finger = source.json("assets/arms/finger-build.json") or {}
    apply_definitions(data, finger, problems)
    for key, part in (source.json("assets/arms/finger-parts.json") or {}).get("parts", {}).items():
        data["parts"].setdefault(key, part)
    bands = source.json("assets/boosters/band.json") or {}
    apply_definitions(data, bands, problems)
    pumps = source.json("assets/boosters/pump.json") or {}
    apply_definitions(data, pumps, problems)
    chamber = source.json("assets/boosters/chamber.json") or {}
    apply_definitions(data, chamber, problems)
    thrust = source.json("assets/boosters/thrust.json") or {}
    apply_definitions(data, thrust, problems)
    bell = source.json("assets/boosters/bell.json") or {}
    apply_definitions(data, bell, problems)
    foot = source.json("assets/foot-build-content.json")
    builds = config["builds"] + extension.get("builds", []) + hip.get("builds", []) + knee.get("builds", []) + room.get("builds", []) + core.get("builds", []) + engine.get("builds", []) + fit.get("builds", []) + bands.get("builds", []) + pumps.get("builds", []) + chamber.get("builds", []) + thrust.get("builds", []) + bell.get("builds", []) + chest.get("builds", []) + eye.get("builds", []) + finger.get("builds", [])
    builds = [b for b in builds if b["id"] not in foot.get("remove_builds", [])] + foot.get("builds", [])
    parents = [config["parent"]] + extension["parents"] + room.get("parents", []) + hip.get("parents", []) + chest.get("parents", []) + chamber.get("parents", []) + thrust.get("parents", []) + bell.get("parents", []) + eye.get("parents", [])
    instances = {record["id"]: record["definition"] for record in parents + builds}
    chapters = (source.json("assets/manual-chapters.json") or {}).get("chapters", [])
    if connections:
        for chapter in chapters:
            chapter["steps"] = [["chest_base", index+delivery] if owner == "chest" else [owner, index] for owner, index in chapter.get("steps", [])]
    stages = source.json("assets/build-stages.json")
    return Content(data, instances, extension["equipment"].get("receivers", {}), chapters, stages, problems)


# --------------------------------------------------------------------------
# Machines: ids and, where a script declares them as a constant, commands.

def machine_catalog(source: Source, content: Content) -> dict[str, list[str] | None]:
    """Machine id -> its manual commands, or None when they are computed at
    run time (those are checked by manual_objectives_test in Godot)."""
    catalog: dict[str, list[str] | None] = {}
    scripts = sorted((PROJECT / "scripts").glob("*.gd"))
    for path in scripts:
        text = source.text(str(path.relative_to(PROJECT))) or ""
        ids = re.findall(r'equipment_id\s*=\s*"(\w+)"', text)
        commands = None
        # A machine on the shared bench drive names its commands in LABELS.
        labels = re.search(r"const LABELS\s*:?=\s*\{(.*?)\}", text, re.S)
        if labels and "setup_drive(" in text:
            commands = re.findall(r'"(\w+)"\s*:', labels.group(1))
        constant = re.search(r"const MANUAL_COMMANDS\s*:?=\s*\[(.*?)\]", text, re.S)
        static = re.search(r"func manual_commands\(\)\s*->\s*Array\s*:\s*return MANUAL_COMMANDS\b", text)
        if constant and static:
            commands = re.findall(r'"([^"]+)"', constant.group(1))
        for mid in ids:
            catalog[mid] = commands
    names = source.text("scripts/player_names.gd") or ""
    block = re.search(r"const EQUIPMENT = \{(.*?)\n\}", names, re.S)
    for mid in re.findall(r'"(\w+)":', block.group(1) if block else ""):
        catalog.setdefault(mid, None)
    for mid in ("left_shoulder", "right_shoulder"):
        catalog.setdefault(mid, None)
    for mid in content.receivers:
        catalog.setdefault(mid, None)
    return catalog


# --------------------------------------------------------------------------
# Rule: pages.

# Page views that show status and navigation, with no work to ghost.
STATUS_VIEWS = ("overview", "prepared")


def page_id(aid: str, index: int, page: dict) -> str:
    step = page.get("step") or page.get("step_id") or ""
    return f"{aid}:{index}" + (f" {step}" if step else "")


def check_pages(source: Source, content: Content) -> list[Finding]:
    found: list[Finding] = []
    defs = content.definitions
    parts, assemblies = defs["parts"], defs["assemblies"]
    catalog = machine_catalog(source, content)
    file = "assets (composed)"
    for problem in content.problems:
        found.append(Finding("pages", file, "compose", problem))
    for aid, definition in assemblies.items():
        slots = definition.get("slots", {})
        for sid, slot in slots.items():
            accepts, child = slot.get("accepts"), slot.get("assembly")
            if accepts and accepts not in parts:
                found.append(Finding("pages", file, f"{aid}/{sid}", accepts, "slot accepts an unknown part"))
            if child and child not in assemblies:
                found.append(Finding("pages", file, f"{aid}/{sid}", child, "slot holds an unknown assembly"))
            for required in slot.get("requires", []):
                if required not in slots:
                    found.append(Finding("pages", file, f"{aid}/{sid}", required, "slot requires an unknown slot"))
    for aid, index, page in content.pages():
        where = page_id(aid, index, page)
        slots = assemblies[aid].get("slots", {})
        if not str(page.get("title", "")).strip():
            found.append(Finding("pages", file, where, "", "page has no title"))
        if page.get("view") in STATUS_VIEWS:
            # Overview and prepared pages show status and navigation, never work.
            if page.get("objectives"):
                found.append(Finding("pages", file, where, page.get("title", ""), "a status page has objectives"))
            continue
        if not str(page.get("goal", "")).strip():
            found.append(Finding("pages", file, where, page.get("title", ""), "page has no goal"))
        objectives = page.get("objectives") or []
        if not objectives:
            found.append(Finding("pages", file, where, page.get("title", ""),
                                 "no objective: nothing for the game to ghost or cue"))
        for sid in page.get("slots", []):
            if sid not in slots:
                found.append(Finding("pages", file, where, sid, "page lists an unknown slot"))
        for objective in objectives:
            op = objective.get("op")
            named = list(objective.get("slots", []) or [])
            if op == "seat":
                named.append(objective.get("slot", ""))
            for sid in named:
                if sid not in slots:
                    found.append(Finding("pages", file, where, sid, f"{op} names an unknown slot"))
            machines = []
            if op in ("operate", "connect", "detach"):
                machines.append((objective.get("machine", ""), objective.get("command", "") if op == "operate" else op))
            if isinstance(objective.get("via"), dict):
                machines.append((objective["via"].get("machine", ""), objective["via"].get("command", "")))
            for mid, command in machines:
                if mid not in catalog:
                    found.append(Finding("pages", file, where, mid, "unknown machine"))
                elif catalog[mid] is not None and command and command not in catalog[mid]:
                    found.append(Finding("pages", file, where, f"{mid} {command}", "machine has no such command"))
            if op not in ("fit", "seat", "operate", "connect", "detach"):
                found.append(Finding("pages", file, where, str(op), "unknown objective op"))
        done = page.get("completed_by")
        if isinstance(done, dict) and "owner" in done:
            # "@self": the page's own build (as the game binds it).
            owner = aid if done.get("owner") == "@self" else content.instances.get(done.get("owner", ""), done.get("owner", ""))
            if owner not in assemblies:
                found.append(Finding("pages", file, where, done.get("owner", ""), "completed_by names an unknown build"))
            elif done.get("slot") and done["slot"] not in assemblies[owner].get("slots", {}):
                found.append(Finding("pages", file, where, done["slot"], "completed_by names an unknown slot"))
    return found


# --------------------------------------------------------------------------
# Rule: stages.

# Manual chapters whose id is not their stage's id.
CHAPTER_STAGES = {"left_foot_frame": "foot", "left_foot_core": "actuator", "left_foot_drives": "foot_drives",
                  "left_foot_sole": "foot_sole", "pelvis_delivery": "pelvis", "face": "head_sensors"}


def chapter_stage(chapter_id: str) -> str:
    return CHAPTER_STAGES.get(chapter_id, chapter_id)


def page_places(content: Content) -> dict[tuple[str, int], list[tuple[str, str]]]:
    """(definition id, page index) -> [(stage, build instance)] for every chapter step showing the page."""
    result: dict[tuple[str, int], list[tuple[str, str]]] = {}
    for chapter in content.chapters:
        for step in chapter.get("steps", []):
            if not isinstance(step, list) or len(step) != 2:
                continue
            definition = content.instances.get(step[0], step[0])
            places = result.setdefault((definition, int(step[1])), [])
            place = (chapter_stage(chapter["id"]), str(step[0]))
            if place not in places:
                places.append(place)
    return result


def page_stages(content: Content) -> dict[tuple[str, int], list[str]]:
    """(definition id, page index) -> the stages whose chapter lists the page."""
    result: dict[tuple[str, int], list[str]] = {}
    for key, places in page_places(content).items():
        result[key] = list(dict.fromkeys(stage for stage, _ in places))
    return result


def build_stage_work(source: Source) -> dict[str, str]:
    """build_stages.gd: stage -> the body of its work, nested calls inlined once."""
    text = source.text("scripts/build_stages.gd") or ""
    bodies: dict[str, str] = {}
    for match in re.finditer(r"^func (\w+)\(.*?\n(?=^func |^static func |\Z)", text, re.S | re.M):
        bodies[match.group(1)] = match.group(0)
    complete = bodies.get("complete", "")
    work: dict[str, str] = {}
    shared = ("command", "jog", "_fill", "_foot_fill", "_slots", "_foot_steps", "_need", "settle", "_equipment")
    # An arm names one or more stages and returns a call, on its line or on a few of its own.
    for names, arm in re.findall(r'^\t\t("\w+"(?:,"\w+")*):(.*(?:\n(?:\t\t\t.*)?)*)', complete, re.M):
        body = arm
        for call in dict.fromkeys(re.findall(r"\b(\w+)\(", arm)):
            if call not in bodies or call in shared:
                continue
            body += bodies[call]
            for inner in set(re.findall(r"\b(\w+)\(", bodies[call])):
                if inner in bodies and inner != call and inner not in shared:
                    body += bodies[inner]
        for stage in re.findall(r"\w+", names):
            work[stage] = body
    return work


def check_stages(source: Source, content: Content) -> list[Finding]:
    found: list[Finding] = []
    data = content.stages
    file = "assets/build-stages.json"
    stage_ids = [s["id"] for s in data["stages"]]
    groups = {g["id"] for g in data["groups"]}
    diagram = source.text("scripts/stage_diagram.gd") or ""
    modules = set(re.findall(r'\["(\w+)",Rect2', diagram))
    seen = set()
    for stage in data["stages"]:
        if stage["id"] in seen:
            found.append(Finding("stages", file, stage["id"], stage["id"], "duplicate stage id"))
        seen.add(stage["id"])
        if stage.get("group") not in groups:
            found.append(Finding("stages", file, stage["id"], str(stage.get("group")), "unknown group"))
        for module in stage.get("modules", []):
            if module not in modules:
                found.append(Finding("stages", file, stage["id"], module, "module not in stage_diagram.gd"))
    # Every stage but the last has scripted work in build_stages.gd, and only real stages do.
    work = build_stage_work(source)
    for stage in stage_ids[:-1]:
        if stage not in work:
            found.append(Finding("stages", "scripts/build_stages.gd", "complete()", stage, "stage has no scripted work"))
    for stage in work:
        if stage not in stage_ids:
            found.append(Finding("stages", "scripts/build_stages.gd", "complete()", stage, "work for an unknown stage"))
    # The work names existing builds, pages and slots.
    assemblies = content.definitions["assemblies"]
    text = source.text("scripts/build_stages.gd") or ""
    for number, line in enumerate(text.splitlines(), 1):
        code = player_text.strip_comment(line)
        for owner, steps in re.findall(r'_foot_fill\("(\w+)",\[([^\]]*)\]', code):
            definition = assemblies.get(content.instances.get(owner, owner))
            if definition is None:
                found.append(Finding("stages", "scripts/build_stages.gd", str(number), owner, "unknown build"))
                continue
            page_steps = [str(p.get("step", "")) for p in definition.get("manual", [])]
            for step in re.findall(r'"([^"]+)"', steps):
                if not any(s.startswith(step) for s in page_steps if s):
                    found.append(Finding("stages", "scripts/build_stages.gd", str(number), f"{owner} {step}",
                                         "no page of the build has this step"))
        for owner, prefixes in re.findall(r'_slots\("(\w+)",\[([^\]]*)\]', code):
            definition = assemblies.get(content.instances.get(owner, owner))
            if definition is None:
                found.append(Finding("stages", "scripts/build_stages.gd", str(number), owner, "unknown build"))
                continue
            for prefix in re.findall(r'"([^"]+)"', prefixes):
                if not any(sid.startswith(prefix) for sid in definition.get("slots", {})):
                    found.append(Finding("stages", "scripts/build_stages.gd", str(number), f"{owner} {prefix}",
                                         "no slot of the build starts so"))
        for owner, joined in re.findall(r'(?:_fill|_foot_bench)\("(\w+)"(\s*\+)?', code):
            # "socket_"+side names a family of builds by prefix.
            if not (any(i.startswith(owner) for i in content.instances) if joined else owner in content.instances):
                found.append(Finding("stages", "scripts/build_stages.gd", str(number), owner, "unknown build"))
    # Chapters: each maps to a stage, each step to a build's page.
    for chapter in content.chapters:
        steps = chapter.get("steps")
        if not steps:
            continue
        if chapter_stage(chapter["id"]) not in stage_ids and chapter["id"] != "orientation":
            found.append(Finding("stages", "assets/manual-chapters.json", chapter["id"], chapter["id"],
                                 "chapter maps to no stage (review_rules.CHAPTER_STAGES)"))
        for step in steps:
            owner, index = step[0], int(step[1])
            definition = assemblies.get(content.instances.get(owner, ""))
            if definition is None:
                found.append(Finding("stages", "assets/manual-chapters.json", chapter["id"], owner, "unknown build"))
            elif index >= len(definition.get("manual", [])):
                found.append(Finding("stages", "assets/manual-chapters.json", chapter["id"], f"{owner}:{index}",
                                     "page index past the build's manual"))
    # Staged test fixtures start at real stages or recipes.
    inventory = source.text("tools/test_inventory.py") or ""
    # Read historical revisions without importing code from the branch.
    sections = {"tools/test_inventory.py": inventory}
    for module in re.findall(r"^import (cases_\w+) as ", inventory, re.M):
        path = "tools/" + module + ".py"
        sections[path] = source.text(path) or ""
    recipes = set(re.findall(r'"(\w+)":\s*"\w+"', re.search(r"const BASES = \{(.*?)\}", source.text(
        "tests/kit/stage_recipes.gd") or "", re.S).group(1))) if source.text("tests/kit/stage_recipes.gd") else set()
    for path, text in sections.items():
        for block in re.findall(r"^STAGED(?:_\w+)? = (\{.*?^\})", text, re.M | re.S):
            # Each **section.STAGED expansion is checked in its own file.
            rows = re.sub(r"^ +\*\*\w+\.STAGED\w*,\s*$", "", block, flags=re.M)
            for name, stage in ast.literal_eval(rows).items():
                if stage not in stage_ids and stage not in recipes:
                    found.append(Finding("stages", path, name, stage, "staged at an unknown stage"))
    return found


# --------------------------------------------------------------------------
# Rule: text.

IMPERATIVES = set("""
add adjust aim align attach back board bolt bring build call carry centre center check choose clamp clear climb close
collect connect crane crouch cut deliver detach disconnect dock drag drive drop engage enter extend face fasten feed fetch
find finish fit fix flip follow free get give go grab grip guide hand hang hold hook insert install jump keep latch lay lead
leave let lift line load lock look lower make mount move nudge open operate pack park pick pin place plug point press pull
pump push put raise reach read rebuild re-engage release remove reopen replace reset rest restock resume retract return ride rig rise
roll rotate run save seat secure see select send set settle shift slide slot spin stack stand start stay steer step stop store
stow swap swing switch take tap tighten tilt tip try turn twist unbolt unclamp undo unhook unlatch unlock unload unpin use wait
walk watch wear wire work
apply cap clip couple dismount empty fill hinge jog land mark mind nest unclip unfasten unscrew refit retighten route teleport
screw sleeve snap thread tie transfer unplug unstack wind
assemble spread complete crimp fly stretch test vent isolate join reacquire reattach recover retain reverse suspend
""".split())
# Words after "this" that are not the noun it should name.
NOT_NOUNS = set("""
a an and as at before by first for from has have here if in into is isn't it now of off on once one or out over still
that the then there to too until up was when while will with won't yet again
""".split())
SHOP_JARGON = re.compile(r"\b(?:tail|head)stocks?\b|\bquills?\b|\bbog(?:ie|ey)s?\b|\bstrongbacks?\b", re.I)
JIG = re.compile(r"\bjigs?\b", re.I)
FORE_AFT = re.compile(r"\bfore(?:\s*(?:-|and)\s*aft)?\b|\baft\b", re.I)
IT = re.compile(r"\bit\b|\bit['’]s\b", re.I)
# Something named before a pronoun: a determiner phrase, a part number or a filled-in name.
ANTECEDENT = re.compile(r"\b(?:the|a|an|each|every|your|both|its|that|these|those)\s+[A-Za-z]|"
                        r"\b[A-Z]{1,3}-\d|\{\}|%s|\b[A-Z][a-z]+\s+[a-z]+\s", re.I)
THIS = re.compile(r"\bthis\b(?:\s+([A-Za-z'’-]+))?", re.I)
INTERNAL_ID = re.compile(r"\b[a-z][a-z0-9]*(?:_[a-z0-9]+)+\b|\b[\w-]+__\d+\b")
# Developer diagnostics (model invariants, save validation): never a player's reading.
INTERNAL = re.compile(
    r"^(?:\{\})?\s*(?:Unknown|Invalid|Missing|Wrong|Cyclic|Unexpected|Duplicate|Corrupt|Unsupported|Inconsistent|"
    r"Stale|Malformed|Unregistered|Orphaned?|Inactive|Player)\b|\b(?:lacks|disagrees|invariant|identit(?:y|ies)|runtime|"
    r"motion flag|mismatch|dictionary|must be an? (?:array|string|number|dictionary))\b"
    # Staging and validation diagnostics: "leg_rail lever: {}", "{}state gate needs ...".
    r"|^[a-z]+(?:_[a-z0-9]+)*\b[^.]*?:|^\{\}(?:[a-z]|:)")


def imperative(text: str) -> bool:
    """Some clause starts with a verb the player can act on."""
    clauses = re.split(r"(?<=[.!?;:])\s+|\s+[—–-]\s+|\(|\)|,\s+(?:then|and|or)\s+|\bthen\s+|\bor\s+", text)
    for clause in clauses:
        stripped = clause.strip()
        # A yes/no or choice question asks the player to act ("Restart this build?").
        if stripped.endswith("?"):
            return True
        # A clause that opens with a filled-in phrase ("{} before refitting") may
        # carry its verb in the phrase: give it the benefit of the doubt.
        if re.match(r"^(?:\{\}|%s)\s+[a-z]", stripped):
            return True
        words = re.findall(r"[A-Za-z][A-Za-z'’-]*", stripped.replace("{}", " ").replace("%s", " ").replace("%d", " "))
        if not words:
            continue
        first = words[0].lower()
        if first in ("please", "don't", "do", "never", "always", "first", "now", "then") and len(words) > 1:
            first = words[1].lower()
        if first in IMPERATIVES:
            return True
    return False


# An error is as short as it can be and still be clear (user, 2026-12-29): longer ones are listed.
ERROR_WORDS = 5


def long_error(text: player_text.Text) -> Finding | None:
    """A warning for an error of more than ERROR_WORDS words, a filled-in name counting as one."""
    if not text.error or INTERNAL.search(text.text):
        return None
    words = re.findall(r"\{\}|%[sd]|[^\s·:,.!?]+", text.text)
    return Finding("text.long", text.file, text.where, text.text, f"{len(words)} words: say it in two or three"
                   ) if len(words) > ERROR_WORDS else None


def long_errors(project: Path = PROJECT) -> list[Finding]:
    found: dict[tuple, Finding] = {}
    for text in player_text.player_texts(project):
        finding = long_error(text)
        if finding:
            found.setdefault(finding.key(), finding)
    return list(found.values())


def text_findings(text: player_text.Text) -> list[Finding]:
    found = []
    value = text.text

    def add(rule: str, detail: str) -> None:
        found.append(Finding("text." + rule, text.file, text.where, value, detail))

    for match in player_text.axis_words(value):
        add("axes", f"axis word {match!r}")
    if INTERNAL.search(value):
        return found
    internal = False
    if JIG.search(value):
        add("jig", 'say what it is: "Foot cradle", "Foot roll", the workbench')
    match = SHOP_JARGON.search(value)
    if match:
        add("jargon", f"machine-shop word {match.group(0)!r}")
    match = FORE_AFT.search(value)
    if match:
        add("fore-aft", f"{match.group(0)!r}: say front/back")
    if text.instruction or text.error or player_text.sentence(value):
        match = IT.search(value)
        if match and not ANTECEDENT.search(value[:match.start()]):
            add("pronoun", '"it" with nothing named before it')
        for match in THIS.finditer(value):
            following = (match.group(1) or "").lower()
            if not following or following in NOT_NOUNS:
                add("pronoun", '"this" without the part or machine named')
                break
    if text.instruction:
        if not internal and not imperative(value):
            add("verb", "no verb for the player to act on: an instruction needs one; status belongs on a lamp")
    if not internal:
        ids = [m.group(0) for m in INTERNAL_ID.finditer(value.replace("{}", " "))]
        if ids:
            add("internal-id", "internal id " + ", ".join(repr(i) for i in ids[:3]))
    return found


def check_text(project: Path = PROJECT) -> list[Finding]:
    found: list[Finding] = []
    for text in player_text.player_texts(project):
        found.extend(text_findings(text))
    return found


def load_exceptions(source: Source | None = None) -> list[dict]:
    if source is None:
        data = json.loads(EXCEPTIONS.read_text(encoding="utf-8")) if EXCEPTIONS.is_file() else {}
    else:
        data = source.json("tests/player_text_exceptions.json") or {}
    return data.get("exceptions", [])


def exception_key(entry: dict) -> tuple[str, str, str]:
    return (entry["rule"], entry["file"], entry["text"])


def ratchet_text(found: list[Finding], exceptions: list[dict]) -> tuple[list[Finding], list[dict]]:
    """(new hits, stale exceptions): hits not listed, and listed entries no longer hit."""
    listed = {exception_key(e) for e in exceptions}
    hit = {f.key() for f in found}
    new, seen = [], set()
    for finding in found:
        if finding.key() not in listed and finding.key() not in seen:
            new.append(finding)
            seen.add(finding.key())
    stale = [e for e in exceptions if exception_key(e) not in hit]
    return new, stale


# --------------------------------------------------------------------------
# Rule: zones, and the ratchets against a base revision.

def check_zones() -> list[Finding]:
    import workshop_zones
    try:
        workshop_zones.audit(quiet=True)
    except AssertionError as error:
        return [Finding("zones", "tools/workshop_zones.py", "audit", line.strip())
                for line in str(error).splitlines()[1:]]
    return []


def _zones_known(text: str | None) -> set[str]:
    if not text:
        return set()
    match = re.search(r"^KNOWN: dict\[str, str\] = (\{.*?\n\})", text, re.S | re.M)
    return set(ast.literal_eval(match.group(1))) if match else set()


def _leaves(node) -> int:
    if isinstance(node, dict):
        return sum(_leaves(v) for v in node.values())
    if isinstance(node, list):
        return sum(_leaves(v) for v in node) if node and isinstance(node[0], (dict, list)) else len(node)
    return 1


# Stages whose geometry findings are listed in tests/geometry_review_known.json.
GEOMETRY_KNOWN_STAGES = ("backpack",)


def check_ratchets(base: Source, head: Source) -> list[Finding]:
    """Known-issue lists only shrink: none may grow between base and head."""
    found: list[Finding] = []
    old, new = base.json("tests/layout_limits.json"), head.json("tests/layout_limits.json")
    if old and new:
        for key in ("islands", "narrow_gaps"):
            if new.get(key, 0) > old.get(key, 0):
                found.append(Finding("ratchets", "tests/layout_limits.json", key, f"{old.get(key)} -> {new.get(key)}",
                                     "layout limits only go down"))
        # What a named machine may add (the chest lift's two islands) never grows, and no other machine joins it.
        for id, count in new.get("machines", {}).items() if "machines" in old else ():
            if count > old["machines"].get(id, 0):
                found.append(Finding("ratchets", "tests/layout_limits.json", id, f"{old['machines'].get(id, 0)} -> {count}",
                                     "a machine's allowance needs the coordinator's decision"))
        # Gap lines move with the layout (layout_limits.gd rewrites them); only the counts ratchet.
    old, new = base.json("tests/equipment_clearance_deferred.json"), head.json("tests/equipment_clearance_deferred.json")
    if old is not None and new is not None and _leaves(new) > _leaves(old):
        found.append(Finding("ratchets", "tests/equipment_clearance_deferred.json", "entries",
                             f"{_leaves(old)} -> {_leaves(new)}", "the clearance ratchet grew"))
    old, new = (source.json("tests/geometry_review_known.json") or {} for source in (base, head))
    for stage in sorted(new.keys() - {"about"}):
        # A stage's list starts once, by naming it here; from then on it only shrinks.
        added = new[stage].keys() - old.get(stage, new[stage] if stage in GEOMETRY_KNOWN_STAGES else {}).keys()
        for key in sorted(added):
            found.append(Finding("ratchets", "tests/geometry_review_known.json", stage, key, "new known geometry finding"))
    # A ratchet file new in this range has no baseline to grow from.
    before = {exception_key(e) for e in load_exceptions(base)}
    for entry in load_exceptions(head) if base.text("tests/player_text_exceptions.json") is not None else []:
        if exception_key(entry) not in before:
            found.append(Finding("ratchets", "tests/player_text_exceptions.json", entry["rule"], entry["text"],
                                 "new text exception: needs the lead's yes, and the user's for the wording"))
    grown = _zones_known(head.text("tools/workshop_zones.py")) - _zones_known(base.text("tools/workshop_zones.py"))
    for key in sorted(grown):
        found.append(Finding("ratchets", "tools/workshop_zones.py", "KNOWN", key, "new known layout violation"))
    return found


# --------------------------------------------------------------------------

@dataclass
class Report:
    findings: dict[str, list[Finding]]   # rule -> failures
    notes: dict[str, str]                # rule -> one-line summary
    warnings: list[Finding] = field(default_factory=list)  # to read, not failures

    @property
    def passed(self) -> bool:
        return not any(self.findings.values())


def run(rules=RULES, base: str | None = None, head_revision: str | None = None) -> Report:
    """Every rule on the working tree; the ratchets compare `base` with
    `head_revision` (the working tree when None)."""
    head = Source()
    findings: dict[str, list[Finding]] = {}
    notes: dict[str, str] = {}
    warnings: list[Finding] = []
    content = compose(head) if {"pages", "stages"} & set(rules) else None
    if "pages" in rules:
        findings["pages"] = check_pages(head, content)
        notes["pages"] = f"{sum(1 for _ in content.pages())} pages in {len(content.definitions['assemblies'])} assemblies"
    if "stages" in rules:
        findings["stages"] = check_stages(head, content)
        notes["stages"] = f"{len(content.stages['stages'])} stages, {len(content.chapters)} chapters"
    if "text" in rules:
        hits = check_text()
        exceptions = load_exceptions()
        new, stale = ratchet_text(hits, exceptions)
        findings["text"] = new + [Finding("text.stale", e["file"], "exception", e["text"],
                                          f"{e['rule']} no longer hit: drop it from player_text_exceptions.json")
                                  for e in stale]
        warnings = long_errors()
        notes["text"] = (f"{len({f.key() for f in hits})} known hits in {len(exceptions)} reviewed exceptions, "
                         f"{len(warnings)} errors over {ERROR_WORDS} words")
    if "zones" in rules:
        findings["zones"] = check_zones()
        notes["zones"] = "workshop_zones audit"
    if "ratchets" in rules and base:
        findings["ratchets"] = check_ratchets(Source(base), Source(head_revision))
        notes["ratchets"] = f"against {base}"
    return Report(findings, notes, warnings)


# Who owns the fix of a seeded hit (2026-12-23 tracks), by file; the first match
# wins. Used only by --seed-exceptions: afterwards the owners live in the file.
SEED_OWNERS = (
    (r"cylinder|hip_rig\.gd|hip_cylinder", "hip cylinders on the workbench"),
    (r"foot_jig\.gd|foot_carrier\.gd|sole_pallets\.gd|foot-build-|\b(?:foot )?jig\b", "foot controls pilot"),
    (r"solid_handling\.gd|player_names\.gd|manual_placement_guidance\.gd|component_interaction\.gd",
     "F01 placement follow-up"),
    (r"indexed_leg_rail\.gd|leg_rig_|leg_cradle\.gd|captive_controls\.gd|passive_joint_restraints\.gd",
     "leg rig track (accepted equipment: the user decides)"),
    (r"mobile_work_platform\.gd|work_access_lift\.gd|lift_shelf\.gd|rope_access\.gd|work_stands\.gd",
     "structure and platform kit"),
    (r"workshop_access\.gd|gantry", "gantry track"),
)


def seed_owner(finding: Finding) -> str:
    probe = f"{finding.file} {finding.where} {finding.text}"
    for pattern, owner in SEED_OWNERS:
        if re.search(pattern, probe):
            return owner
    return "lead: wording pass"


def write_exceptions(owner_of=seed_owner) -> None:
    """Rewrite the exceptions to today's hits, keeping reviewed entries (review the diff)."""
    old = {exception_key(e): e for e in load_exceptions()}
    entries, seen = [], set()
    for finding in check_text():
        if finding.key() in seen:
            continue
        seen.add(finding.key())
        entries.append(old.get(finding.key()) or {"rule": finding.rule, "file": finding.file, "text": finding.text,
                                                  "owner": owner_of(finding)})
    entries.sort(key=lambda e: (e["owner"], e["rule"], e["file"], e["text"]))
    about = ("Reviewed hits of the player-text rules (tools/review_rules.py); lower only. A new hit fails "
             "test_review_rules, and so does an entry no longer hit (drop it). Each entry names who owns the fix. "
             "Rule-following rewording needs no approval sheet; record old -> new in the playtest checklist.")
    lines = ",\n".join("  " + json.dumps(e, ensure_ascii=False) for e in entries)
    EXCEPTIONS.write_text(json.dumps({"about": about})[:-1] + ',\n "exceptions": [\n' + lines + "\n ]\n}\n",
                          encoding="utf-8")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--rules", nargs="+", choices=RULES, default=list(RULES))
    parser.add_argument("--base", help="git revision for the ratchets (e.g. main or a merge base)")
    parser.add_argument("--all-hits", action="store_true", help="list every text hit, excepted or not")
    parser.add_argument("--seed-exceptions", action="store_true",
                        help="rewrite tests/player_text_exceptions.json to today's hits (the lead's call; review the diff)")
    args = parser.parse_args(argv)
    if args.seed_exceptions:
        write_exceptions()
        print(f"wrote {EXCEPTIONS.relative_to(ROOT)}")
        return 0
    if args.all_hits:
        for finding in check_text():
            print(finding.line())
        return 0
    report = run(args.rules, args.base)
    for rule, items in report.findings.items():
        status = "PASS" if not items else f"FAIL {len(items)}"
        print(f"{rule:9s} {status:8s} {report.notes.get(rule, '')}")
        for finding in items[:40]:
            print("   " + finding.line())
        if len(items) > 40:
            print(f"   ... {len(items) - 40} more")
    for finding in report.warnings:
        print("WARN " + finding.line())
    print("REVIEW_RULES " + ("PASS" if report.passed else "FAIL"))
    return 0 if report.passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
