"""Bench copies of the finished hand castings, with working tooth clearance."""
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, 'models/arms/src')
from arms import *


def flanks(o, teeth, pitch_radius, addendum, station, phase):
    # The display polygons in finger.py meet sooner than the analytic teeth.
    # Take 2.2% of one pitch off each tip flank and 1.2% off each root flank.
    # Keep the root lands, skew, tooth depth, bore and shaft phase.
    centre = Vector((.06, .14, -station/1000))
    step = math.tau / teeth
    sector = o.name == 'AR-548'
    axis = 0 if sector else 1
    for v in o.data.vertices:
        p = v.co + o.location - centre
        rad = math.hypot(p[axis], p.z)*1000
        if min(abs(rad-pitch_radius-addendum), abs(rad-pitch_radius+1.25*addendum)) > .01:
            continue
        a = math.atan2(p[axis], -p.z)
        skew = p.y*1000/(12*pitch_radius) if sector else 0
        u = ((a-skew)/step-phase+.5) % 1-.5
        if abs(u) > .499:
            continue
        a -= math.copysign(step*(.022 if rad > pitch_radius else .012), u)
        v.co[axis] = centre[axis]-o.location[axis]+rad*.001*math.sin(a)
        v.co.z = centre.z-o.location.z-rad*.001*math.cos(a)
    o.data.update()


def build_drive():
    run = Run('arms_finger_drive')
    for family, ids in [('drive', (541, 545, 546, 547, 548)), ('grip', (558, 559, 560))]:
        with bpy.data.libraries.load('models/arms/arms_hand_'+family+'.blend') as (_, data):
            data.objects = [full(i) for i in ids]
        for i, source in zip(ids, data.objects):
            dest = run[i]
            assert (dest.location-source.location).length < 1e-6
            mesh = source.data.copy()
            mesh.materials.clear()
            run.swap(dest, mesh)
            bpy.data.objects.remove(source)
    # Only geometry comes from the two hand files. Discard their duplicate
    # material libraries and keep the kit loaded by Run.
    for image in list(bpy.data.images):
        if image.name.startswith('K.Surface.'):
            image.user_remap(bpy.data.images['K.Surface'])
            bpy.data.images.remove(image)
    run.as_drawn(545, 'worm thread, journals and crank hexagon')
    for i, spec in [(546, (18, 18, 2, 7654, 0)), (547, (44, 44, 2, 7592, .5)),
                    (548, (28, 50.4, 3.6, 7520, .5))]:
        flanks(run[i], *spec)
    run.paint(run[545], 'K.Steel', lambda p, n: p.x < .020 or p.x > .100)
    run.paint(run[548], 'K.Steel', lambda p, n: abs(n.y) < .01 and math.hypot(p.x-.06, p.z+7.52) < .017)
    return run


if __name__ == '__main__':
    build_drive().finish(sheet=False)
