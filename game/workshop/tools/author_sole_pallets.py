"""Sole pallet #1 as crane-carried equipment (leg holder Revision 3.3).

The crane carries model records only, and pallet #1 travels alone once: from
the foot rig at the dispatch to its rest beside the right-foot store (crane
task `empty_pallet`). Pallet #2 has no record: it always travels with the
right foot. Where each pallet is follows from milestones, crane delivery and
the tailstock (scripts/sole_pallets.gd). leg_cradle.gd draws the pallet on the
foot rig or the fork; this record's body is shown only on the crane and the
rest. Geometry follows the rail's `pallet` spec, as leg_cradle.gd `_pallet`.

A step of author_leg_prototype.py's robot content chain (robot-content.json,
robot-definitions.json); run that script, or this one, to regenerate or --check.
"""
from pathlib import Path

PALLET = "sole_pallet"


def boxes(pallet):
    """Pallet pieces (id, lo, hi) in its sole frame: top face at the sole
    datum (y -0.002), x across, z along the foot."""
    w = pallet["width"]/2; o = pallet["opening"]; top = -.002; bottom = top-pallet["thickness"]
    z0 = pallet["centre"]-pallet["length"]/2; z1 = pallet["centre"]+pallet["length"]/2
    mid = (top+bottom)/2; pin = pallet["pin"]; lug = pallet["lugs"]
    out = [("toe", [-w, bottom, z0], [w, top, -o]), ("heel", [-w, bottom, o], [w, top, z1])]
    for side in (-1, 1):
        out.append((f"side_{side}", [min(side*o, side*w), bottom, -o], [max(side*o, side*w), top, o]))
        a, b = side*pallet["pins"][0], side*pallet["pins"][1]
        out.append((f"pin_{side}", [min(a, b), mid-pin/2, -pin/2], [max(a, b), mid+pin/2, pin/2]))
    for n, (dz, side) in enumerate([(dz, side) for dz in (-lug["z"], lug["z"]) for side in (-1, 1)], 1):
        a, b = side*lug["x"][0], side*lug["x"][1]; z = pallet["centre"]+dz
        out.append((f"lug_{n}", [min(a, b), bottom, z-lug["length"]/2], [max(a, b), top+lug["top"], z+lug["length"]/2]))
    return [(name, [round(v, 6) for v in lo], [round(v, 6) for v in hi]) for name, lo, hi in out]


def extend(trial, layout):
    """Pallet #1's sources, parent record and supports; returns its definition."""
    pallet = layout["workshop"]["rail"]["pallet"]
    task = layout["crane"]["tasks"]["empty_pallet"]
    context = []
    for name, lo, hi in boxes(pallet):
        uid = "SP-"+name
        center = [round((a+b)/2, 6) for a, b in zip(lo, hi)]
        size = [round(b-a, 6) for a, b in zip(lo, hi)]
        trial["sources"][uid] = dict(family="SP-PALLET", position=center, rotation_degrees=[0, 0, 0],
            primitives=[dict(shape="box", center=[0, 0, 0], size=size)],
            motion_shapes=[dict(type="box", position=[0, 0, 0], size=size)],
            mass_kg=round(size[0]*size[1]*size[2]*7800, 3), mass_center=center)
        context.append(uid)
    trial["parents"] = [p for p in trial["parents"] if p["id"] != PALLET]+[dict(id=PALLET, definition=PALLET,
        label="Sole pallet", location="support:"+task["source_support"], home=list(task["source_pose"]["position"]))]
    for support in (task["source_support"], task["receiver_support"]):
        trial["supports"][support] = dict(assemblies=[PALLET], assembly_ids=[PALLET])
    for key in ("assemblies", "assembly_ids"):
        if PALLET not in trial["supports"]["crane_rigging"][key]:
            trial["supports"]["crane_rigging"][key].append(PALLET)
    return dict(title="Sole pallet", carry_class="equipment", bounds=[2.1, .27, 3.5], work_locations=["support"],
        interaction="components", context_sources=context, slots={}, supplied_milestones=["prepared"],
        milestones={"prepared": []}, manual=[dict(title="Sole pallet", view="overview", slots=[],
        body="Lift the pallet by its four lift lugs.")])


def empty_pallet_page():
    """The right leg's crane page before the right foot's (`Deliver the foot`):
    the empty pallet rides the crane from the foot rig to its rest. The ride's
    landing ghost is the pallet itself, at the rest. Authored as a console trip
    like every crane page; author_crane_ride.py turns it into ride steps."""
    crane = "service_crane"
    return dict(title="Empty pallet", goal="Crane the empty pallet from the foot rig to its rest beside the right foot.", slots=[],
        objectives=[dict(op="operate", machine=crane, command="pickup", task="empty_pallet"),
                    dict(op="operate", machine=crane, command="down"), dict(op="connect", machine=crane),
                    dict(op="operate", machine=crane, command="up"),
                    dict(op="operate", machine=crane, command="go:receiver", task="empty_pallet"),
                    dict(op="operate", machine=crane, command="down"), dict(op="operate", machine=crane, command="up")],
        view="components", context_sources=[],
        diagram_views=[dict(title="Empty pallet", sources=[], context=[], offsets={}, direction=[-1, 1, 1], up=[0, 1, 0], context_padding=.08)])


if __name__ == "__main__":
    # A step of the robot content chain: regenerate (or --check) through it.
    import subprocess, sys
    here = Path(__file__).resolve().parent
    sys.exit(subprocess.run([sys.executable, str(here/"author_leg_prototype.py")]+sys.argv[1:]).returncode)
