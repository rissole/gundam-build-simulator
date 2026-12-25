"""Author the frame-up left foot (FA-02 build design) from the FA-02 source identities.

Reads design/legs/foot-and-ankle/build-steps.csv (the reviewed step list) and the
FA-02 foot sources (assets/foot-fa02/sources.json through foot_sources.py: ids,
part numbers, owners, fastener stacks, harnesses and frames); writes two
overlays loaded after the leg and robot data:

- assets/foot-build-definitions.json: part types and assemblies (foot, ring,
  forefoot frame, adapter, junction box, roll and forefoot actuators), each step
  a manual page, slot merge groups, state gates and render modes.
- assets/foot-build-content.json: the new stock, the builds that start loose
  (rig subassemblies and bench interludes), supports, the foot rig's placement
  rules and the kit families (shelved in the parts hall's foot aisles by
  author_workshop_blockout.py).

Instance ids are the FA-02 identities (fa02-identity-switch-plan.md §1); the 126
ids FA-02 had not modelled at the switch keep their FA-01 ids. Since the 08b
mounts (Phase 5) only the leg-owned shin flange set still shows placeholders. The
pitch actuator definition and its bench pages are not touched. FA-605-L stays
a left-leg part (the leg build owns its slot today); every other foot source
is installed here exactly once.
Run: python3 game/workshop/tools/author_foot_build.py [--check]
"""
import argparse, collections, csv, json, math, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import foot_sources as fs  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
ASSETS = ROOT / 'game/workshop/assets'
DESIGN = ROOT / 'design/legs/foot-and-ankle'
STEPS = list(csv.DictReader(open(DESIGN / 'build-steps.csv')))
NAMES = {r['part_id']: r['name'] for r in csv.DictReader(open(DESIGN / 'foot-components.csv'))}
PITCH_DEF = json.loads((ASSETS / 'pitch-actuator-definitions.json').read_text())
PITCH = PITCH_DEF['assemblies']['pitch_actuator']
OLD_FOOT = json.loads((ASSETS / 'leg-prototype-definitions.json').read_text())['assemblies']['foot']
CONFIG = json.loads((ASSETS / 'pitch-workshop.json').read_text())
LEG = json.loads((ASSETS / 'leg-prototype-content.json').read_text())
ROBOT = json.loads((ASSETS / 'robot-content.json').read_text())
FOOT_CENTER = (0, .8, -.7)   # workshop_world.gd: foot body origin in source coordinates
SOURCES = fs.ids()

def uid(family, n=1): return f'{family}__{n:03}'
def fam(i): return i.split('__')[0]
def num(i): return int(i.split('__')[1])
def base(i): return fs.base_family(fam(i))   # FA-401-L -> FA-401: families match without the hand suffix

# ---------------------------------------------------------------- identities
LEG_OWNED = {'FA-605__001'} | {uid('H-36090', n) for n in range(1, 5)} | {uid('W-36', n) for n in range(21, 25)}
EXISTING = {p['instance_id']: p for p in CONFIG['parts']}          # heel pads + pitch, kept as they are
LETTER = 'ABCDEF'
SHARED_PITCH_KIND = {'FA-528': 'fa-528-pitch', 'FA-530': 'fa-530__001'}
HARDWARE = {'H-36140': ('h-36140', 'H-36140', 'M36 × 140 bolt'), 'W-36': ('lg-w36', 'W-36', None),
            'H-24060': ('h-24060', 'H-24060', 'M24 × 60 bolt'), 'H-24070': ('h-24070', 'H-24070', None),
            'H-24120': ('bolt', 'H-24120', None), 'W-24': ('washer', 'W-24', None),
            'H-12030': ('h-12030', 'H-12030', None), 'H-12040': ('h-12040', 'H-12040', None),
            'H-12050': ('h-12050', 'H-12050', None), 'W-12': ('w-12', 'W-12', None),
            'S-12050': ('s-12050', 'S-12050', 'M12 × 50 captive screw')}
TWO_HAND = {'FA-100', 'FA-101', 'FA-102', 'FA-103', 'FA-104', 'FA-105', 'FA-106', 'FA-200', 'FA-201', 'FA-210',
            'FA-300', 'FA-301', 'FA-302', 'FA-303', 'FA-304', 'FA-400', 'FA-401', 'FA-402', 'FA-403', 'FA-404',
            'FA-600', 'FA-606', 'FA-510', 'FA-516', 'FA-518', 'FA-220'}
HAND = {'FA-202', 'FA-203', 'FA-204', 'FA-205', 'FA-208', 'FA-209', 'FA-211', 'FA-213', 'FA-230', 'FA-221', 'FA-525',
        'FA-526', 'FA-511', 'FA-512', 'FA-513', 'FA-514', 'FA-517', 'FA-519', 'FA-521', 'FA-601', 'FA-603'}

def part_number(i):
    """FA-02's part number; the parts still drawn by placeholders keep the design
    list's: clevises and stops lettered in source order, the pitch pins and
    keepers -A, the roll and forefoot ones -B."""
    if not fs.placeholder(i): return fs.part_id(i)
    f = fam(i); n = num(i)
    if f in ('FA-220', 'FA-230'): return f+'-'+LETTER[n-1]
    if f in ('FA-221', 'FA-222'): return f+('-B' if n > 2 else '-A')
    return f

# Bin labels and prompts stay short names (AGENTS.md "Player-facing text").
SHORT_TITLES = {'FA-221-B': 'Eye pin, 40 mm', 'FA-222-B': 'Eye-pin keeper, 40 mm', 'FA-526-B': 'Spherical eye bearing, 40 mm',
                'FA-527-B': 'Eye retaining ring, 40 mm', 'FA-103-L': 'Fixed ankle cradle', 'FA-102': 'Front crossmember',
                'FA-201': 'Roll adapter', 'FA-603': 'Controller board', 'FA-604': 'Box bulkhead socket', 'FA-606-A': 'Pitch branch harness',
                'FA-606-B': 'Roll branch harness', 'FA-606-C': 'Forefoot branch harness'}
KINDS = {}
def kind_of(i):
    """Part type for an instance. Existing types are reused: one physical part, one number."""
    if i in EXISTING: return EXISTING[i]['kind']
    f = fam(i)
    if f in HARDWARE: return HARDWARE[f][0]
    if f in SHARED_PITCH_KIND: return SHARED_PITCH_KIND[f]
    if f == 'FA-302': return 'pad'
    if f == 'FA-305': return 'sleeve'
    if f == 'FA-220' and num(i) <= 2: return uid('FA-220', num(i)).lower()
    pn = part_number(i)
    if pn in ('FA-221-A', 'FA-222-A', 'FA-526-A', 'FA-527-A'): return f.lower()+'-pitch'
    key = pn.lower()
    if key not in KINDS:
        title = NAMES.get(pn) or NAMES[base(i)]
        title = re.sub(r'^(Pitch|Roll|Forefoot) (?=(cylindrical|front|rear|motor|reduction|clamp|lead|travelling|hollow|rod|anti|bearing|clearance|threaded|base|spherical|eye))', '', title) if pn.endswith(('-B', '-C', '-D', '-E', '-F')) and f.startswith('FA-5') else title
        title = SHORT_TITLES.get(pn, title)
        carry = 'two_hand' if base(i) in TWO_HAND else 'hand' if base(i) in HAND else 'pocket'
        KINDS[key] = dict(family=pn, variant='foot', title=pn+' · '+title[0].upper()+title[1:], short_title=title[0].upper()+title[1:],
                          carry_class=carry, catalogue_image=f'res://assets/part-images/{key}.png', image_source=i)
    assert KINDS[key]['family'] == pn, (i, pn, KINDS[key]['family'])
    return key
NEW_HW = {'h-36140': ('H-36140', 'M36 × 140 bolt'), 'h-24060': ('H-24060', 'M24 × 60 bolt'), 's-12050': ('S-12050', 'M12 × 50 captive screw')}
for key, (pn, title) in NEW_HW.items():
    src = fs.family_ids(pn)[0]
    KINDS[key] = dict(family=pn, variant='standard', title=pn+' · '+title, short_title=title, carry_class='pocket',
                      catalogue_image=f'res://assets/part-images/{key}.png', image_source=src)

# Hardware by owner: every FA-02 fastener has one, in bolt-and-washer stacks.
def fixings(owner, n=None):
    pairs = fs.stacks(owner)
    return pairs if n is None else pairs[:n]

# ---------------------------------------------------------------- definitions
class Definition:
    def __init__(self, id, title, root=None, **extra):
        self.id, self.slots, self.pages, self.milestones = id, {}, [], {}
        self.data = dict(title=title, **extra)
        if root: self.data['root_slot'] = 'base'; self.root = root
        self.step_slots = {}

    def slot(self, sid, accepts=None, requires=(), source=None, label=None, group=None, **extra):
        s = dict(accepts=accepts or kind_of(source or sid), requires=list(requires), pose_source=source or sid)
        s['label'] = label or KIND_TITLE(s['accepts'])
        if group: s['merge_group'] = group
        s.update(extra)
        self.slots[sid] = s
        return sid

    def mount(self, sid, assembly, milestone, source, requires=(), label='', **extra):
        self.slots[sid] = dict(assembly=assembly, milestone=milestone, requires=list(requires), pose_source=source, label=label, **extra)
        return sid

    def out(self):
        d = dict(self.data); d['slots'] = self.slots; d['milestones'] = self.milestones; d['manual'] = self.pages
        return d

def KIND_TITLE(kind):
    if kind in KINDS: return KINDS[kind]['short_title']
    return {'washer': 'M24 washer', 'w-12': 'M12 washer', 'bolt': 'M24 × 120 bolt', 'h-24070': 'M24 × 70 bolt',
            'h-12030': 'M12 × 30 screw', 'h-12040': 'M12 × 40 screw', 'h-12050': 'M12 × 50 cap screw',
            'lg-w36': 'M36 washer', 'sleeve': 'Pad compression sleeve', 'pad': 'Heel grip pad',
            'fa-220__001': 'Pitch cradle clevis', 'fa-220__002': 'Pitch ring clevis', 'fa-221-pitch': 'Eye pin',
            'fa-222-pitch': 'Pin keeper', 'fa-528-pitch': 'End sensor', 'fa-530__001': 'Actuator connector',
            'fa-526-pitch': 'Spherical eye bearing', 'fa-527-pitch': 'Eye retaining ring'}.get(kind, kind)

def diagram(title, sources, context=()):
    return dict(title=title, sources=list(sources), context=list(context), offsets={}, direction=[1, 1, 1], up=[0, 1, 0], context_padding=.08)

def offsets(sources):
    """Exploded drawing: fasteners back out along their hole axis, the pin out of its bores."""
    out = {}
    for i in sources:
        if fs.is_hardware(i) and fs.axis(i): out[i] = [round(c*(.03 if i.startswith('H-') else .012), 4)+0.0 for c in fs.axis(i)]
        elif fam(i) in ('FA-221', 'FA-222'): out[i] = [-.09 if fam(i) == 'FA-221' else -.04, 0, 0]
    return out

# The 08b ring mounts and stop E bolt up from below (build-steps K07, K08, H06):
# their drawings look up from inboard and behind, as D01's does, with each
# washer and bolt backed out down its hole and the part they bolt to drawn
# faint behind them (`context`), as D01 draws FA-103. H06 mixes stop E (bolts
# up) and stop F (bolts down), so it looks in from inboard, almost level.
FROM_BELOW, FROM_INBOARD = [1, -.8, 1], [1, -.2, .5]
def drawn(d, sids, title, direction, context=()):
    sources = [d.slots[s]['pose_source'] for s in sids if 'accepts' in d.slots[s]]
    return dict(diagram(title, sources, context), offsets=offsets(sources), direction=direction)

def pinned(d, sids, title, context):
    """One eye's pin set drawn apart, one view per eye as D02 draws the pitch
    base: the pin, its keeper, washer and screw back out in fitting order
    along the keeper screw's axis (the pin's head side), with the clevis and
    the eye housing faint around them. Seen from behind, across the pin,
    leaning toward the side it goes in from: C's reversed pin (08b review r1)
    from below, D's from above, E's and F's from the outer side."""
    sources = [d.slots[s]['pose_source'] for s in sids if 'accepts' in d.slots[s]]
    (pin,) = [i for i in sources if fam(i) == 'FA-221']
    keeper = uid('FA-222', num(pin))
    (screw, washer), = fixings(keeper)
    head = fs.axis(screw)
    assert abs(head[2]) < 1e-6 and set(sources) == {pin, keeper, washer, screw}, (pin, head, sources)
    out = {part: [round(c*k, 4)+0.0 for c in head] for part, k in ((pin, .08), (keeper, .12), (washer, .14), (screw, .17))}
    return dict(diagram(title, sources, context), offsets=out, direction=[round(.4*head[0], 3)+0.0, round(.4*head[1], 3)+0.0, 1])

def fit_objectives(d, sids, where=None):
    """One objective per part type, then hardware pairs, in slot order."""
    parts, hardware = [], []
    for s in sids:
        (hardware if d.slots[s]['accepts'] in HW_KINDS else parts).append(s)
    out, order = [], collections.OrderedDict()
    for s in parts: order.setdefault(d.slots[s]['accepts'], []).append(s)
    for kind, group in order.items(): out.append(dict(op='fit', slots=group))
    if hardware:
        o = dict(op='fit', slots=hardware)
        if where: o['where'] = where
        out.append(o)
    return out
HW_KINDS = {'washer', 'w-12', 'bolt', 'h-24070', 'h-12030', 'h-12040', 'h-12050', 'lg-w36', 'h-36140', 'h-24060', 's-12050'}

def page(d, step, title, goal, sids, objectives=None, context=(), **extra):
    p = dict(title=title, goal=goal, slots=list(sids), objectives=objectives if objectives is not None else fit_objectives(d, sids),
             view='components', context_sources=list(context), step=step)
    p['diagram_views'] = [diagram(title, [d.slots[s]['pose_source'] for s in sids if 'accepts' in d.slots[s]], context)]
    p.update(extra)
    d.pages.append(p)
    d.step_slots[step] = list(sids)
    return p

def fastened(d, part_sid, owner_uid, requires_extra=(), group=None, n=None, prefix='', **extra):
    """Washer then bolt per hole, each washer after its part."""
    out = []
    for bolt, washer in fixings(owner_uid, n):
        w = d.slot(prefix+washer, requires=[part_sid, *requires_extra], source=washer, group=group, **extra)
        b = d.slot(prefix+bolt, requires=[w], source=bolt, group=group, **extra)
        out += [w, b]
    return out

FOOT = Definition('foot', 'Left foot · frame-up build', carry_class='equipment', work_locations=['support'],
                  interaction='components', service_access='assisted', render_groups=True)
RING = Definition('ring', 'FA-200 · Ankle ring', root='FA-200__001', frame_source='FA-200__001', carry_class='two_hand',
                  work_locations=['support'], interaction='components', access_policy='mounted', render_groups=True)
FORE = Definition('forefoot', 'Forefoot frame', root='FA-104__001', frame_source='FA-104__001', carry_class='two_hand',
                  work_locations=['support'], interaction='components', access_policy='mounted', render_groups=True)
ADAPTER = Definition('ankle_adapter', 'FA-201 · Roll adapter', root='FA-201__001', frame_source='FA-201__001',
                     work_locations=['station'], interaction='components', service_access='open_station', render_groups=True)
BOX = Definition('junction_box', 'FA-600 · Junction box', root='FA-600__001', frame_source='FA-600__001',
                 work_locations=['station'], interaction='components', service_access='open_station', render_groups=True)

# ------------------------------------------------- S1 frame
F = FOOT
rails = [F.slot(uid('FA-100', 1), group='rear-frame', label='FA-100-A · Outer rear rail'),
         F.slot(uid('FA-100', 2), group='rear-frame', label='FA-100-B · Inner rear rail')]
page(F, 'F01', 'Outer rear rail', 'Lay FA-100-A in the outer rear jaws.', rails[:1], context=())
page(F, 'F02', 'Inner rear rail', 'Lay FA-100-B in the inner rear jaws.', rails[1:], context=[uid('FA-100', 1)])
FORE.slot('base', source='FA-104__001', group='forefoot-frame', label='FA-104-A · Outer forefoot rail')
JIG_PAGES = []   # (definition, step, title, goal, objectives, completed_by)
def rig_page(step, title, goal, objectives, completed_by=None, d=F, slots=()):
    p = dict(title=title, goal=goal, slots=list(slots), objectives=objectives, view='components', context_sources=[], step=step,
             diagram_views=[diagram(title, [], [])])
    if completed_by: p['completed_by'] = completed_by
    d.pages.append(p); d.step_slots[step] = list(slots)
    return p
def op(command, machine='foot_jig', **extra): return dict(op='operate', machine=machine, command=command, **extra)
def filled(owner, sid): return dict(owner=owner, slot=sid)

# The forefoot's root rail is always filled, so the page is done once the
# carriage holds it or, after that, once F04's rail is in.
rig_page('F03', 'Outer forefoot rail', 'Carry the outer forefoot rail (FA-104-A) to the open jaws at the toe end of the Foot cradle.', [op('carriage:load')], filled('forefoot', uid('FA-104', 2)))
fr_b = FORE.slot(uid('FA-104', 2), requires=['base'], group='forefoot-frame', label='FA-104-B · Inner forefoot rail')
page(FORE, 'F04', 'Inner forefoot rail', 'Lay FA-104-B in the toe carriage jaws.', [fr_b])
# The first hand control: teach "hold E and move it" once (rig control kit pilot).
rig_page('F05', 'Close the rear clamps', 'Clamp both rear rails.', [op('clamps:close')], filled('foot', uid('FA-101')))['note'] = dict(at=0, text='Hold E on a handle and move it.')
rig_page('F06', 'Close the toe clamp', 'Clamp both forefoot rails.', [op('toe:close')], filled('foot', 'forefoot'))
# The first haul on the roll ring: teach the pins once.
rig_page('F07', 'Roll the frame over', 'Roll the foot to 90°.', [op('roll:90')], filled('foot', uid('FA-107', 1)))['note'] = \
    dict(at=0, text='Hold E on a pin and pull the mouse down. Let go, then catch the next pin.')
# Nut plates by part number; a plate belongs to the rail on its side (outer: -X).
def plates_of(pn): return [p for p in fs.family_ids('FA-107') if fs.part_id(p) == pn]
plates_a, plates_b, plates_c = plates_of('FA-107-A'), plates_of('FA-107-B'), plates_of('FA-107-C')
assert (len(plates_a), len(plates_b), len(plates_c)) == (4, 2, 4)
def outer(part): return fs.position(part)[0] < 0
def rail_for(plate): return rails[0] if outer(plate) else rails[1]
UNDERSIDE = []   # slots placed with the jig rolled to 90°
def plates(d, ids, step, title, goal, rail_slot=None):
    sids = []
    for p in ids:
        s = d.slot(p, requires=[rail_slot(p)] if rail_slot else ['base'] if outer(p) else [fr_b], group='rear-frame' if d is F else 'forefoot-frame')
        sids.append(s)
    hw = []
    for p in ids: hw += fastened(d, p, p, group='rear-frame' if d is F else 'forefoot-frame')
    UNDERSIDE.extend((d.id, s) for s in sids+hw)
    page(d, step, title, goal, sids+hw, where='keepers, from below')
    return sids+hw
pa = plates(F, plates_a, 'F08', 'Crossmember nut plates', 'Fit four FA-107-A nut plates under the rear rail ledges.', rail_for)
pb = plates(F, plates_b, 'F09', 'Cradle nut plates', 'Fit both FA-107-B nut plates under the rails at the cradle.', rail_for)
pc = plates(FORE, plates_c, 'F10', 'Forefoot nut plates', 'Fit four FA-107-C nut plates under the forefoot rails.')
rig_page('F11', 'Roll upright', 'Roll the foot back to 0°.', [op('roll:0')], filled('foot', uid('FA-101')))
def member(d, part, plates_req, step, title, goal, group):
    s = d.slot(part, requires=plates_req, group=group)
    hw = fastened(d, s, part, group=group)
    page(d, step, title, goal, [s]+hw, where='down into the nut plates')
    return [s]+hw
def under(part, plates):
    """The two plates nearest the member's Y station (source z), with their screws."""
    return sorted(plates, key=lambda p: abs(fs.position(p)[2]-fs.position(part)[2]))[:2]
def plate_set(sids, ids): return [s for s in sids if s in ids or (fs.is_hardware(s) and fs.owner(s) in ids)]
xm_rear = member(F, uid('FA-101'), plate_set(pa, under(uid('FA-101'), plates_a)), 'F12', 'Rear crossmember', 'Bolt FA-101 across both rear rails.', 'rear-frame')
xm_front = member(F, uid('FA-102'), plate_set(pa, under(uid('FA-102'), plates_a)), 'F13', 'Front crossmember', 'Bolt FA-102 with its hinge lugs.', 'rear-frame')
assert set(under(uid('FA-101'), plates_a)).isdisjoint(under(uid('FA-102'), plates_a))
beam = member(FORE, uid('FA-106'), plate_set(pc, under(uid('FA-106'), plates_c)), 'F14', 'Hinge beam', 'Bolt FA-106, moving lugs rearward.', 'forefoot-frame')
toe_xm = member(FORE, uid('FA-105'), plate_set(pc, under(uid('FA-105'), plates_c)), 'F15', 'Toe crossmember', 'Bolt FA-105 to close the forefoot box.', 'forefoot-frame')
assert set(under(uid('FA-106'), plates_c)).isdisjoint(under(uid('FA-105'), plates_c))
# The hinge beam and toe crossmember bolts aim at their heads: an M36 x 140's
# mesh centre lies 59 mm down the shank, inside the stacked plates, where few
# views reach it (Phase 1 review, F14). FA-02 bolt frames sit on the head's
# bearing face, with the head along +axis.
for sid in beam+toe_xm:
    if fs.fam(sid) == 'H-36140':
        FORE.slots[sid]['target_offset'] = [round(.011*c, 4) for c in fs.frame_vector(sid, fs.axis(sid))]

# ------------------------------------------------- S2 cradle
cradle = F.slot(uid('FA-103'), requires=pb, group='rear-frame', label='FA-103-L · Ankle cradle', support_required=True, source_supports=['crane_rigging'])
crane = lambda task, sid: dict(
    objectives=[op('ride_call', 'service_crane', task=task, completed_by=dict(machine='service_crane', task=task, phase='released')),
                op('ride_pickup', 'service_crane', task=task, completed_by=dict(machine='service_crane', task=task, phase='released')),
                op('ride_engage', 'service_crane', task=task, completed_by=dict(machine='service_crane', task=task, phase='released')),
                op('ride_carry', 'service_crane', task=task, completed_by=dict(machine='service_crane', task=task, phase='released')),
                dict(op='seat', slot=sid, task=task, via=dict(machine='service_crane', command='ride_seat'),
                     requires_state=dict(machine='service_crane', task=task, phase='arrived'), completed_by=dict(machine='service_crane', task=task, phase='released')),
                op('ride_release', 'service_crane', task=task, completed_by=dict(machine='service_crane', task=task, phase='released'))],
    machine_scope=dict(service_crane=dict(task=task)),
    completed_by={'all': [filled('foot', sid), dict(machine='service_crane', task=task, phase='released')]})
c = crane('foot_cradle', cradle)
page(F, 'C01', 'Crane in the ankle cradle', 'Ride FA-103-L from the Foot Bay onto the rails.', [cradle], c.pop('objectives'), **c)
cradle_hw = fastened(F, cradle, cradle, group='rear-frame')
page(F, 'C02', 'Bolt the cradle', 'Bolt the cradle feet into FA-107-B.', cradle_hw, where='down into the nut plates')
def stops(d, ids, requires, step, title, goal, group, direction=None, context=()):
    sids = [d.slot(i, requires=requires, group=group) for i in ids]
    hw = []
    for i in ids: hw += fastened(d, i, i, group=group)
    page(d, step, title, goal, sids+hw, **(dict(diagram_views=[drawn(d, sids+hw, title, direction, context)]) if direction else {}))
    return sids+hw
pitch_stops = stops(F, [uid('FA-230', 1), uid('FA-230', 2)], cradle_hw, 'C03', 'Pitch stops', 'Bolt both pitch stops inside the cradle.', 'rear-fittings')

# ------------------------------------------------- S3 ankle core
rig_page('K01', 'Raise the core prop', 'Raise the core prop to PREP.', [op('prop:prep')], filled('foot', 'ring'))
RING.slot('base', source='FA-200__001', group='ring', label='FA-200 · Ankle ring')
rig_page('K02', 'Ring on the prop', 'Carry the ankle ring (FA-200) onto the raised core prop, in the middle of the Foot cradle.', [op('prop:load')], filled('foot', 'ring'))
bush = [RING.slot(uid('FA-204', n), requires=['base'], group='ring') for n in (1, 2)]
page(RING, 'K03', 'Pitch bushings', 'Press both FA-204 bushings into the ring bosses.', bush)
RING.milestones['prepared'] = list(RING.slots)
ring = F.mount('ring', 'ring', 'prepared', 'FA-200__001', requires=pitch_stops, label='FA-200 · Ankle ring',
               support_required=True, source_supports=['foot_prop'])
page(F, 'K04', 'Lower the ring onto the pin line', 'Lower the core prop until the bores line up.', [ring],
     [dict(op='seat', slot=ring, via=dict(machine='foot_jig', command='prop:pin_line'))])
pw = [F.slot(uid('FA-206', n), requires=[ring], group='rear-fittings') for n in (1, 2)]
page(F, 'K05', 'Pitch thrust washers', 'Drop both FA-206 washers into the cheek gaps.', pw)
pins = [F.slot(uid('FA-202', n), requires=[pw[n-1]], group='rear-fittings') for n in (1, 2)]
caps = [F.slot(uid('FA-208', n), requires=[pins[n-1]], group='rear-fittings') for n in (1, 2)]
pin_hw = fastened(F, caps[0], uid('FA-208', 1), group='rear-fittings') + fastened(F, caps[1], uid('FA-208', 2), group='rear-fittings')
page(F, 'K06', 'Pitch pins', 'Push both short pitch pins in from outside, then cap them.', pins+caps+pin_hw)
roll_stops = stops(F, [uid('FA-230', 3), uid('FA-230', 4)], [ring], 'K07', 'Roll stops', 'Bolt both roll stops on the ring.', 'ring', FROM_BELOW, ['FA-200__001'])
def copy_pitch_slot(sid, requires):
    s = dict(OLD_FOOT['slots'][sid]); s['requires'] = requires; s['merge_group'] = 'ring' if '__002' in sid or sid.endswith(('__015', '__016', '__025', '__026')) else 'rear-fittings'
    F.slots[sid] = s
    return sid
# The roll ring clevis C. The pitch ring clevis B rides in on the pitch
# actuator's rod eye (08a review r1): it is pinned there on the bench and
# bolted to the ring at D02, since with B bolted first the actuator can't be
# seated or removed.
clevis_c = [F.slot('roll_drive/'+uid('FA-220', 3), source=uid('FA-220', 3), requires=[ring], group='ring', label='FA-220-C · Roll ring clevis')]
clevis_c += fastened(F, clevis_c[0], uid('FA-220', 3), group='ring', prefix='roll_drive/')
page(F, 'K08', 'Roll ring clevis', 'Bolt FA-220-C behind the ring.', clevis_c, diagram_views=[drawn(F, clevis_c, 'Roll ring clevis', FROM_BELOW, ['FA-200__001'])])
# Bench adapter (BA01)
A = ADAPTER
A.slot('base', source='FA-201__001', group='adapter', label='FA-201 · Roll adapter')
ab = [A.slot(uid('FA-205', n), requires=['base'], group='adapter') for n in (1, 2)]
# Clevis D bolts on at the pin line (K11), not on the stand (the design's
# BA01): the station holds the FA-201 frame at its centre, and D would reach
# past the 0.55 m stand sphere.
def reach(sources, frame):
    o = fs.position(frame)
    return max(math.dist(fs.from_frame(u, p), o) for u in sources for tri in fs.frame_triangles(u) for p in tri)
STAND_SPHERE = .55
assert reach(['FA-201__001']+[uid('FA-205', n) for n in (1, 2)], 'FA-201__001') <= STAND_SPHERE
assert reach([uid('FA-220', 4)], 'FA-201__001') > STAND_SPHERE
page(A, 'BA01', 'Adapter on the stand', 'Press both roll bushings into the roll adapter.', ab)
A.milestones['prepared'] = list(A.slots)
A.pages.append(dict(title='Ready to install', body='The adapter is ready. Lower it into the ring.', slots=list(A.slots), view='prepared'))
adapter = F.mount('adapter', 'ankle_adapter', 'prepared', 'FA-201__001', requires=[ring]+roll_stops, label='FA-201 · Roll adapter', service_access='assisted')
page(F, 'K09', 'Adapter into the ring', 'Lower the prepared adapter into the ring opening.', [adapter], [dict(op='seat', slot=adapter)])
rw = [F.slot(uid('FA-207', n), requires=[adapter], group='ring') for n in (1, 2)]
page(F, 'K10', 'Roll thrust washers', 'Drop both FA-207 washers into the adapter gaps.', rw)
rpins = [F.slot(uid('FA-203', n), requires=[rw[n-1]], group='ring') for n in (1, 2)]
rcaps = [F.slot(uid('FA-209', n), requires=[rpins[n-1]], group='ring') for n in (1, 2)]
rpin_hw = fastened(F, rcaps[0], uid('FA-209', 1), group='ring') + fastened(F, rcaps[1], uid('FA-209', 2), group='ring')
ad = F.slot(uid('FA-220', 4), requires=[adapter], group='ring', label='FA-220-D · Roll adapter clevis')
adh = fastened(F, ad, uid('FA-220', 4), group='ring')
page(F, 'K11', 'Roll pins', 'Pin and cap the roll pins, then bolt the adapter clevis.', rpins+rcaps+rpin_hw+[ad]+adh)

# ------------------------------------------------- S4 pitch drive (existing slot ids and pages)
clevis_a = [copy_pitch_slot('pitch/FA-220__001', cradle_hw)]
for s in ['pitch/W-24__023', 'pitch/H-24070__013', 'pitch/W-24__024', 'pitch/H-24070__014']:
    clevis_a.append(copy_pitch_slot(s, OLD_FOOT['slots'][s]['requires']))
old_pages = {p['title']: p for p in OLD_FOOT['manual']}
def reuse_page(d, step, title, sids, requires_extra=None):
    p = json.loads(json.dumps(old_pages[title])); p['step'] = step; p['slots'] = sids
    d.pages.append(p); d.step_slots[step] = list(sids)
reuse_page(F, 'D01', 'Cradle clevis', clevis_a)
# The pitch actuator's bench gains clevis B on its rod eye (08a review r1):
# the rod pin, keeper and screw go in there, so the prepared actuator carries
# B into the foot. A patch on the pitch actuator: its slots, a page after the
# rod eye, and the prepared milestone.
ROD_CLEVIS = [uid('FA-220', 2), uid('FA-221', 2), uid('FA-222', 2), 'W-12__054', 'H-12030__030']
rod_eye = PITCH['manual'][12]
assert rod_eye['title'] == 'Rod eye' and PITCH['manual'][13]['title'] == 'Ready to install' and len(PITCH['manual']) == 14
ROD_SLOTS = {}
for n, src in enumerate(ROD_CLEVIS):
    old = OLD_FOOT['slots']['pitch/'+src]
    ROD_SLOTS[src] = dict(accepts=old['accepts'], requires=list(rod_eye['slots']) if n == 0 else [ROD_CLEVIS[n-1]], pose_source=src,
                          label=old['label'], enclosed=False, merge_group='pitch-actuator-rod')
    if n: ROD_SLOTS[src]['target_offset'] = old['target_offset']
def capped_boxes(uid, frame, limit, depth=3, shave=.01):
    """Collision boxes for `uid` (its part frame) that stay within `limit` of
    `frame`'s origin: fitted boxes, split where they reach past it, and any box
    still past it shaved on its far faces by at most `shave`."""
    o = fs.position(frame)
    corners = lambda lo, hi: [[(lo, hi)[i >> k & 1][k] for k in range(3)] for i in range(8)]
    reach = lambda lo, hi: max(math.dist(fs.from_frame(uid, c), o) for c in corners(lo, hi))
    def split(lo, hi, d):
        fit = fs.fitted_box(uid, lo, hi)
        if fit is None: return []
        lo, hi = fit
        if reach(lo, hi) <= limit or d == 0: return [(lo, hi)]
        k = max(range(3), key=lambda a: hi[a]-lo[a]); mid = (lo[k]+hi[k])/2
        return split(lo, [mid if a == k else hi[a] for a in range(3)], d-1)+split([mid if a == k else lo[a] for a in range(3)], hi, d-1)
    out, here = [], fs.to_frame(uid, o)
    for lo, hi in split(*fs.bounds_local(uid), depth):
        lo, hi, start = list(lo), list(hi), list(lo)+list(hi)
        while reach(lo, hi) > limit:
            # Pull in the far corner's face along the axis it is farthest out on.
            far = max(corners(lo, hi), key=lambda c: math.dist(fs.from_frame(uid, c), o))
            k = max(range(3), key=lambda a: abs(far[a]-here[a]))
            if far[k] > here[k]: hi[k] -= .0005
            else: lo[k] += .0005
            assert all(abs(a-b) <= shave for a, b in zip(lo+hi, start)), (uid, lo, hi)
        out.append(dict(type='box', position=[round((a+b)/2, 4) for a, b in zip(lo, hi)], size=[round(b-a, 4) for a, b in zip(lo, hi)]))
    return out
# The prepared actuator must fit its bench stand's 0.55 m sphere about the
# FA-510 frame: B's chamfered land corner reaches 0.549 m, its bounds box 0.569 m.
ROD_SLOTS[uid('FA-220', 2)]['collision_shapes'] = capped_boxes(uid('FA-220', 2), PITCH['frame_source'], .5495)
rod_page = dict(title='Ring clevis', goal='Pin FA-220-B to the rod eye.', slots=list(ROD_CLEVIS),
                objectives=[dict(op='fit', slots=[s]) for s in ROD_CLEVIS[:3]]+[dict(op='fit', slots=ROD_CLEVIS[3:])], view='components',
                diagram_views=[dict(diagram('FA-220-B • rod eye', ROD_CLEVIS, [uid('FA-525', 2), uid('FA-526', 2), uid('FA-527', 2)]),
                                    offsets=offsets(ROD_CLEVIS), direction=[-1, .6, -.8])])
ready = dict(PITCH['manual'][13]); ready['slots'] = list(PITCH['slots'])+ROD_CLEVIS
PITCH_MILESTONES = dict(PITCH['milestones']); PITCH_MILESTONES['prepared'] = list(PITCH['milestones']['prepared'])+ROD_CLEVIS
pitch = F.slots['pitch'] = dict(OLD_FOOT['slots']['pitch']); F.slots['pitch']['requires'] = clevis_a+pins+caps+pin_hw
# On the foot: B's two bolts down into the ring, then the base pin through the longeron port.
ring_bolts = [copy_pitch_slot(s, ['pitch'] if s.startswith('pitch/W-') else ['pitch/W-24__025' if s.endswith('15') else 'pitch/W-24__026'])
              for s in ['pitch/W-24__025', 'pitch/H-24070__015', 'pitch/W-24__026', 'pitch/H-24070__016']]
pitch_pins = []
for s in ['pitch/FA-221__001', 'pitch/FA-222__001', 'pitch/W-12__053', 'pitch/H-12030__029']:
    pitch_pins.append(copy_pitch_slot(s, OLD_FOOT['slots'][s]['requires']))
    F.slots[s]['merge_group'] = 'rear-fittings'
seat_page = json.loads(json.dumps(old_pages['Seat & pin actuator']))
ring_view = json.loads(json.dumps(old_pages['Ring clevis']['diagram_views'][0]))
seat_page.update(goal='Seat the actuator, bolt the ring clevis down, then pin the base end.', slots=['pitch']+ring_bolts+pitch_pins,
                 objectives=[dict(op='seat', slot='pitch'), dict(op='fit', slots=ring_bolts), dict(op='fit', slots=pitch_pins, where='base end')],
                 diagram_views=[ring_view, seat_page['diagram_views'][0]], step='D02')
assert seat_page['diagram_views'][1]['title'] == 'Base • pin and keeper'
F.pages.append(seat_page); F.step_slots['D02'] = list(seat_page['slots'])

# ------------------------------------------------- actuators: roll and forefoot repeat the pitch pages
def role(i):
    """An actuator part's role: its FA-02 name without the actuator words."""
    return re.sub(r'^(Pitch|Roll and forefoot|Roll|Forefoot) ', '', fs.part_name(i))
def actuator_map(act):
    """Pitch source -> the same piece in actuator `act` (fa02-identity-switch-plan.md
    §1, twin rule): parts by family and role, fasteners stack by stack within the
    twin owner, in the same order in each actuator's frame."""
    pitch = [i for i in SOURCES if fs.record(i).get('actuator') == 'P']
    mapping = {}
    for i in pitch:
        if fs.is_hardware(i): continue
        # The same role in the same family (FA-02 numbers the roll gaskets front
        # first), copies of one role in id order.
        twins = [j for j in SOURCES if fam(j) == fam(i) and fs.record(j).get('actuator') == act and role(j) == role(i)]
        pitch_twins = [j for j in SOURCES if fam(j) == fam(i) and fs.record(j).get('actuator') == 'P' and role(j) == role(i)]
        assert len(twins) == len(pitch_twins), (i, twins, pitch_twins)
        mapping[i] = twins[pitch_twins.index(i)]
    # Stacks of one owner pair in the same order in each actuator's frame: by
    # axial station (10 mm bands), then by angle about the axis. The roll and
    # forefoot actuators are larger than the pitch, so their holes sit 25-160 mm
    # from the pitch's; only the order carries over.
    def ordered(pairs, frame):
        def key(pair):
            x, y, z = frame(fs.seat(pair[1]))
            return (round(z/.01), round(math.degrees(math.atan2(y, x))) % 360)
        return sorted(pairs, key=key)
    here, there = fs.actuator_frame('P'), fs.actuator_frame(act)
    for owner in sorted({fs.owner(i) for i in pitch if fs.is_hardware(i)}, key=fs.natural):
        mine, twins = ordered(fixings(owner), here), ordered(fixings(mapping[owner]), there)
        assert len(mine) == len(twins), owner
        for (bolt, washer), (tb, tw) in zip(mine, twins):
            assert fam(tb) == fam(bolt) and fam(tw) == fam(washer), (bolt, tb)
            mapping[bolt], mapping[washer] = tb, tw
    assert len(mapping) == len(pitch) == 91
    return mapping
ROD_FAMILIES = {'FA-517', 'FA-518'}
def actuator_definition(id, act, title, pn, steps, group):
    m = actuator_map(act)
    rev = {v: k for k, v in m.items()}
    d = Definition(id, title, root=m['FA-513__001'], frame_source=m[PITCH['frame_source']], interaction='components',
                   service_access='open_station', work_locations=['station'], part_id=pn, render_groups=True)
    rod_eye = {m[x] for x in [uid('FA-525', 2), uid('FA-526', 2), uid('FA-527', 2)]}
    rod_sources = {i for i in m.values() if fam(i) in ROD_FAMILIES} | rod_eye
    rod_sources |= {i for i in m.values() if fs.is_hardware(i) and fs.owner(i) in rod_eye | {m[uid('FA-517')], m[uid('FA-518')]}}
    def sid_of(pitch_sid):
        return 'base' if pitch_sid == 'base' else m[pitch_sid]
    for psid, s in PITCH['slots'].items():
        src = m[s['pose_source']]
        new = dict(s); new['pose_source'] = src; new['accepts'] = kind_of(src)
        new['requires'] = [sid_of(r) for r in s['requires']]
        new['label'] = KIND_TITLE(new['accepts']) if new['accepts'] in KINDS else s['label']
        new['merge_group'] = group+('-rod' if src in rod_sources else '-base')
        d.slots[sid_of(psid)] = new
    d.data['bounds'] = bounds_of([s['pose_source'] for s in d.slots.values()], d.data['frame_source'])
    d.data['enclosure_source'] = d.data['frame_source']
    for name, members in PITCH['milestones'].items(): d.milestones[name] = [sid_of(x) for x in members]
    for step, (title_, pages_, goal) in zip(steps, CHUNKS):
        sids = [sid_of(x) for i in pages_ for x in PITCH['manual'][i]['slots']]
        objs = [dict(o, slots=[sid_of(x) for x in o['slots']]) for i in pages_ for o in PITCH['manual'][i].get('objectives', [])]
        # Each cloned piece is on its twin's FA-02 bench page.
        for x in sids:
            assert (fs.record(d.slots[x]['pose_source'])['bench_step'] or '').split('.')[0] == step, (step, x)
        p = dict(title=title_, goal=goal, slots=sids, objectives=objs, view='components', step=step,
                 diagram_views=[diagram(title_, [d.slots[x]['pose_source'] for x in sids], [])])
        d.pages.append(p); d.step_slots[step] = sids
    d.pages.append(dict(title='Ready to install', body=f'{pn} is ready. Pin it into the foot.', slots=list(d.slots), view='prepared'))
    return d, m
CHUNKS = [('Drive cartridge', [0], 'Mount the gearbox on the motor.'),
          ('Screw support', [1, 2, 3], 'Fit the coupling, bearing and lead screw, then lock the shaft.'),
          ('Nut and rod', [4, 5], 'Thread the nut on and join the output rod.'),
          ('Enclose the drive', [6, 7], 'Close the barrel around the drive and fit the guide key.'),
          ('Sensors and seals', [8, 9], 'Fit both end sensors, the plug, the front guide and seals.'),
          ('Close the housing', [10], 'Fit both end caps and bolt them shut.'),
          ('Both eyes', [11, 12], 'Build the base eye and the rod eye. Leave the rod at neutral.')]
def bounds_of(sources, frame):
    """Size of the sources' boxes in the frame source's part frame."""
    lo = [9]*3; hi = [-9]*3
    for s in sources:
        a, b = fs.bounds_source(s)
        for corner in ([x, y, z] for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])):
            p = fs.to_frame(frame, corner)
            for k in range(3):
                lo[k] = min(lo[k], p[k]); hi[k] = max(hi[k], p[k])
    return [round(hi[k]-lo[k], 3) for k in range(3)]
ROLL, ROLL_MAP = actuator_definition('roll_actuator', 'R', 'FA-500-R · Roll actuator', 'FA-500-R', [f'BR0{n}' for n in range(1, 8)], 'roll-actuator')
TOE, TOE_MAP = actuator_definition('forefoot_actuator', 'F', 'FA-500-F · Forefoot actuator', 'FA-500-F', [f'BF0{n}' for n in range(1, 8)], 'forefoot-actuator')
# The pitch actuator keeps its pages and ids; only its rigid bodies are named for merging.
pitch_rod = {uid('FA-517'), uid('FA-518'), uid('FA-525', 2), uid('FA-526', 2), uid('FA-527', 2)}
pitch_rod |= {i for i in (s['pose_source'] for s in PITCH['slots'].values()) if fs.is_hardware(i) and fs.owner(i) in pitch_rod}
PITCH_PATCH = {sid: dict(set=dict(merge_group='pitch-actuator-'+('rod' if s['pose_source'] in pitch_rod else 'base')))
               for sid, s in PITCH['slots'].items()}
PITCH_ASSEMBLY_PATCH = dict(set=dict(milestones=PITCH_MILESTONES), slots=PITCH_PATCH, add_slots=ROD_SLOTS,
                            manual_replace={'13': rod_page}, manual_append=[ready])

# ------------------------------------------------- S5 hinge
fb = [FORE.slot(uid('FA-211', n), requires=[beam[0]], group='forefoot-frame') for n in (1, 2)]
page(FORE, 'H01', 'Forefoot bushings', 'Press both FA-211 bushings into the moving lugs.', fb)
cf = FORE.slot(uid('FA-220', 6), requires=[beam[0]], group='forefoot-frame', label='FA-220-F · Forefoot lever clevis')
cfh = fastened(FORE, cf, uid('FA-220', 6), group='forefoot-frame')
page(FORE, 'H02', 'Lever clevis', 'Bolt FA-220-F on the hinge beam.', [cf]+cfh)
FORE.milestones['joinable'] = [s for s in FORE.slots if s not in [cf]+cfh]
forefoot = F.mount('forefoot', 'forefoot', 'joinable', 'FA-104__001', requires=xm_front, label='Forefoot frame',
                   support_required=True, source_supports=['foot_carriage'])
page(F, 'H03', 'Join the forefoot', 'Turn the toe carriage in until the lugs interleave.', [forefoot],
     [dict(op='seat', slot=forefoot, via=dict(machine='foot_jig', command='carriage:joined'))],
     note=dict(at=0, text='Hold E, then circle the mouse clockwise.'))
fw = [F.slot(uid('FA-212', n), requires=[forefoot], group='rear-fittings') for n in (1, 2)]
page(F, 'H04', 'Forefoot thrust washers', 'Drop both FA-212 washers into the lug gaps.', fw)
axle = F.slot(uid('FA-210'), requires=fw, group='rear-fittings')
acap = F.slot(uid('FA-213'), requires=[axle], group='rear-fittings')
acap_hw = fastened(F, acap, uid('FA-213'), group='rear-fittings')
page(F, 'H05', 'Forefoot axle', 'Push the axle in from the outer side, then cap it.', [axle, acap]+acap_hw)
LEVER = {'all': [filled('forefoot', cf)]+[filled('forefoot', s) for s in cfh]}
# The 08b stops bolt to FA-102 and bear on the hinge beam FA-106 (stop E under
# the axle, F on its pad at 30°); FA-220-F carries no lever, so they no longer
# wait for it (build-steps H06 follows the axle only). The forefoot actuator
# still does (D06).
toe_stops = stops(F, [uid('FA-230', 5), uid('FA-230', 6)], acap_hw, 'H06', 'Forefoot stops', 'Bolt both forefoot stops to FA-102.', 'rear-fittings', FROM_INBOARD, ['FA-102__001'])

# ------------------------------------------------- S6 roll drive
roll_mount = F.mount('roll_drive', 'roll_actuator', 'prepared', ROLL_MAP[PITCH['frame_source']], requires=clevis_c+[adapter, ad]+adh+rpins+rcaps+rpin_hw,
                     label='FA-500-R · Roll actuator', service_access='assisted', connections=[uid('FA-220', 3), uid('FA-220', 4)])
def drive_pins(prefix, mount_sid, n_base, n_rod, base_group, rod_group):
    out = []
    for n, group in ((n_base, base_group), (n_rod, rod_group)):
        pin = F.slot(prefix+uid('FA-221', n), source=uid('FA-221', n), requires=[mount_sid], group=group)
        keeper = F.slot(prefix+uid('FA-222', n), source=uid('FA-222', n), requires=[pin], group=group)
        (bolt, washer), = fixings(uid('FA-222', n))
        w = F.slot(prefix+washer, source=washer, requires=[keeper], group=group)
        b = F.slot(prefix+bolt, source=bolt, requires=[w], group=group)
        out += [pin, keeper, w, b]
    return out
roll_pins = drive_pins('roll_drive/', roll_mount, 3, 4, 'ring', 'adapter')
# One view per eye, titled as the pitch pages title theirs.
def eye_views(pins, clevises, housings):
    return [pinned(F, pins[:4], 'Base • pin and keeper', [clevises[0], housings[uid('FA-525', 1)]]),
            pinned(F, pins[4:], 'Rod • pin and keeper', [clevises[1], housings[uid('FA-525', 2)]])]
page(F, 'D03', 'Seat & pin the roll actuator', 'Seat FA-500-R behind the ring and pin both eyes.', [roll_mount]+roll_pins,
     [dict(op='seat', slot=roll_mount), dict(op='fit', slots=roll_pins[:4], where='base end'), dict(op='fit', slots=roll_pins[4:], where='rod end')],
     diagram_views=eye_views(roll_pins, [uid('FA-220', 3), uid('FA-220', 4)], ROLL_MAP))
rig_page('D04', 'Retract the core prop', 'Lower the core prop below the frame.', [op('prop:retract')], filled('foot', uid('FA-300')))

# ------------------------------------------------- S7 services
B = BOX
B.slot('base', source='FA-600__001', group='junction-box', label='FA-600 · Junction box housing')
sockets = [B.slot(uid('FA-604', n), requires=['base'], group='junction-box') for n in range(1, 5)]
page(B, 'BJ01', 'Box sockets', 'Fit all four bulkhead sockets in the housing.', sockets)
board = B.slot(uid('FA-603'), requires=['base'], group='junction-box')
page(B, 'BJ02', 'Controller board', 'Screw the controller board onto its standoffs.', [board]+fastened(B, board, uid('FA-603'), group='junction-box'))
gasket = B.slot(uid('FA-602'), requires=[board]+sockets, group='junction-box')
lid = B.slot(uid('FA-601'), requires=[gasket], group='junction-box')
page(B, 'BJ03', 'Close the box', 'Lay the gasket and screw the lid shut.', [gasket, lid]+fastened(B, lid, uid('FA-601'), group='junction-box'))
B.milestones['prepared'] = list(B.slots)
B.pages.append(dict(title='Ready to install', body='The junction box is closed. Fit it on its frame ears.', slots=list(B.slots), view='prepared'))
box = F.mount('junction_box', 'junction_box', 'prepared', 'FA-600__001', requires=cradle_hw, label='FA-600 · Junction box', service_access='assisted')
box_hw = fastened(F, box, uid('FA-600'), group='rear-fittings')
page(F, 'E01', 'Junction box', 'Seat the closed box on its ears and screw it down.', [box]+box_hw, [dict(op='seat', slot=box), dict(op='fit', slots=box_hw)])
def harness(step, harness_uid, clip_ids, requires, title, goal):
    sids = []
    if harness_uid:
        sids.append(F.slot(harness_uid, requires=requires, render='separate'))
    for c in clip_ids:
        cs = F.slot(c, requires=sids[:1] or requires)
        sids.append(cs); sids += fastened(F, cs, c)
    page(F, step, title, goal, sids)
    return sids
def clips(harness_uid): return [c for c in fs.family_ids('FA-607') if fs.record(c)['harness'] == harness_uid]
h_pitch = harness('E02', uid('FA-606', 1), clips(uid('FA-606', 1)), [box, 'pitch'], 'Pitch branch', 'Route FA-606-A to the pitch actuator and clip it.')
h_roll = harness('E03', uid('FA-606', 2), clips(uid('FA-606', 2)), [box, roll_mount], 'Roll branch', 'Route FA-606-B to the roll actuator and clip it.')
assert len(clips(uid('FA-605'))) == 5
h_main = harness('E04', None, clips(uid('FA-605')), [box, adapter], 'Main input clips', 'Fit the five main-input clips along its route.')
F.pages[-1]['note'] = dict(at=0, text='FA-605-L lays into these clips during the leg build.')

# ------------------------------------------------- S8 forefoot drive
clevis_e = [F.slot('toe_drive/'+uid('FA-220', 5), source=uid('FA-220', 5), requires=xm_front, group='rear-fittings', label='FA-220-E · Forefoot fixed clevis')]
clevis_e += fastened(F, clevis_e[0], uid('FA-220', 5), group='rear-fittings', prefix='toe_drive/')
page(F, 'D05', 'Forefoot fixed clevis', 'Bolt FA-220-E reaching back from FA-102.', clevis_e)
toe_mount = F.mount('toe_drive', 'forefoot_actuator', 'prepared', TOE_MAP[PITCH['frame_source']], requires=clevis_e+[forefoot, axle, acap]+acap_hw,
                    label='FA-500-F · Forefoot actuator', service_access='assisted', connections=[uid('FA-220', 5), uid('FA-220', 6)],
                    requires_state=LEVER, state_refusal='Fit the lever clevis first.')
toe_pins = drive_pins('toe_drive/', toe_mount, 5, 6, 'rear-fittings', 'forefoot-frame')
page(F, 'D06', 'Seat & pin the forefoot actuator', 'Seat FA-500-F on the centreline and pin both eyes.', [toe_mount]+toe_pins,
     [dict(op='seat', slot=toe_mount), dict(op='fit', slots=toe_pins[:4], where='base end'), dict(op='fit', slots=toe_pins[4:], where='rod end')],
     diagram_views=eye_views(toe_pins, [uid('FA-220', 5), uid('FA-220', 6)], TOE_MAP))
rig_page('D07', 'Open the toe clamp', 'Let the forefoot hang on its actuator.', [op('toe:open')], filled('foot', uid('FA-300')))
rig_page('D08', 'Stow the toe carriage', 'Turn the carriage out to STOW.', [op('carriage:stow')], filled('foot', uid('FA-300')))
h_toe = harness('E05', uid('FA-606', 3), clips(uid('FA-606', 3)), [box, toe_mount], 'Forefoot branch', 'Route FA-606-C to the forefoot actuator and clip it.')

# ------------------------------------------------- S9 sole
rig_page('P01', 'Roll onto its side', 'Roll the foot to 90°.', [op('roll:90')], filled('foot', uid('FA-300')))
carrier_r = F.slot(uid('FA-300'), requires=rails, group='rear-sole')
carrier_r_hw = fastened(F, carrier_r, uid('FA-300'), group='rear-sole')
page(F, 'P02', 'Rear sole carrier', 'Hang FA-300 on its spigots and bolt it up into the rails.', [carrier_r]+carrier_r_hw)
carrier_f = F.slot(uid('FA-301'), requires=[forefoot, axle], group='forefoot-sole')
carrier_f_hw = fastened(F, carrier_f, uid('FA-301'), group='forefoot-sole')
page(F, 'P03', 'Forefoot sole carrier', 'Hang FA-301 on its spigots and bolt it to the forefoot rails.', [carrier_f]+carrier_f_hw)
UNDERSIDE.extend(('foot', s) for s in [carrier_r]+carrier_r_hw+[carrier_f]+carrier_f_hw)
def on_axis(part, washer, reach):
    """Whether a part's frame origin lies on a fastener stack's hole line."""
    d = [a-b for a, b in zip(fs.position(part), fs.seat(washer))]
    along = sum(a*b for a, b in zip(d, fs.axis(washer)))
    return math.sqrt(max(0.0, sum(c*c for c in d)-along*along)) < .001 and abs(along) < reach
def sleeves_for(pad):
    """The sleeves on the pad's four bolt holes, in bolt order."""
    out = [[v for v in fs.family_ids('FA-305') if on_axis(v, washer, .1)] for _, washer in fixings(pad)]
    assert len(out) == 4 and all(len(v) == 1 for v in out), (pad, out)
    return [v[0] for v in out]
def pad_page(step, pad, carrier_sid, carrier_hw, group, title):
    s = F.slot(pad, requires=[carrier_sid]+carrier_hw, group=group)
    sl = [F.slot(x, requires=[s], group=group) for x in sleeves_for(pad)]
    hw = []
    for (bolt, washer), sleeve in zip(fixings(pad), sl):
        w = F.slot(washer, requires=sl, group=group); b = F.slot(bolt, requires=[w], group=group); hw += [w, b]
    UNDERSIDE.extend(('foot', x) for x in [s]+sl+hw)
    page(F, step, title, 'Hang the pad on its lip, sleeve its four bores and bolt it.', [s]+sl+hw)
pad_page('P04', uid('FA-302', 1), carrier_r, carrier_r_hw, 'rear-sole', 'Outer heel pad')
pad_page('P05', uid('FA-302', 2), carrier_r, carrier_r_hw, 'rear-sole', 'Inner heel pad')
pad_page('P06', uid('FA-303', 1), carrier_r, carrier_r_hw, 'rear-sole', 'Outer midfoot pad')
pad_page('P07', uid('FA-303', 2), carrier_r, carrier_r_hw, 'rear-sole', 'Inner midfoot pad')
pad_page('P08', uid('FA-304', 1), carrier_f, carrier_f_hw, 'forefoot-sole', 'Outer forefoot pad')
pad_page('P09', uid('FA-304', 2), carrier_f, carrier_f_hw, 'forefoot-sole', 'Inner forefoot pad')
rig_page('P10', 'Roll upright', 'Roll the foot back to 0°.', [op('roll:0')], filled('foot', uid('FA-402')))

# ------------------------------------------------- S10 armour
rig_page('R01', 'Sole support to handover', 'Raise the sole support under all six pads.', [op('lift:sole', 'foot_carrier')], filled('foot', uid('FA-402')))
rig_page('R02', 'Open the rear clamps', 'Hand the foot to the sole support.', [op('clamps:open')], filled('foot', uid('FA-402')))
OPEN = dict(machine='foot_jig', state=dict(rear_clamps_closed=False))
ARMOUR = []   # slots placed with the clamp beams sprung up (the Foot cradle refuses them while the beams swing or are held)
def shell(step, part, requires, group, title, goal, extra_gate=None):
    s = F.slot(part, requires=requires, group=group, requires_state={'all': [OPEN, extra_gate]} if extra_gate else OPEN, state_refusal='Open the rear clamps first.')
    # Each captive screw's collar lies on its stack's axis.
    collars = [[v for v in fs.family_ids('FA-405') if on_axis(v, washer, .05)] for _, washer in fixings(part)]
    assert len(collars) == 4 and all(len(v) == 1 for v in collars), (part, collars)
    collars = [v[0] for v in collars]
    # The collar holds the screw captive from behind its washer, so it goes in first.
    hw = []
    for (screw, washer), collar in zip(fixings(part), collars):
        co = F.slot(collar, requires=[s], group=group); w = F.slot(washer, requires=[co], group=group); sc = F.slot(screw, requires=[w], group=group)
        hw += [co, w, sc]
    collar_slots = hw[::3]; screws = [x for x in hw if x not in collar_slots]
    page(F, step, title, goal, [s]+hw, [dict(op='fit', slots=[s]), dict(op='fit', slots=collar_slots), dict(op='fit', slots=screws, where='captive screws')])
    ARMOUR.extend(('foot', x) for x in [s]+hw)
    return [s]+hw
heel = shell('A01', uid('FA-402'), rails+xm_rear, 'heel-cover', 'Heel cover', 'Slide FA-402 forward onto the rear frame and screw it on.')
upper = shell('A02', uid('FA-401-L'), xm_front+h_pitch+h_roll+h_main+h_toe, 'upper-plate', 'Upper plate', 'Lower FA-401-L around the adapter and screw it down.')
STOWED = dict(machine='foot_jig', state=dict(carriage='stow'))
toecap = shell('A03', uid('FA-400'), [carrier_f], 'toe-cap', 'Toe cap', 'Lower FA-400 onto the forefoot and screw it down.', STOWED)
F.slots[uid('FA-400')]['state_refusal'] = 'Open the clamps, stow the carriage.'
inner = shell('A04', uid('FA-403-L'), [upper[0]]+pins, 'inner-guard', 'Inner guard', 'Fit FA-403-L above the plate skirt.')
outer_guard = shell('A05', uid('FA-404-L'), [upper[0], 'pitch'], 'outer-guard', 'Outer guard', 'Fit FA-404-L from the outer aisle.')

# ------------------------------------------------- milestones, checks, outputs
F.milestones['complete'] = list(F.slots)
F.milestones['cradle_secured'] = [cradle]+cradle_hw
F.milestones['sole_complete'] = [s for s in F.slots if F.slots[s].get('merge_group') in ('rear-sole', 'forefoot-sole')]
F.milestones['pitch_secured'] = clevis_a+['pitch']+ring_bolts+pitch_pins
F.milestones['frame'] = [s for s in F.slots if F.slots[s].get('merge_group') == 'rear-frame' and s not in [cradle]+cradle_hw]
FORE.milestones['prepared'] = list(FORE.slots)
for d in (F, FORE):   # roll the foot onto its side only for the underside work
    for s in d.slots:
        pass
PLACEMENT = dict(underside=[f'{o}/{s}' for o, s in UNDERSIDE], armour=[f'{o}/{s}' for o, s in ARMOUR])

DEFS = [F, RING, FORE, ADAPTER, BOX, ROLL, TOE]
installed = [d.slots[s]['pose_source'] for d in DEFS for s in d.slots if 'accepts' in d.slots[s]]
pitch_sources = [s['pose_source'] for s in PITCH['slots'].values()]+ROD_CLEVIS
everything = installed+pitch_sources
dupes = [i for i, n in collections.Counter(everything).items() if n > 1]
assert not dupes, dupes
# Every foot source is installed exactly once, except the leg-owned ones.
assert set(everything) == set(SOURCES) - LEG_OWNED, sorted(set(everything) ^ (set(SOURCES) - LEG_OWNED))[:10]

# Every step in the design CSV has a page (bench pitch steps are the existing 13 pages).
step_pages = {s for d in DEFS for s in d.step_slots}
for row in STEPS:
    sid = row['step_id']
    if sid.startswith('BP') or sid.startswith('T'): continue
    assert sid in step_pages, sid

def item(i, location='bin'):
    rec = dict(instance_id=i, source_id=i, part_id=part_number(i) if kind_of(i) not in ('pad', 'sleeve') else fam(i), kind=kind_of(i))
    known = {'washer': 'W-24', 'w-12': 'W-12', 'bolt': 'H-24120', 'h-24070': 'H-24070', 'h-12030': 'H-12030', 'h-12040': 'H-12040',
             'h-12050': 'H-12050', 'lg-w36': 'W-36', 'fa-528-pitch': 'FA-528', 'fa-530__001': 'FA-530', 'fa-221-pitch': 'FA-221',
             'fa-222-pitch': 'FA-222', 'fa-526-pitch': 'FA-526', 'fa-527-pitch': 'FA-527', 'fa-220__001': 'FA-220-A', 'fa-220__002': 'FA-220-B'}
    rec['part_id'] = KINDS[rec['kind']]['family'] if rec['kind'] in KINDS else known.get(rec['kind'], rec['part_id'])
    if location != 'bin': rec['location'] = location
    return rec
ROOTS = {'FA-200__001', 'FA-104__001', 'FA-201__001', 'FA-600__001', ROLL_MAP['FA-513__001'], TOE_MAP['FA-513__001']}
new_items = [item(i, 'support:foot_cradle_pad' if i == 'FA-103__001' else 'bin') for i in sorted(installed) if i not in EXISTING]
assert len(new_items)+len(EXISTING) == len(everything)

# The ring, the forefoot's first rail and the adapter start along the kit
# table beside the jig (workshop-layout.json foot_jig.kit_table), as they did
# before leg holder Revision 3.2 moved the table 1.70 m with the jig and left
# them behind: the adapter fell off its end to the floor (FA-02 Phase 4).
LAYOUT = json.loads((ASSETS / 'workshop-layout.json').read_text())
KIT = LAYOUT['foot_jig']['kit_table']
BENCHES = {b['id']: b for b in LAYOUT['workshop']['parts_hall']['benches']}
def on_bench(bench, y, dx, dz):
    """A home on a workbench's top, from its west and north edges."""
    b = BENCHES[bench]
    return [round(b['x0'] + dx, 6), y, round(b['z0'] + dz, 6)]
KIT_TABLE, KIT_TOP = KIT['center'], KIT['center'][1]+KIT['size'][1]/2
def on_kit_table(y, along): return [KIT_TABLE[0], y, round(KIT_TABLE[2] + along, 6)]
def resting(base):
    """Home height that rests a build's root on the kit table, 1 mm over (the
    08a ring and adapter, whose frames keep FA-01's origins, and the forefoot's
    first rail, whose Phase 1/4 height of 0.86 m sank it 60 mm into the top)."""
    return round(KIT_TOP - fs.bounds_local(base)[0][1] + .001, 3)
BUILDS = [
    dict(id='ring', definition='ring', label='Ankle ring', base='FA-200__001', home=on_kit_table(resting('FA-200__001'), -1.05)),
    dict(id='forefoot', definition='forefoot', label='Forefoot frame', base='FA-104__001', home=on_kit_table(resting('FA-104__001'), .05), home_rotation_degrees=[0, 0, 0]),
    dict(id='roll_drive', definition='roll_actuator', label='Roll actuator', base=ROLL_MAP['FA-513__001'], home=on_bench('bench_3', .86177, 1.3, .4), home_rotation_degrees=[0, 0, 90]),
    dict(id='toe_drive', definition='forefoot_actuator', label='Forefoot actuator', base=TOE_MAP['FA-513__001'], home=on_bench('bench_4', .86177, 1.3, .4), home_rotation_degrees=[0, 0, 90]),
    dict(id='junction_box', definition='junction_box', label='Junction box', base='FA-600__001', home=on_bench('bench_3', .86, 2.42, .18)),
    # 0.15 m short of Phase 4's 1.1: the 08a adapter's clevis D bracket reaches
    # 0.34 m behind its frame, under C01's empty spreader bar as the ride steps
    # down beside the jig (crane_ride_clearance_test); now 4 cm clear of it.
    dict(id='adapter', definition='ankle_adapter', label='Roll adapter', base='FA-201__001', home=on_kit_table(resting('FA-201__001'), .95)),
]
# The prepared right foot shows every foot source its own slots don't hold,
# mirrored as R- (workshop_world.gd _mirror_foot_context), shells and collars
# included (FA-02 Phase 3; user, 2026-12-22: "mirror the shells"). They are
# context, not stock, so the left-only -L families need no -R numbers.
old_items = {p.get('source_id', p['instance_id']) for p in CONFIG['parts']+LEG['parts']+ROBOT['parts']}
right_context = sorted((u for u in SOURCES if u not in old_items), key=fs.natural)
assert {base(u) for u in right_context} >= {'FA-400', 'FA-401', 'FA-402', 'FA-403', 'FA-404', 'FA-405'}
# Foot kit families (the Foot Bay racks), big two-hand parts first.
kit = collections.OrderedDict()
for rec in new_items:
    if rec['instance_id'] in ROOTS or rec.get('location'): continue
    k = rec['kind']
    if k in KINDS or k in ('pad',): kit.setdefault(KINDS[k]['family'] if k in KINDS else 'FA-302', KINDS.get(k, {}).get('carry_class', 'two_hand'))
# The heel pads were the retired bench builds' roots; they are rack stock now.
kit.setdefault('FA-302', 'two_hand')

# Collision for parts whose bounds box would bury other connections' aim
# points: the bounds-box fallback (workshop.gd) put the F10, F14 and F15
# fasteners inside FA-104's box (Phase 1 review). Each box is the tight fit of
# the part's own surface inside a coarse region of its part frame (metres,
# foot_sources.fitted_box); a part not listed keeps its bounds box.
# foot_aim_visibility_test checks every foot connection can be seen.
def mirrored(regions):
    return {name: ([-hi[0], lo[1], lo[2]], [-lo[0], hi[1], hi[2]]) for name, (lo, hi) in regions.items()}
RAIL_REGIONS = {   # FA-104-A: the box-section rail, its inboard flanges, the fin, post and boss on top
    'tube': ([-.235, -.13, -.67], [-.028, .125, .27]),
    'rear_flange': ([-.028, .025, 0], [.13, .09, .27]),
    'front_flange': ([-.028, .025, -.67], [.13, .09, -.4]),
    'rear_fin': ([-.2, .125, 0], [-.05, .24, .27]),
    'front_post': ([-.2, .125, -.67], [-.05, .24, -.4]),
    'boss': ([-.3, -.13, -.2], [-.235, .24, 0]),
}
TOE_BEAM_ENDS = {   # FA-105, left end: the bolted plate over the rail's flange and the outer box
    'plate_l': ([-.465, .06, -.1], [-.345, .13, .1]),
    'outer_l': ([-.67, -.13, -.1], [-.465, .13, .1]),
}
HINGE_BEAM_END = {   # FA-106, left end: the hinge lug bracket behind the bolted plate
    'bracket_l': ([-.47, -.14, -.235], [-.30, .14, .07]),
}
def foot_regions(uid, regions):
    """Regions given in foot mm (+X inner, +Y forward, +Z up; x0, x1, y0, y1,
    z0, z1) as boxes in the part frame of `uid` (identity basis)."""
    assert fs.quaternion(uid) == [0.0, 0.0, 0.0, 1.0], uid
    o = fs.position(uid)
    return {name: ([x0/1000-o[0], z0/1000-o[1], -y1/1000-o[2]], [x1/1000-o[0], z1/1000-o[1], -y0/1000-o[2]])
            for name, (x0, x1, y0, y1, z0, z1) in regions.items()}
# FA-103-L, the ankle cradle: its bounds box filled the space between the
# cheeks, which buried the K03 bushings in the ring at PREP (Phase 2).
CRADLE_SIDE = {   # left (-X) side, foot mm
    'longeron': (-720, -600, -720, 1000, 380, 800),
    'post_front': (-720, -600, 380, 600, 800, 1500), 'post_rear': (-720, -600, -660, -420, 800, 1500),
    'cheek_base': (-640, -440, -200, 200, 380, 690), 'cheek': (-560, -440, -145, 145, 690, 1090),
    'cheek_top': (-590, -440, -110, 110, 1090, 1160), 'inner_rail': (-450, -300, -170, 170, 330, 560),
}
CRADLE_REGIONS = {**{k+'_l': v for k, v in CRADLE_SIDE.items()},
                  **{k+'_r': (-x1, -x0, y0, y1, z0, z1) for k, (x0, x1, y0, y1, z0, z1) in CRADLE_SIDE.items()},
                  'beam_front': (-600, 600, 170, 350, 380, 700), 'beam_rear': (-600, 600, -430, -170, 380, 700),
                  'outrigger': (-600, -200, 350, 1000, 380, 700), 'front_r': (450, 600, 350, 800, 380, 700)}
# FA-201, the 08a roll adapter (part frame, metres): its bounds box reached
# 22-43 mm over the flange top to its roll tab and centre boss, so the leg's
# W-36 seats on the shin flange and the parked FA-605 plug sat inside it.
# The right foot's mirrored context uses these boxes too (Phase 2 review).
ADAPTER_REGIONS = {
    'stub': ([-.05, -.34, -.08], [.05, -.21, .07]),
    'trunnions': ([-.1, -.22, -.23], [.1, .05, .23]),
    'hub_flange': ([-.19, -.17, -.15], [.19, -.13, .15]),
    'frame': ([-.19, -.13, -.15], [.19, .23, .15]),
    # In two, its rounded top apart: one box's far corner reached 552 mm from the
    # stand's middle, past the 550 a workbench stand turns, and no stand took the
    # adapter (2026-12-25; the metal reaches 541).
    'rear_bracket': ([.05, .02, .1], [.33, .28, .35]),
    'rear_bracket_top': ([.05, .28, .1], [.33, .3, .35]),
    'plate': ([-.27, .23, -.23], [.29, .315, .23]),
    'boss': ([-.11, .3, -.08], [.11, .34, .07]),
    'tab': ([.29, .23, -.23], [.37, .36, -.1]),
}
COLLISION_REGIONS = {
    'FA-103__001': foot_regions('FA-103__001', CRADLE_REGIONS),
    'FA-201__001': ADAPTER_REGIONS,
    'FA-104__001': RAIL_REGIONS,
    'FA-104__002': mirrored(RAIL_REGIONS),
    'FA-105__001': {'middle': ([-.345, -.13, -.1], [.345, .13, .1]), **TOE_BEAM_ENDS,
                    **{k.replace('_l', '_r'): v for k, v in mirrored(TOE_BEAM_ENDS).items()}},
    'FA-106__001': {'beam': ([-.33, -.14, -.265], [.33, .14, -.105]), 'plate': ([-.47, .035, -.39], [.47, .085, -.235]), **HINGE_BEAM_END,
                    **{k.replace('_l', '_r'): v for k, v in mirrored(HINGE_BEAM_END).items()}},
}
for source, regions in COLLISION_REGIONS.items():
    shapes, fits = [], []
    for name, (lo, hi) in regions.items():
        fit = fs.fitted_box(source, lo, hi)
        assert fit is not None, (source, name)
        fits.append(fit)
        shapes.append(dict(type='box', position=[round((a+b)/2, 4) for a, b in zip(*fit)], size=[round(b-a, 4) for a, b in zip(*fit)]))
    if source == 'FA-201__001':
        # Every vertex of the adapter lies in one of its boxes (none of it left
        # without collision).
        left = [p for t in fs.frame_triangles(source) for p in t
                if not any(all(lo[k]-1e-4 <= p[k] <= hi[k]+1e-4 for k in range(3)) for lo, hi in fits)]
        assert not left, (source, left[:3])
    KINDS[kind_of(source)]['collision_shapes'] = shapes

definitions = dict(version=1, parts={k: {x: y for x, y in v.items() if x != 'image_source'} for k, v in KINDS.items()},
                   assemblies={d.id: d.out() for d in DEFS},
                   assembly_patches=dict(pitch_actuator=PITCH_ASSEMBLY_PATCH),
                   manual_removals=dict(left_leg=['Deliver the foot']))
content = dict(version=1, parts=new_items, builds=BUILDS, remove_builds=['pad_1', 'pad_2'],
               supports=dict(foot_jig=dict(assemblies=['foot'], assembly_ids=['foot']),
                             foot_prop=dict(assemblies=['ring'], assembly_ids=['ring']),
                             foot_carriage=dict(assemblies=['forefoot'], assembly_ids=['forefoot']),
                             foot_cradle_pad=dict(parts=['fa-103-l'], item_ids=['FA-103__001'])),
               rigging_parts=['fa-103-l'], rigging_items=['FA-103__001'],
               foot_location='support:foot_jig', placement=PLACEMENT, right_foot_context=right_context,
               kit=[dict(family=f, carry_class=c) for f, c in kit.items()],
               left_only_families=sorted(v['family'] for v in KINDS.values() if v['family'].endswith('-L')),
               images={k: v['image_source'] for k, v in KINDS.items()},
               # The foot's source GLBs, loaded by workshop_world.gd through the
               # part frames in sources.json.
               foot_glbs=[fs.RES_DIR+name for name in fs.GLBS])

# Robot manual chapters: every step in the design's order, by owner page.
OWNER = {'foot': 'foot', 'ring': 'ring', 'forefoot': 'forefoot', 'ankle_adapter': 'adapter',
         'junction_box': 'junction_box', 'roll_actuator': 'roll_drive', 'forefoot_actuator': 'toe_drive'}
where = {}
for d in DEFS:
    for index, p in enumerate(d.pages):
        if 'step' in p: where[p['step']] = [OWNER[d.id], index]
for n in range(1, 14): where[f'BP{n:02}'] = ['pitch', n-1]
# The pitch bench's ring clevis page (part of D02 in the design) comes just before D02.
BENCH_BEFORE = {'D02': ['pitch', 13]}
CHAPTER_STAGES = [('left_foot_frame', 'Left-foot frame', ('S1', 'S2')), ('left_foot_core', 'Left-foot ankle and pitch drive', ('S3', 'S4')),
                  ('left_foot_drives', 'Left-foot hinge, drives and wiring', ('S5', 'S6', 'S7', 'S8')), ('left_foot_sole', 'Left-foot sole and armour', ('S9', 'S10'))]
chapters = []
for cid, title, stages in CHAPTER_STAGES:
    steps = [step for r in STEPS if r['stage'].split()[0] in stages and r['step_id'] in where
             for step in ([BENCH_BEFORE[r['step_id']]] if r['step_id'] in BENCH_BEFORE else [])+[where[r['step_id']]]]
    chapters.append(dict(id=cid, title=title, after=[chapters[-1]['id']] if chapters else [], steps=steps))
def patch_chapters(text):
    lines = text.split('\n')
    out, skip = [], False
    for line in lines:
        if line.strip().startswith(('{"id": "left_heel_pads"', '{"id": "left_pitch_actuator"', '{"id": "left_foot_')):
            skip = True
            if not any(l.startswith('    {"id": "left_foot_frame"') for l in out):
                for c in chapters:
                    out.append('    {"id": "%s", "title": "%s", "after": %s,' % (c['id'], c['title'], json.dumps(c['after'])))
                    out.append('     "steps": %s},' % json.dumps(c['steps']))
            continue
        if skip and line.strip().startswith('"steps"'):
            continue
        skip = False
        out.append(line)
    text = '\n'.join(out)
    text = text.replace('"after": ["left_heel_pads", "left_pitch_actuator"]', '"after": ["left_foot_sole"]')
    # The left leg's "Deliver the foot" page is retired (manual_removals): every
    # later left-leg page moves up one (the build, its recovery reference and
    # the sole pallet's recovery after the docking).
    leg_steps = json.dumps([['left_leg', n] for n in range(1, 13)])
    text = text.replace('"steps": '+leg_steps, '"steps": '+json.dumps([['left_leg', n] for n in range(1, 12)]))
    text = text.replace('["left_leg", 14, "Left leg: supported construction recovery"]', '["left_leg", 13, "Left leg: supported construction recovery"]')
    text = text.replace('["pelvis", 11], ["left_leg", 15]]', '["pelvis", 11], ["left_leg", 14]]')
    return text

def dump(path, data):
    text = json.dumps(data, indent=1, ensure_ascii=False)+'\n'
    return path, text
outputs = [dump(ASSETS/'foot-build-definitions.json', definitions), dump(ASSETS/'foot-build-content.json', content),
           (ASSETS/'manual-chapters.json', patch_chapters((ASSETS/'manual-chapters.json').read_text()))]
if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--check', action='store_true'); args = parser.parse_args()
    for path, text in outputs:
        if args.check: assert path.read_text() == text, f'Regenerate {path.name} with author_foot_build.py'
        else: path.write_text(text)
    counts = {d.id: len(d.slots) for d in DEFS}
    print(f'FOOT_BUILD PASS: {len(everything)} objects ({len(new_items)} new stock), slots {counts}, kit families {len(kit)}, pages {sum(len(d.pages) for d in DEFS)}')
