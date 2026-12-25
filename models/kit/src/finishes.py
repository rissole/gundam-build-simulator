"""The chest's new finishes on simple parts, beside three old ones, in the board's light and one more
strip, for the glass to mirror.

  cd models/kit && ONLY=none blender --background kit.blend -P src/render.py -P src/finishes.py
  python3 src/finishes.py

The first line draws work/finish-*.png, the second sets the sheet, output/finishes-chest.jpg.
"""
import os
from math import cos, pi, sin

ALL = [('Steel', 'STEEL', ''), ('Ivory', 'OFF-WHITE', ''), ('Frame', 'GUNMETAL', ''), ('Glass', 'CLEAR GLASS', 'NEW'),
       ('BlueGlass', 'BLUE GLASS', 'NEW'), ('Leather', 'LEATHER', 'NEW'), ('MotorGreen', 'MOTOR GREEN', 'NEW')]
PARTS = [('lamp', 'LENS OVER A LAMP'), ('screen', 'SCREEN PANEL, ONE TILE BESIDE IT'), ('pad', 'SEAT PAD'), ('motor', 'SMALL MOTOR')]


def draw():
    import sys
    import bmesh
    import bpy
    from mathutils import Matrix, Vector
    sys.dont_write_bytecode = True
    sys.path.insert(0, os.path.abspath('src'))
    from skin import EXTRA, material, skin
    data, scene = bpy.data, bpy.context.scene
    made = []

    def part(bm, name, at=(0, 0, 0), turn=None):
        """Finish a built part the way models are finished, and stand it in the scene."""
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        m = data.meshes.new(name)
        bm.to_mesh(m)
        bm.free()
        name = 'K.'+name
        m.materials.append(material(name) if name in EXTRA else data.materials[name])
        o = data.objects.new(name, m)
        scene.collection.objects.link(o)
        skin(o)
        o.matrix_world = Matrix.Translation(at) @ (turn or Matrix())
        made.append(o)
        return o

    def turned(rings, n=64):
        """Round part from (radius, height) pairs, closed at both ends."""
        bm = bmesh.new()
        rows = [[bm.verts.new((r*cos(2*pi*i/n), r*sin(2*pi*i/n), z)) for i in range(n)] for r, z in rings]
        for a, b in zip(rows, rows[1:]):
            for i in range(n):
                bm.faces.new((a[i], a[(i+1) % n], b[(i+1) % n], b[i]))
        bm.faces.new(rows[0][::-1])
        bm.faces.new(rows[-1])
        return bm

    def block(x, y, z, edge=.004):
        """Box of these sizes round the origin, its edges broken."""
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((x, y, z, 1)))
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=edge, segments=1, affect='EDGES')
        return bm

    def cushion(x, y, z, rows=3):
        """Padding with piped edges, sewn in flutes."""
        bm, n = bmesh.new(), 72
        top = {}
        for i in range(n+1):
            for j in range(n+1):
                u, v = sin(pi*(i/n-.5)), sin(pi*(j/n-.5))      # denser towards the edges
                puff = (1-abs(u)**10)*(1-abs(v)**10)
                seam = min(abs((v+1)/2*rows-k) for k in range(1, rows))
                deep = .007*max(0, 1-seam/.10)**2 if abs(u) < .97 else 0
                top[i, j] = bm.verts.new((u*x/2, v*y/2, z/2+.018*puff**.5-deep))
        for i in range(n):
            for j in range(n):
                bm.faces.new((top[i, j], top[i+1, j], top[i+1, j+1], top[i, j+1]))
        rim = [top[i, 0] for i in range(n)]+[top[n, j] for j in range(n)]+[top[i, n] for i in range(n, 0, -1)]+[top[0, j] for j in range(n, 0, -1)]
        low = [bm.verts.new((v.co.x, v.co.y, -z/2)) for v in rim]
        for k in range(len(rim)):
            q = (k+1) % len(rim)
            bm.faces.new((low[k], low[q], rim[q], rim[k]))
        bm.faces.new(low[::-1])
        return bm

    def piping(x, y, z, r=.005):
        """Cord round the cushion's edge."""
        bm = bmesh.new()
        for a, b, size in (((-1, -1), (1, -1), x), ((1, -1), (1, 1), y), ((1, 1), (-1, 1), x), ((-1, 1), (-1, -1), y)):
            p, q = (Vector((c[0]*x/2, c[1]*y/2, z)) for c in (a, b))
            bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=r, radius2=r, depth=size+r,
                                  matrix=Matrix.Translation((p+q)/2) @ (q-p).to_track_quat('Z', 'Y').to_matrix().to_4x4())
        return bm

    def coupon(name):
        """The same plate and knob in every finish; the clear one lies on two bars."""
        if name == 'Glass':
            for x, under in ((-.075, 'Ochre'), (.075, 'Frame')):
                part(block(.06, .34, .020), under, (x, 0, -.032))
        part(block(.26, .26, .036, .006), name)
        part(turned([(.060, 0), (.060, .044), (.054, .050), (.034, .050), (.030, .046)]), name, (0, 0, .018))

    def lamp():
        part(turned([(.15, -.06), (.15, .004), (.144, .010), (.118, .010), (.118, -.004)]), 'Frame')
        part(turned([(.112, -.004), (.112, .001), (.110, .003)]), 'Ivory')
        rim = [(.142, .010), (.142, .022), (.136, .028), (.126, .028), (.126, .010)]
        bm = bmesh.new()
        rows = [[bm.verts.new((r*cos(2*pi*i/64), r*sin(2*pi*i/64), z)) for i in range(64)] for r, z in rim]
        for a, b in zip(rows, rows[1:]+rows[:1]):
            for i in range(64):
                bm.faces.new((a[i], a[(i+1) % 64], b[(i+1) % 64], b[i]))
        part(bm, 'Steel')
        dome = [(.125*cos(a), .016+.050*sin(a)) for a in (pi/2*k/9 for k in range(9))]
        part(turned([(.125, .012)]+dome), 'Glass')

    def screen():
        w, h, b, d = .62, .42, .055, .055
        for s in (1, -1):
            part(block(w+2*b, b, d), 'Frame', (0, s*(h+b)/2, 0))
            part(block(b, h, d), 'Frame', (s*(w+b)/2, 0, 0))
        part(block(w, h, .012, .001), 'BlueGlass', (0, 0, .010))
        for x in (-.2, .2):
            for s in (1, -1):
                part(block(.045, .022, .010, .002), 'Ochre', (x, s*(h/2-.002), .024))
        part(block(.15, .15, .024, .003), 'BlueGlass', (.28, -.40, 0), Matrix.Rotation(.3, 4, 'Z'))

    def pad():
        part(cushion(.39, .38, .044), 'Leather')
        part(piping(.39, .38, .020), 'Leather')
        part(block(.36, .35, .014), 'Frame', (0, 0, -.034))

    def motor():
        lay = Matrix.Rotation(-pi/2, 4, 'X')
        ribs = [(.118, -.17), (.124, -.164)]
        for k in range(7):
            z = -.13+k*.035
            ribs += [(.124, z), (.116, z+.004), (.116, z+.012), (.124, z+.016)]
        part(turned(ribs+[(.124, .150), (.118, .156)]), 'MotorGreen', turn=lay)
        part(turned([(.130, .156), (.134, .160), (.134, .176), (.130, .180), (.050, .180), (.046, .192), (.022, .192), (.022, .262), (.018, .266)]), 'Steel', turn=lay)
        part(block(.11, .13, .06, .006), 'MotorGreen', (0, .02, .140))
        part(block(.075, .085, .008, .002), 'Frame', (0, .02, .173))

    spp = int(os.getenv('SPP', '64'))
    scene.cycles.samples = spp
    scene.render.threads_mode, scene.render.threads = 'FIXED', int(os.getenv('THREADS', '4'))
    camera = scene.camera
    fill = data.objects.new('Front fill', data.lights.new('Front fill', 'AREA'))     # the board's own, for round and dark metal
    fill.data.shape, fill.data.size, fill.data.size_y, fill.data.energy = 'RECTANGLE', 3, 1.5, 155
    fill.location = (.5, -3, 1.45)
    fill.rotation_euler = fill.location.to_track_quat('Z', 'Y').to_euler()
    scene.collection.objects.link(fill)
    strip = data.objects.new('Strip to mirror', data.lights.new('Strip to mirror', 'AREA'))
    strip.data.shape, strip.data.size, strip.data.size_y, strip.data.energy = 'RECTANGLE', .3, 4, 17
    strip.location = (1.25, 2.6, 2.9)
    strip.rotation_euler = strip.location.to_track_quat('Z', 'Y').to_euler()
    scene.collection.objects.link(strip)

    def shot(key, width, axis, size, build, center=(0, 0, 0)):
        if os.getenv('SHOT') and key not in os.environ['SHOT'].split():
            return
        build()
        scene.render.resolution_x, scene.render.resolution_y = size
        camera.data.ortho_scale = width
        away = Vector(axis).normalized()
        turn = away.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        camera.matrix_world = Matrix.Translation(Vector(center)+away*4) @ turn
        scene.render.filepath = os.path.abspath(f'work/finish-{key}.png')
        bpy.ops.render.render(write_still=True)
        for o in made:
            data.objects.remove(o, do_unlink=True)
        made.clear()

    for name, _, _ in ALL:
        shot(name, .40, (-.5, -.9, 1), (420, 420), lambda: coupon(name))
    shot('lamp', .40, (-.4, -1, .9), (760, 620), lamp)
    shot('screen', 1.14, (-.45, -.8, 1), (760, 620), screen, (.05, -.07, 0))
    shot('pad', .56, (-.5, -1, .8), (760, 620), pad)
    shot('motor', .54, (-1, -.75, .75), (760, 620), motor, (0, .02, .02))


def sheet():
    from PIL import Image, ImageDraw, ImageFont
    ink, rust = '#23272c', '#b05525'
    page = Image.new('RGB', (2240, 1110), '#f8f7f4')
    pen = ImageDraw.Draw(page)

    def text(x, y, s, size, color=ink):
        pen.text((x, y), s, font=ImageFont.truetype('/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf', size), fill=color)
    pen.rectangle((60, 53, 79, 110), fill='#d4861d')
    text(98, 42, 'CHEST FINISHES', 59)
    pen.line((60, 146, 2180, 146), fill=ink, width=3)

    def tile(key, x, y, w, h, label, note=''):
        page.paste('#eeedea', (x, y, x+w, y+h))
        raw = Image.open(f'work/finish-{key}.png').convert('RGBA')
        raw.thumbnail((w, h), Image.Resampling.LANCZOS)
        page.paste(raw, (x+(w-raw.width)//2, y+(h-raw.height)//2), raw)
        text(x, y+h+10, label, 27)
        if note:
            text(x+w-52, y+h+13, note, 22, rust)
    for i, (key, label, note) in enumerate(ALL):
        tile(key, 60+i*304+(12 if i > 2 else 0), 180, 284, 300, label, note)
    for i, (key, label) in enumerate(PARTS):
        tile(key, 60+i*533, 590, 517, 422, label)
    page.save('output/finishes-chest.jpg', quality=93, subsampling=0)


if __name__ == '__main__':
    try:
        import bpy  # noqa: F401
    except ImportError:
        sheet()
    else:
        draw()
