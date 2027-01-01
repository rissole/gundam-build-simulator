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
                            approach=dict(start=radial(bearing, .10, -.026), above=[0, -.026, 0],
                                          slide=.20, duration=.85, thread=.025, turns=20))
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

HOOP_STAGE, HOOP_TITLE = "booster_bell_hoops", "Bell hoops"


def hoop_solids(first, lug, wall, height, flange):
    # Eighteen short arcs preserve the open centre and the other half.
    y = first["position"][1]
    levels = [(y+h, wall+.023, wall+flange) for h in (-height, height)]
    shapes = [segment(first, (a, a+10), levels) for a in range(lug, lug+180, 10)]
    # The lugs stop at the joint. Keep the washer and nut faces exposed.
    for end in [lug, lug+180]:
        centre = [a+b for a, b in zip(radial(end, wall+.04375, y), radial(lug+90, .011))]
        shapes.append(dict(type="box", size=[.0305, .029, .014], position=offset(first, centre),
                           rotation_degrees=[0, end, 0]))
    return shapes


def hoops(doc, slots, pieces, banks, add, fit):
    kinds = ("bp-263", "bp-264", "bp-265", "w-10", "h-10050", "n-10")
    small, middle, large, washers, bolts, nuts = [
        [sid for sid in pieces if slots[sid]["accepts"] == kind] for kind in kinds]
    assert len(small) == len(middle) == len(large) == 2
    assert len(washers) == len(bolts) == len(nuts) == 6
    # Carry upright. The large hoop's chord runs diagonally through the
    # hand box so it clears the narrowest gap on the way out of aisle 9.
    for ids, rotation, distance in ((small, [15, 90, 90], .735),
                                    (middle, [75, 90, 90], .65),
                                    (large, [90, 0, 0], .60)):
        doc["parts"][slots[ids[0]]["accepts"]]["handling"] = dict(rotation_degrees=rotation, distance=distance)
    context = [sid for sid in banks if slots[sid]["accepts"] == "bp-262"]
    waiting = [sid for sid in banks if slots[sid]["accepts"] == "h-08025"]
    for n, (halves, wall, height, flange, goal) in enumerate([
            (small, .58724, .018, .0305, "Hang both halves. Fit a washer, screw and nut at each joint."),
            (middle, .657, .024, .044, "Hang the middle hoop and bolt both ends together."),
            (large, .708, .026, .052, "Fit the large hoop and tighten both joints.")]):
        lug = 15+60*n
        first = doc["sources"][halves[0]]
        shapes = hoop_solids(first, lug, wall, height, flange)
        grip = offset(first, radial(lug+90, wall+(.052 if n == 2 else .0305), first["position"][1]))
        offsets, ends = {}, []
        for i, half in enumerate(halves):
            angle = lug+i*180
            far = radial(angle+90, .25)
            slots[half].update(requires=waiting, collision_shapes=shapes, target_offset=grip,
                               render="separate", sight_depth=.03, approach=dict(start=far, duration=.45))
            offsets[half] = far
            k = n*2+i
            washer, bolt, nut = washers[k], bolts[k], nuts[k]
            into = radial(angle+90, .08)
            slots[washer].update(requires=halves, target_offset=[0, .002, 0], render="separate",
                                 sight_depth=.02, approach=dict(start=into, duration=.20))
            slots[bolt].update(requires=[washer], target_offset=[0, .010, 0], render="separate",
                               sight_depth=.02, approach=dict(start=into, duration=.25))
            slots[nut].update(requires=[bolt], target_offset=[0, .008, 0], render="separate",
                              sight_depth=.02, approach=dict(start=radial(angle-90, .08),
                                  above=radial(angle-90, .012), slide=.14, duration=.55, turns=8))
            for sid, travel in [(washer, .36), (bolt, .46), (nut, -.38)]:
                offsets[sid] = radial(angle+90, travel)
            ends.append([washer, bolt, nut])
        title = doc["parts"][first["family"].lower()]["short_title"]
        add(title, goal, halves+sum(ends, []), [fit(halves), *map(fit, ends)], context, offsets)
        # The next size needs two of the same tongue slots for its hangers.
        waiting = [end[-1] for end in ends]
        context = context+halves
