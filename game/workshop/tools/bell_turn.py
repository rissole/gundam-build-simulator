"""Turn the finished bell onto the inclined rollers and prove it runs free."""
from bell_lip_storage import HANDLING

STAGE, TITLE = "booster_bell_turn", "Bell turnover"
TRIP = "bell_over_1"


def pages(doc, manual, slots, seal, root, lips, add, fit):
    rim = [sid for sid in lips if slots[sid]["accepts"] == "bp-275"]
    scope = dict(service_crane=dict(task=TRIP))
    released = dict(machine="service_crane", task=TRIP, phase="released")
    clear = dict(machine="bell_turnover", state=dict(clear=True))

    def control(machine, command, **extra):
        return dict(op="operate", machine=machine, command=command, **extra)

    def ride(verb):
        row = control("service_crane", "ride_"+verb, task=TRIP, completed_by=released)
        if verb == "land":
            row["requires_state"] = dict(released, phase="arrived")
        return row

    def frame(verb):
        return control("bell_turnover", verb, task=TRIP, completed_by=released if verb != "clear" else clear)

    def bed(verb):
        return control("bell_bed", verb)

    add("Bell cradle", "Turn the table home and park the mobile platform clear. Raise the cradle and pin the crossbars.",
        [], [control("bell_table", "home", hide_when_met=True), bed("rise"), bed("pin")], rim, {})
    add("Lifting jaws", "Lower the frame over the lip. Pull the jaw bar and engage the magnets.",
        [], [ride("call"), ride("pickup"), frame("grip"), ride("engage")], rim, {},
        machine_scope=scope, completed_by=released)
    add("Turnover", "Lift the bell. Pull down on the pins, select the right cradle and turn the rake wheel.",
        [], [frame("roll"), frame("slew"), frame("rake")], rim, {}, completed_by=released)
    add("Right cradle", "Land on the rollers. Hold the catch grip, release the magnets and lift the frame clear.",
        [], [ride("carry"), ride("land"), bed("lock"), ride("release"), frame("clear")], rim, {},
        machine_scope=scope, completed_by=dict(all=[released, clear, dict(machine="bell_bed", state=dict(locked=True))]))
    # The spring-backed seal is drawn compressed. Keep the bottom of its
    # section in the groove and let the free face stand 6 mm higher.
    doc["parts"]["bp-276"].update(handling=HANDLING["BP-276"], finish="carbon composite")
    slots[seal].update(requires=[sid for sid in lips if sid not in rim], render="separate",
                       requires_state=clear, state_refusal="Lift the frame clear",
                       target_offset=[-.426, .0125, 0], sight_depth=.035,
                       approach=dict(start=[0, .20, 0], duration=.5, extension=.006))
    add("Neck seal", "Press the seal into the groove from the mobile platform. Lower the platform, step off and pull the rim one full turn.",
        [seal], [fit([seal]), bed("lap")], [root], {seal: [0, .20, 0]})
    manual[-1]["diagram_views"][0].update(direction=[-.65, 1, .45], up=[0, 1, 0])
