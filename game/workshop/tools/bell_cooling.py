"""Tube banks around the wall of the first bell. Angles follow the drawing."""
from author_chamber import vec
from bell_wall import radial

STAGE, TITLE = "booster_bell_tubes", "Bell cooling tubes"


def offset(source, point):
    return vec(a-b for a, b in zip(point, source["position"]))


def segment(source, angles, levels):
    """A short arc in the first mesh's frame, before its seat quaternion."""
    points = [offset(source, radial(a, r, y))
              for y, inner, outer in levels for a in angles for r in (inner, outer)]
    return dict(type="convex", points=points)


def tube_solids(first):
    # The central gap between the two groups of tubes is the only line of
    # sight to the screw head. Don't span it with the carrier's bounding box.
    foot = [(-.236, .4508, .474), (-.249, .4508, .474)]
    bar = [(-1.332, .775, .796), (-1.345, .7755, .796)]
    shapes = [segment(first, pair, band) for band in (foot, bar) for pair in ((2.1, 15), (15, 27.9))]
    levels = [(-.249, .453, .471), (-.262, .453, .471), (-.400, .5235, .5415),
              (-.650, .6215, .6395), (-1., .7075, .7255), (-1.330, .7725, .7905), (-1.385, .7725, .7905)]
    for a, b in zip(levels, levels[1:]):
        for angles in ((2.6, 13.9), (16.1, 27.4)):
            shapes.append(segment(first, angles, (a, b)))
    return shapes


def tubes(doc, slots, pieces, seams, add, fit):
    banks, screws = pieces[:len(seams)], pieces[len(seams):]
    assert len(banks) == len(seams) == len(screws)
    doc["parts"]["bp-262"]["handling"] = dict(distance=1.)
    first = doc["sources"][banks[0]]
    shapes = tube_solids(first)
    grip = offset(first, radial(15, .796, -1.3385))
    for i, (bank, screw) in enumerate(zip(banks, screws)):
        bearing = 30*i+15
        slots[bank].update(requires=seams, render="separate", target_offset=grip, sight_depth=.03,
                           collision_shapes=shapes, approach=dict(start=radial(bearing, .16, -.20), duration=.45))
        slots[screw].update(requires=[bank], render="separate", target_offset=[0, .008, 0], sight_depth=.015,
                            approach=dict(start=radial(bearing, .10, -.025), above=[0, -.025, 0],
                                          slide=.20, duration=.85, turns=20))
    # Each bank hooks independently. If a bank on the other page was fitted
    # first, light its missing screw before sending the player back for more.
    for n, (title, goal) in enumerate([
            ("Tube banks", "Hook each bank onto the seal. Drive a screw through the foot."),
            ("Finish the tubes", "Fit the remaining banks and screw down each foot.")]):
        group = range(n*6, n*6+6)
        pairs = [[banks[i], screws[i]] for i in group]
        offsets = {banks[i]: radial(i*30+15, .16, -.20) for i in group}
        offsets.update({screws[i]: radial(i*30+15, .30, -.12) for i in group})
        add(title, goal, sum(pairs, []), [fit(pair) for pair in pairs], [*seams, *banks[:n*6]], offsets,
            fasten_first=dict(zip(banks, screws)))
