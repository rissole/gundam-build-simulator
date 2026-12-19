#!/bin/sh
# Run from any directory. Preserve the input scenes and write only under models/reference.
set -eu
cd "$(dirname "$0")/.."
mkdir -p work
export PYTHONDONTWRITEBYTECODE=1
scene=../leg-lg01/output/leg-lg01.blend
mannequin=../silhouette-mannequin/output/mannequin.blend
leg='leg_side leg_front leg_back'
foot='foot_side foot_front foot_back foot_top'
robot='robot_front robot_side robot_back'
digest=$(shasum -a 256 "$scene")

blender --background "$scene" --python-exit-code 1 --python src/trace_setup.py -- --views leg_front leg_side leg_back
blender --background work/leg-lg01-trace.blend --python-exit-code 1 --python src/preview.py
blender --background "$scene" --python-exit-code 1 --python src/widen.py

python3 src/outline_check.py --self-test --views $leg $foot $robot --out baseline/identity
python3 src/outline_check.py --blend "$scene" --views $leg --out baseline/leg
python3 src/outline_check.py --blend work/wide.blend --views $leg --out baseline/wide
python3 src/outline_check.py --blend "$scene" --views $leg --z 5.9 9.3 --out baseline/thigh
python3 src/outline_check.py --blend "$scene" --views $foot --out baseline/foot \
  --collection actuators --collection ankle --collection electrical --collection foot-armor \
  --collection foot-frame --collection foot-hardware --collection forefoot --collection soles
if [ -f "$mannequin" ]; then
  python3 src/outline_check.py --blend "$mannequin" --collection mannequin \
    --exclude-glob 'person_*' --exclude-glob 'scale_*' --views $robot --out baseline/robot
else
  echo "Mannequin scene unavailable, leaving optional turnaround baseline untouched."
fi

test "$digest" = "$(shasum -a 256 "$scene")"
python3 - "$digest" <<'PY'
import json
import sys
from pathlib import Path

def read(name, count):
    report = json.loads(Path('baseline',name,'report.json').read_text())
    assert report['mesh_count'] == count
    return report['views']

leg, wide = read('leg',813), read('wide',813)
read('foot',745)
read('thigh',813)
changes = {}
for key, view in leg.items():
    original = view['roi']['iou']
    changed = wide[key]['roi']['iou']
    delta = round(changed-original,6)
    changes[key] = dict(original=original, wider=changed, delta=delta)
    if key == 'leg_side':
        assert abs(delta)<0.001, changes
    else:
        # LG-01 is narrower than the revised target. Widening improves IoU.
        assert delta > 0.01, changes
result = dict(sha256_before_and_after=sys.argv[1].split()[0], world_scale=[1.1,1,1], iou=changes)
Path('baseline/sensitivity.json').write_text(json.dumps(result,indent=2)+'\n')
print(changes)
PY
