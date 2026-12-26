"""Both side-entry lifts, in metres and Godot axes. From the repository root:

blender -b --factory-startup --python-exit-code 1 --python models/workshop/lifts.py

The fixed kit is local to the lift. Car and carriage meshes are local to their
respective AnimatableBody3Ds. Each gate replaces the visual at its centre,
including the current visibility switch. No new motion, keys or collision.
The shelf and both jaw pieces use their current local centres. Scale ONLY
the upright in Y to the jaw height. See assemble() for all the mount points.
"""
import json
import sys
from math import ceil, cos, sin, pi
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import workshop as w

kit, Part, move, rot = w.kit, w.Part, w.move, w.rot
kit.OUT = HERE / "output"
layout = json.loads((w.ROOT / "game/workshop/assets/workshop-layout.json").read_text())["workshop"]
lifts = layout["elevators"]
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
SIGNS = (-1, 1)


def tube(p, path, radius=.024, bend=.085, paint="yellow"):
    p.sweep(paint, kit.fillet(path, bend), radius, 10)


def screen(p, half, low, high):
    """Welded diamond wires, two layers each terminated on the inside of the frame."""
    for sign in SIGNS:
        for i in range(ceil((2*half+high-low)/.103)):
            start = -half+i*.103
            a, b = max(-half, start-high+low), min(half, start)
            if b-a > .01:
                p.rod("graphite", (sign*a, low+start-a, sign*.003),
                      (sign*b, low+start-b, sign*.003), .0032, 4, False)


def gate_frame(p,width):
    r = width/2-.046
    tube(p, [(-r, -.492, 0), (-r, .524, 0), (r, .524, 0), (r, -.492, 0)])
    p.box("slate", (0, -.478, 0), (2*r+.046, .156, .033), .005)
    p.box("yellow", (0, -.410, 0), (2*r, .035, .042), .003)
    p.rod("ochre", (-r, .055, 0), (r, .055, 0), .014)
    screen(p, r-.011, -.397, .506)
    # Twin knuckles, exposed pin and a hooked keeper on the opposite stile.
    for y in (-.285, .36):
        p.box("deep_slate", (-r-.009, y, 0), (.054, .116, .054), .006)
        for offset in (-.052, .011):
            p.rod("steel", (-r-.026, y+offset, 0), (-r-.026, y+offset+.044, 0), .019)
        p.rod("graphite", (-r-.026, y-.070, 0), (-r-.026, y+.070, 0), .010)
    p.box("deep_slate", (r-.024, .337, 0), (.102, .106, .055), .007)
    p.prism("steel", [(r-.12,.33), (r+.044,.33), (r+.044,.365),
                      (r+.018,.35), (r-.12,.35)], "z", -.017, .017)
    p.rod("rubber", (r-.167,.34,0), (r-.09,.34,0), .020)
    for sign in SIGNS:
        p.bolt((r-.04, .337, sign*.027), (0, 0, sign), .010, .0025)


def gate(width, side=False):
    p = Part()
    # Bake in Godot axes before the kit converts to Blender coordinates.
    with p.frame(rot(Y,-90 if side else 0)):
        gate_frame(p,width)
    return p


def car(d):
    p = Part()
    a, b = (v/2 for v in d["size"])
    # Return folds under the sill, joists and three inset anti-slip pans.
    p.box("deep_slate", (0,-.074,0), (2*a-.044,.068,2*b-.044), .012)
    bay = (2*a-.068)/3
    for i in (-1, 0, 1):
        p.box("deck", (i*bay,-.022,0), (bay-.004,.040,2*b-.068), .003)
        for j in range(-10,11):
            for k in SIGNS:
                with p.frame(move(i*bay+k*.185,-.003,j*.114) @ rot(Y, k*12)):
                    p.box("slate", (0,0,0), (.28,.006,.009))
    for x in (-.87, 0, .87):
        p.box("slate", (x,-.110,0), (.087,.020,2*b-.04), .003)
    for sign in SIGNS:
        p.box("slate", (0,-.060,sign*(b-.016)), (2*a,.120,.032), .005)
        # 3 mm behind the yellow sill: shared faces flicker.
        p.box("slate", (sign*(a-.019),-.0615,0), (.032,.117,2*b-.064), .004)
        p.box("yellow", (sign*(a-.018),-.029,0), (.036,.058,d["door_width"]), .003)
        for offset in (-1.13,-.82,.82,1.13):
            p.bolt((sign*(a-.004),-.065,offset), (sign,0,0), .012, .004)
    x, z = a-.04, b-.04
    p.rod("yellow", (-x,1.05,-z), (x,1.05,-z), .027)
    for s in SIGNS:
        for end in SIGNS:
            u = end*(d["door_width"]/2+.029)
            tube(p, [(s*x,.02,end*z), (s*x,1.05,end*z), (s*x,1.05,u), (s*x,.022,u)])
            for v in (end*z, u):
                p.lathe("deep_slate", (s*x,0,v), Y, [(0,.029),(.092,.029),(.098,.025)])
                p.bolt((s*x,.05,v), (s,0,0), .009, .033)
            with p.frame(move(s*x,0,end*(abs(u)+z)/2) @ rot(Y,90)):
                screen(p, (z-abs(u))/2-.012, .101, 1.03)
                p.box("ochre", (0,.059,0), (z-abs(u),.114,.021), .003)
    with p.frame(move(0,0,-z)):
        screen(p, x-.012, .105, 1.032)
        p.box("ochre", (0,.060,0), (2*x,.116,.018), .003)
    # Leave the car panel and all caps to control_finish.gd.
    x, y, z = d["panel_position"]
    with p.frame(move(x,0,z)):
        # Slotted channel, return flanges, folded shelf and two pressed webs.
        h = y-.26
        p.box("deep_slate",(0,.016,0),(.176,.032,.142),.005)
        # Seat the channel inside both plates without reaching either outer face.
        p.box("slate",(0,h/2,-.030),(.084,h-.004,.014),.002)
        for side in SIGNS:
            p.box("slate",(side*.037,h/2,.004),(.011,h-.004,.061),.002)
            p.box("steel",(side*.031,h/2,.032),(.016,h-.004,.007))
            p.prism("slate",[(side*.037,h-.135),(side*.121,h-.018),
                              (side*.037,h-.018)],"z",-.032,.027,.003)
            for off in SIGNS:
                p.bolt((side*.066,.032,off*.044),Y,.012,.009)
        p.box("deep_slate",(0,h-.009,0),(.27,.018,.111),.003)
        tube(p,[(0,.020,.014),(0,.53,.014),(-.012,.65,.024),
                (-.012,h-.018,.024)],.012,.033,"rubber")
        for j in (.19,.53,.73):
            p.box("steel",(0,j,.035),(.068,.020,.008),.002)
    for x,z in d["guide_positions"]:
        s = -1 if x>0 else 1
        with p.frame(move(x,0,z)):
            # Inboard cheek slides on the projecting blade. Keep the rack centre free.
            p.box("slate", (s*.092,.4,-.080), (.030,.8,.182), .005)
            p.box("bronze", (s*.073,.4,-.109), (.008,.787,.052), .001)
            # The band overhangs the cheek by 4 and 2 mm. Start it 6 mm up
            # so neither lower 45-degree bevel shares the cheek's plane.
            for h in (.046,.748):
                p.box("yellow", (s*.091,h,-.080), (.036,.080,.196), .005)
                for off in (-.132,-.030):
                    p.bolt((s*.109,h,off), (s,0,0), .009,.004)
            # A dog-leg shoe reaches the car's corner from either guide orientation.
            reach = abs(x)-a+.028
            edge = -.08*z
            p.box("deep_slate", (s*(reach+.102)/2,.125,edge),
                  (reach-.102,.214,.110), .009)
            p.box("slate", (s*.122,.125,edge/2), (.044,.194,abs(edge)+.042), .006)
    return p


def guide(p, top, out):
    # Folded web, two bright roller tracks, toothed rack and a recessed
    # twin-link cable chain down the back. No cap across the open guide.
    p.box("deep_slate", (0,top/2,.024), (.088,top,.048), .004)
    # Stagger the three end faces within the sole and head. The track
    # keeps its 50 mm running face and covers both rollers at both stops.
    for sign in SIGNS:
        end = .046 if sign==out else .068
        p.box("slate", (sign*.042,top/2,(end-.075)/2), (.012,top-.002,end+.075), .002)
        p.box("steel", (sign*.041,top/2,-.048), (.018,top-.006,.032), .002)
    p.box("graphite", (0,top/2,-.038), (.04,top-.2,.080))
    for i in range(round((top-.2)/.050)):
        y = .10+(i+.5)*.050
        p.prism("steel", [(-.077,y-.017),(-.10,y-.010),(-.10,y+.010),
                          (-.077,y+.017)], "x", -.019,.019)
    # Leave the 72 mm return channel clear. The game routes the articulated
    # cable carrier between the mid-height feed and the moving motor.
    for sign in SIGNS:
        if sign!=out:
            p.box("steel",(sign*.033,top/2,.066),(.006,top-.006,.008))
    for h in (4.05,8.05,10.15,12.05,16.05,20.10):
        for sign in SIGNS:
            # Leave the head proud of its joint and the rear web clear.
            p.box("slate",(sign*.041,h,.024),(.014,.181,.041),.002)
            for delta in (-.059,.059):
                p.bolt((sign*.045,h+delta,.023),(sign,0,0),.012,.005)
    # The rack stops short of the pinion. Elastomer stop on the base,
    # 12 mm below the gear casing at bottom dead centre.
    p.lathe("deep_slate",(0,.05,-.20),Y,[(0,.042),(.029,.042),(.04,.030),(.14,.030)])
    p.lathe("rubber",(0,.19,-.20),Y,[(0,.037),(.043,.037),(.050,.031)])
    p.box("deep_slate", (0,.025,0), (.14,.05,.55), .005)
    for sign in SIGNS:
        p.bolt((0,.05,sign*.244), Y, .021,.018)
        p.prism("slate", [(sign*.055,.05),(sign*.165,.05),(sign*.055,.20)], "x", -.01,.01)


def carriage(x,z):
    p = Part()
    with p.frame(move(x,0,z)):
        for s in SIGNS:
            # Track face at +/-50 mm. Two rollers per track and a flanged axle.
            for h in (-.139,.14):
                p.lathe("steel", (s*.063,h,-.071), Z,
                        [(0,.013),(.035,.013),(.035,.010),(.042,.010)], 10)
            p.box("deep_slate",(s*.062,.006,-.098),(.014,.386,.055),.003)
            p.box("steel",(s*.061,.35,-.109),(.014,.70,.054),.003)
        p.box("slate", (0,.35,-.124), (.112,.70,.028), .003)
        # Enclosed rack drive, reduction cover, hub and finned motor.
        p.lathe("yellow", (-.049,0,-.20), X,
                [(0,.080),(.009,.098),(.089,.098),(.098,.080)], 20)
        for s in SIGNS:
            p.lathe("deep_slate", (s*.048,0,-.20), (s,0,0),
                    [(0,.076),(.008,.076),(.012,.060),(.012,.035),(.019,.035)], 16)
            p.bolt((s*.067,0,-.20), (s,0,0), .021,.005)
        p.lathe("graphite",(0,.065,-.214),Y,
                [(0,.049),(.038,.049),(.045,.038),(.117,.038),(.132,.026)])
        for i in range(5):
            p.rod("slate",(0,.112+i*.014,-.214),(0,.118+i*.014,-.214),.047,12)
        # Cut the roller faces bright and bring the lead around the free
        # cheek opposite the car, into the moving leg of the cable carrier.
        out = 1 if x>0 else -1
        for h in (-.139,.14):
            p.lathe("bronze",(out*.063,h,-.030),Z,[(0,.011),(.008,.011)],12)
            p.bolt((out*.063,h,-.022),Z,.008,.004)
        tube(p, [(out*.033,.167,-.214),(out*.087,.167,-.214),
                 (out*.087,.063,-.16),(out*.087,.063,.059),
                 (out*.018,.063,.059)],.008,.025,"rubber")
        p.box("graphite",(out*.076,.063,.059),(.041,.030,.020),.004)
    return p


def fixed(name, d):
    p = Part()
    for x,z in d["guide_positions"]:
        with p.frame(move(x,0,z)):
            guide(p,d["guide_top"],1 if x>0 else -1)
        # Tie to actual framing only. The isolated front-left upright has
        # no adjacent beam within its shaft and bears on the sole alone.
        if name == "right":
            with p.frame(move(x,20.156,z)):
                p.box("deep_slate",(-.099,0,.025),(.098,.062,.061),.003)
                p.box("slate",(-.141,0,.025),(.018,.086,.107),.002)
                for dy in (-.029,.029):
                    p.bolt((-.132,dy,.025),X,.010,.006)
        elif z>0:
            for y in (8.05,20.10):
                p.box("steel",(x,y,z+.069),(.080,.138,.002))
    for i, post in enumerate(d["call_posts"]):
        if not post:  # Slice 5's call box bolts directly to the guide here.
            continue
        level = d["levels"][i]
        bottom = level if i else 0
        h = level+.85-bottom
        with p.frame(move(post[0],bottom,post[1])):
            p.box("slate",(0,h/2,0),(.064,h-.004,.064),.009)
            for y in (.035,h-.032):
                p.box("deep_slate",(0,y,0),(.080,.064,.076),.004)
                p.bolt((0,y,-.034),(0,0,-1),.010,.006)
            p.rod("rubber",(0,.056,-.032),(0,h-.056,-.032),.007)
    # Side-entry wedge follows the actual ramp hull. Stop each landing at its
    # authored edge, retaining even the right lift's short middle bridge.
    inner, half = d["size"][0]/2, d["door_width"]/2
    stop, side = d["levels"][0], d["door_sides"][0]
    edge = side*inner
    # Press-brake returns on two triangular stringers. The sloping tread
    # and every rib terminate on or below the original wedge plane.
    def point(t, drop=0):
        return edge+side*t, stop*(1-t/1.2)-drop
    p.prism("deck",[point(0,.004),point(1.2),point(1.064,.017),point(0,.017)],
            "z",-half,half,.001)
    for sign in SIGNS:
        z = sign*(half-.035)
        p.prism("slate",[point(0,.017),point(.94,.017),(edge+side*.94,.01),(edge,.01)],
                "z",z-.014,z+.014,.003)
        p.box("deep_slate",(edge+side*.475,.005,z),(.95,.01,.068),.002)
        for t in (.08,.7):
            p.bolt((edge+side*t,.01,z-sign*.024),Y,.009,.007)
    for i in range(1,12):
        t = i*.10
        p.prism("slate",[point(t-.011,.005),point(t),point(t+.011,.005)],
                "z",-.696,.696)
    for row in layout["solids"]:
        if not row["id"].startswith(f"lift_{name}_") or not row["id"].endswith("_landing_floor"):
            continue
        x,y,z = [v-base for v,base in zip(row["position"],d["origin"])]
        a,b,c = row["size"]
        s = 1 if x>0 else -1
        assert abs(abs(x)-a/2-inner-.02)<1e-5
        with p.frame(move(x,y,z)):
            p.box("deep_slate",(0,-b/2+.009,0),(a,.018,c),.002)
            for end in SIGNS:
                # The inner return fits behind the yellow fold. Retain the
                # inside bolt plane as well as the full outer landing edge.
                inset = .002 if end == -s else 0
                p.box("slate",(end*(a/2-.009-inset/2),-.006,0),(.018-inset,b-.048,c-.016),.002)
                for off in (-.71,-.38,0,.38,.71):
                    p.bolt((end*(a/2-.018),0,off),(-end,0,0),.012,.008)
            p.box("deck",(s*.0015,b/2-.017,0),(a-.003,.026,c-.004),.002)
            p.box("yellow",(-s*(a/2-.014),b/2-.019,0),(.028,.038,c),.002)
            for i in range(-10,11):
                p.box("slate",(s*.014,b/2-.002,i*.069),(a-.040,.004,.012))
    return p


def shelf(d):
    p = Part()
    a,b,c = [v/2 for v in d["size"]]
    p.box("slate",(0,-.004,0),(2*a,2*b-.008,2*c),.008)
    p.box("rubber",(0,b-.004,0),(2*a-.022,.008,2*c-.022),.002)
    for s in SIGNS:
        x = s*(a-.12)
        for sign in SIGNS:
            p.prism("deep_slate", [(-.11,-.6),(.11,-.6),(.06,-.24),
                                   (.12,-b),(-.12,-b),(-.06,-.24)],
                    "x", x+sign*.029-.006,x+sign*.029+.006,.002)
        p.box("slate",(x,-.319,0),(.056,.558,.016))
        p.box("deep_slate",(x,-.595,0),(.070,.010,.24))
        for off in SIGNS:
            p.bolt((x,-.59,off*.076),Y)
    return p


def jaw(pad):
    p = Part()
    if pad:
        p.box("ochre",(0,0,0),(.05,.035,.074),.004)
        for s in SIGNS:
            p.box("rubber",(0,0,s*.04),(.043,.030,.010),.002)
    else:
        p.box("steel",(0,0,0),(.035,1,.035),.003)
    return p


def check_layout():
    for name,d in lifts.items():
        assert d["size"] == [2.6,2.6] and d["levels"] == [.15,8.4,20.6]
        assert d["door_width"] == 1.5 and d["door_center_z"] == d["yaw_degrees"] == 0
        assert d["side_doors"] and len(d["guide_positions"]) == 2
        assert d["shelf"]["size"] == [1.5,.08,.4] and d["shelf"]["yaw_degrees"] == 0
        assert d["guide_top"] == 20.2 and d["door_sides"] == [1,1,1 if name=="left" else -1]
        # Sliding blade overlaps the sleeve at both extremes and throughout
        # the stroke. The last 600 mm of deck rise are above the shoe origin.
        for y in (*d["levels"], d["guide_top"]-.4):
            shoe = min(y+.2,d["guide_top"]-.2)
            assert min(y+.8,shoe+.7)-max(y,shoe) >= .099
            assert .193 <= shoe <= d["guide_top"]-.2


def export(name, build, *args):
    kit.reset()
    model = w.obj(name,build(*args))
    w.bpy.context.view_layer.update()
    if name in {"lift_side","lift_rear"}:
        # Blender bounding boxes are X, -Z, Y. Keep the centres of the
        # game's visual children and leave the hinge-side gap open.
        h = (.03,.7375,.56) if name == "lift_side" else (1.2275,.03,.56)
        for j,r in enumerate(h):
            ends = [v[j] for v in model.bound_box]
            assert -r-.0001 <= min(ends) < -r+.010 and r-.016 < max(ends) <= r+.0001, (name,j,ends)
    print(name,kit.triangles(),"triangles")
    kit.export(name)


def preview_chain(d, shoe):
    """The game instances these links in the channel. Draw the same bend here."""
    p = Part()
    radius = .018
    bend = (shoe+.063+10.15+pi*radius-204*.05)/2
    for x,z in d["guide_positions"]:
        sign = 1 if x>0 else -1
        for i in range(204):
            t = (i+.5)*.05-(10.15-bend)
            angle = min(pi,max(0,t/radius))
            y = bend-radius*sin(angle)+max(-t,t-pi*radius,0)
            with p.frame(move(x-sign*radius*cos(angle),y,z+.059) @ rot(Z,sign*angle*180/pi)):
                p.box("graphite",(0,0,0),(.016,.046,.016))
    me = w.bpy.data.meshes.new("Cable carrier")
    p.bm.normal_update()
    p.bm.to_mesh(me)
    me.materials.append(w._draw["mat"]("ctx24282d","24282d"))
    w.bpy.context.scene.collection.objects.link(w.bpy.data.objects.new("Chain",me))


def assemble(name, y):
    """Show the equipment and the articulated chain. The game supplies the control faces."""
    d = lifts[name]
    w._draw["reset"]()
    def place(asset,at=(0,0,0),matrix=None):
        w._place("lift_"+asset,at,kit.OUT,matrix)

    place(name+"_fixed")
    preview_chain(d,min(y+.2,d["guide_top"]-.2))
    place(name+"_car",(0,y,0))
    for i in range(2):
        place(name+"_carriage_"+str(i),(0,min(y+.2,d["guide_top"]-.2),0))
    place("rear",(0,y+.56,1.26))
    opened = 0
    for i,stop in enumerate(d["levels"]):
        s = d["door_sides"][i]
        if y == stop:
            opened = s
    for s in SIGNS:
        if s != opened:
            place("side",(s*1.26,y+.56,0))
    x,h,z = d["shelf"]["position"]
    place("shelf",(x,y+h,z))
    for s in SIGNS:
        for end in SIGNS:
            place("upright",(x+s*.55,y+h+.07,z+end*.185),w.Matrix.Diagonal((1,.06,1,1)))
            place("pad",(x+s*.55,y+h+.10,z+end*.165))


def main():
    check_layout()
    export("lift_side",gate,1.475,True)
    export("lift_rear",gate,2.455)
    export("lift_shelf",shelf,lifts["left"]["shelf"])
    export("lift_upright",jaw,False)
    export("lift_pad",jaw,True)
    for name,d in lifts.items():
        export(f"lift_{name}_fixed",fixed,name,d)
        export(f"lift_{name}_car",car,d)
        for i,(x,z) in enumerate(d["guide_positions"]):
            export(f"lift_{name}_carriage_{i}",carriage,x,z)
    shots = []
    for i,(name,y,eye,at,fov) in enumerate([
            ("left",.15,(4.9,2.35,3.4),(0,.88,0),28),
            ("right",20.6,(-4.9,22.85,3.6),(0,21.2,0),32),
            ("left",1.2,(3.65,2.78,-3.85),(0,1.80,0),29),
            ("right",20.6,(-2.63,20.84,.05),(-1.45,20.34,1.32),39)]):
        assemble(name,y)
        shots.append((w._shot(eye,at,fov,(960,640)),(960*(i%2),640*(i//2))))
    w._board(shots,(1920,1280),kit.OUT/"lifts.jpg")


if __name__ == "__main__":
    main()
