"""The head's models: the arm's tool (models/arms/src/arms.py, on the chest's, models/chest/src/chest.py, whose first page says how it is used) on the head's design (design.py beside this).

    import sys; sys.path.insert(0, 'models/head/src')
    from head import *
    r = Run('head_guards'); o = r['HD-101']; ...; r.finish()
    r.row(o, (x, y, z), (x, y, z), step=.14)          # small sunk screws along an edge, from place to place; last of all, after r.holes. All plates get theirs here, so they look alike
Places are in robot axes, metres: X out to the robot's right, Y forward, Z up from the soles. Head 15.62 to 18.00.

  blender --background --factory-startup --python models/head/src/head.py -- blocks RUN     the starting solids through every check but the one for bare flats; writes nothing
  blender --background --factory-startup --python models/head/src/head.py -- faults         plants one fault for each kind of check; each must be refused for its own reason
Everything else goes through run.py.
"""
import os, sys
sys.dont_write_bytecode = True
_HEAD = os.path.dirname(os.path.abspath(__file__)); _ARMS = os.path.join(_HEAD, '../../arms/src')
sys.path[:0] = [_HEAD, _ARMS]; import accept, design          # the head's own, before the arm's of the same names can be found
with open(os.path.join(_ARMS, 'arms.py'), encoding='utf-8') as _g: _t = _g.read().split("\nif __name__ == '__main__':")[0]
assert "'AR-'" in _t; exec(compile(_t.replace("'AR-'", "'HD-'"), os.path.join(_ARMS, 'arms.py'), 'exec'))
for _k in ('RELIEVED', 'KEPT', 'ENDED', 'STEPPED'): _d = getattr(shape, _k); _d.clear(); _d.update(getattr(design, _k))          # the arm's parts go, the head's come


def row(r, o, a, b, step=.14, wide=.022, deep=.0025, clear=.035):
    """The small screws of the approved picture, which hold a plate's turned-in edge. The works fits them, so they belong to the plate and are no pieces of their own: a round groove about a flat head, with a key hole. Evenly from a to b, both included, or one alone where a is b, each square to the face it lands on; none within `clear` of a hole the design has. Returns how many."""
    p = r.parts[o.name]; t = BVHTree.FromPolygons([tuple(v) for v in points(o.data)], [tuple(f.vertices) for f in o.data.polygons]); a, b = np.array(a, float), np.array(b, float); far = np.linalg.norm(b-a); n = max(1, round(far/step)) if far > .001 else 0; tools = []
    for i in range(n+1):
        q, out, _, off = t.find_nearest(r.local(o, a+(b-a)*i/max(n, 1)))
        assert off < .012, f'{o.name}: the row leaves the plate by {1000*off:.0f} mm at {[round(float(v), 3) for v in a+(b-a)*i/max(n, 1)]}'
        q, out = np.array(q)+p.at, np.array(out); up = tuple(q+.002*out); down = tuple(-out)
        if any(all(l-clear < v < h+clear for l, v, h in zip(c.lo, q, c.hi)) for c in p.piece.cut): continue
        tools += [r.solid('rod', up, down, .002+deep, wide/2, wide/2-.0025, on=o, m=10), r.solid('rod', up, down, .002+deep, wide/6, on=o, m=6)]
    if tools: r.cut(o, *tools)
    return len(tools)//2


Run.row = row


def faults():
    """On the starting solids, since nothing is finished yet: the middle guard and its hoop."""
    r = Run('head_guards', ['HD-102']); missed = 0
    def tell(pn, what, got, want): nonlocal missed; ok = any(want in g for g in got) if want else not got; missed += not ok; print('ok  ' if ok else 'NO  ', pn, what, '->', next((g for g in got if want in g), (got or ['no fault'])[0])[:170], flush=True)
    def tried(pn, what, want, how='DIFFERENCE', box=None, change=None, **k):
        m = r.parts[pn].solid.copy()
        if box: boolean(m, [r.solid('box', *box, on=r[pn])], how)
        if change: change(m); m.update()
        tell(pn, what, r.check(pn, m, **k), want)
    r.bare = False
    tried('HD-102', 'as designed', '')
    g = r.parts['HD-102']; lo, hi = np.array(g.q.lo), np.array(g.q.hi); back = lambda x, z: guards.skin(2).spot(0, x/.51, z)[0][1]          # the outside of its rear face
    x, z = .10, 16.40; y = back(x, z); a, b = guards.HZ[2]; yh = back(x, 16.545)+.008; c = max(g.piece.cut, key=lambda c: -c.hi[1])
    tried('HD-102', 'size: 6 mm cut off its lower edge', 'short of its drawn size', box=(-.1, 2, -2, 2, lo[2]-.1, lo[2]+.006))
    tried('HD-102', 'walls: 1.5 mm left of 8 over 80 x 80', 'a wall only', box=(x, x+.08, y-.05, y+.0045, z-.04, z+.04))
    tried('HD-102', 'seats: 3 mm out of what lies on the hoop', 'kept points moved', box=(.06, .16, yh-.003, yh+.02, a+.005, b-.005))
    r.relieve(102); tried('HD-102', 'seats: the same, relieved by the script and not by the design', 'its seat on', box=(.06, .16, yh-.003, yh+.02, a+.005, b-.005)); r.relieved.clear()
    tried('HD-102', 'holes: its rear screw hole plugged', 'filled', 'UNION', box=(c.lo[0], c.hi[0], yh-.0085, yh, c.lo[2], c.hi[2]))
    tried('HD-102', 'holes: one too many', 'a hole too many', box=(x, x+.02, y-.05, y+.05, z, z+.02))
    tried('HD-102', 'outline: a lump 20 proud', 'out past the design', 'UNION', box=(x, x+.06, y-.020, y+.004, z, z+.06))
    tried('HD-102', 'one piece: sawn in two', 'separate pieces', box=(-1, 2, -2, 2, z, z+.004))
    tried('HD-102', 'triangles: over its budget', 'triangles, at most', budget=60)
    def rows(m): o = r['HD-102']; was, o.data = o.data, m; n = r.row(o, (.05, back(.05, 16.14), 16.14), (.55, back(.55, 16.14), 16.14)); o.data = was; assert n == 5, n
    tried('HD-102', 'a row of five small screws', '', change=rows)
    r.bare = True; tried('HD-102', 'square edges: as drawn', 'of outer edge is square'); tried('HD-102', 'nobody shaped it', 'still the block-out')
    r.leave(102, 'the line with which the check refused it'); tried('HD-102', 'left plain', ''); tried('HD-102', 'left plain, but shaped after all', 'left plain, but', box=(x, x+.02, y-.05, y+.05, z, z+.02))
    r = Run('head_rings', ['HD-112']); r.bare = False; tried('HD-112', 'as designed', '')
    tried('HD-112', 'outline: its rear face 5 mm back', 'back from its drawn size', box=(-1, 1, -2, r.parts['HD-112'].q.lo[1]+.0065, 16, 17))
    print('PASS faults' if not missed else f'FAIL {missed}')


if __name__ == '__main__':
    what, *rest = sys.argv[sys.argv.index('--')+1:]; import guards
    if what == 'faults': faults()
    elif what == 'measure' and rest[1:]: some(*rest)
    elif what in ('measure', 'look'): chests({'measure': 'start.py', 'look': 'look.py'}[what], *rest)
    else: chest.command()


def stock(name, exact=(), breaks=None):
    """Machine the turned and pressed stock in one assembly.

    Break only the outside before drilling. Glass, wires, springs, gear
    teeth and seals take their profiles directly from the drawing.
    Overrides are millimetres at the exposed edge. Zero preserves a fit.
    """
    from loom import sweep
    from finishing import contacts, machine_blank, clean, reduce_blank
    r = Run(name)
    breaks = breaks or {}

    def machine(o):
        p = r.parts[o.name].piece
        dims = sorted(p.size)
        width = breaks.get(o.name, min(.16*dims[0]*1000, 2.4 if dims[2]>.3 else 1.6))
        if (D.soft(p) or p.mat=='glass' or D.kit.laid(p)
                or any(k in p.name.lower() for k in ('teeth','spring','wire','seal','gear segment'))):
            width = 0
        if len(p.add)>12 or 'cable' in p.name.lower():
            width = 0
        cable = 'cable' in p.name.lower() or p.name=='Inlet wires'
        if cable:
            stock = sweep(D,p)
            if len(stock)<len(p.add):
                home = r.parts[o.name].home
                first,*more = [build(spec,home) for spec in stock]
                r.swap(o,first)
                if more:
                    r.join(o,*more)
                r.holes(o)
        part = r.parts[o.name]
        target = D.budget(p)
        if not (width or cable or triangles(o.data)>target):
            return

        def safe():
            detail = ('still the block-out','outer edge is square','a bare ', 'triangles, at most')
            faults = r.tried(o.name, o.data, None, chest.GROW)
            problems = [line for line in faults if not any(t in line for t in detail)]
            if problems:
                print('Rejected', o.name, problems[0])
            return not problems

        if p.mat=='glass' and len(p.add)==1 and not p.cut:
            from finishing import optical_blank
            spec = D.solid(p.add[0])
            if spec[0]=='faces' and optical_blank(o.data, spec[1], lambda pt:r.local(o,pt)):
                if not safe():
                    r.swap(o,part.solid.copy())
                return
        if width:
            index = contacts(r, part)
            r.body(o)
            machine_blank(o.data, .001*width, index)
            blank = o.data.copy()
            blank.materials.clear()
            allowed = max(target//3, target-48*len(p.cut))
            if triangles(blank)>allowed:
                reduce_blank(o, allowed, index)
            r.holes(o)
            clean(o.data)
            if triangles(o.data)<=max(target,triangles(part.solid)) and safe():
                bpy.data.meshes.remove(blank)
                return
            # Retry without collapse when it damages a land.
            r.swap(o,blank)
            r.holes(o)
            clean(o.data)
        elif not cable:
            clean(o.data)
        if triangles(o.data)>max(target,triangles(part.solid)) or not safe():
            print('Restored', o.name)
            r.swap(o,part.solid.copy())

    for k in exact:
        r.as_drawn(k, r.parts[full(k)].piece.name+' bearing or working surface')
    for pn in r.parts:
        if max(r.parts[pn].piece.size)>.07:
            r.plain(pn, 'unmarked stock faces', '+X -X +Y -Y +Z -Z')
        r.shape(pn, machine)
    r.finish(small=True)
