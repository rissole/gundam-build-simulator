"""Last stand and bench pages. Keep inventory, strokes and diagrams together."""
from itertools import groupby


class StandBook:
    def __init__(self, stock, frame, homes, rows):
        self.stock = stock
        self.frame = frame
        self.homes = homes
        self.rows = rows
        self.kinds = {item["instance_id"]: item["kind"] for item in stock["items"]}
        self.next_step = 99

    def page(self, step, group):
        assert step == self.next_step, (step, self.next_step)
        return Page(self, step, group)


class Page:
    def __init__(self, book, step, group):
        self.book = book
        self.step = step
        self.group = group
        self.row = book.rows[step - 1]
        source = book.stock["order"][step - 1]
        assert source["title"] == self.row["title"]
        self.ids = source["slots"][:]
        self.slots = book.frame["slots"]
        self.sources = book.stock["sources"]
        self.objectives = []
        self.placed = []
        self.contacts = []

    def _seat(self, uid):
        assert uid in self.ids and uid not in self.slots, uid
        kind = self.book.kinds[uid]
        spec = dict(accepts=kind, pose_source=uid, requires=[next(reversed(self.slots))], page=self.group)
        if kind in self.book.stock["parts"]:
            spec["label"] = self.book.stock["parts"][kind]["title"]
        if self.sources[uid]["kg"] < .5:
            spec["collision_shapes"] = []
        self.slots[uid] = spec
        self.placed.append(uid)
        return spec

    def parts(self, ids):
        for _, group in groupby(ids, self.book.kinds.get):
            run = list(group)
            for uid in run:
                assert uid not in self.book.homes, uid
                spec = self._seat(uid)
                if len(run) >= 4 and self.sources[uid]["carry"] == "pocket":
                    spec["sweep"] = run[0]
            self.objectives.append(dict(op="fit", slots=run))

    def control(self, cmd, label, contact, axis=None, **extra):
        strokes = self.book.frame["strokes"]
        assert cmd not in strokes, cmd
        load = extra.pop("load", "")
        assert contact in self.slots or contact == load, (cmd, contact)
        strokes[cmd] = dict(label=label, grip=self.sources[contact]["family"], contact=contact,
                            after=next(reversed(self.slots)), axis=axis or [0, 0, 0], load=load, **extra)
        self.contacts.append(contact)
        row = dict(op="operate", machine="head_hoist", command=cmd,
                   completed_by=dict(machine="head_hoist", owner="@self", turned=cmd))
        if load:
            row["slots"] = [load]
        self.objectives.append(row)

    def load(self, uid, cmd, label, axis, **extra):
        self.control(cmd, label, uid, axis, load=uid, **extra)
        self._seat(uid).update(stroke=cmd, support_required=True, source_supports=[self.book.homes[uid]])

    def finish(self, goal, *, direction=None, context=None):
        assert sorted(self.placed) == sorted(self.ids), self.row["title"]
        title = self.row["title"]
        if context is None:
            context = [uid for uid, slot in self.slots.items()
                       if slot["page"] == self.group and uid not in self.placed]
        shown = self.placed or list(dict.fromkeys(self.contacts))
        view = dict(title=title, sources=shown, context=[s for s in context if s not in shown],
                    offsets={}, direction=direction or [.45, .55, -1], up=[0, 1, 0])
        self.book.frame["manual"].append(dict(title=title, goal=goal, slots=self.placed,
                                              view="components", objectives=self.objectives, diagram_views=[view]))
        self.book.next_step += 1


def build(stock, frame, homes, rows):
    import author_head_power
    import author_head_face
    import author_head_crest

    book = StandBook(stock, frame, homes, rows)
    for module, milestone in ((author_head_power, "power"), (author_head_face, "face"), (author_head_crest, "ready")):
        module.build(book)
        frame["milestones"][milestone] = list(frame["slots"])
    assert book.next_step == len(rows) + 1
