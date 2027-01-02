"""Generate the reusable bed, folded foot plates and two independent saddles.

blender -b --factory-startup --python-exit-code 1 -P models/rigs/bell-bed/build.py
Use the kit's workshop axes. All moving pivots survive the GLB export.
"""
from importlib.util import module_from_spec, spec_from_file_location
from math import cos, sin, tau
from pathlib import Path
import runpy
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import layout as bed

spec = spec_from_file_location("rig_kit", HERE.parents[1]/"rig-kit/build.py")
kit = module_from_spec(spec)
spec.loader.exec_module(kit)
kit.OUT = HERE
Part, obj, T, R = kit.Part, kit.obj, kit.move, kit.rot
O, X, Y, Z = (0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)
S, D, A, M, G, U = "slate", "deep_slate", "yellow", "steel", "graphite", "bronze"


def channel(p, centre, width, height, length, mat, wall=.003, open_top=True):
    """Nesting channels have separate webs and a free mouth along Z."""
    w, h = width/2, height/2
    with p.frame(T(*centre)):
        p.span(mat, (-w, -h, -length/2), (w, wall-h, length/2))
        for s in (-1, 1):
            p.box(mat, (s*(w-wall/2), wall/2, 0), (wall, height-wall, length))
        if not open_top:
            p.box(mat, (0, h-wall/2, 0), (width-2*wall, wall, length))


def floor():
    floor = obj("Foundation")
    rail = Part()
    for half, z in bed.RAIL.items():
        sign = bed.HALF[half]
        # Leave 30 mm below the stowed ram shoulder. The straight stem
        # still engages 60 mm of sleeve with the lift fully raised.
        jacks = Part()
        for x in (.31, 4.54):
            jacks.ring_solid(D, (x, -1.55, z), Y, [(0, .058), (.970, .058),
                                                    (.990, .064), (1.030, .064)], .042, 20)
            rail.lathe(M, (x, -.580, z), Y, [(0, .039), (.990, .039),
                                            (1.000, .048), (1.042, .048)], 20)
            rail.box(D, (x, .471, z), (.123, .018, .110), .003)
            for k in (-1, 1):
                rail.bolt((x+.051*k, .462, z), (0, -1, 0), .007, .005)
        obj("Jacks_"+half, jacks, parent=floor)
        positions = sorted(bed.station(s, i)[0][0] for s in bed.SIGN for i in range(3))
        for lo, hi in zip([.062]+[x+.056 for x in positions], [x-.056 for x in positions]+[4.79]):
            for y in (.486, .554):
                rail.span(S, (lo, y-.006, z-.060), (hi, y+.006, z+.060), .002)
            for k in (-1, 1):
                rail.box(D, ((lo+hi)/2, .520, z+.045*k), (hi-lo, .056, .009))
            for x in (lo+.024, hi-.024):
                rail.box(S, (x, .520, z), (.009, .056, .110))
                rail.bolt((x, .520, z-sign*.055), (0, 0, -sign), .008, .005)
        for x in positions:
            channel(rail, (x, .520, z+sign*.060), .112, .080, .260, D)
        # One millimetre proud of the flanges and webs it caps.
        rail.box(A, (.082, .520, z), (.044, .082, .122), .002)
    root = obj("Lift", rail, parent=floor)
    for half in bed.RAIL:
        sign = bed.HALF[half]
        for stage in range(1, 4):
            p = Part()
            dz = sign*(.060+bed.BAR_STEP*stage)
            for x in positions:
                channel(p, (x, .520+.002*stage, bed.RAIL[half]+dz),
                        .112-.008*stage, .080-.004*stage, .260,
                        (M, S, A)[stage-1], open_top=stage < 3)
            obj(f"Bar_{half}{stage}", p, parent=root)
    # The yokes enter in open channels. One dog per station bridges the
    # inner ends only at full reach, below the flying saddle.
    pawls = Part()
    for x in positions:
        pawls.rod(M, (x, .525, 2.064), (x, .525, 2.116), .013, 12)
        pawls.box(D, (x, .525, 2.06), (.055, .040, .012), .002)
    obj("BarPins", pawls, parent=bpy.data.objects["Bar_N3"])
    keys = {half: Part() for half in bed.HALF}
    for side in bed.SIGN:
        for i in range(3):
            pos, _, half, _, _ = bed.station(side, i)
            if abs(pos[0]-2.425-bed.SIGN[side]*1.880) > .16:
                z = bed.CENTRE[half]+bed.HALF[half]*.058
                # Withdraw below the third channel's roof before it
                # passes over this key. The shoulder clears the foot.
                keys[half].lathe(A, (pos[0], .523, z), Y, [(0, .0115), (.049, .0115), (.051, .0095)])
    for half, pins in keys.items():
        obj("Keys_"+half, pins, parent=bpy.data.objects["Bar_"+half+"1"])
    controls(root)
    return root


def scaled_kit(make, label, root, at, factor, turn=None):
    """Preserve kit pivots and local motion without runtime scale."""
    before = set(bpy.data.objects)
    make()
    for item in set(bpy.data.objects)-before:
        item.name = label+item.name
        if item.data:
            item.data.transform(Matrix.Scale(factor, 4))
        item.location *= factor
        if not item.parent:
            item.parent = root
            item.matrix_basis = kit.C4 @ (T(*at) @ (turn or Matrix.Identity(4))) @ kit.C4I


def controls(root):
    # Both grips face up. This leaves the walking edge of the pit flush.
    pillar = Part()
    pillar.box(D, (.207, .569, 2.90), (.134, .018, .114), .003)
    pillar.box(S, (.207, .697, 2.90), (.077, .241, .077), .003)
    pillar.box(D, (.207, .822, 2.90), (.139, .0115, .139), .002)
    for x in (.154, .260):
        pillar.bolt((x, .578, 2.90), Y, .007, .004)
    obj("PalmPost", pillar, parent=root)
    scaled_kit(kit.palm_button, "Rise", root, (.207, .82775, 2.90), .42)
    shaft = Part()
    shaft.rod(M, (.070, .510, 2.970), (4.78, .510, 2.970), .006)
    for x in (.102, 1.84, 2.37, 4.75):
        shaft.box(D, (x, .510, 2.962), (.031, .034, .034), .002)
    shaft.box(S, (2.102, .575, 2.886), (.602, .030, .095), .004)
    shaft.box(G, (2.102, .592, 2.886), (.540, .006, .058), .001)
    obj("Drive", shaft, parent=root)
    slide = Part()
    slide.box(A, (0, 0, 0), (.207, .014, .070), .003)
    grip = obj("Crossbar", slide, at=(2.252, .602, 2.886), parent=root)
    scaled_kit(kit.grab_handle, "Pull", grip, (0, .007, 0), .65, R(X, -90))


def transom(side, half, head):
    mark = side+half
    x0 = 2.425+bed.SIGN[side]*1.345
    foot = 2.425+bed.SIGN[side]*1.88
    z = bed.CENTRE[half]
    end = bed.HALF[half]
    p = Part()
    # Two keyed telescopes close between the two rigid heads. Interrupt
    # the girder at the actual socket of each end, leaving its bore open.
    for a, b in ((-.695, -.285), (-.215, .215), (.285, .695)):
        p.span(S, (x0+a, .576, z-.046), (x0+b, .620, z+.046), .004)
        p.span(D, (x0+a+.009, .582, z-.051), (x0+b-.009, .610, z-.046), .002)
        for x in (x0+a+.018, x0+b-.018):
            p.bolt((x, .598, z-.051), (0, 0, -1), .006, .005)
    for k in (-1, 1):
        x = x0+k*.670
        socket_z = 2.085-end*.620
        p.box(D, (x, .578, (socket_z+z)/2), (.079, .008, abs(z-socket_z)+.064), .003)
        p.box(S, (x, .599, (socket_z+z)/2), (.067, .032, abs(z-socket_z)-.057), .003)
        p.ring_solid(M, (x, .582, socket_z), Y, [(0, .031), (.030, .031),
                     (.032, .033), (.036, .033), (.038, .031)], .0215, 24)
        p.rod(G, (x, .582, socket_z), (x, .583, socket_z), .0214, 24)
        p.box(A, (x, .615, (socket_z+z)/2), (.066, .003, .013))
        channel(p, (x0+k*.250, .598, z), .070, .044, .200, D, .0025)
    # Lower flanges bear on the bar tops. A second shoulder lies over
    # each foot plate and the rear support of the box girder.
    for i in range(3):
        pos, _, where, _, _ = bed.station(side, i)
        if where != half:
            continue
        x = pos[0]
        if abs(x-foot) > .16:
            p.box(D, (x, .568, z), (.100, .016, .090), .002)
        else:
            continue
        # Two cheeks bracket the raised landing key.
        for offset in (-.0215, .0215):
            p.box(M, (x+offset, .570, z+end*.058), (.018, .020, .030), .001)
    p.ring_solid(M, (foot, .620, z), Y, [(0, .033), (.003, .033),
                                       (.006, .030)], .017, 20)
    p.bolt((foot, .620, z), Y, .014, .005)
    obj("Beam_"+mark, p, parent=head)
    for stage in range(1, 4):
        p = Part()
        for k in (-1, 1):
            channel(p, (x0+k*.250, .598+.00175*stage, z+end*stage*bed.TIE_STEP),
                    .070-.007*stage, .044-.0035*stage, .200,
                    (M, S, A)[stage-1], .0025, stage < 3)
        obj(f"Tie_{mark}{stage}", p, parent=head)
    sockets = []
    for k in (-1, 1):
        sockets.append(obj(f"Eye_{mark}{len(sockets)}", at=(x0+k*.670, .620, socket_z), parent=head))
    obj("Guide_"+mark, at=(foot, .576, z), parent=head,
        m=Matrix(bed.axes(side)).transposed().to_4x4())


def plate(side, half, parent):
    p = Part()
    p.box(S, (0, .007, 0), (.318, .014, .220), .003)
    for k in (-1, 1):
        p.box(D, (.101*k, .015, 0), (.086, .002, .090))
        for s in (-1, 1):
            p.bolt((k*.135, .014, s*.084), Y, .008, .004)
        p.box(A, (k*.155, .0079, 0), (.010, .0138, .095), .001)
    p.ring_solid(M, O, Y, [(.001, .053), (.016, .053)], .032, 20)
    obj("Foot_"+side+half, p, (2.425+bed.SIGN[side]*1.880, .560, bed.CENTRE[half]), parent)


def catch_drive(side, south):
    x = 2.425+bed.SIGN[side]*1.000
    p = Part()
    p.box(D, (x, .602, 2.852), (.186, .040, .052), .005)
    p.box(M, (x, .624, 2.861), (.165, .004, .032), .001)
    # A flexible drive runs over one of the two telescopic ties.
    # Common shaft passes the inboard tie and reaches the rear station.
    # The keyed inner shaft of the telescoping tie carries drive forward.
    d = bed.SIGN[side]
    for dx in (.520, .232, .097):
        p.box(D, (x+d*dx, .610, 2.860), (.038, .032, .037), .002)
        p.ring_solid(M, (x+d*dx-.011, .636, 2.861), X, [(0, .013), (.022, .013)], .009, 20)
    for dx in (-.066, .066):
        p.ring_solid(S, (x+dx-.005, .636, 2.861), X, [(0, .017), (.010, .017)], .009, 20)
    # Put a fixed pin guide and a bored crank lug at the free end,
    # towards the middle of the bed. Both pin caps face the centre.
    outward = (-d, 0, 0)
    p.box(D, (x-d*.095, .634, 2.861), (.018, .040, .019), .001)
    p.ring_solid(M, (x-d*.086, .662, 2.861), outward, [(0, .010), (.018, .010)], .0057, 20)
    obj("Gear_"+side, p, parent=south)
    p = Part()
    p.rod(U, (-d*.083, 0, 0), (d*.574, 0, 0), .008, 12)
    p.box(S, (-d*.078, .012, 0), (.010, .014, .012), .001)
    p.ring_solid(U, (-d*.073, .026, 0), outward, [(0, .010), (.010, .010)], .0057, 20)
    for dx in (.097, .232, .520):
        p.box(A, (d*(dx-.020), .009, 0), (.006, .006, .009), .001)
    for dx in (-.052, .052):
        p.box(A, (dx, .025, 0), (.010, .056, .011), .001)
    p.rod(G, (-.066, .052, 0), (.066, .052, 0), .011, 12)
    p.rod("rubber", (-.046, .052, 0), (.046, .052, 0), .013, 12)
    lever = obj("Catch_"+side, p, (x, .636, 2.861), south)
    obj("Hand_"+side, at=(0, .052, 0), parent=lever)
    pin = Part()
    pin.lathe(A, O, X, [(0, .004), (.001, .005), (.031, .005),
                        (.032, .010), (.039, .010)], 20)
    obj("Index_"+side, pin, (x-d*.074, .662, 2.861), south, R(Y, 180 if d > 0 else 0))


def dog(mark, carrier, contact):
    # Hinge at r696, h1845. Local Y points from the tread into the bore.
    # Two telescoping leaves carry the bearing strip and the guide tire.
    p = Part()
    p.ring_solid(U, (-.014, 0, 0), X, [(0, .006), (.028, .006)], .0042, 12)
    p.span(S, (-.0135, .005, -.008), (-.007, .0805, .008), .0004)
    p.box(D, (0, .025, 0), (.022, .021, .016), .001)
    # The upright has two inward-facing ways. The slide in each way
    # carries one edge of the central tongue, with room for lap relief.
    def strip(part, mat, bottom, top, inner, outer, tip=.014):
        for sign in (-1, 1):
            part.box(mat, ((tip-.014)/2, (bottom+top)/2, sign*(inner+outer)/2),
                     (tip+.014, top-bottom, outer-inner))

    strip(p, S, .0805, .0935, .0071, .008)
    strip(p, S, .0805, .0839, .0062, .0071)
    strip(p, S, .0901, .0935, .0062, .0071)
    hinge = obj("Dog_"+mark, p, (-.104, -.020, 0), carrier)
    p = Part()
    strip(p, M, .081, .093, .0046, .006)
    strip(p, M, .084, .090, .006, .0069)
    strip(p, M, .081, .0844, .0036, .0046)
    strip(p, M, .0896, .093, .0036, .0046)
    slide = obj("Slide_"+mark, p, (.016, 0, 0), hinge)
    p = Part()
    # Only the steel face reaches the capture plane under the tip.
    # Stop the tongue and its two runners inside the tyre's outer radius.
    p.box(A, (0, .097, 0), (.028, .004, .016))
    p.box(A, (.007, .1045, 0), (.014, .011, .016), .0006)
    p.box(M, (0, .0945, 0), (.028, .001, .016))
    p.span(A, (-.014, .082, -.0034), (.006, .094, .0034))
    strip(p, U, .0845, .0885, .0034, .0044, tip=.006)
    p.rod(M, (.0025, .062, 0), (.0025, .084, 0), .0035, 12)
    shoe = obj("Nose_"+mark, p, (.016, 0, 0), slide)
    p = Part()
    p.ring_solid(U, O, Y, [(-.007, .005), (.007, .005)], .0036)
    p.ring_solid("rubber", O, Y, [(-.006, .006), (-.004, .0075),
                                  (.004, .0075), (.006, .006)], .0048, 24)
    obj("Tyre_"+mark, p, (contact-.7355, .072, 0), shoe)


def pedestal(mark, at, cols, head):
    # The axle cartridge rides on the two steel columns. Their lower
    # plinths are horizontal, welded to the girder at the station.
    p = Part()
    for side in (-1, 1):
        foot = at+cols @ Vector((side*.024, -.055, 0))
        p.lathe(S, (foot.x, .615, foot.z), Y, [(0, .015), (.017, .015), (.019, .014)], 12)
        p.rod(D, (foot.x, .630, foot.z), (foot.x, foot.y-.005, foot.z), .0145, 12)
        p.rod(M, (foot.x, foot.y-.010, foot.z), foot, .011, 12)
        if foot.y > .690:
            p.lathe(A, (foot.x, .640, foot.z), Y, [(0, .018), (.012, .018),
                                                  (.016, .015), (.018, .015)])
    obj("Stand_"+mark, p, parent=head)


def axle(mark, head, at, cols):
    p = Part()
    for side in (-1, 1):
        x = .024*side
        p.box(S, (x, -.043, 0), (.014, .037, .033), .003)
        p.rod(D, (x-.008, -.040, 0), (x+.008, -.040, 0), .015, 16)
        p.bolt((side*.032, -.040, 0), (side, 0, 0), .010, .005)
    p.rod(M, (-.032, -.040, 0), (.032, -.040, 0), .0065, 16)
    # The dog folds over the lip side of its cantilever. Keep the inner
    # pivot clear both sides of the upright, and below the running face.
    p.box(S, (-.061, -.046, 0), (.076, .015, .026), .002)
    p.rod(M, (-.138, -.020, 0), (-.086, -.020, 0), .004, 12)
    for x in (-.138, -.086):
        p.box(D, (x, -.035, 0), (.008, .041, .022), .002)
        p.rod(M, (x-.004, -.020, 0), (x+.004, -.020, 0), .005, 10)
    p.box(S, (-.112, -.051, 0), (.058, .010, .022), .001)
    p.lens((.030, -.033, .015), Z, .005)
    carrier = obj("Spring_"+mark, p, at, head, cols.to_4x4())
    obj("Pressure_"+mark, kit.lens_part((.030, -.033, .015), Z, .005), parent=carrier)
    w = Part()
    w.ring_solid(U, O, X, [(-.015, .012), (.015, .012)], .0067, 16)
    w.ring_solid(S, O, X, [(-.0052, .031), (.0052, .031)], .0118, 32)
    w.ring_solid(M, O, X, [(-.006, .034), (-.003, .037), (-.001, .040),
                           (.001, .040), (.003, .037), (.006, .034)], .030, 64)
    obj("Tread_"+mark, w, (0, -.040, 0), carrier)
    brake = Part()
    brake.box(A, (.012, -.020, 0), (.010, .014, .018), .001)
    brake.box("rubber", (.0065, -.020, 0), (.001, .012, .014))
    obj("Brake_"+mark, brake, parent=carrier)
    return carrier


def saddle(side, root):
    parent = obj("Saddle_"+side, parent=root)
    heads = obj("Carriage_"+side, parent=parent)
    obj("Mouth_"+side, parent=heads, at=bed.MOUTH[side],
        m=Matrix(bed.axes(side)).transposed().to_4x4())
    half_heads = {}
    for half in bed.HALF:
        plate(side, half, parent)
        head = obj("Head_"+side+half, parent=heads)
        transom(side, half, head)
        half_heads[half] = head
    catch_drive(side, half_heads["S"])
    for i in range(3):
        mark = side+str(i)
        position, basis, half, _, contact = bed.station(side, i)
        at, cols = Vector(position), Matrix(basis).transposed()
        head = half_heads[half]
        pedestal(mark, at, cols, head)
        carrier = axle(mark, head, at, cols)
        dog(mark, carrier, contact)


def finish():
    for node in bpy.context.scene.objects:
        if node.type != "MESH":
            continue
        bm = bmesh.new()
        bm.from_mesh(node.data)
        bm.normal_update()
        for face in bm.faces:
            face.smooth = True
        for edge in bm.edges:
            edge.smooth = edge.is_manifold and edge.calc_face_angle() < .53
        bm.to_mesh(node.data)
        bm.free()
        mod = node.modifiers.new("Weighted", 'WEIGHTED_NORMAL')
        mod.keep_sharp, mod.weight, mod.mode = True, 75, 'FACE_AREA_WITH_ANGLE'
        bpy.context.view_layer.objects.active = node
        bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.context.view_layer.objects.active = None
    bpy.data.orphans_purge(do_recursive=True)
    bpy.context.scene.render.filepath = "//"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/"bell-bed.blend"),
                                relative_remap=False, compress=True)
    kit.export("bell-bed")
    print(len(bpy.context.scene.objects), "nodes", kit.triangles(), "triangles")
    # Factory browser history can retain a local directory past a NUL,
    # even with no linked resources. Scrub the saved file after export.
    sys.argv = ["blender", "--", str(HERE/"bell-bed.blend")]
    runpy.run_path(str(HERE.parents[1]/"tools/blend_clean.py"))


if __name__ == "__main__":
    kit.reset()
    lift = floor()
    for side in bed.SIGN:
        saddle(side, lift)
    finish()
