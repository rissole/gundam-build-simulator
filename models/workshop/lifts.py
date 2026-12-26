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
from math import ceil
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
                    p.box("steel", (0,0,0), (.28,.006,.009))
    for x in (-.87, 0, .87):
        p.box("slate", (x,-.110,0), (.087,.020,2*b-.04), .003)
    for sign in SIGNS:
        p.box("slate", (0,-.060,sign*(b-.016)), (2*a,.120,.032), .005)
        p.box("slate", (sign*(a-.016),-.060,0), (.032,.120,2*b-.064), .004)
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
                p.box("ochre", (0,.057,0), (z-abs(u),.114,.021), .003)
    with p.frame(move(0,0,-z)):
        screen(p, x-.012, .105, 1.032)
        p.box("ochre", (0,.058,0), (2*x,.116,.018), .003)
    # Leave the car panel and all caps to control_finish.gd.
    x, y, z = d["panel_position"]
    p.box("slate", (x,(y-.26)/2,z), (.082,y-.26,.082), .008)
    p.box("deep_slate", (x,.024,z), (.156,.048,.144), .006)
    p.box("deep_slate", (x,y-.275,z), (.206,.030,.103), .004)
    for x,z in d["guide_positions"]:
        s = -1 if x>0 else 1
        with p.frame(move(x,0,z)):
            # Inboard cheek slides on the projecting blade. Keep the rack centre free.
            p.box("slate", (s*.092,.4,-.080), (.030,.8,.182), .005)
            p.box("bronze", (s*.073,.4,-.109), (.008,.787,.052), .001)
            for h in (.042,.748):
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


def guide(p, top):
    # Folded web, two bright roller tracks, toothed rack and a recessed
    # twin-link cable chain down the back. No cap across the open guide.
    p.box("deep_slate", (0,top/2,.024), (.088,top,.048), .004)
    for sign in SIGNS:
        p.box("slate", (sign*.043,top/2,.0025), (.014,top,.155), .002)
        p.box("steel", (sign*.041,top/2,-.048), (.018,top,.032), .002)
    p.box("graphite", (0,top/2,-.038), (.04,top-.2,.080))
    for i in range(round((top-.2)/.050)):
        y = .10+(i+.5)*.050
        p.prism("steel", [(-.077,y-.017),(-.10,y-.010),(-.10,y+.010),
                          (-.077,y+.017)], "x", -.019,.019)
    for sign in SIGNS:
        p.rod("rubber", (sign*.013,.12,.057), (sign*.013,top-.02,.057), .009, 6)
    for i in range(int((top-.16)/.125)):
        y = .22+i*.125
        p.box("graphite", (0,y,.070), (.071,.098,.011))
        p.box("slate", (.023*(-1)**i,y+.060,.071), (.013,.032,.014))
    p.box("deep_slate", (0,.025,0), (.14,.05,.55), .005)
    for sign in SIGNS:
        p.bolt((0,.05,sign*.215), Y, .03,.024)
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
            p.box("steel",(s*.061,.35,-.109),(.016,.70,.054),.003)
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
    return p


def fixed(name, d):
    p = Part()
    for x,z in d["guide_positions"]:
        with p.frame(move(x,0,z)):
            guide(p,d["guide_top"])
    for i, post in enumerate(d["call_posts"]):
        if not post:  # Slice 5's call box bolts directly to the guide here.
            continue
        level = d["levels"][i]
        bottom = level if i else 0
        h = level+.85-bottom
        with p.frame(move(post[0],bottom,post[1])):
            p.box("slate",(0,h/2,0),(.064,h,.064),.009)
            for y in (.035,h-.032):
                p.box("deep_slate",(0,y,0),(.080,.064,.080),.004)
                p.bolt((0,y,-.034),(0,0,-1),.010,.006)
            p.rod("rubber",(0,.056,-.032),(0,h-.056,-.032),.007)
    # Side-entry wedge follows the actual ramp hull. Stop each landing at its
    # authored edge, retaining even the right lift's short middle bridge.
    inner, half = d["size"][0]/2, d["door_width"]/2
    stop, side = d["levels"][0], d["door_sides"][0]
    edge = side*inner
    p.prism("deck", [(edge,0),(edge,stop),(edge+side*1.2,0)], "z", -half,half)
    for i in range(1,12):
        x = edge+side*i*.10
        y = stop*(1-i/12)
        p.prism("steel", [(x-.011,y+side*.011*stop/1.2),(x,y+.002),
                          (x+.011,y-side*.011*stop/1.2),(x,y-.004)],"z",-.696,.696)
    for row in layout["solids"]:
        if not row["id"].startswith(f"lift_{name}_") or not row["id"].endswith("_landing_floor"):
            continue
        x,y,z = [v-base for v,base in zip(row["position"],d["origin"])]
        a,b,c = row["size"]
        s = 1 if x>0 else -1
        assert abs(abs(x)-a/2-inner-.02)<1e-5
        with p.frame(move(x,y,z)):
            p.box("slate",(0,-.016,0),(a,b-.032,c),.004)
            p.box("deck",(s*.023,b/2-.016,0),(a-.046,.032,c),.002)
            p.box("yellow",(-s*(a/2-.023),b/2-.016,0),(.046,.032,c),.003)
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
        p.box("slate",(x,-.32,0),(.056,.56,.016))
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


def assemble(name, y):
    """Illustrate the game poses. Grey proxy panel and keys are preview only."""
    d = lifts[name]
    w._draw["reset"]()
    def place(asset,at=(0,0,0),matrix=None):
        w._place("lift_"+asset,at,kit.OUT,matrix)

    def proxy(at,size,colour):
        w._draw["block"](tuple(a-v/2 for a,v in zip(at,size)),
                         tuple(a+v/2 for a,v in zip(at,size)),colour)

    place(name+"_fixed")
    place(name+"_car",(0,y,0))
    for i in range(2):
        place(name+"_carriage_"+str(i),(0,min(y+.2,d["guide_top"]-.2),0))
    place("rear",(0,y+.56,1.26))
    opened = 0
    for i,stop in enumerate(d["levels"]):
        s = d["door_sides"][i]
        if y == stop:
            opened = s
        post = d["call_posts"][i]
        if post:
            x,z = post
        else:
            x,z = max((v for v in d["guide_positions"] if s*v[0]>0),key=lambda v:v[1])
            z += .2
        proxy((x,stop+1,z),(.10,.30,.24),"465359")
        proxy((x+s*.0775,stop+1,z),(.055,.078,.078),"b3b9bf")
    for s in SIGNS:
        if s != opened:
            place("side",(s*1.26,y+.56,0))
    x,h,z = d["panel_position"]
    proxy((x,y+h,z),(.36,.52,.12),"465359")
    for s in SIGNS:
        proxy((x,y+h+s*.12,z+.1),(.09,.09,.08),"b3b9bf")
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
