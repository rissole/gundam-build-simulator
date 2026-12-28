"""The strings a player reads, and the wording rules they must pass (AGENTS.md
"Player-facing text"). Pure Python, no Godot: tests/test_player_text_axes.py and
tools/review_rules.py share it.

Sources:
- content assets: the values of PLAYER_KEYS anywhere in assets/*.json;
- game scripts: string literals in scripts/*.gd outside comments and outside
  calls that never reach a player (node lookups, metadata, logs, asserts).
  A literal joined to an expression with `+` ("Close the "+name+" first.") is
  read as one template, the expression standing in as "{}".
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
# Keys whose string values are shown to the player.
PLAYER_KEYS = {"title", "short_title", "label", "goal", "text", "where", "body", "state_refusal",
               "you_do", "note", "notes", "caption", "prompt", "hint", "error", "refusal", "message", "name_plate"}
# Of those, the keys that ask the player to do something, and the ones that refuse an action.
INSTRUCTION_KEYS = {"goal", "you_do", "prompt", "hint", "message"}
ERROR_KEYS = {"state_refusal", "refusal", "error"}

# Axis words: the model's axes, which players never see (playtest 2026-12-23:
# "Rear rail with positive-X ledge" reached the game as a part title).
AXES = re.compile(
    r"\b(?:positive|negative|plus|minus)[\s-]?[XYZ]\b"      # positive-X, negative Z, minus-Y
    r"|(?<![\w.])[+\-−±][XYZ](?![\w])"                     # +X, -Y, −Z
    r"|(?<![\w.])[XYZ][+\-−](?![\w])"                       # X+, Z-
    r"|\b[XYZ][\s-]?axis\b",                               # X axis, Z-axis
    re.IGNORECASE)


def axis_words(text: str) -> list[str]:
    """Axis words in a player string. Signed lower-case letters inside code-like
    tokens ("roll+", "x-") are not prose."""
    return [m.group(0) for m in AXES.finditer(text)
            if not re.fullmatch(r"[+\-−±][xyz]|[xyz][+\-−]", m.group(0))]


# A string literal in GDScript.
LITERAL = re.compile(r'"((?:[^"\\\n]|\\.)*)"')
# Calls whose string arguments never reach a player.
DEV_CALLS = re.compile(
    r"\b(?:push_error|push_warning|printerr|print|prints|print_debug|assert|get_node|get_node_or_null|"
    r"find_child|find_children|has_node|has_meta|get_meta|set_meta|remove_meta|emit_signal|connect|"
    r"is_connected|disconnect|load|preload|has_method|call|call_deferred|callv|set_deferred|get_slice|"
    r"begins_with|ends_with|trim_prefix|trim_suffix|split|replace|is_action_pressed|is_action_just_pressed|"
    r"get_shader_parameter|set_shader_parameter|add_to_group|is_in_group|get_nodes_in_group|"
    r"has_signal|add_user_signal|Color|StringName|NodePath|get_environment|expect)\s*\(\s*$")


@dataclass(frozen=True)
class Text:
    """One player string: where it lives, its text, and how it is used."""
    file: str      # project-relative path, e.g. "scripts/foot_jig.gd" or "assets/build-stages.json"
    where: str     # line number for scripts, JSON path for assets
    text: str
    instruction: bool  # asks the player to do something (must carry a verb), not a name or label
    error: bool = False  # refuses an action: needs no verb, as few words as are clear


def asset_strings(node, path=""):
    """(json path, key, text) for every PLAYER_KEYS value in a parsed asset."""
    if isinstance(node, dict):
        for key, value in node.items():
            here = f"{path}.{key}"
            if isinstance(value, str) and key in PLAYER_KEYS:
                yield here, key, value
            elif isinstance(value, list) and key in PLAYER_KEYS:
                for i, item in enumerate(value):
                    if isinstance(item, str):
                        yield f"{here}[{i}]", key, item
            yield from asset_strings(value, here)
    elif isinstance(node, list):
        for i, item in enumerate(node):
            yield from asset_strings(item, f"{path}[{i}]")


def strip_comment(line: str) -> str:
    """Cut a trailing comment, keeping "#" inside string literals."""
    quoted = False
    for i, char in enumerate(line):
        if char == '"' and (i == 0 or line[i - 1] != "\\"):
            quoted = not quoted
        elif char == "#" and not quoted:
            return line[:i]
    return line


def script_literals(source: str):
    """(line number, literal) for every string literal outside comments."""
    for number, line in enumerate(source.splitlines(), 1):
        for match in LITERAL.finditer(strip_comment(line)):
            yield number, match.group(1)


_JOIN = re.compile(r"^\s*\+[^,;:()\[\]{}\"]*\+\s*$|^\s*\+\s*$")


def script_templates(source: str):
    """(line number, template, code before, code after) for each literal run.
    Literals joined by `+ expr +` become one template with "{}" for the
    expression; the code before the first literal decides dev-only calls."""
    for number, line in enumerate(source.splitlines(), 1):
        code = strip_comment(line)
        matches = list(LITERAL.finditer(code))
        i = 0
        while i < len(matches):
            first = matches[i]
            parts = [first.group(1)]
            j = i
            while j + 1 < len(matches) and _JOIN.match(code[matches[j].end():matches[j + 1].start()]):
                between = code[matches[j].end():matches[j + 1].start()].strip()
                if between != "+":
                    parts.append("{}")
                parts.append(matches[j + 1].group(1))
                j += 1
            before = code[:first.start()]
            after = code[matches[j].end():]
            # "x"+expr at the end of a template, or expr+"x" at its start.
            if re.match(r"^\s*\+\s*[\w.\[\]()]+", after):
                parts.append("{}")
            if re.search(r"[\w.\])]\s*\+\s*$", before):
                parts.insert(0, "{}")
            yield number, "".join(parts), before, after
            i = j + 1


# Code just before a literal that makes it a refusal or toast, whatever its form.
REFUSAL_CONTEXT = re.compile(r'"(?:error|refusal|state_refusal|reason)"\s*:\s*$|\btoast\s*\(\s*$|\bblocked_reason\s*=\s*$|'
                             r'\b(?:ask|need|_first|_theirs|Refusal\.\w+)\([^"]*(?:"[^"]*"[^"]*)*$')
# What a function of these returns is a refusal ("" is none).
REFUSAL_FUNC = re.compile(r"error|refus|reason|blocked|_first\b|_next\b|^request|^_why|^fetch|^shortage|^_away|^_beside|^_occupant")
RETURNED = re.compile(r"\breturn\b[^\"]*(?:\"[^\"]*\"[^\"]*)*$")
# Shared words, all of them refusals (design/game/error-words.md).
REFUSAL_FILE = "scripts/refusal.gd"


# Functions whose strings are developer diagnostics: save validation and model
# invariants (logged with push_warning when a save is discarded, never shown),
# and the stage runner's fresh-workshop checks (a failure is a bug).
DEV_FUNCS = {"validate", "validate_crane", "validate_other_task", "integrity_errors", "state_gate_errors",
             "_check", "stage_errors", "_foot_stage_errors", "derived", "claim"}
# Files whose function bodies are all diagnostics: the stage runner reports a
# failed supplied stage (a bug) in the stage notice; its titles stay player text.
DEV_FILES = {"scripts/build_stages.gd"}
FUNC = re.compile(r"^\s*(?:static\s+)?func\s+(\w+)")
# A dev-only call opened earlier on the line: assert(cond, "message").
DEV_CALL_OPEN = re.compile(r"\b(?:assert|push_error|push_warning|printerr|print|prints|print_debug)\s*\(")


def _dev_context(before: str) -> bool:
    if DEV_CALLS.search(before):
        return True
    for match in DEV_CALL_OPEN.finditer(before):
        tail = before[match.end():]
        if tail.count("(") >= tail.count(")"):
            return True
    # A dictionary key ("error": ...) or a match pattern ("foo":) is not text itself.
    return False


def _is_key(code_after: str) -> bool:
    return bool(re.match(r"^\s*:(?!=)", code_after))


_WORD = re.compile(r"[A-Za-z][A-Za-z'’-]*")


def prose(text: str) -> bool:
    """Looks like words a person reads, not an id, path, format or key."""
    if not text or "res://" in text or "user://" in text or "://" in text:
        return False
    words = _WORD.findall(text)
    if not words:
        return False
    if " " in text.strip():
        return len(words) >= 2
    # A single word: only a plain capitalised word ("Tailstock", "OPEN") counts;
    # CamelCase ("TailstockFace") is a node name.
    return bool(re.fullmatch(r"(?:[A-Z][a-z'’-]+|[A-Z]{2,})[.!?]?", text.strip()))


def sentence(text: str) -> bool:
    """A sentence the player reads: capitalised (or a leading name) and ending in . ! ?"""
    stripped = text.strip()
    return prose(stripped) and " " in stripped and bool(re.search(r"[.!?]$", stripped)) and bool(
        re.match(r"^(?:[A-Z]|\{\}|%s|%d)", stripped))


def file_texts(rel: str, content: str):
    """The player strings of one project file (assets/*.json or scripts/*.gd), given its text."""
    if rel.startswith("assets/") and rel.endswith(".json"):
        for where, key, text in asset_strings(json.loads(content)):
            if prose(text):
                yield Text(rel, where, text, key in INSTRUCTION_KEYS, key in ERROR_KEYS)
    elif rel.startswith("scripts/") and rel.endswith(".gd"):
        funcs, current = {}, ""
        for number, line in enumerate(content.splitlines(), 1):
            match = FUNC.match(line)
            if match:
                current = match.group(1)
            elif line[:1] not in ("", " ", "\t", "#"):
                current = ""  # a top-level const, var or class ends the function
            funcs[number] = current
        for number, text, before, after in script_templates(content):
            if funcs.get(number) in DEV_FUNCS or (rel in DEV_FILES and funcs.get(number)):
                continue
            if _dev_context(before) or _is_key(after) or not prose(text):
                continue
            error = rel == REFUSAL_FILE or bool(REFUSAL_CONTEXT.search(before)) or bool(
                RETURNED.search(before) and funcs.get(number) != "status_text" and (sentence(text) or REFUSAL_FUNC.search(funcs.get(number, ""))))
            # Any other sentence in a script is a notice or a prompt detail.
            yield Text(rel, str(number), text, sentence(text) and not error, error)


def player_texts(project: Path = PROJECT):
    """Every player string in the content assets and the game scripts."""
    paths = sorted((project / "assets").glob("*.json")) + sorted((project / "scripts").glob("*.gd"))
    paths.extend(sorted((project / "assets/boosters").glob("*.json")))
    for path in paths:
        yield from file_texts(str(path.relative_to(project)), path.read_text(encoding="utf-8"))
