"""A single radial paint line across the neck cover and its seat."""
from math import cos, radians, sin

import bmesh
from mathutils import Vector


def index_mark(run, obj, start):
    # Seen from the east end between the trestles, the moving mark sweeps
    # across the near side. Keep clear of the seal and both lug slots.
    angle = radians(38)
    radial = Vector((cos(angle), sin(angle), 0))
    across = Vector((-radial.y, radial.x, 0))
    bounds = [(across, -.004), (-across, -.004),
              (radial, start), (-radial, -start-.040)]
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    origin = obj.location.copy()

    # Split just the skin, following the cover's existing sloping recess.
    def touches(face):
        return (face.normal.z < -.1 and face.calc_center_median().z + origin.z < 14.858 and
                all(any(axis.dot(v.co + origin) >= limit - 1e-6 for v in face.verts)
                    for axis, limit in bounds))

    for axis, limit in bounds:
        faces = [f for f in mesh.faces if touches(f)]
        edges = {e for f in faces for e in f.edges}
        bmesh.ops.bisect_plane(mesh, geom=faces + list(edges), dist=1e-6,
                               plane_co=axis*limit-origin, plane_no=axis)
    mesh.to_mesh(obj.data)
    mesh.free()
    run.paint(obj, 'K.Ochre', lambda p, n: n.z < -.1 and p.z < 14.858 and
              all(axis.dot(p) >= limit for axis, limit in bounds))
