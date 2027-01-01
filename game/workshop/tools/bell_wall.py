"""The twelve bell sectors and the seams that straddle them."""
from math import cos, radians, sin
from author_chamber import vec

STAGE, TITLE = "booster_bell_wall", "Booster bell wall"
PANEL, STRIP = "BP-259", "BP-260"


def radial(angle, radius, y=0):
    return vec([radius * cos(radians(angle)), y, -radius * sin(radians(angle))])


def profile(first):
    """Short frusta in the first mesh's own frame. Preserve the open nozzle."""
    x, y, z = first["position"]
    panel = first["family"] == PANEL
    angles = [0, 10, 20, 30] if panel else [-.95, .95]
    inner, outer = (.001, .012) if panel else (.005, .0232)
    # A chord approximation of the drawing, from the foot to the wide rim.
    levels = [(-.217, .4335) if panel else (-.258, .442), (-.400, .518), (-.650, .616),
              (-1.000, .702), (-1.338, .769)]
    result = []
    for pair in zip(levels, levels[1:]):
        for angles_pair in zip(angles, angles[1:]):
            points = []
            for h, r in pair:
                for angle in angles_pair:
                    for offset in [inner, outer]:
                        a, b, c = radial(angle, r+offset, h)
                        points.append(vec([a-x, b-y, c-z]))
            result.append(dict(type="convex", points=points))
    if panel:
        a, b, c = radial(15, .7581, -1.384)
        result.append(dict(type="box", position=vec([a-x,b-y,c-z]), size=[.0062,.188,.039], rotation_degrees=[0,15,0]))
    return result


def wall(doc, slots, wall, seams, seal, add, fit):
    panels, screws = wall[:len(seams)], wall[len(seams):]
    assert len(panels) == len(screws) == len(seams) == 12
    for i, (panel, screw, seam) in enumerate(zip(panels, screws, seams)):
        # Snap points stay on the outer sheet. Each mounting screw's moving
        # pose starts at the socket over the tongue, high above the blind hole.
        slots[panel].update(requires=[seal], target_offset=[.068, .0475, .022],
                            driver=screw, render="separate", sight_depth=.03)
        slots[screw].update(requires=[panel], target_offset=[0, 0, 0], render="separate", sight_depth=.02)
        slots[seam].update(requires=[screws[i-1], screw], target_offset=[.061, 0, 0], render="separate",
                           spring_travel=[.12, 0, 0], sight_depth=.03)
    # Broadside at the aisle end, the panel clears both walls at this hold.
    doc["parts"][PANEL.lower()]["handling"] = dict(distance=1.0)
    for kind, parts in ((PANEL, panels), (STRIP, seams)):
        shapes = profile(doc["sources"][parts[0]])
        for sid in parts:
            slots[sid]["collision_shapes"] = shapes
    for n, (title, goal) in enumerate([
            ("Wall panels", "Stand each panel in the ring. Feed a screw into the driver over the rim."),
            ("Close the wall", "Fit the remaining panels and screw down each foot.")]):
        subset = range(n*6, n*6+6)
        pairs = [[panels[i], screws[i]] for i in subset]
        offsets = {panels[i]: radial(i*30+15, .18, -.12) for i in subset}
        offsets.update({screws[i]: radial(i*30+15, -.16) for i in subset})
        # The one clip may be holding any of the twelve, including one
        # whose drawing is on the other page. Its screw frees the clip.
        add(title, goal, sum(pairs, []), [fit(pair) for pair in pairs], [seal, *panels[:n*6]], offsets,
            fasten_first=dict(zip(panels, screws)))
    add("Seams", "Snap a strip over each pair of folded edges.", seams, [fit(seams)], panels,
        {sid: radial(i*30, .16) for i, sid in enumerate(seams)})
