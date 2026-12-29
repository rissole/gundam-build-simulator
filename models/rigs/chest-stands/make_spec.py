"""Writes spec.json: python3 models/rigs/chest-stands/make_spec.py, from the repo's root."""
import json
r=lambda v:0 if abs(v)<1e-9 else round(v,4)
X0,RISE,RAM=.787,.844,.24      # a stand's middle, the rise, a ram's distance from it along z
def two(b,x0=X0):
    """A box given about a stand's middle, at both stands."""
    return [[r(s*x0+b[0]),r(s*x0+b[1]),*b[2:]] for s in (-1,1)]
def rams(b):
    """A box given about a ram's middle, at all four."""
    return [q for z in (-RAM,RAM) for q in two([*b[:4],r(z+b[4]),r(z+b[5])])]
S=two([-.15,.15,-.02,.004,-.40,.40])+two([-.123,.123,-.30,-.015,-.373,.373])+rams([-.087,.087,-.281,-.23,-.087,.087])                              # curb, liner, glands
S+=rams([-.0505,.0505,-.33,.68,-.0505,.0505])+rams([-.081,.081,.631,.666,-.081,.081])+two([-.0995,.0995,.663,.8425,-.3505,.3505])+two([-.0865,.0865,.8245,.8505,-.3365,.3365])      # rams, their flanges, saddle, pad
S+=[[-.10,.10,-.03,.005,-3.43,-.10],[-.637,.637,-.03,.005,-.10,.10],[-.12,.12,0,.049,-.95,-.65]]                              # cover, pedal
seat=lambda x,z,y:[[r(s*(X0+x)),z,y] for s in (-1,1)]
E=two([-.10,.10,.03,.63,-.185,.185])+two([-.18,-.1005,.01,.9,-.42,.42])+two([.1005,.18,.01,.9,-.42,.42])
L,R=two([-.101,.101,-.331,.8505,-.351,.351])
stands=dict(space=S,tris=15000,mat="yellow",
  seats=[*seat(0,0,.85),*seat(.055,.30,.85),*seat(-.055,-.30,.85),*seat(.135,0,.003),*seat(.095,.10,-.28),[0,-2.6,.004],[-.37,0,.004],[.37,0,.004],[0,-.725,.0405]],
  own=["Ground","Stand_L","Stand_R","Pad_L","Pad_R","Pedal"],
  nodes=dict(Ground=[0,0,0],Stand_L=[-X0,0,0],Stand_R=[X0,0,0],Pad_L=[-X0,.825,0],Pad_R=[X0,.825,0],Seat_L=[-X0,.85,0],Seat_R=[X0,.85,0],Pedal=[0,.02,-.925]),
  parents=dict(Pad_L="Stand_L",Seat_L="Stand_L",Pad_R="Stand_R",Seat_R="Stand_R",Ground="",Stand_L="",Stand_R="",Pedal=""),
  within=dict(Stand_L=L,Stand_R=R,Pedal=[-.099,.099,.005,.049,-.94,-.66]),          # a node with its children keeps to this box
  sinks=dict(by=RISE,nodes=["Stand_L","Stand_R"],top=.05),                          # down, nothing of the model stands higher than `top`
  way=dict(node="Ground",boxes=two([-.106,.106,-.225,1,-.356,.356]),bores=[[r(s*X0),z] for s in (-1,1) for z in (-RAM,RAM)],r=.0502,y=[-.275,.05]),   # what the stands pass through
  rods=dict(at=[[r(s*X0),z] for s in (-1,1) for z in (-RAM,RAM)],r=.05,y=[-.2,0,.3,.6]),
  empty=E)
stud=dict(space=[[-.015,.015,0,.008,-.015,.015],[-.009,.009,0,.031,-.009,.009],[-.028,.028,.03,.036,-.028,.028],[-.009,.009,.035,.11,-.009,.009],[-.013,.013,.097,.123,-.06,.06],[.089,.151,0,.034,-.031,.031]],
  tris=3200,mat="steel",own=["Socket"],parents=dict(Stud="",Socket=""),nodes=dict(Stud=[0,0,0],Socket=[.12,0,0]),
  seats=[[0,0,.123],[.024,0,.036],[0,.024,.036],[.144,0,.034],[.12,.024,.034],[.12,0,.003]],clear=[dict(at=[.12,0],r=.0157,y=[.0035,.05])],
  round=[[.0045,.015],[.0075,.015],[.0085,.009],*[[round(.0095+.0011*k,4),.009] for k in range(18)],[.0295,.009],[.0305,.028],[.0355,.028],[.0365,.009],[.06,.009],[.09,.009]])
spec=dict(about="Metres. x right, y up, z away from the chest lift. chest_stands: origin on the floor, in the middle between the two stands.",
  place=dict(on="chest_lift",at=[.30,0,5.0],hall=[-7.10,0,15.4]),
  solids=two([-.1,.1,0,.85,-.35,.35]), rise=RISE, pedal=dict(at=[0,.02,-.925],turns_about_x=4), holes=[[b[0],b[1],b[4],b[5]] for b in two([-.13,.13,0,0,-.38,.38])],
  notes=["The model is drawn up. At rest Stand_L and Stand_R are moved -rise in y, both together: a pad's top is then .006 over the floor.",
         "holes, x0 x1 z0 z1: cut the hall floor's picture there, its edge lies under the yellow curb. Leave the floor's collision whole, so nothing ever falls in.",
         "solids: one box a stand while it is up, both on one moving body, which sinks with them. Ground and Pedal have none.",
         "The stands don't rise while the player stands on a pad, nor under the floor hoist or the trolley. They don't sink under a load.",
         "The curb's yellow and the cover are lit and painted as the lift's own kerb and ground are (chest_lift.gd).",
         "Pedal is drawn at rest, its toe end raised: a press turns it turns_about_x degrees, the toe end going down."],
  stud=dict(in_socket=[0,.004,0]),
  loads=dict(beam=[[-1.53,1.53,.85,.88,-.22,.22],[-1.53,1.53,.85,1.26,-.22,-.19],[-1.53,1.53,.85,1.26,.19,.22],[-1.70,-1.38,.85,1.26,-.19,.19],[1.38,1.70,.85,1.26,-.19,.19]],
             bands=[[-.965,.965,.85,1.11,-.16,-.05],[-.965,.965,.85,1.11,.05,.16]],rail=[[-1.58,1.58,.85,1.01,-.08,.08]]),
  parts=dict(chest_stands=stands,test_stud=stud),
  poses=dict(lift=dict(chest_stands=[.30,0,5.0],lift_head=[0,1,0],lift_plate=[0,0,0],lift_pit=[0,0,0],lift_ground=[0,0,0],lift_power=[3.9,0,-2.95],lift_boom=[3.9,2.5,-2.95]),
             down=dict(chest_stands=[.30,0,5.0],lift_head=[0,1,0],lift_plate=[0,0,0],lift_pit=[0,0,0],lift_ground=[0,0,0],lift_power=[3.9,0,-2.95],lift_boom=[3.9,2.5,-2.95]),
             beam=dict(chest_stands=[0,0,0],hoist_base=[0,0,1.40],hoist_mast=[0,.8375,1.40],hoist_carriage=[0,2.075,1.40]),
             **{k:dict(chest_stands=[0,0,0]) for k in ("close","shaft","pedal","pads")}),
  floor=dict(lift=dict(hole=[-1.75,1.75,-1.4,1.55],eyes=[[4.6,2.3,8.6],[-4.4,2.4,-3.4]],at=[.2,.4,3.0],man=[1.9,3.4]),
             down=dict(hole=[-1.75,1.75,-1.4,1.55],eyes=[[2.4,1.7,7.2],[.0,1.65,3.1]],at=[.25,0,4.8],man=[-1.6,4.2]),
             beam=dict(hole=None,eyes=[[2.9,1.8,-2.6],[-2.8,1.9,3.0]],at=[0,.8,.3],man=[.6,2.6]),
             close=dict(hole=None,eyes=[[.10,.95,-1.05],[1.75,.75,.95]],at=[.787,.45,0],man=[-1.8,-1.0]),
             shaft=dict(hole=None,eyes=[[.25,1.2,-.35],[1.35,.75,.35]],at=[.787,-.08,0],man=[-1.8,-1.0]),
             pedal=dict(hole=None,eyes=[[.32,.55,-1.45]],at=[0,.02,-.78],man=[-1.8,-1.0]),
             pads=dict(hole=None,eyes=[[.05,.8,-.75]],at=[.787,0,0],man=[-1.8,-1.0])),
  down=["down","pads","pedal"],
  ghost=dict(beam="beam"))
out="{\n"+",\n".join(f' {json.dumps(k)}: '+(("{\n"+",\n".join(f'  {json.dumps(a)}: {json.dumps(b)}' for a,b in v.items())+"\n }") if k in("parts","poses","floor","loads") else ("[\n"+",\n".join("  "+json.dumps(a) for a in v)+"\n ]" if k=="notes" else json.dumps(v))) for k,v in spec.items())+"\n}\n"
json.loads(out); open("models/rigs/chest-stands/spec.json","w").write(out)
