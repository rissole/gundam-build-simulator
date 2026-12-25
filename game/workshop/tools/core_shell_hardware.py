#!/usr/bin/env python3
"""Where the plain screws, washers and dowels of the power core's shell, nose, catches, ring, front contact and
pads go. They are not modelled; their holes are. Door, heart and coil screws are not listed here.

Design metres: X right, Y forward, Z up, origin on the core's axis. Angles from behind, anticlockwise from +X.
Briefs: design/torso/core/model-briefs/06-shell.md, 06b-nose-catches.md, 07-ring.md. Pages: shell.md "The build".

hardware() gives one dict a piece, in build order: part, of (the piece under the head or washer; a dowel's tight
piece), into (the piece threaded into), at, axis (from tip to head), page. `at` is the face under a cap screw's
head, the middle of a flush screw's flat top, a washer's face on the part, or a dowel's middle.

Run this file to check every record against the meshes in models/power-core/output.
"""
import math
from collections import Counter

COUNTS = {'PC-F8X16': 36, 'PC-F12X25': 16, 'PC-H8X20': 22, 'H-12030': 10, 'H-12040': 15, 'H-12050': 2,
          'W-12': 12, 'PC-H16X30': 11, 'PC-D12X25': 12}
UPSTAND_Y = (.30, -.23, -.76)          # 06-shell PC-219
COIL_Y = (.10, -.22, -.54, -.86)       # 06-shell PC-215, the coils' middles
RAIL_Y = (.45, .02, -.49, -.92)        # 06-shell PC-201
CATCH_Y = (.37, -.03, -.43, -.83)      # 06b PC-228
WASHER = .0025
FOOT_Z = -.37288                       # measured: where a flat washer rests on the front foot's curved base


def _round(v):
    return [round(c, 5) + 0.0 for c in v]


def _out(a):
    """Radially outward at angle a."""
    return _round((math.cos(math.radians(a)), 0, math.sin(math.radians(a))))


def _in(a):
    return _out(a + 180)


def _polar(r, a, y):
    return _round((r * math.cos(math.radians(a)), y, r * math.sin(math.radians(a))))


def _id(part, n=1):
    return '%s__%03d' % (part, n)


def _groups():
    """(group name, records) in the order the briefs list them."""
    groups = {}

    def add(group, part, of, into, at, axis, page):
        groups.setdefault(group, []).append(
            dict(part=part, of=of, into=into, at=_round(at), axis=_round(axis), page=page))

    def washered(group, part, of, into, face, axis, page):
        """A W-12 on the face, then the screw bearing on top of it."""
        add(group + ' washers', 'W-12', of, into, face, axis, page)
        add(group + ' screws', part, of, into, [c + WASHER * n for c, n in zip(face, axis)], axis, page)

    # 06-shell, "skin inner face r 0.39, rail screws": PC-203 into the rails at 225 and 315 degrees.
    for rail, a in (('PC-201', 225), ('PC-202', 315)):
        for y in RAIL_Y:
            washered('rail', 'H-12040', _id('PC-203'), _id(rail), _polar(.390, a, y), _in(a), 2)

    # 06-shell, "cramp seat ... blind M8 at r 0.366": in each seam face, over a rim's middle; the head is flush with
    # that face. Rows: first cramp number, page, then (seam angle, way out of the face, rim) for its four cramps.
    bot_r, bot_f = _id('PC-204'), _id('PC-205')
    near_r, near_f, far_f, far_r = (_id('PC-226', n) for n in (1, 2, 3, 4))
    lid_r, lid_f = _id('PC-232', 1), _id('PC-232', 2)
    for first, page, seats in (
            (1, 5, ((219.6, -1, bot_r), (320.4, 1, bot_r), (219.6, -1, bot_f), (320.4, 1, bot_f))),
            (5, 27, ((-39.6, -1, near_r), (46.8, 1, near_r), (-39.6, -1, near_f), (46.8, 1, near_f))),
            (9, 12, ((219.6, 1, far_f), (133.2, -1, far_f), (219.6, 1, far_r), (133.2, -1, far_r))),
            (13, 31, ((46.8, -1, lid_r), (133.2, 1, lid_r), (46.8, -1, lid_f), (133.2, 1, lid_f)))):
        for n, (a, way, rim) in enumerate(seats, first):
            y = -1.015 if rim in (bot_r, near_r, far_r, lid_r) else .555
            add('rim cramps', 'PC-F8X16', _id('PC-206', n), rim, _polar(.366, a, y),
                [way * c for c in _out(a + 90)], page)

    # 06b PC-228, "two flush M8 at 42.5 degrees, 0.020 either side ... mirrored in X": keeper into side skin.
    for k, y in enumerate(CATCH_Y):
        for side, a, page in ((0, 42.5, 29), (1, 137.5, 14)):
            for dy in (-.020, .020):
                add('catch keepers', 'PC-F8X16', _id('PC-228', 2 * k + side + 1), _id('PC-225', side + 1),
                    _polar(.390, a, y + dy), _in(a), page)

    # 07-ring PC-282, "two M8 countersinks at Y +0.09 and +0.21": face into body, on the flat top at r 0.455.
    for n, mid in ((1, 46.8), (2, 133.2)):
        for y in (.09, .21):
            add('pad faces', 'PC-F8X16', _id('PC-282', n), _id('PC-281', n), _polar(.455, mid, y), _out(mid), 35)

    # 06b PC-207, "flush M12 holes, sunk from behind, at r 0.318": nose lip (Y +0.528) into the front rim.
    for a in (235, 258, 282, 305):
        add('nose lip', 'PC-F12X25', _id('PC-207'), _id('PC-205'), _polar(.318, a, .528), (0, -1, 0), 6)

    # 06-shell PC-219/220, "flush M12 at 222.5 (317.5), 0.030 either side": upstand (inner face r 0.378) into skin.
    for n, y in enumerate(UPSTAND_Y, 1):
        for upstand, a in (('PC-219', 222.5), ('PC-220', 317.5)):
            for dy in (-.030, .030):
                add('upstands', 'PC-F12X25', _id(upstand, n), _id('PC-203'), _polar(.378, a, y + dy), _in(a), 10)

    # 06-shell PC-216, "foot r 0.375..0.390 ... hole at 232 (308)": saddle into skin, no washer.
    for n, y in enumerate(COIL_Y, 1):
        for a in (232, 308):
            add('saddles', 'H-12030', _id('PC-216', n), _id('PC-203'), _polar(.375, a, y), _in(a), 7)

    # 06-shell PC-217, "r 0.292..0.306 at 270, sunk M8 hole 14 x 8": head seat at r 0.300.
    for n, y in enumerate(COIL_Y, 1):
        add('coil dogs', 'PC-H8X20', _id('PC-217', n), _id('PC-216', n), _polar(.300, 270, y), _in(270), 7)

    # 06b PC-233, "flanges r 0.384..0.390, holes at 57.5, 0.0225 either side": catch body into lid skin.
    for k, y in enumerate(CATCH_Y):
        for side, a in enumerate((57.5, 122.5)):
            body = 2 * k + side + 1
            for dy in (-.0225, .0225):
                add('catch bodies', 'PC-H8X20', _id('PC-233', body), _id('PC-231'), _polar(.384, a, y + dy), _in(a),
                    32 if body == 1 else 33)

    # 07-ring PC-258, "ears r 0.260..0.272, holes at Y +0.355 and +0.415": terminal onto the ring bar's tail.
    for y in (.355, .415):
        add('lead terminal', 'PC-H8X20', _id('PC-258'), _id('PC-256'), _polar(.272, 45, y), _out(45), 24)

    # 07-ring PC-251/252, "holes at X +-0.05, Z -0.30": plate (rear face Y +0.262) to foot, on washers.
    for x in (-.05, .05):
        washered('contact plate', 'H-12050', _id('PC-251'), _id('PC-252'), (x, .262, -.30), (0, -1, 0), 21)

    # 07-ring PC-252, "holes at X +-0.05, Y +0.356": foot down into the skin, upright, on washers.
    for x in (-.05, .05):
        washered('contact foot', 'H-12030', _id('PC-252'), _id('PC-203'), (x, .356, FOOT_Z), (0, 0, 1), 25)

    # 06-shell PC-225, "at -25 degrees: M16 through, counterbore 28 x 13": near panel into the near upstands.
    for n, y in enumerate(UPSTAND_Y, 1):
        add('near panel', 'H-12040', _id('PC-225', 1), _id('PC-220', n), _polar(.407, -25, y), _out(-25), 30)

    # 07-ring PC-281, "holes 4.5 degrees either side, Y +0.15, counterbores down to r 0.442": pad into drum.
    for n, mid in ((1, 46.8), (2, 133.2)):
        for a in (mid - 4.5, mid + 4.5):
            into = _id('PC-231') if 46.8 < a < 133.2 else _id('PC-225', n)
            add('pads', 'H-12040', _id('PC-281', n), into, _polar(.442, a, .15), _out(a), 36)

    # 07-ring "holes" and shell.md page 20: dowels on the diagonals at r 0.29, bottomed at Y -1.033; then the
    # joint bolts at r 0.33 (seat Y -1.050), rear lap into the next quarter's front lap.
    joints = ((45, 1, 2), (135, 2, 3), (225, 3, 4), (315, 4, 1))
    for a, rear, front in joints:
        add('ring dowels', 'PC-D12X25', _id('PC-241', rear), _id('PC-241', front), _polar(.29, a, -1.0455),
            (0, 1, 0), 20)
    for a, rear, front in joints:
        add('ring joints', 'PC-H16X30', _id('PC-241', rear), _id('PC-241', front), _polar(.33, a, -1.050),
            (0, -1, 0), 20)

    # 07-ring, "at r 0.36, +-22: counterbore 28 x 13" (seat Y -1.047): far and bottom quarters into the rear rims.
    for quarter, rim, angles in ((3, _id('PC-226', 4), (158, 202)), (4, _id('PC-204'), (248, 292))):
        for a in angles:
            add('ring rims', 'PC-H16X30', _id('PC-241', quarter), rim, _polar(.36, a, -1.047), (0, -1, 0), 20)

    # 06-shell PC-219, "hole 17 at 205 with a seat 0.3 deep, inside": far upstands into the far panel.
    for n, y in enumerate(UPSTAND_Y, 1):
        add('far panel', 'PC-H16X30', _id('PC-219', n), _id('PC-225', 2), _polar(.3783, 205, y), _in(205), 15)

    # 06b PC-233, "cross hole 12 through both at (0.2252, 0.3030)": hinge pin, tight in the body.
    for k, y in enumerate(CATCH_Y):
        for side, x in enumerate((.2252, -.2252)):
            n = 2 * k + side + 1
            add('catch pins', 'PC-D12X25', _id('PC-233', n), _id('PC-234', n), (x, y, .3030), (0, 1, 0),
                32 if n == 1 else 34)
    return groups


def hardware() -> list[dict]:
    records = sorted((h for group in _groups().values() for h in group), key=lambda h: h['page'])
    assert Counter(h['part'] for h in records) == COUNTS
    return records
