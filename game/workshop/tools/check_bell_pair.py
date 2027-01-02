"""Authoring checks for both bell manuals and the stock reserved by Swap."""
from collections import Counter
from math import dist


def opposite(ids, page, slots, sources):
    """One fit lights two diametrically opposed seats, each with its own screw or stud."""
    assert len(ids) == 4, ids
    first, screw, other, mate = ids
    assert slots[first]["accepts"] == slots[other]["accepts"], ids
    for piece, fastener in ((first, screw), (other, mate)):
        assert set(ids).isdisjoint(slots[piece]["requires"]), ids
        assert page["fasten_first"][piece] == fastener and slots[fastener]["requires"] == [piece], ids
    x, y, z = sources[first]["position"]
    assert dist([-x, y, -z], sources[other]["position"]) < .0001, ids


def manual(unit, build, sources):
    slots = build["slots"]
    seen = {build["root_slot"]}
    paired = {"bp-259", "bp-262", "bp-271", "bp-272"}
    for page in build["manual"]:
        supplies = []
        for objective in page["objectives"]:
            if objective["op"] == "seat":
                supplies.append(objective["slot"])
            if objective["op"] == "fit":
                group = objective["slots"]
                supplies.extend(group)
                if unit == 2 and slots[group[0]]["accepts"] in paired:
                    opposite(group, page, slots, sources)
        assert supplies == page["slots"], page["title"]
        for sid in supplies:
            assert sid not in seen and seen.issuperset(slots[sid]["requires"]), (page["title"], sid)
            seen.add(sid)
        for view in page["diagram_views"]:
            assert seen.issuperset(view["context"]), view["title"]
            assert set(view["offsets"]).issubset(view["sources"]), view["title"]
            assert all(sources[sid]["unit"] == unit for sid in view["sources"]), view["title"]
    assert seen == slots.keys(), seen ^ slots.keys()


def audit(reg, doc, chapters):
    registered = {uid: s for uid, s in reg["sources"].items() if s["sub"] == "bell"}
    assert Counter(item["instance_id"] for item in doc["items"]) == Counter(registered.keys())
    for item in doc["items"]:
        uid = item["instance_id"]
        assert item["source_id"] == uid and item["kind"] == registered[uid]["family"].lower(), uid
    expected, drawings_by_unit = [], []
    for unit in (1, 2):
        owner = f"booster_bell_{unit}"
        build = doc["assemblies"][owner]
        drawings = [p for p in reg["order"] if p["sub"] == "bell" and p["unit"] == unit]
        ready = [uid for p in drawings for uid in p["slots"]]
        lipped = [uid for p in drawings if p["page"] != "b12" for uid in p["slots"]]
        assert build["root_slot"] == build["frame_source"] == ready[0], owner
        assert build["milestones"]["ready"] == ready and build["milestones"]["lipped"] == lipped, owner
        assert set(ready) == build["slots"].keys() == {k for k, v in registered.items() if v["unit"] == unit}
        for sid, slot in build["slots"].items():
            assert slot["pose_source"] == sid and slot["accepts"] == registered[sid]["family"].lower(), sid
            for key in ("node", "position", "quaternion", "frame"):
                assert doc["sources"][sid][key] == registered[sid][key], (sid, key)
        manual(unit, build, doc["sources"])
        expected.extend([owner, i] for i in range(len(build["manual"])))
        drawings_by_unit.append(ready)
    # Opposite cues and a different crane trip must preserve all physical dependencies.
    first, second = (doc["assemblies"][f"booster_bell_{unit}"]["slots"] for unit in (1, 2))
    twin = dict(zip(*drawings_by_unit))
    assert len(twin) == len(first) == len(second)
    for sid, other in twin.items():
        assert first[sid]["accepts"] == second[other]["accepts"], (sid, other)
        assert [twin[k] for k in first[sid]["requires"]] == second[other]["requires"], (sid, other)
    actual = [step for ch in chapters["chapters"] for step in ch.get("steps", []) if step[0] in doc["assemblies"]]
    assert actual == expected, "Bell chapter steps do not match the two manuals"
