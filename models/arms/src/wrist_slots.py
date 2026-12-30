"""Check the slot floor, the two cheeks and the two banks of the actual wrist ball."""
import sys,os,math
sys.path.insert(0,os.path.abspath('models/arms/src'))
from arms import *
p=Part('AR-472')
m=p.solid
if sys.argv[-1].endswith('.blend'):
    with bpy.data.libraries.load(os.path.abspath(sys.argv[-1])) as (a,b):
        b.objects=['AR-472']
    m=b.objects[0].data
t=tree(m)
assert is_closed(m) and not folded(m)
for sign in (-1,1):
    n=0
    for a in range(-52,53,2):
        c,s=math.cos(math.radians(a)),math.sin(math.radians(a))
        for y in (-.010,-.007,0,.007,.010):
            for rad in (.102,.106,.117):
                q=Vector((sign*rad*c,y,-5.60+rad*s))-Vector(p.at)
                expected=abs(y)>.0082 or rad<.104
                assert bool(inside(t,q)) == expected,(sign,a,y,rad)
                n+=1
    print('slot',sign,n,'samples passed')
