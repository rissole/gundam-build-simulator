"""Operations after the loose halves. Keep one slot for each reusable fastener."""
from itertools import groupby
from chest_turn import ID, OFFSET
from chest_halves import HALVES

STAGES = {
    "trial": ("chest_trial", "Ring trial"),
    "peg": ("chest_rack", "Ring transfer"),
    "shoe": ("chest_spine", "Shoulder spine"),
    "clevis": ("chest_forks", "Motor forks"),
    "leads": ("chest_plugs", "Shoulder plugs"),
}
PAGES = {
    "trial": ("Fit the seal. Lower both halves, fit the washers and bolts and pull the ball to 500 kg. Ease the rope.",
              ["washer:lower_first,lower_second"], ["drive_ring", "hook_ball", "pull", "slack"]),
    "ringoff": ("Withdraw the bolts. Hoist the halves back to the timbers and return the ball. Start each bolt in its original hole.", [], ['undo_ring', 'lift_second', 'lift_first', 'recover', 'park_pairs']),
    "dustcap": ("Press the dust cap into the mouth.", [], ['press_cap']),
    "peg": ("Turn the wheel to bring the socket upright. Fit the yellow peg and tighten both screws.", ['ch-845:upright'], ['peg_screws']),
    "hang": ("Hang both halves and snap the ring onto the peg. Clamp the rack. Sling the outer half first and lock each saddle before releasing the sling. Refit the ring on the rack.", ['r-40:hang_inner,hang_outer'], ['clamp_rack', 'stop_half', 'sling_outer', 'tray_ring', 'draw_outer', 'lock_deep', 'clear_slide', 'sling_inner', 'retract', 'draw_inner', 'lock_near', 'rack_ring', 'stow']),
    "shoe": ("Seat the spine shoe and tighten the four screws.", [], ['shoe_screws']),
    "spine": ("Slide the tube onto the shoe and drive the pin.", [], ['mallet']),
    "foot": ("Slide the foot onto the tube and push in the pin.", [], ['foot_pin']),
    "lead": ("Feed the drive lead through the spine.", [], []),
    "bridge": ("Clamp the bridge to the foot and tighten both screws.", ['h-16060:clamp_bridge'], ['bridge_screws']),
    "clevis": ("Seat the three forks and tighten the six screws.", [], ['fork_screws']),
    "bushes": ("Press the long bush into the wider cheek of each fork and the short bush opposite.", [], ['press_bush']),
    "pins": ("Push a pin through each fork and snap a ring onto each end.", [], ['snap_pins']),
    "leads": ("Plug the sensor and drive leads into the rear wall.", [], []),
    "plugs": ("Bolt the plug arm to the bridge and seat the motor plug.", ['ch-839:plug_screws'], []),
    "armplug": ("Slide the bracket over the cable. Tighten the screws and turn the plug collar.", ['ch-849:arm_screws'], ['collar']),
}


def build(chest, joint, steps, rests, items):
    for half in HALVES:
        for suffix in ("_rim","_peg","_saddle"):
            rests[half+suffix] = dict(assemblies=[half], assembly_ids=[half])
    rests["socket_sling"] = dict(assemblies=HALVES+["socket_ball"], assembly_ids=HALVES+["socket_ball"])
    mech = joint["joint"]
    before, gate = mech["trials"]["glide"], "glide"
    context = ["CH-811__001"]
    pages = [p for p in chest["order"] if p["sub"]=="sockets" and p["unit"]==[1]]
    for page in pages[21:21+len(PAGES)]:
        name, pieces = page["page"], page["slots"]
        if name in STAGES:
            stage, title = STAGES[name]
            steps[stage] = [title, []]
        goal, prior, after = PAGES[name]
        rows = []

        def operate(command):
            nonlocal gate
            gate = command
            mech["trials"][gate] = before
            rows.append(dict(op="operate", machine="socket_fork", command=command,
                             completed_by=dict(machine="socket_fork", owner="@self", turned=gate)))

        for kind, group in groupby(pieces, lambda u: items[u]["kind"]):
            lot = list(group)
            for entry in prior:
                match, commands = entry.split(":")
                if kind == match:
                    for command in commands.split(","):
                        operate(command)
            for uid in lot:
                slot = dict(accepts=kind, pose_source=uid, requires=before, fitting_only=True, collision_shapes=[],
                            requires_state=dict(machine="cup_tools", state=dict(closed=True)),
                            state_refusal="Tighten the rim screws")
                if kind in chest["parts"]:
                    slot["label"] = chest["parts"][kind]["title"]
                if uid in chest["ways"]:
                    slot["way"] = chest["ways"][uid][-1]
                if name in ("shoe","spine","foot","bridge","clevis","bushes","pins","plugs","armplug"):
                    slot["target_offset"] = [round(.7*v,6) for v in slot["way"]]
                if kind in ("ch-834","ch-846"):
                    slot["collision_shapes"] = socket_profile(name,chest["sources"][uid]["position"])
                if kind == "or-754":
                    slot["target_offset"] = [0,0,-.38]
                # Directions in ways are given in chest coordinates. In
                # particular the screw frame has already rotated onto its axis.
                if name in ("bushes","pins","clevis") and abs(chest["sources"][uid]["position"][2])<.13:
                    # The inboard fork sits behind the C. Aim on the exposed
                    # side of the tool, clear of the bridge web.
                    slot.pop("target_offset")
                    side = chest["sources"][uid]["position"][2]
                    shift = [.08,.02,.04 if side>0 else -.04]
                    slot["target"] = [round(x+y+z,6) for x,y,z in
                                      zip(chest["sources"][uid]["position"],OFFSET,shift)]
                if name=="shoe" and kind.startswith("h-"):
                    slot.pop("target_offset")
                    slot["target"] = [round(x+y+z,6) for x,y,z in
                                      zip(chest["sources"][uid]["position"],OFFSET,[0,0,.20])]
                screw = kind.startswith(("h-","c-")) and name!="trial"
                if screw or kind=="d-16080" or name=="bushes" or (name=="pins" and kind=="r-40") or kind=="ch-849":
                    command = prior[0].split(":")[1] if screw and name in ("plugs","armplug") else after[0]
                    mech.setdefault("strokes",{})[uid] = command
                    mech["moving"].append(uid)
                if kind=="ch-825" or name=="hang":
                    mech["moving"].append(uid)
                if kind in ("washer","h-24200"):
                    mech["moving"].append(uid)
                    slot["target"] = [round(x+y+z,6) for x,y,z in zip(chest["sources"][uid]["position"],OFFSET,[.027,-.101,0])]
                mech["gates"][uid] = gate
                joint["slots"][uid] = slot
            rows.append(dict(op="fit", slots=lot))
            before = lot
        for command in after:
            operate(command)
        steps[stage][1].append([ID,len(joint["manual"])])
        shown = pieces or ["WG-12__001"]
        diagram = dict(title=page["title"], sources=shown, context=context.copy(), offsets={},
                       direction=[.6,-1,-.6], up=[0,0,-1], context_padding=.05)
        joint["manual"].append(dict(title=page["title"], goal=goal, slots=pieces, view="components",
                                    objectives=rows, diagram_views=[diagram]))
        if name in ("bridge","clevis","bushes","pins","plugs"):
            # Use the cup's existing low crouch while working below its lip.
            joint["manual"][-1]["look_under"] = dict(point="chest_cup", eye=.45, full=1.2, reach=1.65)
        context.extend(pieces)


def socket_profile(name, centre):
    """The C and its cable leave the inner clevis open. Use the dimensions
    in sockets.py, in the part frame, keeping the hole between the arms."""
    from math import radians, sin, cos
    from itertools import product

    def local(x,y,z):
        return [round(v-c,6) for v,c in zip((x,y,z),centre)]

    def point(t,a,b):
        return local(2.45+.258819*t+.965926*a,14.4-.965926*t+.258819*a,-b)

    def block(t,a,b):
        return dict(type="convex",points=[point(*v) for v in product(t,a,b)])

    if name=="lead":
        path = [local(1.847,14.575,z) for z in (.274,.34)]
        path.extend(point(t,-.58,-.48) for t in (-.25,-.17,.41))
        path.extend([point(.47,-.52,-.42),point(.545,-.52,-.13),point(.545,-.52,.13),
                     point(.50,-.36,.455),point(.525,-.36,.455)])
        return [dict(type="convex",points=[[round(x+y,6) for x,y in zip(end,delta)]
                     for end in (a,b) for delta in product((-.006,.006),repeat=3)])
                for a,b in zip(path,path[1:])]
    out = [block((.56,.72),(-.575,-.535),(-.12,.12))]
    for sign in (-1,1):
        out.append(block((.56,.698),(-.5355,-.405),(.08*sign,.12*sign)))
        out.append(block((.59,.69),(-.19488,-.15488),(.41001*sign,.49601*sign)))
        for i in range(5):
            angles = [radians(113+53*j/5) for j in (i,i+1)]
            out.append(dict(type="convex",points=[point(t,r*cos(g),sign*r*sin(g))
                            for t,r,g in product((.61,.67),(.40,.46),angles)]))
    return out
