"""Turn the finished bell onto the inclined rollers and prove it runs free."""
from bell_lip_storage import HANDLING
import bell_crane as crane

STAGE, TITLE = "booster_bell_turn", "Bell turnover"


def pages(doc, manual, slots, seal, root, lips, add, fit, unit):
    trip = crane.OVERS[unit]
    cradle = "right" if unit == 1 else "left"
    frame_id = crane.machine("bell_turnover", unit)
    bed_id = crane.machine("bell_bed", unit)
    rim = [sid for sid in lips if slots[sid]["accepts"] == "bp-275"]
    scope = dict(service_crane=dict(task=trip))
    released = dict(machine="service_crane", task=trip, phase="released")
    clear = dict(machine=frame_id, state=dict(clear=True))

    def control(machine, command, **extra):
        return dict(op="operate", machine=machine, command=command, **extra)

    def ride(verb):
        row = control("service_crane", "ride_"+verb, task=trip, completed_by=released)
        if verb == "land":
            row["requires_state"] = dict(released, phase="arrived")
        return row

    def frame(verb):
        return control(frame_id, verb, task=trip, completed_by=released if verb != "clear" else clear)

    def bed(verb):
        return control(bed_id, verb)

    home = control(crane.machine("bell_table", unit), "home", hide_when_met=True)
    pickup = [ride("call"), ride("pickup"), frame("grip"), ride("engage")]
    if unit == 1:
        add("Bell cradle", "Turn the table home and park the mobile platform clear. Raise the cradle and pin the crossbars.",
            [], [home, bed("rise"), bed("pin")], rim, {})
        goal = "Lower the frame over the lip. Pull the jaw bar and engage the magnets."
    else:
        # Both rails are already pinned under the first bell.
        pickup.insert(0, home)
        goal = "Turn the table home and park the platform clear. Lower the frame, pull the jaw bar and engage the magnets."
    add("Lifting jaws", goal, [], pickup, rim, {}, machine_scope=scope, completed_by=released)
    add("Turnover", f"Lift the bell. Pull down on the pins, select the {cradle} cradle and turn the rake wheel.",
        [], [frame("roll"), frame("slew"), frame("rake")], rim, {}, completed_by=released)
    add(cradle.capitalize()+" cradle", "Land on the rollers. Hold the catch grip, release the magnets and lift the frame clear.",
        [], [ride("carry"), ride("land"), bed("lock"), ride("release"), frame("clear")], rim, {},
        machine_scope=scope, completed_by=dict(all=[released, clear, dict(machine=bed_id, state=dict(locked=True))]))
    # The spring-backed seal is drawn compressed. Keep the bottom of its
    # section in the groove and let the free face stand 6 mm higher.
    doc["parts"]["bp-276"].update(handling=HANDLING["BP-276"], finish="carbon composite")
    slots[seal].update(requires=[sid for sid in lips if sid not in rim], render="separate",
                       requires_state=clear, state_refusal="Lift the frame clear",
                       target_offset=[-.426 if unit == 1 else .426, .0125, 0], sight_depth=.035,
                       approach=dict(start=[0, .20, 0], duration=.5, extension=.006))
    add("Neck seal", "Press the seal into the groove from the mobile platform. Lower the platform, step off and pull the rim one full turn.",
        [seal], [fit([seal]), bed("lap")], [root], {seal: [0, .20, 0]})
    manual[-1]["diagram_views"][0].update(direction=[-.65, 1, .45], up=[0, 1, 0])
