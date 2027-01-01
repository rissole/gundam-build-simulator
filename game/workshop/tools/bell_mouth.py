"""The bell's lower manifold and shield, assembled mouth up on the table."""
from bell_lip_storage import HANDLING
from bell_wall import radial
import bell_crane as crane

STAGE, TITLE = "booster_bell_mouth", "Lower bell ring"


def mouth(doc, slots, pieces, hoops, add, fit, trip, moves, move):
    seal, ring, *wedges = pieces
    assert ring == crane.LOWER and len(wedges) == 12
    nuts = [sid for sid in hoops if slots[sid]["accepts"] == "n-10"]
    doc["parts"]["bp-266"]["handling"] = HANDLING["BP-266"]
    slots[seal].update(requires=nuts, render="separate", target_offset=[0, 0, .786], sight_depth=.03,
                       approach=dict(start=[0, -.30, 0], duration=.55))
    slots[ring].update(requires=[seal], support_required=True, source_supports=["crane_rigging"])
    # Approach from the open bore. The mallet meets the heel, not the nose
    # that runs through the tongue. Offsets follow each seat's quaternion.
    inward = {}
    for i, sid in enumerate(wedges):
        slots[sid].update(requires=[ring], render="separate", sight_depth=.025,
                          target_offset=radial(15, -.023))
        inward[sid] = radial(i*30+15, -1)
    moves["wedges"] = dict(how="tap", pieces=wedges, name="Wedge", far=.12, outs=inward,
                            grip=radial(15, -.023), near=.04, refresh_contact=True)
    home = dict(op="operate", machine="bell_table", command="home", hide_when_met=True,
                completed_by=dict(any=[dict(machine="bell_table", state=dict(home=True)),
                                       dict(owner=crane.BELL, slot=ring)]))
    add("Lower ring", "Move the parts trolley clear. Fit the seal from the mobile platform, then land the ring.",
        [seal, ring], [fit([seal]), home, *trip(ring)], hoops,
        {seal: [0, -.30, 0], ring: [0, -.50, 0]}, machine_scope=dict(service_crane=dict(task=crane.TASK[ring])),
        completed_by=dict(all=[dict(owner=crane.BELL, slot=ring), trip(ring)[-1]["completed_by"]]))
    add("Wedges", "Turn the rim to bring each tongue close. Tap a wedge out through each slot.",
        wedges, [fit(wedges), move("wedges")], [ring],
        {sid: radial(i*30+15, -.12) for i, sid in enumerate(wedges)})


FILL_STAGE, FILL_TITLE = "booster_bell_fill", "Bell coolant"


def coolant(slots, pieces, mouth, add, fit):
    inlet, vent, valve = pieces
    proof = dict(machine="bell_table", state=dict(filled=True))
    for sid in pieces:
        slots[sid].update(render="separate", sight_depth=.02,
                          target_offset=[0, -.03 if sid == valve else -.0125, 0],
                          approach=dict(start=[0, -.10, 0], above=[0, -.013, 0],
                                        slide=.18, duration=.68, turns=6))
    slots[valve].update(requires=mouth[2:])
    for sid in (inlet, vent):
        slots[sid].update(requires=[valve], requires_state=proof, state_refusal="Finish filling the bell")
    pour = dict(op="operate", machine="bell_table", command="fill", completed_by=proof)
    add("Coolant", "Fit the relief valve. Hold the flask until the return runs clear, then fit both plugs.",
        [valve, inlet, vent], [fit([valve]), pour, fit([inlet, vent])], mouth[1:],
        {sid: [0, -.10, 0] for sid in pieces})
