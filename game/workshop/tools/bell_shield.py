"""Heat-shield petals, hooked ribs and the retaining lip."""
from author_chamber import minus, vec
from author_core_parts import about, act, from_quaternion, mul, to_quaternion
from bell_cooling import segment, offset
from bell_wall import radial, sector_groups
from bell_lip_storage import HANDLING

STAGE, TITLE = "booster_bell_shield", "Bell heat shield"
LIP_STAGE, LIP_TITLE = "booster_bell_lip", "Bell lip"


def petal(first, centre, half, inner, outer):
    ring = [(-.195, .4335), (-.240, .4335), (-.400, .518), (-.650, .616),
            (-1., .702), (-1.2, .742), (-1.345, .760), (-1.4735, .760)]
    levels = [(y, r+inner, r+outer) for y, r in ring]
    return [segment(first, (a, a+half), (low, high)) for low, high in zip(levels, levels[1:])
            for a in (centre-half, centre)]


def stud_section(doc, sid, panel, petal, centre):
    """One stud shown twice. The ears go in upright and turn behind the wall."""
    key = sid+"__insertion"
    seat = doc["sources"][sid]
    rotate = mul(mul(about(1, centre), about(0, 90)), about(1, -centre))
    axis = radial(centre, .616+.041/3-.019, -.700)
    relative = act(rotate, minus(seat["position"], axis))
    doc["sources"][key] = dict(seat, quaternion=to_quaternion(mul(rotate, from_quaternion(seat["quaternion"]))),
                                 position=vec(x+y for x, y in zip(axis, relative)))
    return dict(title="BP-273", sources=[key, sid], offsets={key: radial(centre, -.044)},
                context=[panel, petal], direction=radial(centre+90, 1, -.55), up=[0, -1, 0],
                clip_axis=radial(centre+90, 1), clip_range=[-.024, 0], context_padding=.012)


def shield(doc, slots, skins, coolant, add, fit, groups, table, repeat):
    outers, inners, studs = skins[:6], skins[6:12], skins[12:]
    assert len(outers) == len(inners) == len(studs)//2 == 6
    fasteners = dict(zip(outers, studs[::2])) | dict(zip(inners, studs[1::2]))
    context = [*groups["bp-267"], *coolant]
    for n, (title, goal, petals, half, lo, hi) in enumerate([
            ("Outer petals", "Lower each outer petal. Feed a stud into the driver and turn the black grip.",
             outers, 14.5, -.011, -.0086),
            ("Inner petals", "Overlap each pair of outer petals. Fit and turn the studs.", inners, 16.8, -.0145, -.012)]):
        first = doc["sources"][petals[0]]
        kind = first["family"]
        doc["parts"][kind.lower()]["handling"] = HANDLING[kind]
        centre = 15+30*n
        shapes = petal(first, centre, half, lo, hi)
        rim = offset(first, radial(centre, .760+lo, -1.472))
        pairs, offsets = [], {}
        for i, sid in enumerate(petals):
            k = n+2*i
            screw = studs[k]
            before = [studs[k-1], studs[(k+1)%len(studs)]] if n else coolant[:2]
            travel = radial(15+k*30, 0 if n else -.012, -.40)
            path = dict(start=travel, duration=.52)
            if not n:
                path.update(above=radial(15+k*30, -.012), slide=.45)
            slots[sid].update(requires=before, target_offset=rim, render="separate", sight_depth=.022,
                              collision_shapes=shapes, approach=path, stud=screw,
                              outward=radial(15+k*30, 1))
            slots[screw].update(requires=[sid], target_offset=[0,0,0], render="separate", sight_depth=.02)
            pairs.append([sid, screw])
            offsets[sid] = travel
            offsets[screw] = radial(15+k*30, -.18, -.4)
        command = "lock_outer" if n == 0 else "lock_inner"
        lock = dict(op="operate", machine=table, command=command,
                    prioritize_when=dict(machine=table, state=dict(stud=True)))
        pairs = sector_groups(pairs, repeat)
        add(title, goal, sum(pairs, []), [*map(fit, pairs), lock], context, offsets,
            fasten_first=fasteners,
            detail=stud_section(doc, studs[n], groups["bp-259"][n], petals[0], centre))
        context = context + petals


def ribs(doc, slots, pieces, groups, add, fit):
    first = doc["sources"][pieces[0]]
    doc["parts"]["bp-274"]["handling"] = HANDLING["BP-274"]
    stud_ids = groups["bp-273"]
    offsets = {}
    for i, rib in enumerate(pieces):
        a = 30*i
        offsets[rib] = radial(a, .12, -.025)
        slots[rib].update(requires=stud_ids, render="separate", sight_depth=.02,
                          target_offset=offset(first, [.830, -1.45, 0]),
                          approach=dict(start=offsets[rib], above=radial(a, .001, -.025),
                                        hook=radial(a, .001, -.004), slide=.30, lower=.47, duration=.55))
    add("Ribs", "Hook each rib under the large hoop and rock the foot over the ring.",
        pieces, [fit(pieces)], groups["bp-267"]+groups["bp-265"], offsets)


def lips(doc, slots, pieces, ribs, add, fit, ring):
    lips, screws = pieces[:6], pieces[6:]
    first = doc["sources"][lips[0]]
    doc["parts"]["bp-275"]["handling"] = HANDLING["BP-275"]
    bands = ((-1.4465,-1.456,.772,.852), (-1.456,-1.49,.7385,.773),
             (-1.49,-1.52,.765,.773), (-1.50,-1.53,.824,.858))
    shapes = [segment(first, (a,a+10), ((y,lo,hi),(z,lo,hi))) for y,z,lo,hi in bands
              for a in (-7.5,2.5,12.5,22.5,32.5,42.5)]
    # Keep all three driver openings through the roller face and the
    # larger port in the middle, preserving the clear gap below each.
    for a,b in ((-7.45,6.6),(8.4,21.6),(23.4,36.6),(38.4,52.45)):
        shapes.append(segment(first, (a,b), ((-1.519,.765,.835),(-1.53,.765,.824))))
    fasteners = {lid: screws[3*k:3*k+3] for k, lid in enumerate(lips)}
    for n, (title, goal) in enumerate([("Lip segments", "Lower each segment over two ribs. Drive three screws through the access holes."),
                                       ("Finish the lip", "Fit the remaining segments and tighten each screw.")]):
        groups, offsets = [], {}
        for k in range(3*n, 3*n+3):
            lid = lips[k]
            bolts = fasteners[lid]
            offsets[lid] = [0,-.30,0]
            groups.append([lid,*bolts])
            slots[lid].update(requires=ribs, render="separate", sight_depth=.035,
                              target_offset=offset(first, radial(22.5,.786,-1.53)),collision_shapes=shapes,
                              approach=dict(start=offsets[lid],duration=.50))
            for sid in bolts:
                offsets[sid] = [0,-.42,0]
                slots[sid].update(requires=[lid],render="separate",sight_depth=.016,
                                  target_offset=[0,.074,0], approach=dict(start=[0,-.12,0],above=[0,-.025,0],
                                                                       slide=.24,duration=.78,turns=20))
        # Section the lip at the first screw. The same bit above the
        # roller face points down the opening onto the buried shoulder.
        axis = 7.5+180*n
        lid, sid = groups[0][:2]
        key = sid+"__approach"
        doc["sources"][key] = dict(doc["sources"][sid])
        detail = dict(title="H-08025", sources=[sid, key], offsets={key: [0, -.12, 0]},
                      context=[lid, ring], direction=radial(axis+90, 1, -.3), up=[0, -1, 0],
                      clip_axis=radial(axis+90, 1), clip_range=[-.034, 0], context_padding=.038)
        add(title, goal, sum(groups, []), list(map(fit, groups)), [*ribs, *lips[:3*n]], offsets, detail=detail,
            fasten_first=fasteners)
