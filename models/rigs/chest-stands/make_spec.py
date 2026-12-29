"""Writes spec.json: python3 models/rigs/chest-stands/make_spec.py, from the repo's root."""
import json
r=lambda v:0 if abs(v)<1e-9 else round(v,4)
def two(b,x0=.787):
    """A box given about a stand's middle, at both stands."""
    return [[r(s*x0+b[0]),r(s*x0+b[1]),*b[2:]] for s in (-1,1)]
S=[]
for b in ([-.18,.18,0,.04,-.38,.38],[-.17,.17,.039,.085,-.37,.37],[-.17,.17,.039,.3,-.37,.37],[-.1,.1,.039,.8,-.35,.35],[-.1,.1,.7,.826,-.35,.35],[-.1,.1,.824,.85,-.35,.35],[-.07,.07,0,.035,-3.5,-.36]): S+=two(b)
S+=[[-.64,.64,.0,.115,-.07,.07]]
seat=lambda x,z:[[r(s*.787+x),z,.85] for s in (-1,1)]
E=two([-.1,.1,.36,.66,-.14,.14])+two([-.18,-.1005,.42,.9,-.42,.42])+two([.1005,.18,.42,.9,-.42,.42])
stands=dict(space=S,tris=8000,mat="slate",
  seats=[*seat(0,0),*seat(.055,.30),*seat(-.055,-.30),*[[r(s*.787),-2.0,.012] for s in (-1,1)],*[[r(s*.787),-3.2,.012] for s in (-1,1)]],
  own=["Pad_L","Pad_R"],nodes=dict(Stands=[0,0,0],Pad_L=[-.787,.825,0],Pad_R=[.787,.825,0],Seat_L=[-.787,.85,0],Seat_R=[.787,.85,0]),empty=E)
stud=dict(space=[[-.015,.015,0,.008,-.015,.015],[-.009,.009,0,.031,-.009,.009],[-.028,.028,.03,.036,-.028,.028],[-.009,.009,.035,.11,-.009,.009],[-.013,.013,.097,.123,-.06,.06],[.089,.151,0,.034,-.031,.031]],
  tris=3200,mat="steel",own=["Socket"],nodes=dict(Stud=[0,0,0],Socket=[.12,0,0]),
  seats=[[0,0,.123],[.024,0,.036],[0,.024,.036],[.144,0,.034],[.12,.024,.034],[.12,0,.003]],clear=[dict(at=[.12,0],r=.0157,y=[.0035,.05])],
  round=[[.0045,.015],[.0075,.015],[.0085,.009],*[[round(.0095+.0011*k,4),.009] for k in range(18)],[.0295,.009],[.0305,.028],[.0355,.028],[.0365,.009],[.06,.009],[.09,.009]])
spec=dict(about="Metres. x right, y up, z away from the chest lift. chest_stands: origin on the floor, in the middle between the two stands.",
  place=dict(on="chest_lift",at=[.30,0,5.0],hall=[-7.10,0,15.4]),
  solids=two([-.1,.1,0,.85,-.35,.35]), rise=.844, pedal=dict(at=[0,.005,-.80],turns_about_x=12),
  stud=dict(in_socket=[0,.004,0]),
  loads=dict(beam=[[-1.53,1.53,.85,.88,-.22,.22],[-1.53,1.53,.85,1.26,-.22,-.19],[-1.53,1.53,.85,1.26,.19,.22],[-1.70,-1.38,.85,1.26,-.19,.19],[1.38,1.70,.85,1.26,-.19,.19]],
             bands=[[-.965,.965,.85,1.11,-.16,-.05],[-.965,.965,.85,1.11,.05,.16]],rail=[[-1.58,1.58,.85,1.01,-.08,.08]]),
  parts=dict(chest_stands=stands,test_stud=stud),
  poses=dict(lift=dict(chest_stands=[.30,0,5.0],lift_head=[0,1,0],lift_plate=[0,0,0],lift_pit=[0,0,0],lift_ground=[0,0,0],lift_power=[3.9,0,-2.95],lift_boom=[3.9,2.5,-2.95]),
             beam=dict(chest_stands=[0,0,0],hoist_base=[0,0,1.40],hoist_mast=[0,.8375,1.40],hoist_carriage=[0,2.075,1.40]),
             close=dict(chest_stands=[0,0,0])),
  floor=dict(lift=dict(hole=[-1.75,1.75,-1.4,1.55],eyes=[[4.6,2.3,8.6],[-4.4,2.4,-3.4]],at=[.2,.4,3.0],man=[1.9,3.4]),
             beam=dict(hole=None,eyes=[[2.9,1.8,-2.6],[-2.8,1.9,3.0]],at=[0,.8,.3],man=[.6,2.6]),
             close=dict(hole=None,eyes=[[.55,1.25,-1.25],[-.2,1.1,1.35]],at=[.787,.45,0],man=[-1.8,-1.0])),
  ghost=dict(beam="beam"))
out="{\n"+",\n".join(f' {json.dumps(k)}: '+(("{\n"+",\n".join(f'  {json.dumps(a)}: {json.dumps(b)}' for a,b in v.items())+"\n }") if k in("parts","poses","floor","loads") else json.dumps(v)) for k,v in spec.items())+"\n}\n"
json.loads(out); open("models/rigs/chest-stands/spec.json","w").write(out)
