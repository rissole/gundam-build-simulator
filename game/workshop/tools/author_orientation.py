"""Author the orientation room's content: the drive cog build and the door lock.

Writes assets/orientation-content.json and the cog parts' catalogue images.
Geometry comes from assets/orientation-cog-sources.json (the model frame: origin
on the axis at the hub flange's back face, +X toward the cell); the lock's seat
comes from the layout. `--check` asserts the files are current.

The build's frame (frame_source OR-100__FRAME) is the model frame turned 90°
about Z, so the cog's axis runs along the frame's -Y. Workshop builds are carried
and hung on stands in PREP_BASIS (a -90° turn about X), which then holds the cell
face toward the player: on the stand the screws face away (turn the stand to
reach them), and a cog carried to the lock arrives already facing its seat, with
only a roll about its own axis left to snap.

The two retaining screws are H-12025, not H-12030: the game keeps one drawer per
part number, the hangar's Fasteners cabinet already holds H-12030, and the room
is sealed once its door locks. Astra's bolt seats keep their source ids.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"
PATH = ASSETS / "orientation-content.json"
SOURCES = ASSETS / "orientation-cog-sources.json"
LAYOUT = ASSETS / "workshop-layout.json"

PARTS = {
    # Flange, body and key: a single bounding box would bury the ring's face.
    "or-100": dict(family="OR-100", variant="orientation", title="OR-100 · Cog hub", short_title="Cog hub", carry_class="hand",
                   collision_shapes=[dict(type="cylinder", radius=0.119, height=0.014, position=[0.007, 0, 0], rotation_degrees=[0, 0, 90]),
                                     dict(type="cylinder", radius=0.072, height=0.176, position=[0.102, 0, 0], rotation_degrees=[0, 0, 90]),
                                     dict(type="box", size=[0.124, 0.016, 0.024], position=[0.077, 0.075, 0])]),
    "or-110": dict(family="OR-110", variant="orientation", title="OR-110 · Gear ring", short_title="Gear ring", carry_class="hand"),
    "or-120": dict(family="OR-120", variant="orientation", title="OR-120 · Power cell", short_title="Power cell", carry_class="pocket"),
    "h-12025": dict(family="H-12025", variant="standard", title="H-12025 · M12 × 25 screw", short_title="M12 × 25 screw", carry_class="pocket"),
}
# Item id, kind, source id (pose and mesh), starting location.
ITEMS = [
    ("OR-100__001", "or-100", "OR-100__001", None),
    ("OR-110__001", "or-110", "OR-110__001", "bin"),
    ("OR-120__001", "or-120", "OR-120__001", "bin"),
    ("H-12025__001", "h-12025", "H-12030__OR1", "bin"),
    ("H-12025__002", "h-12025", "H-12030__OR2", "bin"),
]
BOLTS = ["H-12025__001", "H-12025__002"]
FRAME = "OR-100__FRAME"


def content(sources: dict, layout: dict) -> dict:
    for _, _, source, _ in ITEMS:
        assert source in sources, f"{SOURCES.name} lacks {source}"
    room = layout["workshop"]["orientation"]
    slots = {"base": dict(accepts="or-100", requires=[], pose_source="OR-100__001"),
             # Aim at the ring's front face, above the key: its centre is inside the hub.
             "OR-110__001": dict(accepts="or-110", requires=["base"], pose_source="OR-110__001",
                                 target_offset=[0.05, 0.11, 0], label="Gear ring")}
    for uid, (_, _, source, _) in zip(BOLTS, ITEMS[3:]):
        # Seen through the ring from the front the seats are 57 mm deep; reach them
        # from the back, where they are 9 mm deep, by turning the cog.
        slots[uid] = dict(accepts="h-12025", requires=["OR-110__001"], pose_source=source,
                          sight_depth=0.04, label="M12 × 25 screw")
    slots["OR-120__001"] = dict(accepts="or-120", requires=["base"], pose_source="OR-120__001", label="Power cell")
    fitted = ["OR-110__001", *BOLTS, "OR-120__001"]
    cog = dict(title="Drive cog", root_slot="base", frame_source=FRAME, work_locations=["station"],
               milestones=dict(prepared=["base", *fitted]), slots=slots,
               manual=[dict(title="Build the drive cog", goal="Build the cog at the workbench.",
                            view="prepare", slots=fitted,
                            objectives=[dict(op="fit", slots=["OR-110__001"]), dict(op="fit", slots=BOLTS),
                                        dict(op="fit", slots=["OR-120__001"])],
                            note=dict(at=1, text="Hold or tap R, then move the mouse to turn the cog."))])
    lock = dict(title="Door lock", work_locations=["fixture"],
                milestones=dict(complete=["cog"], cog_secured=["cog"]),
                slots=dict(cog=dict(assembly="drive_cog", milestone="prepared", requires=[],
                                    snap_position=[0, 0, 0], snap_rotation_degrees=[0, 0, 90],
                                    target_offset=[0, -0.1, 0], label="Drive cog")),
                # Page 0 is the orientation's first step: basic movement, its rows
                # ticking from play in any order (title and goal user-approved
                # 2026-12-19, zoom added 2026-12-29). No figure: the keys are on the rows.
                manual=[dict(title="Basic movement", goal="Walk, jump, crouch and zoom.", view="install", slots=[],
                             figure=False,
                             objectives=[dict(op="operate", machine="orientation", command=command, independent=True)
                                         for command in ["walk", "jump", "crouch", "zoom"]]),
                        dict(title="Fit the drive cog", goal="Fit the cog to the door lock.",
                             view="install", child_slot="cog", slots=["cog"],
                             objectives=[dict(op="seat", slot="cog"),
                                         dict(op="operate", machine="orientation", command="pin"),
                                         dict(op="operate", machine="orientation", command="open")])])
    items = []
    for uid, kind, source, location in ITEMS:
        record = dict(instance_id=uid, source_id=source, part_id=PARTS[kind]["family"], kind=kind)
        if location:record["location"] = location
        items.append(record)
    home = room["cog_home"]
    return dict(
        version=1, sources="res://assets/orientation-cog-sources.json",
        # Never stocked or drawn: only its transform is used, as the build's frame.
        frames={FRAME: dict(sources["OR-100__001"], rotation_degrees=[0, 0, 90])},
        parts=PARTS, assemblies=dict(drive_cog=cog, door_lock=lock), items=items,
        builds=[dict(id="drive_cog", definition="drive_cog", label="Drive cog", base="OR-100__001",
                     home=home["position"], home_rotation_degrees=home["rotation_degrees"])],
        # The lock's frame: +X out of the wall into the room (world -X), the turn axis.
        # The slot's 90° Z turn seats the build frame's -Y (the cog's axis) on it.
        parents=[dict(id="door_lock", definition="door_lock", label="Door lock",
                      home=room["lock"]["cog_seat"], rotation_degrees=[0, 180, 0])],
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    sources = json.loads(SOURCES.read_text())
    document = content(sources, json.loads(LAYOUT.read_text()))
    # Schematic catalogue thumbnails from the sources' primitives, as for robot parts.
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from author_leg_prototype import catalogue_images
    document["parts"] = {key: dict(value) for key, value in PARTS.items()}
    catalogue_images(args.check, document["parts"], document["items"], sources, {})
    text = json.dumps(document, indent=1, ensure_ascii=False) + "\n"
    if args.check:
        assert PATH.read_text() == text, "Regenerate with author_orientation.py"
    else:
        PATH.write_text(text)
    print(f"ORIENTATION_CONTENT PASS: {len(document['items'])} items; byte equality={args.check}")


if __name__ == "__main__":
    main()
