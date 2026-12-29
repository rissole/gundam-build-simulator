"""blender -b --factory-startup --python-exit-code 1 -P models/workshop/mallet.py [-- sheet]

Godot axes. Dimensions below in mm, placements in metres.
"""
import sys
from math import cos, sin, tau
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from workshop import Part, V, kit, move, obj, rot
from mathutils import Matrix

OUT = HERE / "output"
Y, Z = (0, 1, 0), (0, 0, 1)
MOUNT = move(-.355, .300, .560)
# Across the rail, grip down. The ferrule ends 49 below the head centre.
HUNG = move(-.055, .044, .052) @ Matrix(((0, 1, 0), (0, 0, -1), (-1, 0, 0))).to_4x4()


def mm(*xyz):
    return V(*(a * .001 for a in xyz))


def face(p, end, sign):
    # A compressed lip, locally flattened where the plastic has taken blows.
    rings = []
    for depth, radius, loss in [(0, 24.6, 1), (.9, 26.3, .8), (3, 27.5, .36),
                                (14, 27.5, 0), (15.5, 26, 0)]:
        ring = []
        for i in range(32):
            angle = tau * i / 32
            wear = {3: .6, 4: 1.6, 5: .5, 14: .8, 22: 1.2, 23: .7}.get((i+sign*4) % 32, 0)
            r = radius - wear * loss
            ring.append(mm(r*cos(angle), end + sign*depth, r*sin(angle)))
        rings.append(ring)
    start = len(p.bm.faces)
    p.loft(rings, 'graphite', smooth=True)
    # Rubbed patches on the existing chamfer, with no overlay.
    for i, f in enumerate(list(p.bm.faces)[start:start+64]):
        if (i+sign*4) % 32 in (4, 5, 14, 22, 23, 24) and (i < 32 or i % 32 == 9):
            f.material_index = p.slots.index('slate')


def mallet():
    p = Part()

    def turn(paint, profile, shaft=False):
        p.lathe(paint, mm(0, 55, 0) if shaft else mm(0, 0, 0), Z if shaft else Y,
                [(t*.001, r*.001) for t, r in profile], 20 if shaft else 32)

    p.slots.append('slate')
    for end, sign in [(0, 1), (110, -1)]:
        face(p, end, sign)
        turn('steel', [(end+sign*t, r) for t, r in
                       [(15, 25), (15.8, 26), (18.6, 26), (19.5, 25)]])
    turn('yellow', [(18.9, 25.2), (21, 27.5), (89, 27.5), (91.1, 25.2)])
    turn('deep_slate', [(19, 17), (30, 17), (39, 14), (48, 14), (49, 13)], True)
    turn('steel', [(45, 9), (155, 9)], True)
    # Oval palm swell with a rolled stop at either end.
    profile = [(148, 13), (150, 16), (154, 16), (162, 13.5), (181, 13.8),
               (211, 15), (240, 14), (255, 14), (265, 17), (269, 17), (272.5, 14)]
    angles = [tau*i/24 for i in range(24)]
    p.loft([[mm(r*cos(a), 55+1.12*r*sin(a), z) for a in angles]
            for z, r in profile], 'rubber', smooth=True)
    return p


def clip():
    p = Part()
    p.box('deep_slate', mm(0, -20, 3), mm(88, 38, 6), .0015)
    for side in (-1, 1):
        foot = mm(32*side, -21.5, 6)
        p.lathe('graphite', foot, Z, [(-.001, .009), (.002, .009)], 16)
        p.bolt(foot + mm(0, 0, 2), Z, .0065, .005)
    # Spring strip wraps the stem. The flared ends guide it into the 16 mm mouth.
    half = [(12, 5), (12, 10), (9, 15), (9, 44), (12, 51),
            (12, 53), (10, 59), (15, 66), (13.5, 67), (8, 60), (8, 58),
            (10, 52), (8, 46), (7, 45), (7, 15), (5, 12)]
    outline = half + [(-x, z) for x, z in reversed(half)]
    p.prism('slate', [(x*.001, z*.001) for x, z in outline], 'y', -.031, -.005, .00035)
    return p


def sheet():
    import chamber_sheet as views
    import numpy as np
    import bpy

    w, h = 532, 640
    tiles = []
    for index in range(4):
        views.hall()
        height = (h, 432, 208, h)[index]
        draw = views.kit
        if index == 0:
            pose = move(0, .355, 0) @ rot(Y, 6) @ HUNG
            eye, aim, angle = (-.255, .34, .455), (.012, .280, .045), 42
        elif index in (1, 2):
            views.bring(OUT/"chamber_bed.glb", lambda name: [Matrix.Identity(4)] if name == 'Bed' else [])
            pose = MOUNT @ HUNG
            eye, aim, angle = (.15, 1.62, 1.59), (-.355, .240, .615), 11
            if index == 2:
                eye, aim, angle = (-.305, .394, .820), (-.355, .280, .589), 16
        else:
            # Guide vane envelope on the bench.
            draw["block"]((-.6, .76, -.4), (.6, .85, .25), "58666b")
            draw["block"]((-.023, .85, -.020), (.023, .90, .020), "9ba3a9")
            pose = move(0, .90, 0) @ rot(Y, 68)
            eye, aim, angle = (.47, 1.62, .92), (.114, .946, .05), 19
        views.bring(OUT/"mallet.glb", lambda name: [MOUNT] if name == 'Clip' and index in (1, 2)
                    else [pose] if name == 'Mallet' and index != 2 else [])
        draw["camera"](eye, aim, angle, (w, height))
        path = OUT/"mallet-tile.png"
        draw["render"](path)
        tile = bpy.data.images.load(str(path))
        pixels = np.empty(w*height*4, np.float32)
        tile.pixels.foreach_get(pixels)
        tiles.append(pixels.reshape(height, w, 4))
        bpy.data.images.remove(tile)
        path.unlink()
    board = bpy.data.images.new("Mallet sheet", 3*w, h)
    board.pixels.foreach_set(np.hstack((tiles[0], np.vstack((tiles[2], tiles[1])), tiles[3])).ravel())
    board.file_format = "JPEG"
    board.filepath_raw = str(OUT/"mallet.jpg")
    board.save()


kit.OUT = OUT
kit.reset()
obj("Mallet", mallet())
obj("Clip", clip())
kit.bpy.context.view_layer.update()
kit.export("mallet")
if "--" in sys.argv and "sheet" in sys.argv:
    sheet()
