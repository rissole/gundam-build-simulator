#!/bin/zsh
# Export the browser build to builds/web with the local Godot, headless.
# Serve it with: python3 -m http.server -d builds/web 8060
# The deployed build comes from the "Deploy web build" GitHub Action instead.
set -eu
root="$(cd -- "$(dirname -- "$0")/../../.." && pwd)"
project="$root/game/workshop"
godot="${GODOT_BIN:-$HOME/.cache/gundam-tools/Godot-4.7.2/Godot.app/Contents/MacOS/Godot}"
templates="$HOME/Library/Application Support/Godot/export_templates/4.7.2.stable"
if [[ ! -f "$templates/web_nothreads_release.zip" ]]; then
  print "Missing Godot 4.7.2 web export templates in $templates."
  print "Download Godot_v4.7.2-stable_export_templates.tpz from the Godot 4.7.2 GitHub release"
  print "and unzip its templates/ folder there."
  exit 1
fi
mkdir -p "$root/builds/web"
"$godot" --headless --path "$project" --editor --import
"$godot" --headless --path "$project" --export-release Web "$root/builds/web/index.html"
# web/shell.html's face: whichever font the screens' role file names.
cp "$project/$(sed -n 's|.*path="res://\([^"]*\.ttf\)".*|\1|p' "$project/assets/fonts/screen.tres")" "$root/builds/web/screen-font.ttf"
ls -lh "$root/builds/web"
