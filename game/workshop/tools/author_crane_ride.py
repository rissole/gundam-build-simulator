"""Every crane trip is ridden from the hook platform (crane hook ride, 2026-12-19).

The component authors write crane pages as console trips (pickup, down,
connect, up, go:receiver, down or seat, up) because author_gantry_manual and
author_manual_progress derive gantry fronts, procedures and completion evidence
from that form. This last step of the robot content chain turns each bound page
into ride steps:

- a trip becomes ride_call, ride_pickup (the spreader onto the lifting points),
  ride_engage (the magnet switch), its upper gantry Open, ride_carry (the load
  over its landing), the landing (ride_land, or the seat via ride_seat) and
  ride_release; each ends with the trip's `released` phase. The engage and
  carry steps were requested by the user (playtest 2026-12-22). An arm's lower gantry Open comes first and ends at
  `delivered`. Work after the landing (the hip's jaws) follows the release.
- every ridden seat holds its landed load, so the rider releases the magnets
  before fastening: the follow-up page loses its crane raise and the upper
  gantry reopen before it, and the handovers the crane used to wait for (the
  shoulder's brakes and weight transfer, the backpack hinge taking its weight).

Page completion evidence and procedure tags stay as bound; a seat page's crane
proof moves from `delivered` to `released`.
"""

CRANE = "service_crane"
FRONTS = "workshop_access"
# Done by releasing the ridden load, not by separate steps.
HANDOVERS = {("left_shoulder", "check_brakes"), ("left_shoulder", "transfer_weight"),
             ("right_shoulder", "check_brakes"), ("right_shoulder", "transfer_weight"),
             ("backpack_hinge", "take_weight")}
# Per-trip notes for the ride itself, at the pickup step.
NOTES = {"pelvis": "Step onto the platform beside the console and press E on its red Operate cap. "
                   "W/A/S/D move where you look; Space and C raise and lower."}
# Fronts a trip closes before the call: the crown's store-to-fixture carry
# passes where the open upper leaves swing.
CLOSE_FIRST = {"head_crown_to_fixture": "upper_close"}
# The core is driven into its dock from the platform: its rope work starts at
# retention, so the delivery page's rope note moves to the next page.
NOTE_TO_NEXT_PAGE = {"core"}


def phase(task, name):
    return dict(machine=CRANE, task=task, phase=name)


def ride(command, task, **extra):
    return dict(op="operate", machine=CRANE, command=command, task=task, **extra,
                completed_by=phase(task, "released"))


def ride_pickup(task):
    """Call the platform, seat the spreader on the lifting points, engage the magnets."""
    return [ride("ride_call", task), ride("ride_pickup", task), ride("ride_engage", task)]


def trip(page):
    """The ridden objectives for a console trip page, and where its note goes."""
    objectives = page["objectives"]
    pickup = next(i for i, o in enumerate(objectives) if o.get("command") == "pickup")
    task = objectives[pickup]["task"]
    arrive = next(i for i, o in enumerate(objectives) if o.get("command") == "go:receiver")
    landing = next((o for o in objectives[arrive:] if o["op"] == "seat"), None)
    if landing:
        landing = dict(op="seat", slot=landing["slot"], task=task, via=dict(machine=CRANE, command="ride_seat"),
                       requires_state=phase(task, "arrived"), completed_by=phase(task, "released"))
    else:
        landing = ride("ride_land", task, requires_state=phase(task, "arrived"))
    fronts = {o["command"]: o for o in objectives if o.get("machine") == FRONTS}
    assert set(fronts) <= {"lower_open", "upper_open"}, (page["title"], fronts)
    out = [o for o in objectives[:pickup] if o.get("machine") != FRONTS]
    if task in CLOSE_FIRST:
        out.append(dict(op="operate", machine=FRONTS, command=CLOSE_FIRST[task], completed_by=phase(task, "released")))
    if "lower_open" in fronts:
        out.append(dict(fronts["lower_open"], completed_by=phase(task, "delivered")))
    out += ride_pickup(task)
    if "upper_open" in fronts:
        out.append(dict(fronts["upper_open"], completed_by=phase(task, "released")))
    out.append(ride("ride_carry", task))
    landing_at = len(out)
    out += [landing, ride("ride_release", task)]
    # Work after the landing that is neither crane nor guide motion.
    out += [o for o in objectives[arrive:] if o["op"] == "operate" and o.get("machine") not in (CRANE, FRONTS, "core_guide")]
    # A note stays on its step; a note on the arrival or landing stays on the landing.
    note_at = None
    if "note" in page:
        target = id(objectives[page["note"]["at"]])
        note_at = next((i for i, o in enumerate(out) if id(o) == target), None)
        if note_at is None and page["note"]["at"] >= arrive:
            note_at = landing_at
    return task, out, note_at


def ride_pages(recipes):
    for recipe in recipes.values():
        manual = recipe["manual"]
        for index, page in enumerate(manual):
            objectives = page.get("objectives", [])
            if not any(o.get("machine") == CRANE for o in objectives):
                continue
            if any(o.get("command") == "pickup" for o in objectives):
                task, page["objectives"], note_at = trip(page)
                for proof in page.get("completed_by", {}).get("all", []):
                    if proof == phase(task, "delivered"):
                        proof["phase"] = "released"
                if task in NOTE_TO_NEXT_PAGE:
                    assert "note" not in manual[index + 1], manual[index + 1]["title"]
                    manual[index + 1]["note"] = dict(at=0, text=page.pop("note")["text"])
                elif "note" in page:
                    assert note_at is not None, page["title"]
                    page["note"]["at"] = note_at
                if task in NOTES:
                    assert "note" not in page, page["title"]
                    page["note"] = dict(at=next(i for i, o in enumerate(page["objectives"]) if o.get("command") == "ride_pickup"),
                                        text=NOTES[task])
            else:
                # A release page: the rider already let go after landing.
                kept = [o for o in objectives if o.get("machine") != CRANE and (o.get("machine"), o.get("command")) not in HANDOVERS
                        and not (o.get("machine") == FRONTS and o.get("command") == "upper_open")]
                if "note" in page:
                    # A note on a dropped step moves to the last remaining one.
                    target = id(objectives[page["note"]["at"]])
                    page["note"]["at"] = next((i for i, o in enumerate(kept) if id(o) == target), len(kept) - 1)
                page["objectives"] = kept
