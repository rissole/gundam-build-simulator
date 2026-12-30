"""Check every interior GLB against the page stock and run fresh acceptance.

From the repository root on a clean tree, after running the scripts, use
python3 -B models/head/src/inside_report.py
The Markdown on stdout can be saved under models/head/work/HD8.
"""
from collections import Counter
from pathlib import Path
import re
import subprocess
import sys

import accept
import design as D


def main():
    brief = Path('design/head/model-briefs/9-stock.md').read_text()
    caps = dict(inside=350, stand=650, frame=480, top=300, latch=120,
                camera=600, wiring=190, bridge=480)
    for name, kb in re.findall(r'\| head_(\w+) \| \d+ \| (\d+) \|', brief):
        caps[name] = int(kb)
    scope = {'frame','top','latch','bridge','camera','range','wiring','stand'}
    expected = Counter((sub,q.piece.page,D.kit.short(q.key))
                       for sub,q in D.PLACED if sub in scope)
    seen = Counter()
    passed = 0
    print('# Head interior export review\n')
    print('One camera before duplication. Hardware shared with armour is counted in its export. '
          'The page comparison below counts only interior and stand placements. '
          'Each picture link opens the run sheet. The last column lists part IDs above budget.\n')
    print('| Sheet | Acceptance | KB / limit | Shape faults | Over budget |')
    print('| --- | --- | ---: | ---: | --- |')
    for name,kb in caps.items():
        run = 'head_'+name
        base = Path('models/head')
        glb = base/'output'/(run+'.glb')
        if not glb.is_file():
            print(f'| {name} | Missing | | | |')
            continue
        data, size = accept.read(glb)
        for node in data['nodes']:
            if 'mesh' not in node:
                continue
            attrs = node['extras']
            sub,page = attrs['page'].split('.',1)
            if sub in scope:
                seen[sub,page,attrs['part_id']] += 1
        test = subprocess.run([sys.executable,'-B',str(base/'src/accept.py'),run,str(kb)],
                              capture_output=True, text=True)
        ok = test.returncode==0
        passed += ok
        log = base/'work'/run/'log.txt'
        result = re.search(r'^FAIL (\d+)$',log.read_text(errors='replace'),re.M) if log.exists() else None
        over = ', '.join(re.findall(r'^NO  ([^:]+): \d+ triangles, at most',test.stdout,re.M))
        faults = result[1] if result else ('0' if ok else 'unknown')
        link = f'[{run}](../../../models/head/output/{run}.jpg)'
        print(f'| {link} | {"Pass" if ok else "Fail"} | {size//1000} / {kb} | {faults} | {over} |',flush=True)
        for line in (test.stderr+test.stdout).splitlines():
            if line.startswith('NO  ') and not any(k in line for k in ('triangles, at most','KB, at most','no record')):
                print(line,file=sys.stderr)
    print(f'\n{passed} of {len(caps)} runs passed acceptance. '
          f'{seen.total()} of {expected.total()} drawn placements exported. '
          f'{(expected-seen).total()} missing, {(seen-expected).total()} unexpected.')
    if expected!=seen:
        print(expected-seen,seen-expected,file=sys.stderr)
    return int(passed!=len(caps) or seen!=expected)


if __name__=='__main__':
    sys.exit(main())
