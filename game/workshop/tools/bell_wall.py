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


def sector_groups(pairs, opposite):
    """Light either side on the repeat build without changing any prerequisite."""
    if not opposite:
        return pairs
    half = len(pairs)//2
    return [a+b for a, b in zip(pairs[:half], pairs[half:])]


def sector_pages(pieces, screws, context, titles, travel, opposite, add, fit):
    groups = sector_groups([[piece, screw] for piece, screw in zip(pieces, screws)], opposite)
    per_page = len(groups)//len(titles)
    offsets = {sid: radial(i*30+15, *motion) for ids, motion in zip((pieces, screws), travel)
               for i, sid in enumerate(ids)}
    for n, (title, goal) in enumerate(titles):
        batch = groups[n*per_page:(n+1)*per_page]
        shown = sum(batch, [])
        # A piece on either page may need its fastener before the next pickup.
        add(title, goal, shown, list(map(fit, batch)), context, {sid: offsets[sid] for sid in shown},
            fasten_first=dict(zip(pieces, screws)))
        context = context + shown[::2]


def wall(doc, slots, wall, seams, seal, add, fit, repeat):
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
    sector_pages(panels, screws, [seal], [
            ("Wall panels", "Stand each panel in the ring. Feed a screw into the driver over the rim."),
            ("Close the wall", "Fit the remaining panels and screw down each foot.")],
        ((.18, -.12), (-.16,)), repeat, add, fit)
    add("Seams", "Snap a strip over each pair of folded edges.", seams, [fit(seams)], panels,
        {sid: radial(i*30, .16) for i, sid in enumerate(seams)})
