"""The parts of the chest that need no modeller: a family at a time from the design's solids, edges broken by size, checked and exported like a run.

  blender --background --factory-startup --python models/chest/src/made.py -- FAMILY [CH-130 ...]

FAMILY is a name from design/torso/chest/model-runs.md: "Round" so far; the plan for the rest is in design/torso/chest/model-briefs/scripted.md.
Writes models/chest/chest_FAMILY.blend and output/chest_FAMILY.glb and .png, one small picture a type.
"""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *


def broken(size, w=None):
    """How far to break an edge on a part this thick: 0.3 to 2 mm."""
    return w or min(.002, max(.0003, .035*size))


def soften(m, w):
    """Break every outward edge of a solid by w. Inner corners stay sharp; a turned part keeps its facets lined up."""
    bm = bmesh.new(); bm.from_mesh(m)
    edges = [e for e in bm.edges if e.is_manifold and e.calc_face_angle_signed(0) > .5]
    if edges: bmesh.ops.bevel(bm, geom=edges, offset=w, offset_type='OFFSET', segments=1, affect='EDGES', clamp_overlap=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=5e-6); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=5e-6)
    bm.to_mesh(m); bm.free(); m.update()


def turned(r, o):
    """A turned part: its solid with broken edges, then its bores and cross holes. Tries smaller edges before it gives up and stays as drawn."""
    p = r.parts[o.name]; thin = min(min(a.hi[i]-a.lo[i] for i in range(3)) for a in p.piece.add)
    for w in (broken(thin), broken(thin)/2, 0):
        r.body(o)
        if w: soften(o.data, w)
        r.holes(o)
        if not r.check(o.name, o.data): return w
    return None


SHAPE = {'Round': turned}
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--')+1:]; family = a[0]; ids = a[1:] or ['CH-'+k for k in D.FAMILY[family]]
    r = Run('chest_'+family.split()[0].lower(), ids); r.bare = False; sharp = []
    for pn in r.parts:
        w = SHAPE[family](r, r[pn])
        if not w: sharp.append(pn)
    print('edges left as drawn:', ', '.join(sharp) or 'none'); r.finish(small=True)
