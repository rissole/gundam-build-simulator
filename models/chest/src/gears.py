"""The chest's gears: outlines of teeth that really mesh, in millimetres round their own axis. made.py gives them their webs, bores and shafts (set toothed).

A tooth is a list of (radius, half its angle), root first. One gear of a pair gets an involute, or keeps the design's flank; the other's flank is what the first leaves free
while both turn, less some play: so no pair can bite into each other. Check, without Blender:  Blender's own python3 models/chest/src/gears.py
"""
import math
import numpy as np
TAU = math.tau


def involute(n, rp, root, tip, angle=22., play=.3, steps=3):
    a = math.radians(angle); base = rp*math.cos(a); inv = lambda x: math.tan(x)-x; out = []
    for i in range(steps+1):
        r = root+(tip-root)*i/steps; out.append((r, math.pi/2/n-play/4/rp+inv(a)-inv(math.acos(min(1, base/r)))))
    return out


def flank(points): return [(math.hypot(r, h), math.atan2(h, r)) for r, h in points]           # the design's teeth: (along the middle, half the width)
def half(tooth, r): return np.interp(r, [a for a, _ in tooth], [b for _, b in tooth])


def solid(n, tooth, at):
    """Whether points (x, y) lie in the gear whose first tooth stands at angle `at`."""
    pitch = TAU/n
    def test(x, y):
        r = np.hypot(x, y); q = np.abs((np.arctan2(y, x)-at+pitch/2) % pitch-pitch/2); return (r < tooth[0][0]) | (r < tooth[-1][0]) & (q < half(tooth, r))
    return test


def rack(pitch, line, first, at):
    """The same for a rack along x: its teeth's outline (height, half the width), root first, one of them at x = first; `at` is how far it has slid."""
    def test(x, y):
        h = y; q = np.abs((x-first-at+pitch/2) % pitch-pitch/2); return (h < line[0][0]) | (h < line[-1][0]) & (q < np.interp(h, [a for a, _ in line], [b for _, b in line]))
    return test


def free(radii, mate, far, play=.2, n=241):
    """The tooth a mate leaves: `mate(x, y, turn)` tells what is metal of it, in this gear's own frame, once this gear has turned by `turn` from where the tooth points straight at it."""
    turns = np.linspace(-far, far, n)[:, None]; out = []
    for r in radii:
        g = np.linspace(0, .5, 1200)[None, :]; hit = mate(r*np.cos(g+turns), r*np.sin(g+turns), turns).any(0); out.append((r, (g[0][hit.argmax()] if hit.any() else .5)-play/r))
    return out


even = lambda a, b, n: [a+(b-a)*i/n for i in range(n+1)]


def pair(n, root, tip, m, tooth, C, steps=4):
    """A pinion's flank against a wheel at centre distance C: the pinion in the middle, the wheel along +x. Below the wheel's reach the tooth widens a little into its root."""
    def mate(x, y, turn): a = math.pi+math.pi/m-turn*n/m; X, Y = x-C, y; pitch = TAU/m; r = np.hypot(X, Y); q = np.abs((np.arctan2(Y, X)-a+pitch/2) % pitch-pitch/2); return (r < tooth[0][0]) | (r < tooth[-1][0]) & (q < half(tooth, r))
    f = free(even(C-tooth[-1][0]+.05, tip, steps), mate, 1.2*TAU/n); return [(root, min(f[0][1]+.35/root, .47*TAU/n)), *f]


def outline(n, tooth, at, tips=0., lands=1, sector=None):
    """The gear's outline, counter-clockwise, its first tooth at angle `at` (degrees). tips: how much lower the tip is. sector: only that many teeth, open between."""
    out = []; at = math.radians(at)
    for i in range(sector or n):
        c = at+TAU*i/n; f = [(k, half(tooth, k)) for r, _ in tooth for k in [min(r, tooth[-1][0]-tips)]]
        out += [(r*math.cos(c+s*q), r*math.sin(c+s*q)) for s, line in ((-1, f), (1, f[::-1])) for r, q in line]
    return out


# --- the pairs ----------------------------------------------------------------------------------------------------------
T407 = involute(27, 78.5*27/35, 57.6, 63.7, steps=2); T409 = pair(8, 14.3, 20.4, 27, T407, 78.5, 3)
T410 = involute(28, 80.5*28/36, 59.5, 65.8, steps=2); T408 = pair(8, 14.2, 20.5, 28, T410, 80.5, 3)
SUN = flank([(37, 5.3), (45, 3.7), (50, 1.9)])                                                  # as the design draws it, to go with the planet 819
RACK = [(-29., 3.4), (-22.9, 1.4)]                                                               # the design's, seen from the gear's middle, teeth up
T615 = [(22.2, math.radians(9.2)), *free(even(22.95, 28.1, 3), lambda x, y, t: rack(10, RACK, 5, 0)(y-25.4648*t, -x), .5)]        # the rack lies at -x here, turned so that its teeth look at the gear
SENSOR = [(7.5, math.radians(8.4)), (8., math.radians(2.8))]                                     # the 16 fine teeth of the angle sensor 771
FAN = pair(92, 45.3, 46.45, 16, SENSOR, 54, 1)


def bites(n, a, m, b, C, n_=400):
    """How deep, in mm, two gears stand in each other at worst while they turn through three teeth."""
    worst = 0
    P = np.array([(x, y) for x, y in outline(n, a, 0)]); Q = np.concatenate([P+(np.roll(P, -1, 0)-P)*k/6 for k in range(6)])
    for t in np.linspace(0, 3*TAU/n, 90):
        c, s = math.cos(t), math.sin(t); X = Q[:, 0]*c-Q[:, 1]*s-C; Y = Q[:, 0]*s+Q[:, 1]*c; r = np.hypot(X, Y); pitch = TAU/m; at = math.pi+math.pi/m-t*n/m; q = np.abs((np.arctan2(Y, X)-at+pitch/2) % pitch-pitch/2)
        deep = np.where(r < b[-1][0], np.minimum(b[-1][0]-r, (half(b, r)-q)*r), -9); worst = max(worst, deep.max())
    return worst


if __name__ == '__main__':
    for name, n, a, m, b, C in (('409 in 407', 8, T409, 27, T407, 78.5), ('408 in 410', 8, T408, 28, T410, 80.5), ('sector in 771', 92, FAN, 16, SENSOR, 54)):
        print(name, 'deepest bite %.2f mm; tooth' % bites(n, a, m, b, C), ' '.join('%.1f/%.2f' % (r, 2*r*q) for r, q in a), '| mate', ' '.join('%.1f/%.2f' % (r, 2*r*q) for r, q in b))
    print('615', ' '.join('%.1f/%.2f' % (r, 2*r*q) for r, q in T615))
