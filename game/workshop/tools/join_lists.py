"""Conservative three-way joins for workshop registries."""
import ast
import json
import re
import subprocess
import tempfile
from pathlib import Path


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate {key}")
        result[key] = value
    return result


def additions(base, left, right):
    """Keep existing order. A removed, edited or ambiguous row needs review."""
    for side in (left, right):
        if [k for k in side if k in base] != list(base) or any(side[k] != v for k, v in base.items()):
            raise ValueError("edited row")
    if any(left[k] != right[k] for k in left.keys() & right.keys()):
        raise ValueError("different additions")
    return left | right


def sections(text):
    parts = re.split(r"(?m)(?=^## )", text)
    return unique((part.partition("\n")[0], part) for part in parts)


def places(rows):
    return unique((row["id"] if isinstance(row, dict) else row, row) for row in rows)


def inventory(text, *, fragment=False):
    rows = {}
    for node in ast.parse(text).body:
        if not isinstance(node, ast.Assign) or not isinstance(node.value, (ast.Tuple, ast.Dict)):
            continue
        value = node.value
        if not isinstance(node.targets[0], ast.Name):
            raise ValueError("not a named registry")
        if not fragment and (any(isinstance(x, ast.Starred) for x in getattr(value, "elts", []))
                             or None in getattr(value, "keys", [])):
            # Validate direct entries too. Imported section rows are checked
            # by the complete inventory in the runner.
            if isinstance(value, ast.Tuple):
                value.elts = [x for x in value.elts if not isinstance(x, ast.Starred)]
            else:
                value.values = [v for k, v in zip(value.keys, value.values) if k is not None]
                value.keys = [k for k in value.keys if k is not None]
        if isinstance(value, ast.Tuple):
            entries = [(ast.literal_eval(x), x) for x in value.elts]
        else:
            entries = [(ast.literal_eval(k), v) for k, v in zip(value.keys, value.values)]
        rows[node.targets[0].id] = (value, unique((k, ast.literal_eval(v)) for k, v in entries))
    return rows


def join_inventory(base, left, right):
    # Git handles independent edits (including moves between routine and
    # diagnostic). Resolve only conflicting groups of literal entries.
    with tempfile.TemporaryDirectory() as folder:
        paths = [Path(folder) / name for name in ("ours", "base", "theirs")]
        for path, text in zip(paths, (left, base, right)):
            path.write_text(text)
        result = subprocess.run(["git", "merge-file", "--diff3", "-p", *paths],
                                text=True, capture_output=True)
    if result.returncode > 127 or not result.stdout:
        raise ValueError("merge-file failed")

    def resolve(match):
        a, old, b = match.groups()
        for opener, closer in [("(", ")"), ("{", "}")]:
            try:
                def parse(raw):
                    return inventory("ROWS = " + opener + "\n" + raw + closer, fragment=True)["ROWS"][1]
                rows = additions(parse(old), parse(a), parse(b))
            except (SyntaxError, KeyError, ValueError):
                continue
            if not rows or not all(isinstance(key, str) for key in rows):
                continue
            if rows == parse(a):
                return a
            if rows == parse(b):
                return b
            extra = ""
            seen = parse(a)
            for line in b.splitlines(True):
                entries = parse(line)
                if entries.keys() & seen.keys() and entries.keys() - seen.keys():
                    return "".join(f"    {k!r}" + (f": {v!r}" if opener == "{" else "") + ",\n"
                                   for k, v in rows.items())
                if entries.keys() - seen.keys():
                    extra += line
            return a + extra
        raise ValueError("not a literal addition")

    text = re.sub(r"(?ms)^<<<<<<< .*?\n(.*?)^\|{7} .*?\n(.*?)^=======\n(.*?)^>>>>>>> .*?\n",
                  resolve, result.stdout)
    result_rows = inventory(text)
    if not result_rows or "<<<<<<< " in text:
        raise ValueError("unresolved list conflict")
    return text


def join(path, base, left, right):
    if path == "game/workshop/tools/test_inventory.py" or re.fullmatch(r"game/workshop/tools/cases_\w+\.py", path):
        return join_inventory(base, left, right)
    if path == "design/game/robot-workshop-playtest-checklist.md":
        return "".join(additions(*map(sections, (base, left, right))).values())
    docs = [json.loads(s, object_pairs_hook=unique) for s in (base, left, right)]
    if path == "game/workshop/tools/look_places.json":
        if any(d.keys() != docs[0].keys() for d in docs):
            raise ValueError("changed place schema")
        merged = {key: list(additions(*(places(d[key]) for d in docs)).values()) for key in docs[0]}
    elif path == "game/workshop/tests/case_seconds.json":
        merged = additions(*docs)
    else:
        raise ValueError("unknown list")
    return json.dumps(merged, indent=1, ensure_ascii=False) + "\n"
