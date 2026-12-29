"""Did a run deliver what its brief asks? Counts the export by itself. The shape it can't see, and a part that failed the shape check is exported too: so it also asks for the record that run.py leaves only when every part passed, and refuses when that is missing or when anything it stood on has changed since. Pure Python.

    python3 models/arms/src/accept.py RUN KB     passed the shape check as it stands, every number and copy there, one mesh a number, triangles and file within their limits, nothing written elsewhere
                                                 a part that the script gave up with r.leave is named LEFT and the rest may pass: "PASS, but 1 left plain"
    python3 models/arms/src/accept.py RUN KB RUN2 RUN3     the same, where one brief works on several runs: what RUN2 and RUN3 write is no fault
    python3 models/arms/src/accept.py solids     before any run: is every solid of the whole arm's design closed, so that a mesh can be made of it?
    python3 models/arms/src/accept.py selftest   breaks a finished booster export six ways, a record seven ways and a listed line eight ways; each must be refused

known.csv beside this: lines of the shape check that were looked at one by one on a finished part and let stand. One row a line: the part, the kind of fault and its place as the check prints them, its size in mm, and why. Only for cut edges of folded sheet, wide facets a brief asks for, and steps that only the drawing has; what a script can mend in a few minutes is mended.
"""
import copy, csv, glob, hashlib, json, os, re, struct, subprocess, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def read(path):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20+n]), len(b)


DEEPER, LONGER, MOVED = .3, 5, 5          # mm a listed line may be deeper, longer and elsewhere than its row says
KNOWN = 'models/arms/src/known.csv'
LINES = {'square': re.compile(r'(?P<part>\S+): one outer edge is square for (?P<long>\d+) mm, (?P<place>between .*\]):'),
         'back': re.compile(r'(?P<part>\S+): stands (?P<deep>[\d.]+) mm back from its drawn size facing (?P<way>[-+][XYZ]), for (?P<long>\d+) mm, at (?P<place>.*)$')}


def place(text):
    """The letters of a place, and its numbers in mm: the check prints corners in metres and heights in mm."""
    k = 1000 if '[' in text else 1; return re.findall('[XYZ]', text), [k*float(v) for v in re.findall(r'-?\d+\.?\d*', text)]


def known(path=KNOWN): return list(csv.DictReader(open(path, encoding='utf-8')))


def listed(line, rows):
    """The row that lets this line of the check stand, or None: the same part, kind and place, and no larger than listed."""
    plain = re.fullmatch(r'(AR-\d+): still the block-out, only \d+% of its surface has any form \(at least 5\)', line)
    if plain:
        return next((q for q in rows if q['kind'] == 'form' and q['part'] == plain[1]
                     and q['place'] == 'plain folds' and q['why'].strip()), None)
    for kind, form in LINES.items():
        m = form.match(line)
        if not m: continue
        at, v = place(m['place'])
        for q in rows:
            there, w = place(q['place'])
            if (q['part'], q['kind']) == (m['part'], ' '.join([kind, *([m['way']] if kind == 'back' else [])])) and at == there and len(v) == len(w) and all(abs(a-b) <= MOVED for a, b in zip(v, w)) and float(m['long']) <= float(q['long_mm'])+LONGER and (kind == 'square' or float(m['deep']) <= float(q['deep_mm'])+DEEPER+1e-9): return q


def record(run): return f'models/arms/work/{run}/passed.json'


def loaded():
    """Every file of the project the round has read as code. Blender runs the exporter and the cleaner, and Python the runner, each by itself, so those stand in stands_on."""
    root = os.path.realpath('.')+os.sep; files = {os.path.realpath(f) for f in (getattr(k, '__file__', None) for k in list(sys.modules.values())) if f}
    return {f[len(root):] for f in files if f.startswith(root) and f.endswith('.py')}


def stands_on(run, more=()):
    """What a PASS is worth: the two files it was given for, the script that made them, whatever made, checked and exported them, and the design. Paths from the root of the project."""
    paths = [f'models/arms/output/{run}.glb', f'models/arms/{run}.blend', f'models/arms/src/{run}.py', KNOWN, *('models/arms/src/%s.py' % k for k in ('arms', 'design', 'edges', 'shape', 'run')), 'models/boosters/src/run.py', 'models/chest/src/chest.py', 'models/kit/src/skin.py', 'models/kit/kit.blend', *('models/tools/%s.py' % k for k in ('blender_export', 'blend_clean', 'solids', 'copies')), *sorted(more), *sorted(glob.glob('design/arms/parts/*.py')+glob.glob('design/arms/parts/*.csv'))]
    return {p: hashlib.sha256(open(p, 'rb').read()).hexdigest() if os.path.exists(p) else 'missing' for p in paths}


def doubt(run, now, was):
    if was is None: return [f'no record that {run} passed its shape check: run.py {run} must end in PASS first']
    return [f'{p}: {"missing" if now.get(p, "missing") == "missing" else "changed"} since {run} passed its shape check: run.py {run} again' for p in sorted({*now, *was}) if now.get(p) != was.get(p) or now.get(p) == 'missing']


def judge(j, size, want, most, kb):
    """want: number -> copies; most: number -> triangles."""
    bad = []; got = {}; tris = lambda m: sum(j['accessors'][p['indices']]['count']//3 for p in j['meshes'][m]['primitives'])
    for n in j['nodes']:
        if 'mesh' not in n: continue
        pn = n.get('extras', {}).get('part_id')
        if not pn: bad.append(f"{n.get('name')}: no part number"); continue
        got.setdefault(pn, []).append(n['mesh'])
    for pn, k in want.items():
        m = got.pop(pn, [])
        if len(m) != k: bad.append(f'{pn}: {len(m)} copies, the design has {k}')
        if len(set(m)) > 1: bad.append(f'{pn}: {len(set(m))} meshes, one is enough')
        if m and tris(m[0]) > most[pn]: bad.append(f'{pn}: {tris(m[0])} triangles, at most {most[pn]}')
    owner = {}
    for n in j['nodes']:
        if 'mesh' in n: owner.setdefault(n['mesh'], set()).add(n.get('extras', {}).get('part_id'))
    bad += [f'{sorted(map(str, v))} share a mesh: merged or misnamed' for v in owner.values() if len(v) > 1]+[f'{pn}: not in this run' for pn in got]
    if size > 1000*kb: bad.append(f'{size//1000} KB, at most {kb}')
    if j.get('images'): bad.append(f"{len(j['images'])} pictures inside the export")
    return bad


def open_solids(D):
    """Solids of the design that no modelling tool can take: an edge that doesn't belong to two faces. Asked of the data the tool reads, so before any run; hulls and turned solids are closed by the way they are built."""
    def faces(s): return [s[1]] if s[0] == 'faces' else faces(s[1])+[f for h in s[2] for f in faces(h)] if s[0] == 'cut' else [f for h in s[1] for f in faces(h)] if s[0] == 'join' else faces(s[1]) if s[0] == 'moved' else []
    bad = {}
    for _, p in D.PIECES:
        try: add, cut = D.solids(p)
        except Exception as e: bad.setdefault(p.pn, f'can\'t be read: {e}'); continue
        for what, one in [('solid', a) for a in add]+[('hole', c) for c in cut]:
            for fs in faces(one):
                n, known = {}, set()
                for f in fs:
                    q = list(dict.fromkeys(tuple(round(v, 6) for v in c) for c in f))
                    if frozenset(q) in known: continue                          # drawn twice: the tool takes one
                    known.add(frozenset(q))
                    for e in zip(q, q[1:]+q[:1]) if len(q) > 2 else (): n[frozenset(e)] = n.get(frozenset(e), 0)+1
                k = sum(v != 2 for v in n.values())
                if k: bad.setdefault(p.pn, f'a {what} is open: {k} of {len(n)} edges don\'t belong to two faces')
    return bad


def selftest():
    j, size = read('models/boosters/output/boosters_thrust_forged.glb'); want = {'BP-202': 2, 'BP-208': 1, 'BP-209': 1}; most = dict.fromkeys(want, 6000); missed = 0
    def case(what, word, change=None, kb=900):
        nonlocal missed; k = copy.deepcopy(j)
        if change: change(k)
        got = judge(k, size, want, most, kb); ok = any(word in g for g in got) if word else not got; missed += not ok; print('ok  ' if ok else 'NO  ', what, '->', got[:1] or 'accepted')
    case('as exported', ''); case('a copy missing', 'copies', lambda k: k['nodes'].pop(1)); case('a part missing', '0 copies', lambda k: k['nodes'].pop(2)); case('two numbers in one mesh', 'share a mesh', lambda k: k['nodes'][3].update(mesh=1))
    case('no part number', 'no part number', lambda k: k['nodes'][0]['extras'].pop('part_id')); case('too large a file', 'KB', None, 500); most['BP-209'] = 1000; case('too many triangles', 'triangles')
    on = {'a.glb': '1', 'a.py': '2'}
    for what, word, was, now in (('a run that passed', '', on, on), ('no record of a pass', 'no record', None, on), ('an export made after the pass', 'a.glb: changed', on, {**on, 'a.glb': '3'}), ('a file gone since', 'a.py: missing', on, {'a.glb': '1', 'a.py': 'missing'})):
        got = doubt('a', now, was); ok = any(word in g for g in got) if word else not got; missed += not ok; print('ok  ' if ok else 'NO  ', what, '->', got[:1] or 'accepted')
    on = stands_on('arms_bone_box')
    for tool in ('models/tools/blender_export.py', 'models/tools/blend_clean.py', 'models/boosters/src/run.py', 'models/arms/src/shape.py'):
        got = doubt('a', {**on, tool: 'another'}, on); ok = any(tool in g and 'changed' in g for g in got); missed += not ok; print('ok  ' if ok else 'NO  ', f'{tool} edited since the pass', '->', got[:1] or 'accepted')
    L = {'back': ('a: stands 7.1 mm back from its drawn size facing +Y, for 8 mm, at X 1520 Y 840', dict(part='a', kind='back +Y', place='X 1520 Y 840', deep_mm='7.1', long_mm='8')), 'square': ('a: one outer edge is square for 240 mm, between [1.662, 0.51, -0.548] and [1.737, 0.51, -0.325]: break it like the others', dict(part='a', kind='square', place='between [1.662, 0.51, -0.548] and [1.737, 0.51, -0.325]', deep_mm='', long_mm='240'))}
    for kind, was, now, stands in (('back', '', '', 1), ('back', '7.1 mm', '7.4 mm', 1), ('back', '7.1 mm', '7.5 mm', 0), ('back', 'for 8', 'for 14', 0), ('back', '1520', '1570', 0), ('back', '+Y', '-Y', 0), ('back', 'X 1520', 'Z 1520', 0), ('back', 'a:', 'b:', 0), ('square', '', '', 1), ('square', '240', '246', 0), ('square', '1.662', '1.612', 0)):
        got = listed(L[kind][0].replace(was, now, 1), [L[kind][1]]); ok = bool(got) == bool(stands); missed += not ok; print('ok  ' if ok else 'NO  ', f'a listed {kind} line, {was or "as it is"} -> {now or "the same"}:', 'stands' if got else 'refused')
    print('PASS selftest' if not missed else f'FAIL {missed}'); return missed


def main():
    if sys.argv[1:] == ['selftest']: raise SystemExit(bool(selftest()))
    import design as D
    if sys.argv[1:] == ['solids']: bad = open_solids(D); print(*(f'NO  {k}: {v}' for k, v in sorted(bad.items())), sep='\n'); print(f'{len(D.PIECES)} pieces:', f'FAIL {len(bad)}' if bad else 'PASS'); raise SystemExit(bool(bad))
    run, kb, others = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; want, most = {}, {}
    for pn in D.RUN[run]:
        for _, q in D.of(pn): k = D.kit.short(q.key); want[k] = want.get(k, 0)+1; most[k] = D.budget(q.piece)
    j, size = read(f'models/arms/output/{run}.glb'); bad = judge(j, size, want, most, kb)
    was = json.load(open(record(run))) if os.path.exists(record(run)) else None; left = was.pop('left', {}) if was else {}; bad += doubt(run, stands_on(run, was or ()), was)[:6]
    for q in known():
        if q['part'] in D.RUN[run]: print(f"listed  {q['part']} {q['kind']}, {q['deep_mm'] and q['deep_mm']+' deep, '}{q['long_mm']} long, {q['place']}: {q['why']}")
    dirty = [l[3:] for l in subprocess.run(['git', 'status', '--porcelain', '-uall'], capture_output=True, text=True).stdout.splitlines()]; names = '|'.join([run, *others]); mine = re.compile(rf'models/arms/(src/({names})\.py|({names})\.blend|output/({names})\.)')
    bad += [f'written outside the run: {p}' for p in dirty if not mine.match(p)]
    for pn, line in left.items(): print(f'LEFT  {pn} is the plain starting solid, not delivered: {line}')
    print(*('NO  '+b for b in bad), sep='\n'); print(f'{sum(want.values())} copies of {len(want)} numbers, {size//1000} KB:', 'FAIL' if bad else f'PASS, but {len(left)} left plain' if left else 'PASS'); raise SystemExit(bool(bad))


if __name__ == '__main__': os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..')); main()
