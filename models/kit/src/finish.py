"""Refresh kit UVs and corner masks after applying modifiers on a working copy."""
import bmesh, math
def finish(mesh, cavity=0.0):
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bm.normal_update()
    uv=bm.loops.layers.uv.get('Detail') or bm.loops.layers.uv.new('Detail')
    mask=bm.loops.layers.float_color.get('COLOR_0') or bm.loops.layers.float_color.new('COLOR_0')
    for e in bm.edges:
        if not e.is_manifold: continue
        e.smooth=e.calc_face_angle()<.53
    for f in bm.faces:
        n=f.normal
        axis=max(range(3),key=lambda i:round(abs(n[i]),2))    # rounded: at 45 degrees both triangles of a flat pick the same
        a,c=(axis+1)%3,(axis+2)%3
        # Limit wear to small transition facets and lips. Never bleed across plate interiors.
        width=2*f.calc_area()/max(.000001,f.calc_perimeter())
        bevel=width<.012 and any(.08<e.calc_face_angle_signed(0)<1.53 for e in f.edges)
        for l in f.loops:
            v=l.vert
            angles=[e.calc_face_angle_signed(0) for e in v.link_edges]
            concave=max(0,-min(angles))
            exposed=max(0,max(angles))
            r=min(1,exposed*2.3+.25) if bevel else .08
            ao=min(1,cavity+concave*.42)
            grime=min(1,.12+.45*ao+.21*r+.09*math.sin(v.co.x*34+v.co.y*57))
            l[mask]=(r,ao,grime,1)
            l[uv].uv=(v.co[a]*2+.19*axis,v.co[c]*2+.39*axis)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    mesh.color_attributes.active_color=mesh.color_attributes['COLOR_0']
    mesh.uv_layers.active=mesh.uv_layers['Detail']
