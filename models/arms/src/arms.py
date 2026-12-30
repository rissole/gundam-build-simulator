"""The left arm's models: the chest's tool (models/chest/src/chest.py, whose first page says how it is used) on the arm's design (design.py beside this).

    import sys; sys.path.insert(0, 'models/arms/src')
    from arms import *
    r = Run('arms_bone_box'); o = r['AR-153']; ...; r.finish()
Places are in arm axes, metres: X = e, out; Y = f, forward; Z = -t, down the arm from the shoulder ball.

  blender --background --factory-startup --python models/arms/src/arms.py -- blocks RUN     the block-outs through every check but the one for bare flats; writes nothing
  blender --background --factory-startup --python models/arms/src/arms.py -- faults [RUN 730 736]     shows that the check refuses what it should, on two parts of the bone and elbow or on those named
Everything else goes through run.py.
"""
import os, sys, math
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../chest/src')]
import accept, design, json                # this folder's own, before the tool asks for a design and other folders come before this one
from chest import *
import chest, edges, shape
from arm_mill import Mill, fold_edges, dressed, trim_rims
from mathutils.bvhtree import BVHTree


def split_faces(mesh):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts)>3])
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()


class ArmPart(chest.Part):
    def lead(self):
        """The trunk and its five strands, each swept once through the drawn bends."""
        import lines
        import outlines
        def sweep(points, radius, sides):
            return outlines.bar([Vector(p)-Vector(self.home) for p in points],
                                radius, 0, sides, tip=False)
        mesh = sweep(lines.ROLL, .005, 12)
        for i in range(5):
            path = list(lines.breakout(i))
            # Bury the first ring in the end of the insulation. The five
            # start centres are 2 mm apart and inside the 5 mm trunk.
            path[0] = (*path[0][:2],path[0][2]-.0005)
            boolean(mesh, [sweep(path,.0009,8)], 'UNION')
        split_faces(mesh)
        return self.face(mesh)

    def hose(self):
        """One hollow line through the chord ends, with shared bend rings."""
        import wram
        from small import mesh
        path = [Vector(p)-Vector(self.home) for p in wram.coil_path()]
        assert len(path) == len(self.piece.add)+1
        n = 10
        verts, faces = [], []
        for i,p in enumerate(path):
            tangent = (path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
            radial = tangent.cross(Vector((0,0,1))).normalized()
            up = radial.cross(tangent)
            # Put each interior seam just onto the outgoing chord. At a
            # 15 degree bend a centred seam bridges a 1.04 mm gap between
            # the flat cut ends at the outside of the bend. The small bias
            # leaves both actual end seats and the full bore unchanged.
            if 0 < i < len(path)-1:
                p = p + .00024*tangent
            for radius in (.008,.004):
                for j in range(n):
                    a = j*math.tau/n
                    verts.append(p+radius*(math.cos(a)*radial+math.sin(a)*up))
        last = 2*(len(path)-1)
        for i,k in [(i,i+2) for i in range(last)]+[(0,1),(last,last+1)]:
            for j in range(n):
                h = (j+1)%n
                faces.append((n*i+j,n*i+h,n*k+h,n*k+j))
        result = mesh(verts,faces)
        assert is_closed(result) and shape.ways(result) == 1
        return self.face(result)

    def fill(self, holes):
        if self.pn == 'AR-526':
            result = self.hose()
            self.sound = is_closed(result) and not folded(result)
            return result
        if self.pn == 'AR-352':
            mesh = self.lead()
            self.sound = is_closed(mesh) and not folded(mesh)
            return mesh
        if self.pn != 'AR-735':
            return super().fill(holes)
        # The narrow track and two screw mouths cross a course joint.
        # Cut into triangles so the sloping sheet can't span the mouth.
        mesh = super().fill(False)
        split_faces(mesh)
        if holes:
            self.track(mesh)
            self.sound = is_closed(mesh) and not folded(mesh)
        return mesh

    def track(self, mesh):
        for spec in chest.bores(self.piece):
            tool = self.face(build(spec, self.home, True, .3))
            boolean(mesh, [tool], 'DIFFERENCE', ('EXACT','MANIFOLD'))
        split_faces(mesh)


chest.Part = ArmPart


class Run(chest.Run):
    made = frozenset()          # the numbers this round has shaped

    def shape(r, number, make): super().shape(number, make); r.made |= {full(number)}

    def __init__(r, *a, **k): r.left = {}; super().__init__(*a, **k)

    def leave(r, pn, line):
        """For a part the check refuses in every shape its brief allows: it goes out as the plain starting solid, so the parts that passed are kept. Called after its r.shape, or in place of it, with the check's own line. Printed with the result, and accept.py names it as not delivered."""
        pn = full(pn); assert len(str(line)) > 15, f'leave {pn}: give the line the check refused it with'
        r.swap(r[pn], r.parts[pn].solid.copy()); r.left[pn] = str(line); r.relieved.discard(pn); r.bad = [b for b in r.bad if not b.startswith(pn+': its function broke')]

    def eyes(r, o): return [] if o.name in r.left else super().eyes(o)

    def under(r, p):
        """The seats under screws, less a stray point that the design's own solid misses too: AR-158 has one, 0.7 mm off a chamfered edge. More than two in a part is no stray and stops the run."""
        P = super().under(p)
        if not len(P): return P
        t = BVHTree.FromPolygons([tuple(v) for v in points(p.solid)], [tuple(f.vertices) for f in p.solid.polygons]); far = np.array([t.find_nearest(Vector(q))[3] for q in P]) > .0004
        if far.sum() > 2: raise ValueError(f'{far.sum()} seat points lie off the design')
        return P[~far]

    def kept(r, p, P):
        keep, seat = super().kept(p, P)
        keep &= ~shape.grooved(p, P+p.at); return keep, seat

    def check(r, pn, m, budget=None, grow=chest.GROW):
        if pn in r.left:
            p = r.parts[pn]; p.where = getattr(p, 'where', None) or p.places(); a, b = points(m), points(p.solid)      # finish() places the copies by it
            return [] if a.shape == b.shape and np.abs(a-b).max() < 1e-6 else [f'{pn}: left plain, but it is not the starting solid: take the shaping after r.leave out']
        bad = super().check(pn, m, budget, min(grow, D.TIGHT.get(pn, grow))); p = r.parts[pn]
        if r.bare and pn not in r.drawn and pn not in r.coils and is_closed(m):
            let = [q[-1] for q in shape.long_square(p, m) if r.stands(shape.square_line(pn, *q))]          # the listed edges are left out of the share too
            share, long, left = edges.square(p, m, D.SQUARE.get(pn, ()), pn not in D.LOOSE, let); most = D.SQUARE_LEFT.get(pn, D.SQUARE_LEFT[None])
            if 1-share > most: bad.append(f'{pn}: {100*(1-share):.0f}% of its {long:.1f} m of outer edge is square, at most {100*most:.0f}: the longest, '+'; '.join(f'{1000*a:.0f} mm between {b} and {c}' for a, b, c in left[:4]))
        return [b for b in bad+shape.more(r, pn, m) if not r.stands(b)]

    def stands(r, line):
        """Whether a line of the check is listed in known.csv; the rows that were used are kept."""
        if not hasattr(r, 'rows'): r.rows, r.used = accept.known(), []
        q = accept.listed(line, r.rows)
        if q and q not in r.used: r.used.append(q); print(f'    known: {line}')
        return bool(q)

    def finish(r, *args, **more):
        """The record that accept.py asks for: written after a full round that passed, gone from the start of the next."""
        os.chdir(ROOT); path = accept.record(r.name); full_round = 'only' not in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
        if full_round and os.path.exists(path): os.remove(path)
        ok = super().finish(*args, **more)           # a round that failed ends here
        idle = [q for q in accept.known() if (q['part'] in r.parts or not D.of(q['part'])) and q not in getattr(r, 'used', ())] if full_round else []
        for q in idle: print(f"NO  {q['part']}: known.csv lists {q['kind']} at {q['place']}, {'which is not there any more' if q['part'] in r.parts else 'but the design has no such number'}: take the row out")
        if idle: raise SystemExit(1)
        for pn, line in r.left.items(): print(f'    {pn}: LEFT PLAIN, not delivered: {line}')
        if full_round: os.makedirs(os.path.dirname(path), exist_ok=True); json.dump({**accept.stands_on(r.name, accept.loaded()), 'left': r.left}, open(path, 'w'), indent=0)
        return ok


chest.Run = Run


def faults(run=None, *pns):
    """Each fault must be refused for its own reason, and the design itself must pass."""
    missed = 0
    def tell(pn, what, got, want): nonlocal missed; ok = any(want in g for g in got) if want else not got; missed += not ok; print('ok  ' if ok else 'NO  ', pn, what, '->', (got or ['no fault'])[0][:200])
    for run, pn in [(run, 'AR-'+k) for k in pns] or (('arms_bone_box', 'AR-157'), ('arms_elbow_forged', 'AR-255')):
        r = Run(run, [pn]); r.bare = False; o = r[pn]; p = r.parts[pn]; lo, hi = np.array(p.q.lo), np.array(p.q.hi); lo, hi = np.minimum(lo, hi), np.maximum(lo, hi)
        def tried(what, want, change=None):
            m = p.solid.copy()
            if change: change(m); m.update()
            tell(pn, what, r.check(pn, m), want)
        round_ = [c for c in p.piece.cut if D.solid(c)[0] == 'turn' and all(l+.004 < (u+v)/2 < h-.004 for u, v, l, h in zip(c.lo, c.hi, p.piece.add[0].lo, p.piece.add[0].hi))] or [c for c in p.piece.cut if D.solid(c)[0] == 'turn']; hole = min(round_, key=lambda c: max(c.hi[i]-c.lo[i] for i in range(3))); a, b = [np.array(p.q.put(tuple(v))) for v in (hole.lo, hole.hi)]; a, b = np.minimum(a, b)-.002, np.maximum(a, b)+.002
        a, b = np.maximum(a, lo), np.minimum(b, hi)
        tried('as designed', '')
        tried('moved 1 mm', 'kept', lambda m: m.vertices.foreach_set('co', (points(m)+(.001, 0, .001)).astype(np.float32).ravel()))
        tried('its smallest hole plugged', 'filled', lambda m: boolean(m, [r.solid('box', a[0], b[0], a[1], b[1], a[2], b[2], on=o)], 'UNION'))
        mid = (lo+hi)/2; tried('sawn in two', 'piece', lambda m: boolean(m, [r.solid('box', lo[0]-.1, hi[0]+.1, lo[1]-.1, hi[1]+.1, mid[2], mid[2]+.004, on=o)], 'DIFFERENCE'))
        z = (lo+hi)/2; n = max(m_.area for m_ in p.solid.polygons); f = next(f for f in p.solid.polygons if f.area == n); high = D.TIGHT.get(pn, .0005)+.004; half = (high+.0005)/2; c = np.array(f.center)+p.at+np.array(f.normal)*(high-half)      # 4 mm over what the part may stand out
        tried(f'a lump {1000*high:.1f} mm proud on its largest face', 'stands' if pn in D.TIGHT else '', lambda m: boolean(m, [r.solid('box', *(v for i in range(3) for v in (c[i]-half, c[i]+half)), on=o)], 'UNION'))
        r.bare = True; got = r.check(pn, p.solid.copy()); tell(pn, 'nobody shaped it', got, 'block-out'); tell(pn, 'its outer edges as drawn', [g for g in got if 'square' in g], 'of outer edge is square'); r.bare = False
    print('PASS faults' if not missed else f'FAIL {missed}')


def chests(script, *args):
    """The chest's start.py or look.py on the arm's design; run.py calls them."""
    import runpy; sys.argv[1:] = ['--', *args]; runpy.run_path(os.path.join(HERE, '../../chest/src', script), run_name='__main__')


def some(run, *pns):
    """What start.py measures, for these parts alone and without the sheet."""
    import runpy; it = runpy.run_path(os.path.join(HERE, '../../chest/src/start.py'), run_name='start'); r = Run(run, ['AR-'+k for k in pns])
    for pn, p in r.parts.items():
        try: it['measure'](r, pn, p)
        except Exception as e: print('FACT', pn, f'NO  not measured: {type(e).__name__}: {e}')


if __name__ == '__main__':
    what, *rest = sys.argv[sys.argv.index('--')+1:]
    if what == 'faults': faults(*rest)
    elif what == 'measure' and rest[1:]: some(*rest)
    elif what in ('measure', 'look'): chests({'measure': 'start.py', 'look': 'look.py'}[what], *rest)
    else: chest.command()
