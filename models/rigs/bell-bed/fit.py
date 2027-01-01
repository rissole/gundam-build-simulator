"""Check the saved Blender scene and exported rig against the room and yoke.

blender -b models/rigs/bell-bed/bell-bed.blend --python-exit-code 1 \
  -P models/rigs/bell-bed/fit.py [-- path/to/bell-turnover.glb]

Uses the rig control hierarchy, including the real moving head and foot nodes.
"""
import json
from math import cos, radians, sin
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ASSETS = ROOT/"game/workshop/assets"
sys.path[:0] = [str(HERE), str(ROOT/"game/workshop/tools")]
import layout as bed
import glb_io

YOKE = (Path(sys.argv[sys.argv.index("--")+1]) if "--" in sys.argv
        else HERE.parent/"bell-turnover/bell-turnover.glb")
TOL = .000002
C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]])
I = np.eye(3)
ZERO = np.zeros(3)
X, Y, Z = I
lines = ["# Bell bed fit", "Metres in workshop X, Y up, Z south. Checks use the GLBs."]


def note(message):
    lines.append(message)
    print(message)


def rotation(axis, deg):
    a = radians(deg)
    r = np.array([[1, 0, 0], [0, cos(a), -sin(a)], [0, sin(a), cos(a)]])
    return np.roll(r, (axis, axis), axis=(0, 1))


def quat(values):
    x, y, z, w = values
    v = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return I+2*w*v+2*v@v


def expect(actual, target):
    assert np.allclose(actual, target, rtol=0, atol=TOL), (actual, target)


def rounded(a):
    return np.round(a, 8).tolist()


def extent(v):
    return np.array((v.min(0), v.max(0)))


def bounds(v):
    return " to ".join("("+", ".join(f"{x:.5f}" for x in row)+")" for row in extent(v))


def all_points(cloud, group=None):
    return np.vstack([v for n, v in cloud.items() if group is None or n in group])


class Asset:
    def __init__(self, path, selected=None):
        doc, blob = glb_io.read(path)
        assert not any("uri" in e for k in ("images", "buffers") for e in doc.get(k, []))
        self.local, self.data, self.parent, self.points, self.faces = {}, {}, {}, {}, {}

        def values(i):
            a = doc["accessors"][i]
            v = doc["bufferViews"][a["bufferView"]]
            typ = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]]
            width = {"SCALAR": 1, "VEC3": 3}[a["type"]]
            assert v.get("byteStride", np.dtype(typ).itemsize*width) == np.dtype(typ).itemsize*width
            offset = v.get("byteOffset", 0)+a.get("byteOffset", 0)
            return np.frombuffer(blob, typ, a["count"]*width, offset).reshape(-1, 3)

        def visit(k, parent=None):
            e = doc["nodes"][k]
            name = e["name"]
            if selected is None or name in selected:
                assert name not in self.local and "scale" not in e and "matrix" not in e
                offset = np.array(e.get("translation", ZERO))
                quaternion = e.get("rotation", [0, 0, 0, 1])
                self.local[name] = (quat(quaternion), offset)
                self.parent[name] = parent
                node = self.data[name] = dict(parent=parent, local_position=rounded(offset),
                                               local_xyzw=quaternion)
                if "mesh" in e:
                    vv, ff, j = [], [], 0
                    for primitive in doc["meshes"][e["mesh"]]["primitives"]:
                        assert primitive.get("mode", 4) == 4
                        p = values(primitive["attributes"]["POSITION"]).astype(float)
                        assert np.isfinite(p).all()
                        vv.append(p)
                        ff.append(values(primitive["indices"]).astype(int)+j)
                        j += len(p)
                    self.points[name] = np.vstack(vv)
                    self.faces[name] = np.vstack(ff)
                    node["triangles"] = len(self.faces[name])
            for child in e.get("children", []):
                visit(child, name)

        for i in doc["scenes"][doc["scene"]]["nodes"]:
            visit(i)

    def under(self, root):
        names = {root}
        for n, par in self.parent.items():
            if par in names:
                names.add(n)
        return names

    def pose(self, shifts=None, turns=None, base=(I, ZERO)):
        transforms, cloud = {None: base}, {}
        for n, (basis, origin) in self.local.items():
            parent, p = transforms[self.parent[n]]
            pos = p+parent @ (origin+basis @ shifts.get(n, ZERO) if shifts else origin)
            axis = parent @ basis
            if turns and n in turns:
                axis = axis @ turns[n]
            transforms[n] = (axis, pos)
            if n in self.points:
                cloud[n] = self.points[n] @ axis.T+pos
        return cloud, transforms


rig = Asset(HERE/"bell-bed.glb")
V, W = rig.pose()


def source_check():
    assert set(rig.data) == set(bpy.data.objects.keys())
    assert not bpy.data.libraries and not bpy.data.images
    err = 0
    for name, node in rig.data.items():
        basis, pos = W[name]
        native = np.array(bpy.data.objects[name].matrix_world)
        err = max(err, np.max(abs(native[:3, :]-np.column_stack((C.T @ basis @ C, C.T @ pos)))))
        node["glb_origin"] = rounded(pos)
        if name in V:
            source = bpy.data.objects[name].data
            source.calc_loop_triangles()
            assert len(source.loop_triangles) == node["triangles"], name
            expect(extent(np.array([C @ v.co for v in source.vertices])), extent(rig.points[name]))
    assert err < TOL, err
    note(f"{len(rig.data)} nodes, {len(V)} meshes, {sum(map(len, rig.faces.values()))} triangles. "
         f"Worst source matrix delta {err:.3g}. All mesh bounds and triangle counts match. "
         "No linked libraries, images or external GLB buffers.")


def pose(lift=1., span=1., pins=1., fold=0., retract=0., float_mm=0., empty=0., lower=0., fly=0.):
    # Factors multiply deltas from the as-exported transforms. The two
    # opening stages must collapse before folding the upright.
    moves, turns = {}, {}

    def move(n, state, v, amount):
        moves[n] = moves.get(n, ZERO) + np.asarray(v)*amount
        rig.data[n].setdefault("translate", {})[state] = rounded(v)

    def turn(n, state, axis, degrees, amount):
        turns[n] = rotation(axis, degrees*amount)
        rig.data[n]["rotate"] = dict(state=state, axis=rounded(I[axis]), degrees=degrees)

    move("Lift", "park", -bed.LIFT*Y, 1-lift)
    move("RiseCap", "press", -.0105*Y, 0)
    move("Crossbar", "collapse", -.300*X, 1-span)
    move("BarPins", "unpin", -.028*Z, 1-pins)
    for half, sign in bed.HALF.items():
        for j in range(1, 4):
            move(f"Bar_{half}{j}", "collapse", -sign*bed.BAR_STEP*j*Z, 1-span)
        move("Keys_"+half, "unpin", -.019*Y, 1-pins)
        for s in bed.SIGN:
            key = s+half
            move("Head_"+key, "collapse", bed.PARK[half]*Z, 1-span)
            move("Foot_"+key, "collapse", bed.PARK[half]*Z, 1-span)
            move("Foot_"+key, "leg", -.59871*Y, fly)
            for j in range(1, 4):
                move(f"Tie_{key}{j}", "collapse", -sign*bed.TIE_STEP*j*Z, 1-span)
    # The last 15% of closure drives the pin with the shaft at rest.
    unlatch = min(1., retract/.15)
    retract = max(0., (retract-.15)/.85)
    for s in bed.SIGN:
        move("Carriage_"+s, "lower", -.200*np.array(bed.axes(s)[1]), lower)
        turn("Catch_"+s, "open", 0, 49, retract)
        move("Index_"+s, "unlatch", .014*X, unlatch)
        for i in range(3):
            k = s+str(i)
            _, _, _, angle, _ = bed.station(s, i)
            move("Spring_"+k, "unloaded", .002*Y, empty)
            move("Brake_"+k, "free", .003*X, float_mm)
            move("Dog_"+k, "open", -.010*X, retract)
            turn("Dog_"+k, "fold", 0, angle, fold)
            move("Slide_"+k, "open", -.016*X, retract)
            move("Nose_"+k, "open", -.016*X, retract)
            moves["Nose_"+k] += .001*float_mm*Y
            rig.data["Nose_"+k]["translate"]["lap"] = [0, .001, 0]
            turn("Tread_"+k, "lap", 0, -7200, 0)
            turn("Tyre_"+k, "lap", 1, 35448, 0)
    return rig.pose(moves, turns)


def obstacles():
    room = json.loads((ASSETS/"workshop-layout.json").read_text())["workshop"]
    things = []
    for item in room["models"]:
        if item["model"] not in ("chamber_bed", "bed_stool", "guide_pad", "mallet"):
            continue
        model = Asset(ASSETS/"rig-kit"/(item["model"]+".glb"))
        p = model.points[item["node"]]
        things.append(p @ rotation(1, item["turn"]).T+item["position"])
        if item["node"] == "Clip":
            # MALLET_HOME in chamber_build.gd
            things.append(model.points["Mallet"] @ np.array([[0, 0, -1], [1, 0, 0],
                                                            [0, -1, 0]])+[2.015, .344, 2.662])
    assert len(things) == 33, len(things)
    return np.vstack(things)


def park():
    actual = obstacles()
    low, high = extent(actual)
    closed = dict(span=0, pins=0, fold=1, retract=1, empty=1)
    parked, grips = pose(lift=0, **closed)
    raised, _ = pose(**closed)
    full, _ = pose(pins=0, fold=1, retract=1, empty=1)
    limits = np.array([[.060, 1.200], [4.790, 2.980]])
    for cloud in (parked, raised, full, V):
        box = extent(all_points(cloud))[:, [0, 2]]
        assert (box[0] >= limits[0]-TOL).all() and (box[1] <= limits[1]+TOL).all(), box
    # No lateral movement while rising. Bound each triangle, even in
    # channels batched across the two rails. The floor itself is recessed.
    gap = [1, 1]
    for n, pts in parked.items():
        z = pts[rig.faces[n], 2]
        north = z.mean(axis=1) < 2
        if north.any():
            gap[0] = min(gap[0], low[2]-z[north].max())
        if (~north).any():
            gap[1] = min(gap[1], z[~north].min()-high[2])
        assert min(gap) > 0 and pts[:, 1].max() <= TOL, (n, gap, bounds(pts))
    # Straight crossbar and head strokes have the same minimum height
    # throughout. Only the posts and rams remain below the rail bottom.
    moving = [n for n in full if n not in ("Jacks_N", "Jacks_S", "Lift")]
    clearance = min(all_points(c, moving)[:, 1].min() for c in (raised, full, V))-high[1]
    assert clearance > .020, clearance
    d = np.linalg.norm(grips["RiseHand"][1]-[.40, 1.63, 3.48])
    assert d < 2.35
    note(f"Bed, 30 stool and guide meshes, clip and parked mallet {bounds(actual)}. "
         f"Continuous vertical rise clears the north and south edges by "
         f"{gap[0]*1000:.2f} and {gap[1]*1000:.2f} mm. The extending carriers clear the highest "
         f"stool by {clearance*1000:.2f} mm. Parked {bounds(all_points(parked))}. "
         f"Rise hand {d:.3f} m from the suggested standing eye.")
    note(f"Raised rig {bounds(all_points(V))}. Crossbar overlap "
         f"{1000*(.260-bed.BAR_STEP):.2f} mm per stage. Saddle tie overlap "
         f"{1000*(.200-bed.TIE_STEP):.2f} mm per stage.")


def jack_clearance(parked):
    # Every lift triangle crossing the sleeve at any elevation starts
    # below its top. Bound those whole triangles by a cylinder. For each
    # fixed triangle a radial supporting plane bounds the bore from below.
    lift = parked["Lift"][rig.faces["Lift"]]
    gaps = []
    for half, z in bed.RAIL.items():
        name = "Jacks_"+half
        for x in (.310, 4.540):
            centre = np.array([x, 0, z])
            shell = parked[name][rig.faces[name]]
            shell = shell[flat(shell.mean(1)-centre) < .1]
            radial = (shell-centre)*[1, 0, 1]
            directions = radial/np.linalg.norm(radial, axis=2)[:, :, None]
            normal = directions.min(1)+directions.max(1)
            normal /= np.linalg.norm(normal, axis=1)[:, None]
            bore = (radial*normal[:, None, :]).sum(2).min()
            foot, rim = shell[:, :, 1].min(), shell[:, :, 1].max()
            ram = lift[((lift.max(1) >= centre-.064)[:, [0, 2]] &
                        (lift.min(1) <= centre+.064)[:, [0, 2]]).all(1)]
            below = ram[ram[:, :, 1].min(1) <= rim]
            bottom = below[:, :, 1].min()
            reach = flat(below.reshape(-1, 3)-centre).max()
            gaps.append((bore-reach, bottom-foot, rim-bottom-bed.LIFT))
    radial, bottom, overlap = np.min(gaps, 0)*1000
    assert radial > 2 and bottom > 69 and overlap > 59, gaps
    note(f"All four jacks over the full lift. At least {radial:.2f} mm radial clearance, "
         f"{bottom:.2f} mm to pit bottom and {overlap:.2f} mm engagement at full rise.")


def slide_gap(a, b, start, end, frame=I):
    # Continuous translation. Hold A fixed, sweep every B triangle's
    # bounding box through its full relative stroke. Positive separation
    # on any axis is enough, even with the other two projections crossing.
    left = (start[a] @ frame)[rig.faces[a]]
    right = (start[b] @ frame)[rig.faces[b]]
    da, db = end[a]-start[a], end[b]-start[b]
    expect(da, da[0])
    expect(db, db[0])
    delta = (db[0]-da[0]) @ frame
    lo = right.min(1)+np.minimum(0, delta)
    hi = right.max(1)+np.maximum(0, delta)
    gap = 1.
    for low, high in zip(left.min(1), left.max(1)):
        gap = min(gap, np.maximum(low-hi, lo-high).max(1).min())
    assert gap > TOL, (a, b, gap)
    return gap


def guides():
    stowed, _ = pose(span=0, pins=0, fold=1, retract=1, empty=1)
    free, _ = pose(pins=0, fold=1, retract=1, empty=1)
    raised, _ = pose(fold=1, retract=1, empty=1)
    jack_clearance(pose(lift=0, span=0, pins=0, fold=1, retract=1, empty=1)[0])
    keys, rails = [], []
    for half in bed.HALF:
        key = "Keys_"+half
        expect(free[key][:, 1].max(), .555)
        expect(raised[key][:, 1].max(), .574)
        for a, b in ((stowed, free), (free, raised)):
            for j in range(1, 4):
                rails.append(slide_gap(key, f"Bar_{half}{j}", a, b))
            for s in bed.SIGN:
                keys.append(slide_gap(key, "Beam_"+s+half, a, b))
    note(f"Through extension and pinning, key clearance at least {min(rails)*1000:.2f} mm "
         f"to the nested bars and {min(keys)*1000:.2f} mm to the saddle cheeks and beams.")

    opened, _ = pose(retract=1)
    lap, _ = pose(float_mm=1)
    gaps = []
    for s in bed.SIGN:
        for i in range(3):
            k = s+str(i)
            frame = W["Spring_"+k][0]
            for a, b in (("Dog", "Slide"), ("Dog", "Nose"), ("Dog", "Tyre"),
                         ("Slide", "Nose"), ("Slide", "Tyre")):
                for c in (opened, lap):
                    gaps.append(slide_gap(a+"_"+k, b+"_"+k, V, c, frame))
    note(f"All six pairs of slideways, tongues and centring rollers through the full "
         f"closing and relief strokes. Minimum triangle box separation {min(gaps)*1000:.3f} mm.")


def catches():
    for f in np.r_[np.linspace(0, .15, 8), np.linspace(.15, 1, 50)]:
        cloud, tr = pose(retract=f)
        for s, sign in bed.SIGN.items():
            pin, lug, stand = "Index_"+s, "Catch_"+s, "Gear_"+s
            trees = {n: BVHTree.FromPolygons(cloud[n], rig.faces[n], all_triangles=True)
                     for n in (pin, lug, stand)}
            for a, b in ((pin, lug), (pin, stand), (lug, stand)):
                assert not trees[a].overlap(trees[b]), (a, b, f)
            # The pin must enter the crank, stay in its fixed guide and
            # leave the lug completely before the shaft can rotate.
            basis, at = tr[pin]
            tip = (at[0]-tr[lug][1][0])*-sign
            expect(basis[:, 0], -sign*X)
            expect(tip, .074+.014*min(f/.15, 1))
            if f == 0:
                # Probe both bored walls on axis and the pierced faces
                # just outside each bore. The lug ends at 83 mm, giving
                # 9 mm insertion and 5 mm withdrawal past the lug.
                along = basis[:, 0]
                for name, start, end in ((lug, -.001, .009), (stand, .012, .030)):
                    centre = at+along*(start+end)/2
                    for ray in (Y, Z, -Y, -Z):
                        gap = trees[name].ray_cast(centre, ray)[3]
                        assert .0055 < gap < .0058, (name, gap)
                    for ray, edge in ((along, start), (-along, end)):
                        hit = trees[name].ray_cast(at+.007*Z+edge*along-.001*ray, ray)[3]
                        expect(hit, .001)
            eye = np.array([2.425+sign, 1.63, 3.48])
            direction = at+.036*basis[:, 0]-eye
            first = min((tree.ray_cast(eye, direction)[3] or 100., n) for n, tree in trees.items())
            assert first[1] == pin, (pin, f, first)
    note("Both bored lugs have 9 mm pin insertion and 5 mm withdrawal clearance. "
         "At eight pin positions and 50 grip angles "
         "the pin, shaft and housing surfaces stay separate and each cap is exposed "
         "from the south operating point.")


def bell():
    reg = json.loads((ASSETS/"boosters/rest/booster-rest.json").read_text())
    selected = {}
    for group in reg["order"]:
        if group["sub"] == "bell" and group["unit"] == 1:
            for uid in group["slots"]:
                item = reg["sources"][uid]
                selected.setdefault(item["model"], []).append(item)
    cloud = []
    for model, sources in selected.items():
        asset = Asset(ROOT/reg["models"][model], {s["node"] for s in sources})
        for source in sources:
            p = asset.points[source["node"]] @ quat(source["quaternion"]).T+source["position"]
            p[:, 1] += 1.530
            if source["family"] == "BP-276":
                p[:, 1] += .006
            cloud.append(p)
    assert len(cloud) == 200
    return np.vstack(cloud)


def flat(v):
    return np.linalg.norm(v[:, [0, 2]], axis=1)


def radius(cloud, s):
    b, at = W["Mouth_"+s]
    return (cloud-at) @ b


def pressures():
    lap, _ = pose(float_mm=1)
    folded, _ = pose(retract=1, fold=1, empty=1)
    for s in bed.SIGN:
        for i in range(3):
            k = s+str(i)
            at, cols, _, _, contact = bed.station(s, i)
            axis = np.array(cols).T
            basis, origin = W["Spring_"+k]
            expect(basis, axis)
            expect(origin, at)

            def local(n, cloud=V):
                return (cloud[n+"_"+k]-at) @ axis

            rim = local("Tread")
            at_face = rim[abs(rim[:, 1]) < TOL]
            expect(extent(at_face[:, 0]), [-.001, .001])
            expect(extent(rim[:, 1]), [-.080, 0])
            expect(local("Tread", folded)[:, 1].max(), .002)
            expect(local("Tyre")[:, 0].max()+.800, contact)
            for cloud, h in ((V, .074), (lap, .075)):
                nose = local("Nose", cloud)
                expect(nose[:, 0].max(), -.058)
                patch = nose[abs(nose[:, 1]-h) < TOL]
                assert patch[:, 0].min() <= -.061 and patch[:, 0].max() >= -.058-TOL
                expect(extent(patch[:, 2]), [-.008, .008])
                # The tongue must never enter the lip underneath the
                # bearing face. Its travel and the axle stay in the bore.
                below = nose[nose[:, 1] < h-TOL]+.800*X
                assert flat(below).max() < .735, (k, flat(below).max())
            expect(local("Brake")[:, 0].min(), .006)
            expect(local("Brake", lap)[:, 0].min(), .009)
    # Sweep the actuators after all three heel rollers are loaded.
    # Use actual radial extent so the far edge accounts for the tangent.
    inside, crown = 0, -1
    for f in np.linspace(0, 1, 19):
        c, _ = pose(retract=1, fold=f)
        for s in bed.SIGN:
            for i in range(3):
                k = s+str(i)
                dog = radius(all_points(c, rig.under("Dog_"+k)), s)
                carrier = "Spring_"+k
                fixed = BVHTree.FromPolygons(c[carrier], rig.faces[carrier], all_triangles=True)
                for name in rig.under("Dog_"+k):
                    moving = BVHTree.FromPolygons(c[name], rig.faces[name], all_triangles=True)
                    assert not fixed.overlap(moving), (name, carrier, f)
                if f == 0:
                    crown = max(crown, flat(dog).max())
                if f == 1:
                    assert dog[:, 1].max() < 0
                inside = max(inside, flat(dog).max())
    assert crown < .710 and inside < .710, (crown, inside)
    note("Six loaded wheel contacts at r800 mm with 2 mm crown and 2 mm spring travel. "
         "Three dogs per side at h1751 mm, relief 1 mm and brake gap 3 mm during proof. "
         f"Closed slides before folding reach r{1000*crown:.2f} mm over the corners. "
         f"At 19 angles the folding dogs clear the forks and stay within r{1000*inside:.2f} mm. "
         "The folded noses and centring rollers clear the tread plane.")


def transport(load):
    lowered, _ = pose(retract=1, fold=1, lower=1, fly=1, empty=1)
    travelling, _ = pose(fly=1)
    room = json.loads((ASSETS/"workshop-layout.json").read_text())["workshop"]
    solids = {p["id"]: p for p in room["solids"]}
    shift = np.array([10.575, 11.00871, 26.57181])
    dx = 100.
    for s in bed.SIGN:
        names = rig.under("Saddle_"+s)
        axis, at = W["Mouth_"+s]
        expect(axis, np.array(bed.axes(s)).T)
        clouds = [all_points(c, names) for c in (V, lowered, travelling)]
        for p in clouds:
            x = np.abs(p[:, 0]-2.425)
            assert x.min() >= .620 and x.max() <= 2.20
            assert p[:, 2].min() >= 1.42819 and p[:, 2].max() <= 2.95819, bounds(p)
        plan = all_points(travelling, names)
        assert plan[:, 2].max() < 2.950
        low = axis[1, 1]
        drift = np.sqrt(1-low*low)
        top = (load[:, 1]*low+flat(load)*drift).max()+at[1]
        bottom = (load[:, 1]*low-flat(load)*drift).min()+at[1]
        assert top < 2.62 and top-plan[:, 1].min() < 2.87
        travel = -.200*axis[:, 1]
        expect(travel, np.array((-11.913, -198.551, 20.869) if s == "R" else
                                (11.929, -198.541, 20.952))*.001)
        crown = max(W["Spring_"+s+str(i)][1][1] for i in range(3))+travel[1]
        retired = all_points(lowered, names)[:, 1].max()
        assert retired < crown+.005
        for half in bed.HALF:
            key = s+half
            base = V["Foot_"+key]
            expect(np.ptp(base[:, [0, 2]], axis=0), [.320, .220])
            expect(base[:, 1].min(), .560)
            foot = lowered["Foot_"+key]+shift
            expect(foot[:, 1].min(), 10.970)
            expect(np.mean(extent(foot), 0)[[0, 2]],
                   [11.12 if s == "L" else 14.88, 28.17181 if half == "N" else 29.37181])
            arm = solids["gantry_arm_"+s.lower()]
            margin = np.array(arm["size"])/2
            expect(foot[:, 1].min(), arm["position"][1]+margin[1])
            assert (abs(foot-arm["position"])[:, [0, 2]] < margin[[0, 2]]).all()
            for k in (0, 1):
                eye = W["Eye_"+key+str(k)][1]
                expect(eye, [2.425+1.345*bed.SIGN[s]+.67*(2*k-1), .62, 2.085-.62*bed.HALF[half]])
                cylinder = (eye-at)*[1, 0, 1]
                length = np.linalg.norm(cylinder)
                projection = cylinder @ axis[:, 1]/length
                dx = min(dx, length-.020-(load[:, 1]*projection+flat(load)).max())
                # The only points inside a vertical finger must be the
                # floor of its blind seat, 37 mm down from the top.
                in_bore = plan[flat(plan-eye) < .020]
                assert len(in_bore) == 0 or in_bore[:, 1].max() <= .583+TOL
        note(f"{s} flights, saddle and extended foot interfaces {bounds(plan)}. Loaded height "
             f"{top-plan[:, 1].min():.4f} m with free seal. Folded and lowered hardware "
             f"{1000*(retired-crown):.2f} mm above highest loaded low tread. Finished bell clears "
             f"retired supports by {1000*(bottom+.100*low-retired):.2f} mm.")
    assert dx > .030
    note(f"Eight Ø40 mm finger axes clear both spinning bells by at least {dx*1000:.2f} mm. "
         "Four foot pads land at y10.970. Guide ends bound straight 200 mm slides.")


def land(load):
    yoke = Asset(YOKE)
    nodes = json.loads(YOKE.with_name("manifest.json").read_text())["nodes"]
    assert set(nodes) == set(yoke.data)
    motion = {n: e["motion"] for n, e in nodes.items() if "motion" in e}
    strokes = {n: m for n, m in motion.items() if m["type"] == "metres"}
    assert set(strokes) == {f"{part}_{i}" for part in ("Guide", "Slide", "Lock", "PadNear", "PadFar")
                            for i in range(4)}
    for s in bed.SIGN:
        axis, at = W["Mouth_"+s]
        yaw, rake, roll = bed.ANGLES[s]
        turns = {}
        for name, angle in dict(Slew=yaw, Rake=rake, Roll=roll, Pinion=-3*yaw, Sector=(roll-180)/2).items():
            vector = motion[name]["axis_local"]
            j = np.argmax(np.abs(vector))
            expect(np.abs(vector), I[j])
            turns[name] = rotation(j, vector[j]*angle)
        pivot = at+.875*axis[:, 1]
        # The entire collar and carried yoke separate from the seats by an
        # inclined plane. The three dogs above that plane lie in the bore.
        nose_names = set().union(*(rig.under(f"Dog_{s}{i}") for i in range(3)))
        base = radius(all_points(V, rig.under("Saddle_"+s)-nose_names), s)
        inside = radius(all_points(V, nose_names), s)
        assert flat(inside).max() < .743
        other = "L" if s == "R" else "R"
        b, p = W["Mouth_"+other]
        lateral = min((((load @ b.T+p)[:, 0]-at[0])*(-bed.SIGN[s])).min(),
                      ((all_points(V, rig.under("Saddle_"+other))[:, 0]-at[0])*(-bed.SIGN[s])).min())
        min_y, min_x = 10, 10
        for phase in np.linspace(0, 3, 13):
            moves = {n: np.array(m["axis_local"])*m["travel"]*np.clip(phase+1-m["order"], 0, 1)
                     for n, m in strokes.items()}
            pts, xform = yoke.pose(moves, turns, (I, pivot))
            expect(xform["Roll"][0], axis)
            relative = radius(all_points(pts), s)
            min_y = min(min_y, relative[:, 1].min()-base[:, 1].max())
            min_x = min(min_x, lateral-((all_points(pts)[:, 0]-at[0])*(-bed.SIGN[s])).max())
            assert np.min(flat(relative[relative[:, 1] < .120])) > .820
            assert all_points(pts)[:, 1].min() > .620
        assert min_y > .015 and min_x > 0, (min_y, min_x)
        note(f"{s} landing with other receiver occupied. Yoke clearance {min_x*1000:.1f} mm "
             f"across X. At 13 poses on the turnover manifest axes the yoke stays at least "
             f"{min_y*1000:.2f} mm above "
             "the heel supports along the inclined axis. Deployed dogs remain inside the collar.")


def rotor_clearance():
    for free, c in ((True, pose(float_mm=1)[0]), (False, pose(empty=1, retract=1, fold=1)[0])):
        for s in bed.SIGN:
            for i in range(3):
                key = s+str(i)
                wheel = "Tread_"+key
                trees = {n: BVHTree.FromPolygons(c[n], rig.faces[n], all_triangles=True)
                         for n in c if n.startswith(("Spring_"+key, "Stand_"+key, "Tread_"+key,
                                                     "Beam_"+s, "Foot_"+s, "Brake_"+key))}
                for n, t in trees.items():
                    if n == wheel or (n.startswith("Brake") and not free):
                        continue
                    assert not trees[wheel].overlap(t), (wheel, n)
    note("All six wheels clear the fork, stand, transom and foot at the loaded and "
         "unloaded positions. The released brake clears each rotor in the loaded pose.")

def main():
    rotor_clearance()
    source_check()
    park()
    guides()
    catches()
    pressures()
    load = bell()
    transport(load)
    land(load)
    manifest = dict(asset="bell-bed.glb", units="metres", basis="workshop, X east, Y up, Z south",
                    rest="Raised, both saddles pinned and loaded, dogs locked, brakes engaged.",
                    motion="Add local translations in the rest basis. Postmultiply local rotations. "
                           "Use fractions of the named states, separately for R and L after landing. "
                           "To open, run unlatch over the first 15%, then open over the last 85%. "
                           "Reverse these phases to close.",
                    nodes=rig.data)
    (HERE/"manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
    note("Model dimensions and motion interfaces only. No physics, rendered inspection or player trial.")
    (HERE/"fit.md").write_text("\n\n".join(lines)+"\n")


main()
