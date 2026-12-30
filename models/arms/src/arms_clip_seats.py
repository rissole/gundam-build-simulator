"""AF2 end plates, two-tone keeper mouldings and chrome guide wraps."""
import sys
sys.path.insert(0, 'models/arms/src')
from arms import *

r = Run('arms_clip_seats')


def plate(o):
    dressed(o,.0014)


def button(o):
    dressed(o,.0012)
    r.paint(o,'K.Steel',lambda p,n: math.hypot(p.y-.20,p.z+2.75)>.109)
    r.paint(o,'K.Rubber',lambda p,n: p.x<.660 and math.hypot(p.y-.20,p.z+2.75)<.106)


def wrap(o):
    dressed(o,.0009)
    r.paint(o,'K.Rubber',lambda p,n: math.hypot(p.x,p.y)<.071)


r.as_drawn(267,'Both faces slide against the stop shoulders of independently rotating drums')
r.as_drawn(268,'Continuous grip button with a compliant socket and flat cheek stop')
r.as_drawn(147,'Plain polished sleeve with the switch lane left open')
r.plain(267,'Smooth wipe faces on the loose oval','+X -X')
r.plain(268,'Uninterrupted button and boss seat','+X -X')
for number, make in ((267,plate),(268,button),(147,wrap)):
    r.shape(number,make)
r.finish()
