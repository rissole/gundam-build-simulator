#!/usr/bin/env python3
"""hand-cart.jpg: the finished cart at the mast with the finished hand on the arm,
drawn from the solids hand_cart.py checks. Holes are not drawn.

    python3 -B design/game/rig-redesign/hand_cart_picture.py

Needs Pillow, and Blender on the PATH or named by BLENDER."""
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
SIZE = 797,1000                 # each view; two and a 6 px gap make 1600
AIM = 0.,4.05                   # x, f both views face
# Where each view stands (x, f, height): the player's front corner at eye height,
# then the back corner, higher.
VIEWS = (3.5,.35,1.63),(-2.3,8.3,3.2)
# sRGB, roughness, metal
PAINT = {
    "slate": ((78,89,100),.45,.35),
    "amber": ((235,170,26),.40,.15),
    "bright": ((214,220,226),.25,.85),
    "bare": ((150,157,164),.38,.70),
    "rubber": ((44,46,50),.85,0.),
    "forearm": ((172,176,180),.52,.10),
    "hand": ((222,222,218),.45,.05),
    "floor": ((158,162,167),.92,0.),
}
AMBER = "side arm","arm carriage","bridge","truck","arm","roller","castor","nut"
BRIGHT = "screw jack","shoe leg","shoe","pilot","foot","foot wheel"


def paint(key, shape):
    if key in AMBER or key=="foot wheel" and shape:     # its screw, then its wheel
        return "amber"
    if key in BRIGHT:
        return "bright"
    return "rubber" if key in ("grip","cord") else "bright" if key=="arm stem" else "slate"


def scene():
    """Every solid as faces, and the points each view has to hold."""
    import hand_cart as h
    import mast_cart as mast
    import palm
    import thumb
    hand = [q for p in palm.SUB.pieces for q in h.lower(p.placed)]
    hand += h.lower([q for p in thumb.SUB.pieces for q in p.placed])
    for row in h.ORDER:                     # fingers straight, as the thumb goes on
        hand += h.knuckle(row,(0,0,0))
        hand += [q for p in h.digit(row).pieces if p.page=="palm" for q in h.lower(p.placed)]
    cart = h.rolling(True)
    groups = [("forearm",h.arm_at_mast()),("hand",hand),(None,cart)]
    for x,f in h.MATS:
        w,d = h.MAT[0]/2,h.MAT[1]/2
        groups.append(("rubber",[mast.block("mat",x-w,x+w,f-d,f+d,0,h.MAT[2])]))
    objects,hold = [],[]
    for group,solids in groups:
        for q in solids:
            # A castor's second cylinder is the same wheel drawn back into its hub.
            for n,shape in enumerate(q.piece.add[:1] if q.key=="castor" else q.piece.add):
                colour = group or paint(q.key,n)
                faces = []
                # Faces that lie in one plane render black: swell each solid a hair differently.
                swell = 1e-4*(len(objects)%5)
                mid,size = [(a+b)/2 for a,b in zip(shape.lo,shape.hi)],[b-a for a,b in zip(shape.lo,shape.hi)]
                grown = lambda v: q.put([c+(u-c)*(1+2*swell/max(d,1e-3)) for u,c,d in zip(v,mid,size)])
                for face in shape.faces:
                    soft = face[0]=="soft"
                    pts = [grown(v) for v in (face[1] if soft else face)]
                    top = q.key.endswith(" plate") and group is None and all(
                        abs(p[2]-q.hi[2])<1e-3 for p in pts)
                    faces.append((soft,"bare" if top else colour,pts))
                    if group!="forearm" or min(p[1] for p in pts)>2.7:  # the forearm runs off to the mast
                        hold += pts
                objects.append(faces)
    return {"objects":objects,"hold":hold}


def linear(c):
    c = c/255
    return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4


def render(source, out):
    import bmesh
    import bpy
    data = json.loads(Path(source).read_text())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    looks = {}
    for name,(rgb,rough,metal) in PAINT.items():
        m = looks[name] = bpy.data.materials.new(name)
        m.use_nodes = True
        node = m.node_tree.nodes["Principled BSDF"]
        node.inputs["Base Color"].default_value = (*[linear(v) for v in rgb],1)
        node.inputs["Roughness"].default_value = rough
        node.inputs["Metallic"].default_value = metal
    floor = [(False,"floor",[(x,f,-.0005) for x,f in ((-60,-60),(60,-60),(60,70),(-60,70))])]
    for n,faces in enumerate(data["objects"]+[floor]):
        bm,verts,used = bmesh.new(),{},[]
        for soft,colour,pts in faces:
            ring = []
            for p in pts:
                key = tuple(round(v,6) for v in p)
                if key not in verts:
                    verts[key] = bm.verts.new(key)
                if verts[key] not in ring:
                    ring.append(verts[key])
            if len(ring)<3 or bm.faces.get(ring):
                continue
            face = bm.faces.new(ring)
            face.smooth = soft
            if colour not in used:
                used.append(colour)
            face.material_index = used.index(colour)
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        mesh = bpy.data.meshes.new(str(n))
        bm.to_mesh(mesh)
        bm.free()
        for colour in used:
            mesh.materials.append(looks[colour])
        solid = bpy.data.objects.new(str(n),mesh)
        sc.collection.objects.link(solid)
        if n<len(data["objects"]):
            edge = solid.modifiers.new("edge","BEVEL")
            edge.width,edge.segments,edge.limit_method,edge.angle_limit = .003,1,"ANGLE",math.radians(35)
    sc.world = bpy.data.worlds.new("sky")
    sc.world.use_nodes = True
    back = sc.world.node_tree.nodes["Background"]
    back.inputs["Color"].default_value = (*[linear(v) for v in (182,186,192)],1)
    back.inputs["Strength"].default_value = .95
    suns = []
    for name,power,size in (("key",2.6,14),("fill",.8,40)):
        lamp = bpy.data.lights.new(name,"SUN")
        lamp.energy,lamp.angle = power,math.radians(size)
        suns.append(bpy.data.objects.new(name,lamp))
        sc.collection.objects.link(suns[-1])
    camera = bpy.data.objects.new("eye",bpy.data.cameras.new("eye"))
    sc.collection.objects.link(camera)
    sc.camera = camera
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 96
    sc.cycles.use_denoising = True
    try:
        gpu = bpy.context.preferences.addons["cycles"].preferences
        gpu.compute_device_type = "METAL"
        gpu.get_devices()
        for d in gpu.devices:
            d.use = True
        sc.cycles.device = "GPU"
    except Exception as error:
        print("Cycles on the CPU:",error)
    sc.render.resolution_x,sc.render.resolution_y = SIZE
    sc.view_settings.view_transform = "Standard"
    for n,stand in enumerate(VIEWS):
        turn = math.atan2(stand[0]-AIM[0],AIM[1]-stand[1])
        right = math.cos(turn),math.sin(turn),0
        ahead = -math.sin(turn),math.cos(turn),0
        # A level camera with its frame slid to fit, so the posts stay upright.
        seen = []
        for p in data["hold"]:
            d = [a-b for a,b in zip(p,stand)]
            deep = sum(a*b for a,b in zip(d,ahead))
            seen.append((sum(a*b for a,b in zip(d,right))/deep,d[2]/deep))
        (u0,u1),(v0,v1) = [(min(s[i] for s in seen),max(s[i] for s in seen)) for i in (0,1)]
        tall = 1.07*max(v1-v0,(u1-u0)*SIZE[1]/SIZE[0])
        cam = camera.data
        cam.sensor_fit,cam.sensor_height = "VERTICAL",32
        cam.lens = 32/tall
        cam.shift_x,cam.shift_y = (u0+u1)/2/tall,(v0+v1)/2/tall
        camera.location = stand
        camera.rotation_euler = math.radians(90),0,turn
        suns[0].rotation_euler = math.radians(48),0,turn-math.radians(35)
        suns[1].rotation_euler = math.radians(62),0,turn+math.radians(60)
        sc.render.filepath = str(Path(out)/("view%d.png"%n))
        bpy.ops.render.render(write_still=True)


def main():
    from PIL import Image
    with tempfile.TemporaryDirectory() as out:
        source = Path(out)/"scene.json"
        source.write_text(json.dumps(scene()))
        run = subprocess.run([os.environ.get("BLENDER","blender"),"-b","--factory-startup",
                              "--python-exit-code","1","-P",str(Path(__file__).resolve()),
                              "--",str(source),out],capture_output=True,text=True,
                             env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1"})
        if run.returncode:
            sys.exit(run.stdout[-3000:]+run.stderr[-3000:])
        sheet = Image.new("RGB",(SIZE[0]*2+6,SIZE[1]),(240,241,243))
        for n in range(2):
            sheet.paste(Image.open(Path(out)/("view%d.png"%n)).convert("RGB"),(n*(SIZE[0]+6),0))
        picture = HERE/"hand-cart.jpg"
        for quality in (90,86,82,76):
            sheet.save(picture,quality=quality,optimize=True)
            if picture.stat().st_size<400_000:
                break
    assert picture.stat().st_size<400_000, picture.stat().st_size
    print(picture.name,sheet.size,picture.stat().st_size//1000,"kB")


if __name__=="__main__":
    if "--" in sys.argv:
        render(*sys.argv[sys.argv.index("--")+1:])
    else:
        sys.path.insert(0,str(HERE))
        main()
