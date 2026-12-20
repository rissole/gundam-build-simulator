#!/bin/sh
# Hip reference evidence. Leaves the leg, foot and turnaround baselines alone.
set -eu
cd "$(dirname "$0")/.."
mkdir -p work
export PYTHONDONTWRITEBYTECODE=1
hip='hip_front hip_side hip_back hipturn_front hipturn_side hipturn_back'
mannequin=../silhouette-mannequin/output/mannequin.blend
# Hip and thighs only: arms hang beside the hip band and are not hip outline.
skip="--exclude-glob person_* --exclude-glob scale_* --exclude-glob forearm_* --exclude-glob upper_arm_*
  --exclude-glob elbow_* --exclude-glob wrist_* --exclude-glob back_of_hand_* --exclude-glob curled_fingers_*
  --exclude-glob thumb_* --exclude-glob shoulder_ball_* --exclude-glob pauldron_*"

python3 src/outline_check.py --self-test --views $hip --out baseline/hip-identity
python3 src/outline_check.py --self-test --perturb-x 1.10 --views $hip --band hip --out baseline/hip-perturbed
if [ ! -f "$mannequin" ]; then
  echo "Mannequin scene unavailable, leaving the optional hip model baseline untouched."
  exit 0
fi
digest=$(shasum -a 256 "$mannequin")
blender --background "$mannequin" --python-exit-code 1 --python src/trace_setup.py -- \
  --views $hip --output work/hip-trace.blend
blender --background work/hip-trace.blend --python-exit-code 1 --python src/preview.py -- --check-only
blender --background "$mannequin" --python-exit-code 1 --python src/widen_mannequin.py
set -f
python3 src/outline_check.py --blend "$mannequin" --collection mannequin $skip --views $hip --band hip \
  --out baseline/hip-mannequin
python3 src/outline_check.py --blend work/mannequin-wide.blend --collection mannequin $skip --views $hip \
  --band hip --out work/hip-mannequin-wide
set +f
test "$digest" = "$(shasum -a 256 "$mannequin")"
python3 - "$digest" <<'PY'
import json
import sys
from pathlib import Path

def views(path, count=None):
    report = json.loads(Path(path, 'report.json').read_text())
    assert count is None or report['mesh_count'] == count, report['mesh_count']
    return report['views']

ident, stretched = views('baseline/hip-identity'), views('baseline/hip-perturbed')
model, wide = views('baseline/hip-mannequin', 62), views('work/hip-mannequin-wide', 62)
result = {'sha256_before_and_after': sys.argv[1].split()[0], 'stretch_x': 1.1, 'iou': {}}
for key in ident:
    assert ident[key]['roi']['iou'] == 1
    assert stretched[key]['roi']['iou'] < 0.95, (key, stretched[key]['roi'])
    delta = round(wide[key]['roi']['iou'] - model[key]['roi']['iou'], 6)
    # X scaling leaves side projections unchanged. The mannequin hip is narrower than the sheets.
    assert abs(delta) < 0.001 if key.endswith('side') else delta > 0.01, (key, delta)
    result['iou'][key] = dict(identity=1.0, sheet_stretched=stretched[key]['roi']['iou'],
                              mannequin=model[key]['roi']['iou'], mannequin_wider=wide[key]['roi']['iou'],
                              delta=delta)
Path('baseline/hip-sensitivity.json').write_text(json.dumps(result, indent=2) + '\n')
print(result['iou'])
PY
