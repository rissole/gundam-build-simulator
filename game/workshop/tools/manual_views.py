"""Author close views of distant fastening sites without changing build slots."""


def split_view(page, first, captions, directions):
    """Partition a single figure by slot, retaining its faint surroundings."""
    view, = page["diagram_views"]
    groups = [[], []]
    for slot, uid in zip(page["slots"], view["sources"], strict=True):
        groups[0 if first(slot) else 1].append(uid)
    assert all(groups), page["title"]
    page["diagram_views"] = [
        dict(view, title=title, sources=group, direction=direction)
        for title, group, direction in zip(captions, groups, directions, strict=True)
    ]
