"""One round of an Astra run on the boosters, by whoever may start Blender: the chest's runner (models/chest/src/run.py: the reading of the script, the fence round its writing) on this folder.

    python3 models/boosters/src/run.py RUN                 build, check, save, sheet: models/boosters/output/RUN.jpg
    python3 models/boosters/src/run.py RUN only 208 209    those parts alone, nothing saved: models/boosters/work/RUN/only.png
    python3 models/boosters/src/run.py RUN look 208        those of the saved .blend from four sides, large: models/boosters/work/RUN/look.jpg
    python3 models/boosters/src/run.py RUN start           models/boosters/work/RUN/start.jpg, and facts.txt beside it
    python3 models/boosters/src/run.py RUN start 231 212   measures those alone and adds them to facts.txt, no sheet: for a run that takes over five minutes
The whole log: models/boosters/work/RUN/log.txt
"""
import importlib.util, os, re, subprocess, sys, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')); os.chdir(ROOT)
spec = importlib.util.spec_from_file_location('chest_run', 'models/chest/src/run.py'); chest = importlib.util.module_from_spec(spec); spec.loader.exec_module(chest); chest.MAY.add('boosters')


def facts(run, work, log):
    """facts.txt: what the design says of every part, and after it what start.py measured on the block-out."""
    kept = f'{work}/measured.txt'; more = {}; was = {}
    for path, d in ((kept, was), (log, more)):
        for l in open(path, errors='replace') if os.path.exists(path) else ():
            if l.startswith('FACT '): _, pn, t = l.rstrip().split(' ', 2); d.setdefault(pn, []).append('  '+t)
    more = {**was, **more}; open(kept, 'w', encoding='utf-8').write(''.join(f'FACT {pn} {t[2:]}\n' for pn, L in more.items() for t in L))
    said = subprocess.run([sys.executable, 'models/boosters/src/facts.py', run], capture_output=True, text=True)
    if said.returncode: raise SystemExit('NO  facts.py: '+said.stderr[-400:])
    out = [l for block in re.split(r'\n(?=BP-)', said.stdout.strip()) for l in (block, *more.pop(block.split(' ')[0], ['  NO  not measured']), '')]
    open(f'{work}/facts.txt', 'w', encoding='utf-8').write('\n'.join(out)); print(f'facts.txt: {sum(map(len, out))//1000} KB')


def main():
    if len(sys.argv) < 2 or sys.argv[1].startswith('-'): raise SystemExit(__doc__)
    run, how, parts = sys.argv[1], (sys.argv[2:] or ['all'])[0], sys.argv[3:]; path = f'models/boosters/src/{run}.py'; work = f'models/boosters/work/{run}'; os.makedirs(work, exist_ok=True)
    if how in ('all', 'only'):
        if not os.path.exists(path): raise SystemExit(f'NO  {path} is missing')
        try: bad = chest.read(path)
        except SyntaxError as e: raise SystemExit(f'NO  {path} line {e.lineno}: {e.msg}')
        if bad: print(*bad, 'NO  not run: take these out', sep='\n'); raise SystemExit(1)
    tool = 'models/boosters/src/boosters.py'; call = {'all': [path], 'only': [path, '--', 'only', *parts], 'look': [tool, '--', 'look', run, *parts], 'start': [tool, '--', 'measure', run, *parts]}.get(how)
    if not call: raise SystemExit(__doc__)
    if subprocess.run(['pgrep', '-x', 'Blender'], capture_output=True).returncode == 0: raise SystemExit('NO  another Blender is running: wait for it, one at a time')
    t = time.time(); log = f'{work}/log.txt'; fence = chest.fence(run).replace('/models/chest/', '/models/boosters/')
    with open(log, 'w') as f: code = subprocess.run(['sandbox-exec', '-p', fence, chest.BLENDER, '--background', '--factory-startup', '--python-exit-code', '1', '--python', *call], stdout=f, stderr=subprocess.STDOUT, timeout=2400).returncode
    if how == 'start' and not code: facts(run, work, log)
    lines = [l.rstrip()[:260].replace(ROOT+'/', '') for l in open(log, errors='replace') if re.match(r'(ok |NO |PASS|FAIL|LOOK|BP-|    BP-)|.*(Error|line \d+, in)', l)]; print(*lines[:chest.SHOW], sep='\n')
    print(f'{time.time()-t:.0f} s, Blender ended with {code}; whole log {log}'); raise SystemExit(bool(code))


if __name__ == '__main__': main()
