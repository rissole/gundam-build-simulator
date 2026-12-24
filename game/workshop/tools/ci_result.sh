#!/bin/bash
# Waits for this commit's "Workshop tests" run on GitHub, then prints only the
# result and any failures. Push the branch first; run this in the background.
#   ci_result.sh [commit]   the push's run (default HEAD)
#   ci_result.sh <run id>   one run, e.g. named diagnostics on the same commit
set -euo pipefail
run=""
if [[ "${1:-}" =~ ^[0-9]{10,}$ ]]; then run="$1"; sha="$1"; else sha="$(git rev-parse "${1:-HEAD}")"; fi
for _ in $(seq 12); do
  [[ -n "$run" ]] && break
  run="$(gh run list --workflow tests.yml --commit "$sha" --event push --limit 1 --json databaseId --jq '.[0].databaseId // empty')"
  [[ -n "$run" ]] && break
  sleep 5
done
[[ -n "$run" ]] || { echo "No test run for $sha. Is it pushed, on main or a swarm/ branch?"; exit 2; }
status=0
gh run watch "$run" --interval 60 --exit-status >/dev/null 2>&1 || status=$?
gh run view "$run" --json conclusion,url,jobs --jq '"\(.conclusion) \(.url)", (.jobs[] | "  \(.conclusion)  \(.name)")'
if [[ $status != 0 ]]; then
  gh run view "$run" --log-failed | cut -f3- | sed -E 's/^[0-9TZ:.-]+ //' | grep -E '^(FAIL|  |REGRESSIONS|DIAGNOSTICS|Error)|ERROR' | head -60 || true
  echo "Full logs: gh run download $run --dir <scratch folder>"
fi
exit $status
