"""Keep an accepted finish through a small mesh repair. Mesh-local metres.

keep(mesh) before the edit; restore(mesh, kept, holes) after a boolean: every old corner gets
its normal and COLOR_0 back, new corners on an old plane take the nearest old corner's, and
hole walls shade round. follow(mesh, before, faces) after moving vertices: turns the
normals with their faces and maps the 'Detail' UVs again."""
import numpy as np
from mathutils import Vector
def _pos(p):return tuple(int(round(x*1e5)) for x in p)
def _nor(n):return tuple(int(round(x*200)) for x in n)
def keep(m):
    n=[c.vector.copy() for c in m.corner_normals];k=m.color_attributes['COLOR_0'].data
    out={};planes={}
    for f in m.polygons:
        plane=planes.setdefault((_nor(f.normal),int(round(f.center.dot(f.normal)*2e4))),[])
        for l in f.loop_indices:
            p=m.vertices[m.loops[l].vertex_index].co.copy()
            v=(n[l],tuple(k[l].color));out.setdefault((_pos(p),_nor(f.normal)),v);plane.append((p,*v))
    return out,planes
def restore(m,kept,holes=()):
    """holes: (point on the axis, unit axis, radius)."""
    old,planes=kept;k=m.color_attributes['COLOR_0'].data
    n=[c.vector.copy() for c in m.corner_normals];count=dict(old=0,plane=0,wall=0,floor=0,other=0)
    for f in m.polygons:
        hole=next((h for h in holes if all(((m.vertices[v].co-h[0])-h[1]*(m.vertices[v].co-h[0]).dot(h[1])).length<h[2]+2e-5 for v in f.vertices)),None)
        for l in f.loop_indices:
            p=m.vertices[m.loops[l].vertex_index].co
            if hole:
                wall=abs(f.normal.dot(hole[1]))<.5;d=p-hole[0];d-=hole[1]*d.dot(hole[1])
                n[l]=-d.normalized() if wall else f.normal.copy();count['wall' if wall else 'floor']+=1;continue
            v=old.get((_pos(p),_nor(f.normal)))
            if v:count['old']+=1
            else:
                key=(_nor(f.normal),int(round(f.center.dot(f.normal)*2e4)))
                near=planes.get(key) or planes.get((key[0],key[1]-1)) or planes.get((key[0],key[1]+1))
                if not near:count['other']+=1;continue
                v=min(near,key=lambda q:(q[0]-p).length)[1:];count['plane']+=1
            n[l]=v[0];k[l].color=v[1]
    m.normals_split_custom_set(n);m.update();print('shading',m.name,count);return count
def follow(m,before,faces):
    """before: ([corner normals], [face normals]) copied from the mesh before its vertices moved."""
    n,was=before;uv=m.uv_layers['Detail'].data
    for i in faces:
        f=m.polygons[i];q=was[i].rotation_difference(f.normal);a=max(range(3),key=lambda j:abs(f.normal[j]));b,c=(a+1)%3,(a+2)%3
        for l in f.loop_indices:
            p=m.vertices[m.loops[l].vertex_index].co;n[l]=q@n[l]
            uv[l].uv=(p[b]*2+.19*a,p[c]*2+.39*a)
    m.normals_split_custom_set(n);m.update()
