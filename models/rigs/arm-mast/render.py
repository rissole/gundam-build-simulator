"""Draw the arm mast's models: work/GROUP/sheet.jpg and the single views beside it.

    blender -b --factory-startup --python models/rigs/arm-mast/render.py -- tower|head|stands|glove|machine|controls [--dir DIR]

tower: the tower, its weight and the chain at B 4.5. head: carriage and head. stands: hoist, button post, step and
turning bar on the tower. glove: both hands, each at its own stand, from the player's eye. machine: everything built, with the arm's plain blocks and a 1.7 m figure, in five states,
then the cart lifting the forearm, the elbow holds shut on it, and the place of the tools' rack.
"""
import math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path.insert(0, str(HERE))
import bpy
import numpy as np
from mathutils import Matrix, Vector
import check

STANDS = ["mast_hoist", "mast_buttons", "mast_step", "capstan_bar"]


def paint(name, rgb):
    """A matt material of an sRGB colour."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = tuple((v/255)**2.2 for v in rgb)+(1,); bsdf.inputs["Roughness"].default_value = .75
    return m


def mesh(name, faces, mat):
    pts, polys = [], []
    for f in faces:
        polys.append(range(len(pts), len(pts)+len(f))); pts += [tuple(p) for p in f]
    me = bpy.data.meshes.new(name); me.from_pydata(pts, [], [list(p) for p in polys]); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def box(name, b, rgb):
    x0, x1, f0, f1, h0, h1 = b
    v = [(x, f, h) for h in (h0, h1) for f in (f0, f1) for x in (x0, x1)]
    return mesh(name, [[v[i] for i in q] for q in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5))], paint(name, rgb))


def scene():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 24; sc.view_settings.view_transform = "Standard"
    w = sc.world = bpy.data.worlds.new("W"); w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.55, .57, .6, 1); bg.inputs[1].default_value = .8
    for energy, angles in ((3.0, (52, 0, 32)), (.9, (68, 0, -140))):
        o = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); o.data.energy = energy; o.data.angle = math.radians(12)
        o.rotation_euler = [math.radians(a) for a in angles]; sc.collection.objects.link(o)
    mesh("ground", [[(-14, -14, -.003), (14, -14, -.003), (14, 14, -.003), (-14, 14, -.003)]], paint("ground", (150, 152, 156)))
    return sc


def load(path):
    """Import a GLB and free its nodes from each other: {node name: object}."""
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(path))
    new = [o for o in bpy.data.objects if o not in before]
    for o in new: o.parent = None
    return {o.name.split(".")[0]: o for o in new}


def build(rig, only, st):
    """The named models, and the kit parts they carry, posed in state st."""
    T = rig.pose(**st)
    for model in rig.models:
        if model not in only: continue
        for n, o in load(check.OUT/f"{model}.glb").items():
            if n in T: o.matrix_world = Matrix(T[n].tolist())
    back = np.linalg.inv(check.C)
    for k, _ in rig.kits:
        if k["on"] not in only: continue
        for n, o in load(check.KIT/f"{k['model']}.glb").items():
            key = f"{k['model']}:{n}"
            if key in T: o.matrix_world = Matrix((T[key] @ back).tolist())


def rest(path):
    """Import a GLB: {node name: (object, its matrix at rest)}, freed from each other."""
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(path)); bpy.context.view_layer.update()
    new = [o for o in bpy.data.objects if o not in before]; W = {o: np.array(o.matrix_world) for o in new}
    for o in new: o.parent = None; o.matrix_world = Matrix(W[o].tolist())
    return {o.name.split(".")[0]: (o, W[o]) for o in new}


def put(path, move, over=None):
    """A GLB moved as a whole by `move`; `over` holds the matrices of its moving nodes over their places at rest."""
    out = {}
    for n, (o, W) in rest(path).items(): out[n] = move @ (over or {}).get(n, np.eye(4)) @ W; o.matrix_world = Matrix(out[n].tolist())
    return out


def holds(**st):
    """Both elbow holds as pose() in check_hold.py has them, with the kit parts they carry."""
    import check_hold as H
    a, b = H.pose(), H.pose(**st)
    for side in "rl":
        flip = np.diag([1 if side == "r" else -1, 1, 1, 1.]); at = put(check.OUT/f"elbow_hold_{side}.glb", np.eye(4), {n: flip @ b[n] @ np.linalg.inv(a[n]) @ flip for n in a})
        for mount, part in (("Mount_Wheel", "hand_wheel"), ("Mount_Lamp", "wall_lamp")):
            if mount not in at: continue
            before = set(bpy.data.objects)
            put(check.KIT/f"{part}.glb", at[mount])
            if st.get("pin") or not st.get("shut"):
                for o in set(bpy.data.objects)-before:
                    if o.name.split(".")[0] in ("Lamp","Lens"):
                        o.data.materials[0] = paint("unloaded",(48,58,63))


def rack(fitted=False, seated=False):
    """The tools' rack with the draw screw, both ram collars and the keyed tie bar; the turning bar comes with the rig."""
    at = put(check.OUT/"mast_hooks.glb", np.eye(4)); up = np.array([[0, 0, -1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.]])     # +x up
    for side in "RL": put(check.OUT/"ram_collar.glb", at[f"Rest_Collar_{side}"])
    screw = put(check.OUT/"draw_screw.glb", check.move(.95, -1.72, .33) @ up)["Mount_Wheel"]
    for n, (o, W) in rest(check.KIT/"hand_wheel.glb").items():
        if n == "Wheel": o.matrix_world = Matrix((screw @ W).tolist())
        else: bpy.data.objects.remove(o)
    if not fitted: put(check.OUT/"tie_bar.glb",check.move(.97,-1.43,.30) @ up)
    from check_tie import storage
    for model,pose in storage().values():
        if fitted and model != "tie_rack" and (model != "end_seat" or seated): continue
        put(check.OUT/(model+".glb"),pose)


def cart(home, load, **st):
    """The arm cart at `home` with its inserts, posed as poses() in check_cart.py has it; its catcher, lock pin and lamp; the dock."""
    import check_cart as K
    move = check.move(0, home, K.DOCK); P = {n: dict(at=w["at"]) for m in ("arm_cart", *load) for n, w in K.SPEC[m]["nodes"].items()}; T = K.poses(P, **st)
    at = {}
    for m in ("arm_cart", *load): at.update(put(check.OUT/f"{m}.glb", move, T))
    for mount, path in (("Mount_Bar_Pin", check.KIT/"lock_pin.glb"), ("Mount_Lamp", check.KIT/"wall_lamp.glb"), ("Mount_Catcher", check.OUT/"axle_catcher.glb")):
        if mount != "Mount_Catcher" or "cart_trestles" not in load: put(path, at[mount])


def forearm():
    """The design's plain blocks of the upper arm and the bare forearm, meshed at B 4.50."""
    check.arm_module(); import mast_dock as D
    for ps, rgb in ((D.upper(1), (150, 156, 163)), (D.load(1), (205, 197, 186))): mesh("arm", [[tuple(q) for q in f[0]] for p in ps for f in p.faces()], paint(f"arm{rgb}", rgb))


def gloves(right=(0, 0), left=(0, 0), worn=False, on_bar=False):
    """Both stands with their gloves, fingers and thumb closed by (m, s) each; `worn` lifts them out of the cradle."""
    import check_glove as G
    T, back = G.tree(), np.linalg.inv(check.C)                                                     # the glove's own axes, y up
    for side, (m, s) in ((-1, right), (1, left)):
        stand = check.move(side*1.7075, 4.25, 0) @ check.turn("h", 180); put(check.OUT/"mast_glove_stand.glb", stand)
        a, b = G.poses(T, 0, 0), G.poses(T, m, s, bar=on_bar and side < 0); flip = np.diag([1 if side < 0 else -1, 1, 1, 1.])  # the left hand is the right one mirrored
        if on_bar and side < 0:
            thumb = b["Thumb_A"]
            delta = thumb @ G.ry(math.radians(35.18-41)) @ np.linalg.inv(thumb)
            for n in ("Thumb_A", "Thumb_B"):
                b[n] = delta @ b[n]
        over = {n: check.C @ flip @ b[n] @ np.linalg.inv(a[n]) @ flip @ back for n in a}
        wrist = check.move(side*1.7075, 4.13, 1.02)
        if worn and (not on_bar or side < 0):
            wrist = check.move(side*1.5875, 4.15, 1.20) @ check.turn("x",20)
        put(check.OUT/f"mast_glove_{'r' if side < 0 else 'l'}.glb", wrist, over)


def chain(B):
    """Both lifting chains: up from the weight, over the wheels, down to the carriage."""
    path = check.OUT/"leaf_link.glb"
    if not path.exists(): return
    link = load(path)["Link"]; up = 8.66-(8.60-B+.748); over = math.pi*.20; down = 8.66-(B+.60)
    for x in (-.12, .12):
        for i in range(int((up+over+down)/.10+.5)):
            s = .05+.10*i
            if s < up: f, h, tf, th = -1.72, 8.66-up+s, 0, 1
            elif s < up+over:
                a = (s-up)/.20; f, h, tf, th = -1.52-.20*math.cos(a), 8.66+.20*math.sin(a), math.sin(a), math.cos(a)
            else: f, h, tf, th = -1.32, 8.66-(s-up-over), 0, -1
            o = link.copy(); bpy.context.scene.collection.objects.link(o)
            o.matrix_world = Matrix((check.move(x, f, h) @ check.turn("x", math.degrees(math.atan2(-tf, th)))).tolist())
    bpy.data.objects.remove(link)


def hand_chain():
    """Both strands of the hand chain, from the wheel's rim down to 0.85, every other link turned."""
    link = load(check.KIT/"chain_link.glb")["Link"]; flat = check.turn("h", 90)
    for f in (-1.512, -1.798):
        for i in range(19):
            o = link.copy(); bpy.context.scene.collection.objects.link(o)
            o.matrix_world = Matrix((check.move(1.746, f, .85+.09*i) @ (flat if i % 2 else np.eye(4))).tolist())
    bpy.data.objects.remove(link)


def arm(mast, parts, B, el, tilt):
    frame = check.move(0, 0, B) @ check.turn("x", tilt); byc = {}
    if "tie" in parts:
        along = frame
        for z in (-2.75, -3.25):
            along = along @ check.move(0,.2,z) @ check.turn("x",el/2) @ check.move(0,-.2,-z)
        bar = along @ check.move(-.24,-1.04,-6.86) @ check.turn("h",90)
        put(check.OUT/"tie_bar.glb",bar)
        for x, sign, end in ((.24,-1,"rear"),(1.99,1,"front")):
            seat = .04 if sign < 0 else 2.12
            out = check.turn("h",90-90*sign)
            if el == 0: put(check.OUT/"end_seat.glb",bar @ check.move(seat,0,0) @ out)
            holder = bar @ check.move(x,0,0) @ check.turn("x",math.degrees(math.atan2(.24,1.46)))
            put(check.OUT/"bar_holder.glb",holder)
            put(check.OUT/f"cuff_pin_{end}.glb",holder @ check.move(1.04+sign*.56-x,0,1.4796) @ out)
    for n in parts:
        if n == "tie": continue
        if n == "hand" and "tie" in parts:
            import mast_glove as glove
            from mast_glove_pictures import hand, WHITE, IRON
            for face, rgb, *_ in hand(glove.hand(1,.6,True,1), WHITE, IRON):
                byc.setdefault(rgb, []).append(check.apply(along, np.array(face)))
            continue
        for face in mast.arm([n], 0, el):
            byc.setdefault(tuple(face[1][:3]), []).append(check.apply(frame, np.array(face[0], float)))
    for rgb, faces in byc.items(): mesh("arm", faces, paint(f"arm{rgb}", rgb))


def figure(x, f):
    blue = (38, 78, 140)
    for side in (-1, 1): box("figure", (x+side*.11-.075, x+side*.11+.075, f-.09, f+.09, 0, .84), blue)
    box("figure", (x-.21, x+.21, f-.12, f+.12, .82, 1.45), blue); box("figure", (x-.11, x+.11, f-.11, f+.11, 1.47, 1.70), blue)


def shot(sc, path, eye, at, high, res):
    """One view: `high` is the vertical angle of view in degrees."""
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam)
    cam.data.sensor_fit = "VERTICAL"; cam.data.angle_y = math.radians(high); cam.location = eye
    cam.rotation_euler = (Vector(at)-Vector(eye)).to_track_quat("-Z", "Y").to_euler(); sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = str(path)
    sc.render.image_settings.file_format = "PNG"; bpy.ops.render.render(write_still=True)


def pixels(path):
    im = bpy.data.images.load(str(path)); w, h = im.size; a = np.empty(w*h*4, np.float32); im.pixels.foreach_get(a)
    bpy.data.images.remove(im); return a.reshape(h, w, 4)


def save(a, path, kind, most=None):
    h, w = a.shape[:2]; o = bpy.data.images.new("out", w, h); o.pixels.foreach_set(np.ascontiguousarray(a, np.float32).ravel())
    if most and max(w, h) > most: o.scale(round(w*most/max(w, h)), round(h*most/max(w, h)))
    o.file_format = kind; o.filepath_raw = str(path); o.save(); bpy.data.images.remove(o)


def sheet(views, work, cols=3):
    im = [pixels(v) for v in views]; h, w = max(a.shape[0] for a in im), max(a.shape[1] for a in im)
    rows = -(-len(im)//cols); page = np.ones((rows*h, cols*w, 4), np.float32)
    for i, a in enumerate(im):
        r = rows-1-i//cols; c = i % cols; page[r*h:r*h+a.shape[0], c*w:c*w+a.shape[1]] = a
    save(page, work/"sheet.jpg", "JPEG", 1600); print("wrote", work/"sheet.jpg", "and", len(views), "views")


def main(argv):
    if "--dir" in argv:
        i = argv.index("--dir"); check.OUT = Path(argv[i+1]).resolve(); argv = argv[:i]+argv[i+2:]
    group = argv[0] if argv else ""
    if group not in ("controls", "tie", "lock", "tower", "head", "stands", "glove", "machine"): print("name a group: tower, head, stands, glove or machine"); sys.exit(1)
    rig = check.Rig(); work = HERE/"work"/group; work.mkdir(parents=True, exist_ok=True); views = []
    wanted = {"controls":list(rig.models),"tie":["mast_tower","mast_step"],"lock":["mast_head","mast_carriage","mast_tower"], "tower": ["mast_tower", "mast_weight"], "head": ["mast_carriage", "mast_head"], "stands": STANDS, "glove": ["mast_step"], "machine": list(rig.models)}[group]
    have = [n for n in wanted if n in rig.models]
    if not have: print(f"nothing of `{group}` is built yet"); sys.exit(1)
    missing = [n for n in wanted if n not in rig.models]
    if missing or (group == "machine" and rig.missing): print("not built yet:", ", ".join(missing or rig.missing))

    def view(name, eye, at, high, res=(900, 1200)):
        views.append(work/f"{name}.png"); shot(bpy.context.scene, views[-1], eye, at, high, res)

    if group == "controls":
        import check_hold as H
        for name, st, lock, eye, aim in (
            ("jaw", dict(B=.99, tip=90, pin=-.05), {}, (1.5,.5,1.63), (.35,.0,1.33)),
            ("oil", dict(B=4.5, dog=0), {}, (2.45,-2,1.63), (1.25,-.92,1.05)),
            ("open", dict(B=4.5, dog=0), dict(pin=H.LIFT), (1.55,.36,1.63), (.82,.33,1.39)),
            ("closed", dict(B=4.5, dog=0), dict(shut=H.OPEN), (1.55,.36,1.63), (.82,.33,1.39))):
            scene()
            build(rig, have, st)
            hand_chain()
            rack()
            if lock:
                forearm()
                lock["way"] = H.drum(90)[0]+.846
            holds(**lock)
            view(name, eye, aim, 55 if not lock else 45, (800,650))
        sheet(views,work,2)
        return
    if group == "tie":
        scene()
        build(rig,have,dict(B=4.5))
        holds()
        rack()
        view("left",(-3.3,-.20,1.9),(-.79,-1.60,1.56),46,(780,780))
        view("right",(2.65,-.32,1.78),(.89,-1.50,1.38),62,(780,780))
        scene()
        put(check.OUT/"tie_bar.glb",check.move(0,0,1))
        for x,deg in ((.04,180),(2.12,0)):
            if el == 0: put(check.OUT/"end_seat.glb",check.move(x,0,1) @ check.turn("h",deg))
        for x in (.24,1.99): put(check.OUT/"bar_holder.glb",check.move(x,0,1))
        view("holders",(2.45,3.4,2.55),(1.08,0,1.73),37,(780,780))
        view("seat",(2.46,.53,.82),(2.04,0,1),34,(780,780))
        sheet(views,work,2)
        return
    if group == "lock":
        for tip in (90,0):
            for k in (0,1):
                scene()
                build(rig,have,dict(B=.99 if tip else 2.4, tip=tip, pin=-.05 if tip else 0,
                                    hasp=k*check.HASP, lock=k*check.LOCK))
                view(f"lock_{tip}_{k}", (1.50,.50,1.63) if tip else (.64,2,1.74),
                     (0,.21,1.39) if tip else (.075,.45,2.13), 26, (800,640))
        sheet(views,work,2)
        return
    if group == "tower":
        scene(); build(rig, have, dict(B=4.5)); chain(4.5)
        view("front_right", (7.0, 6.2, 5.2), (0, -1.4, 4.45), 52, (900, 1300)); view("behind_left", (-6.6, -8.6, 5.2), (0, -1.6, 4.45), 54, (900, 1300))
        view("right_foot", (2.5, .2, 1.63), (.55, -1.65, .55), 50, (900, 1300)); view("tank_pump", (1.35, -4.2, 1.63), (0, -2.2, .55), 46, (900, 1300))
        view("rail_notches", (.95, -.30, 2.40), (.42, -1.37, 2.20), 46, (450, 1300)); view("beam_behind", (1.3, -3.9, 3.75), (0, -1.85, 3.20), 46, (450, 1300))
        halves = [pixels(v) for v in views[-2:]]; del views[-2:]
        views.append(work/"rail_and_beam.png"); save(np.concatenate(halves, 1), views[-1], "PNG")
        view("crown", (1.9, .35, 9.55), (0, -1.55, 8.50), 46, (900, 1300))
    elif group == "head":
        B = 1.63; st = dict(B=B, dog=0, handle=-90); kit_on = have
        scene(); build(rig, kit_on, st)
        view("front_right", (1.9, 1.7, 2.3), (0, -.45, B), 45, (900, 1000)); view("front_left", (-2.0, 1.4, 2.0), (-.2, -.45, B), 45, (900, 1000))
        view("behind", (1.3, -3.2, 2.2), (0, -1.2, B), 40, (900, 1000)); view("below", (.7, .9, .35), (0, -.35, B-.2), 52, (900, 1000))
        scene(); build(rig, kit_on, dict(B=B, jaw=80, handle=0, dog=12))
        view("jaws_open", (.55, 1.5, .55), (0, -.3, B-.15), 55, (900, 1000))
        scene(); build(rig, kit_on, dict(B=B, tip=90, jaw=80, handle=0, pin=-.05))
        view("tipped", (1.8, 2.0, 1.9), (0, -.35, B), 45, (900, 1000))
    elif group == "stands":
        scene(); build(rig, have+(["mast_tower"] if "mast_tower" in rig.models else []), dict(B=4.5))
        view("front_right", (4.6, 3.6, 2.6), (0, -1.3, 1.35), 48); view("front_left", (-4.0, 3.0, 2.4), (-.4, -1.3, 1.0), 48)
        view("hoist", (2.6, .5, 2.3), (1.15, -1.55, 2.30), 42); view("buttons_bar", (2.45, -2.00, 1.63), (1.60, -.85, .70), 60)
        view("step", (-.1, .9, 1.63), (-1.25, -1.0, .60), 55); view("behind", (2.6, -4.4, 2.4), (0, -1.6, 1.2), 50)
    elif group == "glove":
        scene(); gloves()
        for n, x in (("right", -1), ("left", 1)): view(f"{n}_lying", (x*2.18, 4.90, 1.63), (x*1.70, 4.15, 1.05), 50, (900, 800))
        view("both_stands", (0, 9.6, 1.9), (0, 4.3, .75), 44, (900, 800))
        for what, m, s in (("half", .5, 0), ("fist", 1, 1)):
            scene(); gloves((m, s), (m, s), worn=True)
            for n, x in (("right", -1), ("left", 1)): view(f"{n}_{what}", (x*2.18, 4.90, 1.63), (x*1.59, 4.23, 1.27), 46, (900, 800))
        scene(); gloves((0, 0), (0, 0), worn=True); view("left_palm", (2.36, 4.35, 1.45), (1.59, 4.23, 1.26), 46, (900, 800))
        mast = check.arm_module()
        scene()
        gloves((1,.6), worn=True, on_bar=True)
        arm(mast, mast.ALL, 4.5, 90, 0)
        view("right_grip", (-2.18,4.90,1.63), (-.65,3.85,1.12), 83, (900,800))
    else:
        mast = check.arm_module()
        for name, B, parts, el, st in (("b099_lying", .99, ["bone"], 90, dict(tip=90, jaw=80, handle=0, pin=-.05)),
                                       ("b235_tipping", 2.35, ["bone"], 90, {}), ("b300_ring", 3.0, ["bone", "motors", "ring"], 90, dict(dog=0)),
                                       ("b450_bent", 4.5, mast.ALL, 90, dict(dog=0)), ("b780_straight", 7.8, mast.ALL, 0, {}),
                                       ("b450_behind", 4.5, mast.ALL, 90, dict(dog=0))):
            st = dict(st, B=B); st.setdefault("tip", mast.raising(B)[0])
            if st["tip"] > .05: st["pin"] = -.05
            scene(); build(rig, have, st); chain(B); hand_chain(); arm(mast, parts, B, el, st["tip"]); figure(2.45, -2.00); holds(); gloves(); rack("tie" in parts, el == 0); put(check.OUT/"dock_strips.glb", np.eye(4))
            if name == "b099_lying": cart(.05, ["cart_trestles"])
            if name == "b450_bent":
                compare = work/"assembled.png"
                sc = bpy.context.scene
                sc.world.node_tree.nodes["Background"].inputs[1].default_value = .31
                key = bpy.data.objects["Sun"]
                key.rotation_euler = [math.radians(a) for a in (48,0,-118)]
                key.data.energy = 3.6
                shot(sc, compare, (-20, 11, 5.4), (0,1,4.08), 26, (800,960))
                ref = pixels(HERE/"look.jpg")[:,345:955]
                h,w = ref.shape[:2]
                save(np.concatenate([ref,pixels(compare)[np.linspace(0,959,h).astype(int)][:,np.linspace(0,799,w).astype(int)]],1),
                     work/"comparison.jpg","JPEG")
            if name == "b450_behind": view(name, (-9.0, -9.0, 6.0), (0, .2, 3.9), 50)
            else: view(name, (9.6, 8.8, 5.6), (0, .6, 3.9), 54)
        import check_hold as H
        for name, st, man in (("cart_lifts", {}, (.45, 2.75)), ("holds_shut", dict(way=H.drum(90)[0]+.846, shut=H.OPEN), (-1.65, .35))):
            scene(); build(rig, have, dict(B=4.5, dog=0)); chain(4.5); hand_chain(); forearm(); holds(**st); rack(); put(check.OUT/"dock_strips.glb", np.eye(4)); figure(*man)
            cart(-.446447, ["cart_v_post", "cart_heel_post"], u=1, v=-3, w=-3)
            view(name, (4.4, 3.7, 2.1) if not st else (3.6, 2.9, 2.3), (0, .75, 1.15), 52)
        scene(); build(rig, have, dict(B=4.5, dog=0)); hand_chain(); holds(); rack()
        view("rack", (2.9, -.9, 1.63), (.80, -1.60, 1.25), 62)
    sheet(views, work)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
