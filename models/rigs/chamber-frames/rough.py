"""The brief's sizes as plain blocks, to prove check.py. Not the model: build.py is that.

    blender -b --factory-startup --python-exit-code 1 --python models/rigs/chamber-frames/rough.py -- FOLDER [FAULT ...]

Writes the five GLBs into FOLDER. With fault names (or "all") it also writes FOLDER/<fault>/ for each, one thing
planted wrong in one GLB and the other four copied, and FOLDER/faults.json {fault: [node, words]}: a fault is
refused only if check.py prints a line for that node with those words.
"""
import importlib.util
import json
import shutil
import sys
from math import cos, floor, radians, sin
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("rig_kit", HERE.parents[1]/"rig-kit"/"build.py")
kit = importlib.util.module_from_spec(spec); spec.loader.exec_module(kit)
Part, obj, V, rot, move = kit.Part, kit.obj, kit.V, kit.rot, kit.move
kit.PALETTE["slate"] = ("5d6a78",) + kit.PALETTE["slate"][1:]
kit.PALETTE.update(worn=("6f777d", .8, .45, 0), marking=("9c701d", .05, .5, 0), stripe=("222526", .05, .5, 0))

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
FINGERS, HOOKS = (56.25, 146.25, 236.25, 326.25), (85, 175, 265, 355)

# name: (GLB, node as check.py names it, words of the fault it must print)
FAULTS = {
    "wrong_name": ("frame_hanger", "Bridge", "no node of that name"),
    "moved_origin": ("guide_pad", "Pad", "has a transform"),
    "forbidden_paint": ("guide_pad", "Pad", "paint not on the list"),
    "too_many_triangles": ("frame_ring", "Tooth", "too many triangles"),
    "floating_solid": ("guide_pad", "Pad", "a floating solid"),
    "open_solid": ("frame_ring", "Tooth", "not closed"),
    "coplanar_paints": ("frame_hanger", "Bridge", "two paints in one plane"),
    "land_wide": ("frame_hanger", "Bridge", "wider than radius"),
    "keep_out": ("frame_hanger", "Yoke", "inside the keep-out"),
    "hub_blocked": ("frame_hanger", "Yoke", "+X hub bore closed"),
    "arm_no_pin_hole": ("frame_hanger", "Yoke", "-X arm has no pin hole"),
    "index_pin_thick": ("frame_hanger", "Index", "the pin thicker"),
    "disc_no_second_hole": ("frame_rim", "frame_rim Collar", "the -X disc's hole at -90 degrees blocked"),
    "ring_hole_wrong_side": ("frame_ring", "frame_ring Collar", "disc's hole at -98.85 degrees"),
    "hole_3mm_off": ("frame_rim", "frame_rim Collar", "the +X disc's hole at 90 degrees"),
    "trunnion_short": ("frame_rim", "frame_rim Collar", "the +X trunnion pin does not end"),
    "cheek_wide": ("frame_rim", "frame_rim Collar", "past |x| 0.586"),
    "inside_radius": ("frame_rim", "frame_rim Collar", "inside radius 0.524"),
    "arrow_head_wrong": ("frame_rim", "frame_rim Collar", "arrow's head not at its upper end"),
    "chevron_down": ("frame_rim", "frame_rim Collar", "a chevron does not point up"),
    "missing_foot": ("frame_rim", "frame_rim Collar", "no rubber foot at bearing 101.25"),
    "foot_short": ("frame_ring", "frame_ring Collar", "the foot at 200 does not stand"),
    "gap_filled": ("frame_ring", "frame_ring Collar", "something in the gap"),
    "arch_low": ("frame_ring", "frame_ring Collar", "no arch over the gap"),
    "notch_filled": ("frame_rim", "frame_rim Collar", "something in the upper finger notch at 146.25"),
    "no_drive": ("frame_rim", "frame_rim Collar", "not one graphite drive"),
    "no_lug_stripe": ("frame_rim", "frame_rim Collar", "no stripe on the outer edge"),
    "sleeve_steel": ("frame_ring", "frame_ring Collar", "no bronze lining"),
    "finger_long": ("frame_rim", "Upper", "outside the box at x -0.069"),
    "eye_tight": ("frame_rim", "Upper", "eye's bore blocked"),
    "no_eye_stripe": ("frame_rim", "Upper", "no stripe line"),
    "sole_tilted": ("frame_rim", "Lower", "sole not true"),
    "between_tines": ("frame_rim", "Lower", "between the tines"),
    "heel_shallow": ("frame_ring", "Hook", "heel not true"),
    "shaft_thin": ("frame_ring", "Hook", "shaft not round"),
    "slot_shut": ("frame_ring", "Hook", "slot not open"),
    "tooth_short": ("frame_ring", "Tooth", "short of the box side x -0.063"),
    "hook_swing_blocked": ("frame_ring", "Hook", "fouls its Collar"),
    "pad_low": ("guide_pad", "Pad", "rubber face not true"),
    "mark1_two_bars": ("flare_marks", "Mark_1", "not 1 bar"),
    "mark_wrong_bearing": ("flare_marks", "Mark_2", "not at bearing"),
    "mark_thick": ("flare_marks", "Mark_2", "stands off the real flare"),
    "drive_in_finger_way": ("frame_rim", "Upper", "fouls its Collar"),
    "heavy_collar": ("frame_rim", "chamber side", "balance point over"),
}
FAULT = None


def on(name):
    return FAULT == name


def box(p, paint, x, y, z):
    p.span(paint, *zip(*(sorted(v) for v in (x, y, z))))


def turn(p, paint, base, axis, length, r, n=16, bore=0):
    if bore:
        p.ring_solid(paint, base, axis, [(0, r), (length, r)], bore, n)
    else:
        p.lathe(paint, base, axis, [(0, r), (length, r)], n)


def band(p, paint, y, stations, closed=False):
    """A curved bar of rectangular section: stations are ((x, z) inner, (x, z) outer)."""
    p.loft([[(a[0], y[0], a[1]), (b[0], y[0], b[1]), (b[0], y[1], b[1]), (a[0], y[1], a[1])] for a, b in stations], paint, closed=closed)


def chamber_at(b, r, t=0):
    c, s = cos(radians(b)), sin(radians(b))
    return (r*c-t*s, -r*s-t*c)


def ring_at(b, r):
    return (r*sin(radians(b)), .040+r*cos(radians(b)))


def sector(p, paint, x, stations):
    """A flat curved plate about the X axis: stations are (degrees from +Z towards +Y, inner r, outer r)."""
    def at(at_x, r, a):
        return (at_x, r*sin(radians(a)), r*cos(radians(a)))
    p.loft([[at(x[0], i, a), at(x[0], o, a), at(x[1], o, a), at(x[1], i, a)] for a, i, o in stations], paint)


def steps(a, b, most):
    n = int((b-a)/most)+1
    return [a+(b-a)*i/n for i in range(n+1)]


# ---------------------------------------------------------------- the hanger

def hanger():
    p = Part()
    turn(p, "slate", (0, .865, 0), Y, .007, .130, 48, .088)
    box(p, "slate", (-.300, .300), (.871, .899), (-.160, .160))
    for x in (-.22, .22):
        for z in (-.09, .09):
            turn(p, "steel", (x, .898, z), Y, .002, .070 if on("land_wide") else .066, 32)
    if on("coplanar_paints"):
        box(p, "graphite", (-.05, .05), (.895, .899), (-.05, .05))
    obj("Bridg" if on("wrong_name") else "Bridge", p)

    p = Part()
    box(p, "slate", (-.615, .615), (.785, .864), (-.090, .090))
    turn(p, "slate", (0, .850, 0), Y, .020, .086, 48)
    for s in (-1, 1):
        plate = (s*.590, s*.615)
        for side in (-1, 1):
            box(p, "slate", plate, (.05, .14), (side*.016, side*.050))
        box(p, "slate", plate, (.13, .80), (-.060, .060))
        if on("arm_no_pin_hole") and s < 0:
            turn(p, "slate", (s*.590, .105, 0), (s, 0, 0), .050, .022, 24)
        else:
            turn(p, "slate", (s*.590, .105, 0), (s, 0, 0), .050, .022, 24, .012)
        turn(p, "slate", (s*.590, 0, 0), (s, 0, 0), .025, .075, 48, .034)
        turn(p, "bronze", (s*.591, 0, 0), (s, 0, 0), .022, .035, 32, .026)
        turn(p, "slate", (s*.612, 0, 0), (s, 0, 0), .028, .050, 48)
    if on("hub_blocked"):
        turn(p, "bronze", (.600, 0, 0), X, .004, .030, 24)
    if on("keep_out"):
        box(p, "slate", (.55, .60), (.74, .80), (-.03, .03))
    obj("Yoke", p)

    p = Part()
    turn(p, "steel", (.560, .105, 0), X, .041, .0105 if on("index_pin_thick") else .009, 16)
    turn(p, "steel", (.600, .105, 0), X, .009, .0115, 16)
    turn(p, "steel", (.605, .105, 0), X, .041, .0105, 12)
    turn(p, "marking", (.610, .105, 0), X, .015, .0115, 12)
    turn(p, "stripe", (.625, .105, 0), X, .015, .0115, 12)
    turn(p, "yellow", (.645, .105, 0), X, .015, .020, 16)
    obj("Index", p)


# ---------------------------------------------------------------- what both collars have

def discs(p, second, head_up):
    for s in (1, -1):
        holes = [90, second]
        if on("disc_no_second_hole") and s < 0:
            holes = [90]
        if on("ring_hole_wrong_side"):
            holes = [90, -81.15]
        turn(p, "slate", (s*.560, 0, 0), (s, 0, 0), .024, .086, 24)
        gaps = sorted(h % 360 for h in holes)
        for a, b in zip(gaps, gaps[1:]+[gaps[0]+360]):
            sector(p, "slate", (s*.560, s*.584), [(q, .085, .130) for q in steps(a+8, b-8, 15)])
        for h in holes:
            up = .003 if on("hole_3mm_off") and s > 0 and h == 90 else 0
            turn(p, "bronze", (s*.561, .105*sin(radians(h))+up, .105*cos(radians(h))), (s, 0, 0), .024, .018, 16, .0095)
        turn(p, "steel", (s*.562, 0, 0), (s, 0, 0), .047 if on("trunnion_short") and s > 0 else .050, .025, 16)
        face = (s*.583, s*.5875)
        if head_up != on("arrow_head_wrong"):
            sector(p, "marking", face, [(q, .103, .115) for q in steps(-75, 10, 8)])
            sector(p, "marking", face, [(9, .094, .124), (30, .1085, .1095)])
        else:
            sector(p, "marking", face, [(-75, .1085, .1095), (-54, .094, .124)])
            sector(p, "marking", face, [(q, .103, .115) for q in steps(-55, 30, 8)])


# ---------------------------------------------------------------- the chamber's frame

def rim_collar():
    p = Part()
    inner, outer = .5251, .556
    flat = cos(radians(3.75))
    for y, notch in (((-.381, -.355), .023), ((-.400, -.380), None), ((-.425, -.399), .031)):
        if notch is None:
            band(p, "slate", y, [(chamber_at(7.5*i, inner), chamber_at(7.5*i, outer)) for i in range(48)], True)
            continue
        for f in FINGERS:
            end = lambda b, t: (chamber_at(b, inner*flat, t), chamber_at(b, outer*flat, t))
            band(p, "slate", y, [end(f, notch)]+[(chamber_at(f+3.75+7.5*i, inner), chamber_at(f+3.75+7.5*i, outer)) for i in range(12)]+[end(f+90, -notch)])
    discs(p, -90, True)
    for s in (1, -1):
        p.prism("slate", [(-.16, -.40), (.16, -.40), (.09, -.125), (-.09, -.125)], "x", *sorted((s*.545, s*.562)))
        box(p, "slate", (s*.562, s*.582), (.119, .130), (-.012, .012))
    for y0 in (-.418, -.399, -.380):
        v = [(-.02, 0), (0, .015), (.02, 0), (.02, .006), (0, .021), (-.02, .006)]
        if on("chevron_down") and y0 == -.399:
            v = [(x, .021-y) for x, y in v]
        p.prism("marking", [(x, y0+y) for x, y in v], "z", .5525, .557)
    for f in FINGERS:
        with p.frame(rot(Y, f)):
            for y, t0, t1, shank in ((-.340, .024, .036, (-.360, -.340)), (-.440, .032, .044, (-.440, -.420))):
                turn(p, "steel", (.545, y, -t1-.0015), Z, 2*t1+.003, .009, 16)
                for s in (1, -1):
                    turn(p, "slate", (.545, y, s*t0), (0, 0, s), t1-t0, .015, 16)
                    box(p, "slate", (.530, .550), shank, (s*t0, s*t1))
                    if not (on("no_lug_stripe") and s < 0 and f == FINGERS[0]):
                        box(p, "stripe", (.558, .561), (y-.003, y+.003), (s*(t0+.001), s*(t1-.001)))
                if not (on("no_drive") and f == FINGERS[0]):
                    turn(p, "graphite", (.545, y, t1-.001), Z, .040, .015, 16)
    for b in (11.25, 101.25, 191.25, 281.25):
        if not (on("missing_foot") and b == 101.25):
            with p.frame(rot(Y, b)):
                box(p, "rubber", (.530, .5557), (-.460, -.424), (-.020, .020))
    if on("cheek_wide"):
        box(p, "slate", (.560, .5875), (-.24, -.20), (-.02, .02))
    if on("inside_radius"):
        box(p, "slate", (-.02, .02), (-.41, -.37), (.521, .540))
    if on("notch_filled"):
        with p.frame(rot(Y, 146.25)):
            box(p, "slate", (.525, .535), (-.381, -.356), (-.026, .026))
    if on("drive_in_finger_way"):
        # A web over the upper fingers' way out, above the notch the still check looks into.
        with p.frame(rot(Y, FINGERS[0])):
            box(p, "graphite", (.530, .540), (-.358, -.270), (.026, .034))
            box(p, "graphite", (.515, .540), (-.290, -.270), (-.005, .030))
    if on("heavy_collar"):
        for f in FINGERS:
            band(p, "slate", (-.40, -.15), [(chamber_at(b, .555), chamber_at(b, .583)) for b in steps(f+10, f+80, 5)])
    obj("Collar", p)


def fingers():
    p = Part()
    turn(p, "yellow", (0, 0, -.022), Z, .044, .016, 48, .0085 if on("eye_tight") else .0095)
    p.prism("yellow", [(-.068, -.034), (-.040, -.034), (-.012, -.012), (-.012, 0), (-.040, -.004), (-.068, -.018)], "z", -.021, .021)
    box(p, "worn", (-.072 if on("finger_long") else -.069, -.040), (-.035, -.030), (-.012, .012))
    if not on("no_eye_stripe"):
        box(p, "stripe", (.012, .0163), (-.003, .003), (-.018, .018))
    obj("Upper", p)

    p = Part()
    turn(p, "yellow", (0, 0, -.030), Z, .060, .016, 48, .0095)
    box(p, "yellow", (-.099, -.012), (.004, .034), (-.029, .029))
    for s in (1, -1):
        if on("sole_tilted"):
            p.prism("worn", [(-.101, .028), (-.045, .028), (-.045, .0325), (-.101, .035)], "z", *sorted((s*.016, s*.028)))
        else:
            box(p, "worn", (-.101, -.045), (.028, .035), (s*.016, s*.028))
        box(p, "worn", (-.120, -.100), (.004, .056), (s*.016, s*.030))
    if on("between_tines"):
        box(p, "worn", (-.112, -.104), (.010, .020), (-.018, .018))
    box(p, "stripe", (.012, .0163), (-.003, .003), (-.027, .027))
    obj("Lower", p)


# ---------------------------------------------------------------- the rings' frame

def ring_collar():
    p = Part()
    flat = cos(radians(3.75))

    def station(b, inner=None):
        mid = (floor(b/7.5)+.5)*7.5
        k = flat/cos(radians(b-mid))
        return (ring_at(b, inner or .5552*k), ring_at(b, .580*k))

    rows = [station(151)]
    marks = [(7.5*i, None) for i in range(21, 64) if all(abs((7.5*i-h+180) % 360-180) > 2.2 for h in HOOKS)]
    for h in HOOKS:                                               # a relief behind each sleeve's lining
        h += 360 if h < 151 else 0
        marks += [(h-2, None), (h-1.7, .5554), (h+1.7, .5554), (h+2, None)]
    rows += [station(b, r) for b, r in sorted(marks, key=lambda m: m[0]) if 151 < b < 479]
    rows.append(station(479))
    band(p, "slate", (-.050, .020), rows)
    top = .145 if on("arch_low") else .150
    band(p, "slate", (.085, top), [(ring_at(b, .556), ring_at(b, .600)) for b in steps(113, 157, 5.5)])
    for a in (113, 151):
        band(p, "slate", (-.040, .086), [(ring_at(b, .556), ring_at(b, .600)) for b in (a, a+3, a+6)])
    discs(p, -98.85, False)
    for h in HOOKS:
        x, z = ring_at(h, .542)
        turn(p, "steel" if on("sleeve_steel") and h == HOOKS[0] else "bronze", (x, -.050, z), Y, .070, .0135, 32, .0125)
    for b in (20, 108, 200, 290):
        with p.frame(move(0, 0, .040) @ rot(Y, b-90)):
            low = -.212 if on("foot_short") and b == 200 else -.215
            box(p, "slate", (.557, .578), (low+.006, -.049), (-.018, .018))
            box(p, "rubber", (.556, .5797), (low, low+.007), (-.020, .020))
    if on("gap_filled"):
        band(p, "slate", (.060, .086), [(ring_at(b, .565), ring_at(b, .585)) for b in (133, 137)])
    if on("hook_swing_blocked"):
        band(p, "slate", (-.205, -.049), [(ring_at(b, .556), ring_at(b, .575)) for b in (93, 95)])
    obj("Collar", p)


def hook_and_tooth():
    p = Part()
    turn(p, "yellow", (0, -.036, 0), Y, .056, .012, 32)
    turn(p, "steel", (0, .020, 0), Y, .090, .012, 32)
    turn(p, "stripe", (0, .110, 0), Y, .060, .012, 32)
    turn(p, "steel", (0, .170, 0), Y, .170, .0105 if on("shaft_thin") else .012, 32)
    turn(p, "steel", (0, .340, 0), Y, .010, .0115, 32)
    box(p, "yellow", (-.104, -.006), (-.036, -.002), (-.012, .012))
    box(p, "steel", (-.068, -.052), (-.010, -.002 if on("heel_shallow") else 0), (-.010, .010))
    box(p, "yellow", (-.104, -.083), (-.036, .109), (-.012, .012))
    for s in (1, -1):
        box(p, "yellow", (-.104, -.083), (.108, .145), (s*.0102, s*.012))
    if on("slot_shut"):
        box(p, "yellow", (-.104, -.098), (.108, .130), (-.011, .011))
    obj("Hook", p)
    p = Part()
    box(p, "steel", (-.090, -.065 if on("tooth_short") else -.063), (.110, .150), (-.010, .010))
    if on("too_many_triangles"):
        turn(p, "steel", (-.085, .130, 0), X, .010, .006, 24)
    o = obj("Tooth", p)
    if on("open_solid"):
        bm = kit.bmesh.new()
        bm.from_mesh(o.data)
        bm.faces.ensure_lookup_table()
        side = max(bm.faces, key=lambda f: -f.calc_center_median()[1])      # a face the flat rules don't look at
        kit.bmesh.ops.delete(bm, geom=[side], context="FACES_ONLY")
        bm.to_mesh(o.data)
        bm.free()


# ---------------------------------------------------------------- the pad and the marks

def pad():
    p = Part()
    box(p, "slate", (-.040, .022), (0, .016), (-.032, .032))
    for x, z in ((-.030, .023), (-.030, -.023)):
        p.hexa("lamp" if on("forbidden_paint") else "steel", (x, .016, z), Y, .005, .004)
    turn(p, "yellow", (0, .015, 0), Y, .110, .011)
    turn(p, "steel", (0, .124, 0), Y, .010, .016)
    turn(p, "rubber", (0, .133, 0), Y, .004 if on("pad_low") else .007, .008)
    if on("floating_solid"):
        box(p, "slate", (-.024, -.018), (.030, .036), (-.003, .003))
    obj("Pad", p, at=(.002, 0, 0) if on("moved_origin") else (0, 0, 0))


def marks():
    two = [(-.0185, -.005), (.005, .0185)]
    for name, bearing, bars in (("Mark_1", -11.25, two if on("mark1_two_bars") else [(-.018, .018)]), ("Mark_2", 191.25, two)):
        p = Part()
        if on("mark_wrong_bearing") and name == "Mark_2":
            bearing = 180
        proud = .002 if on("mark_thick") and name == "Mark_2" else .0003
        out, high = .47763+proud, .015+proud
        with p.frame(rot(Y, bearing)):
            for bar in bars:
                p.prism("marking", [(.47763, .001), (out, .001), (out, high), (.4632, high), (.4632, .015), (.47763, .015)], "z", *bar)
        obj(name, p)


FILES = {"frame_hanger": [hanger], "frame_rim": [rim_collar, fingers], "frame_ring": [ring_collar, hook_and_tooth],
         "guide_pad": [pad], "flare_marks": [marks]}


def build(folder, file):
    kit.reset()
    kit.OUT = folder
    for part in FILES[file]:
        part()
    kit.bpy.context.view_layer.update()
    kit.export(file)


def main():
    global FAULT
    args = sys.argv[sys.argv.index("--")+1:]
    folder, names = Path(args[0]).resolve(), args[1:]
    if names == ["all"]:
        names = list(FAULTS)
    folder.mkdir(parents=True, exist_ok=True)
    for file in FILES:
        build(folder, file)
    for name in names:
        FAULT, touched = name, FAULTS[name][0]
        (folder/name).mkdir(exist_ok=True)
        for file in FILES:
            if file != touched:
                shutil.copy(folder/(file+".glb"), folder/name/(file+".glb"))
        build(folder/name, touched)
    if names:
        (folder/"faults.json").write_text(json.dumps({n: FAULTS[n][1:] for n in names}, indent=1))


if __name__ == "__main__":
    main()
