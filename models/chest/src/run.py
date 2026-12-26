"""One round of an Astra run, by whoever may start Blender. Astra writes models/chest/src/RUN.py; this reads it, runs it, and prints short lines to send back.

    python3 models/chest/src/run.py RUN                 build, check, save, sheet: models/chest/output/RUN.jpg
    python3 models/chest/src/run.py RUN only 665 661    those parts alone, nothing saved: models/chest/work/RUN/only.png
    python3 models/chest/src/run.py RUN look 665 661    those of the saved .blend from four sides, large: models/chest/work/RUN/look.jpg
    python3 models/chest/src/run.py RUN start           the block-outs with what must stay in red: models/chest/work/RUN/start.jpg, and facts.txt beside it: solids, holes, neighbours, free rooms of every face
The script may write to models/chest/RUN.blend, models/chest/output/RUN.* and models/chest/work/RUN/, nowhere else on the disk but the system's temporary folders, and has no network: macOS holds it to that.
The whole log: models/chest/work/RUN/log.txt
"""
import ast, os, re, subprocess, sys, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')); BLENDER = '/Applications/Blender.app/Contents/MacOS/Blender'
SHOW = 60           # lines printed at most
MAY = {'sys', 'math', 'chest', 'curved', 'mathutils', 'bpy', 'bmesh', 'itertools', 'random', 'functools', 'collections'}
NOT = re.compile(r'^(os|subprocess|shutil|socket|urllib|pathlib|Path|open|exec|eval|compile|__import__|importlib|getattr|globals)$')


def read(path):
    """What a shaping script has no business with. Not a proof: read the script too."""
    out = []
    for n in ast.walk(ast.parse(open(path, encoding='utf-8').read())):
        names = [a.name.split('.')[0] for a in n.names] if isinstance(n, ast.Import) else [(n.module or '').split('.')[0]] if isinstance(n, ast.ImportFrom) else []
        out += [f'NO  line {n.lineno}: imports {k}' for k in names if k not in MAY]
        if isinstance(n, ast.Name) and NOT.match(n.id): out.append(f'NO  line {n.lineno}: uses {n.id}')
        if isinstance(n, ast.Attribute) and (n.attr in ('wm', 'export_scene', 'handlers', 'timers', 'app') or n.attr.startswith('__')): out.append(f'NO  line {n.lineno}: uses .{n.attr}')
    return out


def fence(run):
    """Writing is off for everything under the home folder but the run's own files. Reading and the graphics card stay as they are."""
    own = re.escape(ROOT+'/models/chest/'); r = re.escape(run)
    return ('(version 1)(allow default)(deny network*)(deny file-write* (subpath "%s"))(allow file-write* (regex #"^%swork/%s(/|$)") (regex #"^%s%s\\.blend[^/]*$") (regex #"^%soutput/[^/]*%s[^/]*$"))'
            % (os.path.expanduser('~'), own, r, own, r, own, r))


def facts(run, work, log):
    """facts.txt: what the design says of every part, and after it what start.py measured on the block-out."""
    more = {}
    for l in open(log, errors='replace'):
        if l.startswith('FACT '): _, pn, t = l.rstrip().split(' ', 2); more.setdefault(pn, []).append('  '+t)
    said = subprocess.run([sys.executable, 'models/chest/src/design.py', 'facts', run], capture_output=True, text=True); out = []
    if said.returncode: raise SystemExit('NO  design.py facts: '+said.stderr[-400:])
    for block in re.split(r'\n(?=CH-|OR-)', said.stdout.strip()): out += [block, *more.pop(block.split(' ')[0], ['  NO  not measured']), '']
    open(f'{work}/facts.txt', 'w', encoding='utf-8').write('\n'.join(out)); print(f'facts.txt: {len(out)//2 and sum(o.startswith(("CH-", "OR-")) for o in out)} parts, {sum(map(len, out))//1000} KB'+(f', left over {list(more)}' if more else ''))


def main():
    if len(sys.argv) < 2 or sys.argv[1].startswith('-'): raise SystemExit(__doc__)
    run, how, parts = sys.argv[1], (sys.argv[2:] or ['all'])[0], sys.argv[3:]; path = f'models/chest/src/{run}.py'; work = f'models/chest/work/{run}'; os.chdir(ROOT); os.makedirs(work, exist_ok=True)
    if how in ('all', 'only'):
        if not os.path.exists(path): raise SystemExit(f'NO  {path} is missing')
        try: bad = read(path)
        except SyntaxError as e: raise SystemExit(f'NO  {path} line {e.lineno}: {e.msg}')
        if bad: print(*bad, 'NO  not run: take these out', sep='\n'); raise SystemExit(1)
    call = {'all': [path], 'only': [path, '--', 'only', *parts], 'look': ['models/chest/src/look.py', '--', run, *parts], 'start': ['models/chest/src/start.py', '--', run]}.get(how)
    if not call: raise SystemExit(__doc__)
    if subprocess.run(['pgrep', '-x', 'Blender'], capture_output=True).returncode == 0: raise SystemExit('NO  another Blender is running: wait for it, one at a time')
    t = time.time(); log = f'{work}/log.txt'
    with open(log, 'w') as f:
        try: code = subprocess.run(['sandbox-exec', '-p', fence(run), BLENDER, '--background', '--factory-startup', '--python-exit-code', '1', '--python', *call], stdout=f, stderr=subprocess.STDOUT, timeout=2400).returncode
        except subprocess.TimeoutExpired: code = 'stopped after 40 minutes'
    if how == 'start' and not code: facts(run, work, log)
    lines = [l.rstrip()[:260].replace(ROOT+'/', '') for l in open(log, errors='replace') if re.match(r'(ok |NO |PASS|FAIL|LOOK|CH-|OR-|    CH-|    \d)|.*(Error|line \d+, in)', l)]
    print(*lines[:SHOW], sep='\n')
    if len(lines) > SHOW: print(f'... {len(lines)-SHOW} more in {log}')
    print(f'{time.time()-t:.0f} s, Blender ended with {code}'); raise SystemExit(bool(code))


if __name__ == '__main__': main()
