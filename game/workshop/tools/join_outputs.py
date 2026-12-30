"""Run one recipe's own --check and report the assets compared to its output.

Only used to decide ownership before a merge. Unrecognised comparisons leave
a conflict for review. Never infer ownership just from a folder or extension.
"""
import linecache
from pathlib import Path
import re
import runpy
import sys


def check(script):
    assets = script.parent.parent / "assets"
    seen = set()

    def observe(path):
        # Several generators patch individual chapters in an authored file.
        if path.is_relative_to(assets) and path != assets / "manual-chapters.json":
            seen.add(path)

    def watch(method):
        def read(path, *args, **kwargs):
            caller = sys._getframe(1)
            line = linecache.getline(caller.f_code.co_filename, caller.f_lineno)
            if re.search(r"\.read_(?:text|bytes)\(\)\s*(?:==|!=)|assert (?:same_text|json.loads)\(", line):
                observe(path)
            if script.stem == "render_part_images" and ("manifest.read_text()" in line or "fingerprints.get(" in line):
                observe(path)
            return method(path, *args, **kwargs)
        return read

    for name in ("read_text", "read_bytes", "is_file"):
        setattr(Path, name, watch(getattr(Path, name)))
    if script.stem == "author_lettering":
        from PIL import Image
        original = Image.open

        def image(path, *args, **kwargs):
            if sys._getframe(1).f_code.co_name == "write_sheet":
                observe(path)
            return original(path, *args, **kwargs)
        Image.open = image
    sys.path.insert(0, str(script.parent))
    sys.argv = [str(script), "--check"]
    try:
        runpy.run_path(str(script), run_name="__main__")
    except SystemExit as error:
        if error.code:
            raise
    for path in sorted(seen):
        print("CHECKED", path.relative_to(Path.cwd()))


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve())
