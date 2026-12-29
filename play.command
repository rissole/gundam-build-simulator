#!/bin/zsh
set -eu
workshop_root="$(cd -- "$(dirname -- "$0")" && pwd)"
workshop_project="$workshop_root/game/workshop"
# Stages come from the same data as the in-game stage picker.
# `--stage` lists them; an unknown `--stage=<id>` is refused before Godot starts.
for workshop_arg in "$@"; do
  if [[ "$workshop_arg" == --stage || "$workshop_arg" == --stage=* ]]; then
    workshop_status=0
    python3 - "$workshop_project/assets/build-stages.json" "$workshop_arg" <<'PYTHON' || workshop_status=$?
import json
import sys

data = json.load(open(sys.argv[1], encoding="utf-8"))
chosen = sys.argv[2].partition("=")[2]
ids = [stage["id"] for stage in data["stages"]]
if chosen in ids:
    sys.exit(0)
if chosen:
    print(f"Unknown stage '{chosen}'.\n", file=sys.stderr)
out = sys.stderr if chosen else sys.stdout
print("Stages, in build order. Start one with ./play.command -- --stage=<id>", file=out)
print("or pick one in the game (on launch, or Esc > Reset to stage).", file=out)
groups = {group["id"]: group["title"] for group in data["groups"]}
current = None
column = max(map(len, ids)) + 1
for number, stage in enumerate(data["stages"], 1):
    if stage["group"] != current:
        current = stage["group"]
        print(f"\n{groups[current]}", file=out)
    print(f"  {stage['id']:<{column}}{number:>2}. {stage['title']}", file=out)
sys.exit(2 if chosen else 3)
PYTHON
    # 0: a known stage, so launch it; 3: the list was asked for.
    [[ $workshop_status == 0 ]] && continue
    [[ $workshop_status == 3 ]] && exit 0
    exit $workshop_status
  fi
done
workshop_godot="${GODOT_BIN:-$HOME/.cache/gundam-tools/Godot-4.7.2/Godot.app/Contents/MacOS/Godot}"
if [[ ! -x "$workshop_godot" ]]; then
  if command -v godot >/dev/null 2>&1; then
    workshop_godot="$(command -v godot)"
  elif [[ -x /Applications/Godot.app/Contents/MacOS/Godot ]]; then
    workshop_godot=/Applications/Godot.app/Contents/MacOS/Godot
  else
    print "Godot was not found. Set GODOT_BIN to a Godot 4.7 executable."
    exit 1
  fi
fi
# A pull can add global script classes while leaving an existing cache stale.
# Let the editor scan scripts and incrementally import changed assets before play.
# The regression runner refreshes once up front and sets GUNDAM_SKIP_REFRESH=1.
workshop_refresh=true
[[ "${GUNDAM_SKIP_REFRESH:-}" == 1 ]] && workshop_refresh=false
for workshop_arg in "$@"; do
  [[ "$workshop_arg" == -- ]] && break
  case "$workshop_arg" in
    --editor|-e|--import) workshop_refresh=false ;;
  esac
done
if [[ "$workshop_refresh" == true ]]; then
  "$workshop_godot" --headless --path "$workshop_project" --editor --import
fi
exec "$workshop_godot" --path "$workshop_project" "$@"
