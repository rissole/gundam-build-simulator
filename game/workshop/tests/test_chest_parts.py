"""The chest's generated parts data against the design: every piece of the whole chest is either in the
game's file or in the rest's, in an order that can be followed, on a model of the right size; and the files are current."""
import csv
import json
import math
import re
import struct
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path

GAME = Path(__file__).resolve().parents[1]
DESIGN = GAME.parents[1] / "design" / "torso" / "chest" / "parts"
sys.path.insert(0, str(GAME / "tools"))
from glb_io import read  # noqa: E402
from author_chest_parts import BY_HAND  # noqa: E402

# Split in the game: the design has one number for the right one and the left one, and neither fits the other's place.
HANDED = {"CH-337-B", "CH-571", "CH-937-A", "CH-957"}
# parts.csv counts a cable for each of the four side screens; only the two lower ones have one (screens.py).
HALF = {"CH-675"}
# Modelled another size than the design's plain solids, as reviewed: pressed ribs, a domed guard, cut-back
# hubs and brackets, the ring's gap, the spring's real wire.
OTHER_SIZE = {"CH-605", "CH-879-B", "CH-171", "CH-340", "CH-862-R", "CH-862-L", "R-120", "CH-957-R", "CH-957-L"}


def plain(number):
    if number in ("CH-337-R", "CH-337-L"): return "CH-337-B"
    if number == "CH-879-F": return "CH-879-L"
    return re.sub("-[RL]$", "", number) if re.sub("-[RL]$", "", number) in HANDED else number


def cross(a, b): return [a[k - 2] * b[k - 1] - a[k - 1] * b[k - 2] for k in range(3)]
def dot(a, b): return sum(x * y for x, y in zip(a, b))


def turned(q, p):
    t = [2 * c for c in cross(q[:3], p)]; u = cross(q[:3], t)
    return [p[k] + q[3] * t[k] + u[k] for k in range(3)]


def crossings(faces, points, d=(.5377, .6123, .5796)):
    """Count face crossings per ray. Parallel rays share each face's edges and determinant."""
    counts = [0] * len(points)
    for a, b, c in faces:
        e, f = ([v[k] - a[k] for k in range(3)] for v in (b, c))
        h = cross(d, f)
        det = dot(e, h)
        if abs(det) < 1e-12: continue
        for i, p in enumerate(points):
            s = [p[k] - a[k] for k in range(3)]
            u = dot(s, h) / det
            if not 0 <= u <= 1: continue
            g = cross(s, e)
            v = dot(d, g) / det
            counts[i] += 0 <= v and u + v <= 1 and dot(f, g) / det > 0
    return counts


class ChestParts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((GAME / "assets/chest/chest-parts.json").read_text())
        cls.rest = json.loads((GAME / "assets/chest/rest/chest-rest.json").read_text())
        cls.kinds = {**cls.rest["parts"], **cls.data["parts"]}
        with open(DESIGN.parents[3] / "models/chest/parts.csv", encoding="utf-8") as rows: cls.list = {r["part_id"]: r for r in csv.DictReader(rows)}

    def test_files_are_current(self):
        for tool in ("author_chest_parts.py", "author_chest_build.py"):
            done = subprocess.run([sys.executable, str(GAME / "tools" / tool), "--check"], capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_every_base_piece_is_fitted_once_on_its_own_page(self):
        data = json.loads((GAME / "assets/chest/chest-build.json").read_text())
        base = data["assemblies"]["chest_base"]
        chapters = json.loads((GAME / "assets/manual-chapters.json").read_text())["chapters"]
        steps = [page for chapter in chapters for owner, page in chapter.get("steps", []) if owner == "chest_base"]
        # The corner covers hook over the rear waist bolts, so they come last: once the chest is on the waist.
        corners = next(chapter for chapter in chapters if chapter["id"] == "chest")
        last = [page for owner, page in corners["steps"] if owner == "chest_base"]
        self.assertEqual(corners["after"], ["chest_corners"])
        self.assertEqual(corners["steps"][-1], ["pelvis", 25])  # the pull ends the chest (user, 2027-01-01)
        self.assertEqual([base["manual"][page]["title"] for page in last], ["Right corner cover", "Left corner cover"])
        self.assertEqual(steps, [page for page in range(len(base["manual"])) if page not in last] + last)
        requested = [base["root_slot"]]  # the first beam travels as the build
        for index, page in ((index, base["manual"][index]) for index in steps):
            places = [slot for action in page["objectives"] for slot in
                      ([action["slot"]] if action["op"] == "seat" else action.get("slots", []))]
            self.assertEqual(places, page["slots"], page["title"])
            if places or not index:
                # A mount's own page shows the whole mount by its base.
                shown = [base["slots"][slot]["pose_source"] for slot in places]
                # What was built on the floor stands: every piece of it.
                inside = lambda ident: [piece for spec in data["assemblies"][ident]["slots"].values()
                                        for piece in (inside(spec["assembly"]) if "assembly" in spec else [spec["pose_source"]])]
                whole = {base["slots"][ident]["pose_source"]: inside(ident) for ident in ["chest_turn","left_chest_turn","back_right",*data["stands"], *(i for i in data["assemblies"] if i.startswith("frame_")), "chest_foot", "chest_neck", "dock_narrow","dock_wide","dock_nose", "chest_front", "chest_top", "intake_right", "intake_left", "hatch_frame", "belly_rails", "belly_bottom", "belly_middle", "belly_top", "belly_panel", "cover_right", "cover_left"] if ident in base["slots"]}
                shown = [piece for slot in shown for piece in whole.get(slot, [slot])]
                self.assertCountEqual(page["diagram_views"][0]["sources"], shown if index else [base["root_slot"]], page["title"])
            for slot in places:
                self.assertLessEqual(set(base["slots"][slot]["requires"]), set(requested), slot)
                requested.append(slot)
        design = [sid for page in self.data["order"] if page["sub"] == "base" for sid in page["slots"]]
        self.assertEqual(requested[:len(design)], design)
        self.assertEqual(set(base["milestones"]["ready"]) | {base["root_slot"]}, set(design))
        # The cockpit latches itself in at the end of its ride, on its own manual's page.
        rides = [row for page in data["assemblies"]["cockpit_frame"]["manual"] for row in page["objectives"] if row.get("command") == "ride"]
        self.assertEqual([row["machine"] for row in rides], ["cockpit_work"])
        self.assertCountEqual(requested + ["cockpit_frame"], list(base["slots"]))
        fitted = {slot for slot in requested if "accepts" in base["slots"][slot]}
        apart = self.mount_pieces(data) + [piece for ident in data["stands"] for piece in data["assemblies"][ident]["slots"]]
        hub = data["assemblies"]["chest_hub_motor"]
        motor = [p for p in self.data["order"] if p["sub"] == "hubmotor" and p["unit"] == [1] and p["page"] != "m11"]
        self.assertEqual(list(hub["slots"]), [slot for p in motor for slot in p["slots"]])
        self.assertEqual([p["title"] for p in hub["manual"]], [p["title"] for p in motor])
        apart.extend(hub["slots"])
        joint = data["assemblies"]["chest_turn"]
        design = [p for p in self.data["order"] if p.get("unit")==[1] and (p["sub"]=="turn" or (p["sub"],p["page"])==("hubmotor","m11"))]
        sockets = [p for p in self.data["order"] if p["sub"]=="sockets" and p["unit"]==[1]]
        design.extend(sockets[4:18] + sockets[21:37])
        self.assertEqual([index for chapter in chapters for owner,index in chapter.get("steps", [])
                          if owner=="chest_turn"], list(range(len(design))))
        for page, source in zip(joint["manual"][31:],sockets[21:37],strict=True):
            self.assertEqual(page["slots"],source["slots"])
            self.assertEqual([sid for row in page["objectives"] for sid in row.get("slots",[])],source["slots"])
            for sid in source["slots"]:
                if sid.startswith(("C-","H-")) and source["page"]!="trial":
                    self.assertIn(joint["joint"]["strokes"][sid],[row.get("command") for row in page["objectives"]])
        self.assertEqual([p["title"] for p in joint["manual"]], [p["title"] for p in design])
        self.assertCountEqual(joint["slots"], ["motor","chest_cup"]+[s for p in design for s in p["slots"]])
        apart.extend(s for s in joint["slots"] if s not in ("motor","chest_cup"))
        halves = [data["assemblies"]["socket_half_"+str(i+1)] for i in range(2)]
        rings = sockets[18:21]
        for i,half in enumerate(halves):
            want = [u for p in rings for u in p["slots"][i*len(p["slots"])//2:(i+1)*len(p["slots"])//2]]
            self.assertEqual(list(half["slots"]), want)
            self.assertEqual([half["root_slot"]]+[s for p in half["manual"] for s in p["slots"]], want)
            apart.extend(want)
        ball = data["assemblies"]["socket_ball"]
        self.assertEqual(list(ball["slots"]), ["WG-12__001"])
        apart.append(ball["root_slot"])
        cup = data["assemblies"]["chest_cup"]
        pages = [p for p in self.data["order"] if p["sub"]=="sockets" and p["unit"]==[1]][:4]
        self.assertEqual(list(cup["slots"]), [uid for page in pages for uid in page["slots"]])
        self.assertEqual([p["title"] for p in cup["manual"]], [p["title"] for p in pages])
        apart.extend(cup["slots"])
        # Both sides use the same chapter cuts. Check each left source
        # against the second unit of the kit, including the handed parts.
        left = [p for p in self.data["order"] if p.get("unit")==[2] and p["sub"] in ("turn","hubmotor")]
        left += [p for p in self.data["order"] if p["sub"]=="sockets" and p["unit"]==[2]][:37]
        fitted_left = [sid for name in ("chest_hub_motor","chest_turn","chest_cup","socket_half_1","socket_half_2")
                       for sid, slot in data["assemblies"]["left_"+name]["slots"].items() if "accepts" in slot]
        self.assertCountEqual(fitted_left, [uid for p in left for uid in p["slots"]])
        apart.extend(fitted_left)
        for sub, count, total in (("wheels", 12, 140), ("floor", 14, 107), ("cage", 15, 173), ("interior", 6, 19)):
            steps = next(c["steps"] for c in chapters if c["id"] == "cockpit_" + sub)
            if sub == "cage":
                steps += next(c["steps"] for c in chapters if c["id"] == "cockpit_panels")
            self.assertEqual(len(steps), count)
            expected = [uid for p in self.data["order"] if p["sub"] == sub for uid in p["slots"]]
            if sub == "interior":
                expected = [sid for p in self.data["order"] if (p["sub"], p["page"]) in
                            (("pedals", "floor"), ("pedals", "heel"), ("seat", "bolt")) for sid in p["slots"]]
            self.assertEqual(len(expected), total)
            pieces = []
            for owner, index in steps:
                definition = data["assemblies"][owner]
                if index == 0:
                    pieces.append(definition["root_slot"])
                page = definition["manual"][index]
                pieces.extend(s for s in page["slots"] if "accepts" in definition["slots"][s])
                self.assertEqual(page["slots"], [sid for row in page["objectives"]
                    for sid in ([row["slot"]] if row["op"] == "seat" else row.get("slots", []))])
            self.assertCountEqual(pieces, expected)
            apart.extend(pieces)
        for unit, side in enumerate(("right", "left"), 1):
            intake = data["assemblies"]["intake_" + side]
            design = [p for p in self.data["order"] if p["sub"]=="intake" and p["unit"]==[unit]]
            self.assertEqual(len(intake["manual"]), 28)
            self.assertEqual(len(intake["slots"]), 150)
            self.assertEqual([intake["root_slot"]] + [s for p in intake["manual"] for s in p["slots"]],
                             [s for p in design for s in p["slots"]])
            apart.extend(intake["slots"])
        hatch = [p for p in self.data["order"] if p["sub"] == "hatch"]
        self.assertEqual((len(hatch), sum(len(p["slots"]) for p in hatch)), (29, 176))
        self.assertEqual([s for p in hatch[25:] for s in p["slots"]], [s for s in base["slots"] if s in self.data["sources"] and self.data["sources"][s]["sub"]=="hatch"])
        hatch = hatch[:25]
        for owner, pages in (("hatch_catch", hatch[:2]), ("hatch_opener", hatch[2:8]), ("hatch_frame", hatch[8:])):
            unit = data["assemblies"][owner]
            self.assertEqual([p["title"] for p in unit["manual"]], [p["title"] for p in pages])
            parts = [s for s, spec in unit["slots"].items() if "accepts" in spec]
            self.assertEqual(parts, [s for p in pages for s in p["slots"]])
            apart.extend(parts)
        self.assertEqual([s for s, spec in data["assemblies"]["hatch_frame"]["slots"].items()
                          if "assembly" in spec], ["hatch_catch", "hatch_opener"])
        cockpit = [u for u in data["assemblies"].values() if "cockpit" in u]
        self.assertEqual([len(u["manual"]) for u in cockpit], [22, 16, 10, 7, 7, 7, 9, 4, 22])
        bench = [s for u in cockpit for s in [u["root_slot"]] + [s for p in u["manual"] for s in p["slots"]]]
        frame = data["assemblies"]["cockpit_frame"]
        installed = [sid for c in chapters if c["id"] in ("cockpit_controls","cockpit_hinges","cockpit_windows")
                     for owner,index in c["steps"] for sid in frame["manual"][index]["slots"] if "accepts" in frame["slots"][sid]]
        self.assertEqual((len(bench), len(installed)), (723,39))
        self.assertCountEqual(bench + installed, [s for row in self.data["order"] if row["sub"] in ("sticks", "door", "screens") for s in row["slots"]])
        apart.extend(bench + installed)
        for owner, sub, count in (("chest_front", "front", 213), ("chest_top", "top", 106)):
            unit = data["assemblies"][owner]
            design = [s for p in self.data["order"] if p["sub"] == sub and p["page"] not in ("m1", "m2") for s in p["slots"]]
            self.assertEqual(len(design), count)
            self.assertEqual(list(unit["slots"]), design)
            self.assertEqual([s for p in unit["manual"] for s in p["slots"]], design)
            apart.extend(design)
        plates = [u for u in data["assemblies"].values() if "bed" in u.get("armour", {})]
        self.assertEqual([(name,sid) for name,u in data["assemblies"].items() if u in plates
                          for sid,spec in u["slots"].items() if "assembly" in spec], [("back_right","back_left")])
        fitted_plates = [s for u in plates for s in u["slots"] if "accepts" in u["slots"][s]]
        self.assertCountEqual(fitted_plates, [s for u in plates for p in u["manual"] for s in p["slots"] if "accepts" in u["slots"][s]])
        self.assertEqual(len(fitted_plates), 314)
        apart.extend(fitted_plates)
        # The neck's own builds, beside the chest.
        dock_bench = [name for name in ("dock_narrow","dock_wide","dock_nose") if name in data["assemblies"]]
        apart += [piece for ident in data["assemblies"] if ident.startswith("frame_") for piece in data["assemblies"][ident]["slots"]]
        apart += [piece for ident in dock_bench for piece in data["assemblies"][ident]["slots"]]
        apart += [piece for ident in ("chest_gear", "chest_nest", "chest_neck", "chest_foot") for piece, slot in data["assemblies"][ident]["slots"].items() if "accepts" in slot]
        self.assertCountEqual([item["instance_id"] for item in data["items"]], sorted(fitted) + apart + self.seat_pieces() + self.pedal_pieces())
        for item in data["items"]:
            sid = item["instance_id"]
            # The workshop's own trestles aren't the chest's.
            if "kit" not in data["sources"][sid]:
                self.assertEqual(data["sources"][sid], self.data["sources"][sid])
            if sid not in fitted:
                continue
            self.assertEqual(base["slots"][sid]["accepts"], item["kind"])
            self.assertEqual(base["slots"][sid]["pose_source"], sid)

    def pedal_pieces(self):
        pages = [p for p in self.data["order"] if p["sub"] == "pedals"]
        self.assertEqual(sum(len(p["slots"]) for p in pages), 69)
        return [sid for p in pages[:15] for sid in p["slots"]]

    def test_pedal_chapter(self):
        data = json.loads((GAME / "assets/chest/chest-build.json").read_text())
        chapters = json.loads((GAME / "assets/manual-chapters.json").read_text())["chapters"]
        steps = next(c["steps"] for c in chapters if c["id"] == "cockpit_pedals")
        self.assertEqual(len(steps), 15)
        fitted = []
        for owner, index in steps:
            definition = data["assemblies"][owner]
            if not index:
                fitted.append(definition["root_slot"])
            fitted.extend(s for s in definition["manual"][index]["slots"] if "accepts" in definition["slots"][s])
        self.assertCountEqual(fitted, self.pedal_pieces())
        self.assertEqual(len(fitted), 58)

    def seat_pieces(self):
        return [sid for p in self.data["order"] if p["sub"] == "seat" and p["page"] != "bolt" for sid in p["slots"]]

    def test_seat_chapter(self):
        data = json.loads((GAME / "assets/chest/chest-build.json").read_text())
        steps = next(c["steps"] for c in json.loads((GAME / "assets/manual-chapters.json").read_text())["chapters"] if c["id"] == "cockpit_seat")
        self.assertEqual(len(steps), 34)
        fitted = []
        for owner, index in steps:
            definition = data["assemblies"][owner]
            if not index:
                fitted.append(definition["root_slot"])
            for sid in definition["manual"][index]["slots"]:
                if "accepts" in definition["slots"][sid]:
                    fitted.append(sid)
        self.assertCountEqual(fitted, self.seat_pieces())
        self.assertEqual(len(fitted), 163)

    def test_the_skeleton_goes_on_as_the_design_has_it(self):
        base = json.loads((GAME / "assets/chest/chest-build.json").read_text())["assemblies"]["chest_base"]
        # The shoulder beam, the top bands and the front rail are builds of their own, on the floor stands.
        design = [page for page in self.data["order"] if page["sub"] == "skeleton" and page["slots"] and page["page"] not in ("beam", "bands", "railbuild", "tiebuild")]
        grown = [slot for page in base["manual"] for slot in page["slots"] if slot in {s for p in design for s in p["slots"]}]
        done = [page for page in design if set(page["slots"]) <= set(grown)]
        self.assertEqual(done, design[:len(done)])
        self.assertCountEqual(grown, [slot for page in done for slot in page["slots"]])
        # Everything here goes on with the chest down, and a page asks for one crane load at most.
        for slot in grown:
            gate = base["slots"][slot]["requires_state"]
            lowered, *more = [{"machine": one["machine"], "state": one["state"]} for one in gate.get("all", [gate])]
            self.assertEqual(lowered, {"machine": "chest_lift", "state": {"lowered": True}}, slot)
            # What goes on under a lifting post waits until that post is wound down.
            under = next((page["slots"][0] for page in base["manual"] if slot in page["slots"][1:] and "wind" in base["slots"][page["slots"][0]]), None)
            self.assertEqual(more, [{"machine": "thread_wind", "state": {f"wound:chest_base.{under}": True}}] if under else [], slot)
        # The two cradle trips share a page. Each must end with its own
        # pair of driven pins and release before the next pickup.
        flown = []
        for page in base["manual"]:
            groups = [page["slots"]]
            if page["title"] == "Cradles":
                groups = [page["slots"][:3], page["slots"][3:]]
                self.assertEqual([group[0] for group in groups], ["CH-152__001", "CH-152__002"])
                expected = []
                for task, group in zip(("cradle_front", "cradle_rear"), groups):
                    self.assertEqual(len(group), 3)
                    expected.extend((task, op) for op in ("ride_call", "ride_pickup", "ride_engage", "ride_carry", "seat"))
                    expected.extend([("", "fit"), ("", "drive")] * 2)
                    expected.append((task, "ride_release"))
                self.assertEqual([(o.get("task", ""), o.get("command", o["op"])) for o in page["objectives"]], expected)
            for group in groups:
                flown.append(sum(base["slots"][slot].get("source_supports") == ["crane_rigging"] for slot in group))
        self.assertLessEqual(max(flown), 1)

    def test_the_hoist_keeps_what_its_screws_hold(self):
        """The part, as many of its screws as the design asks for, Unhook, the rest: on one page, in this order."""
        data = json.loads((GAME / "assets/chest/chest-build.json").read_text())
        kept = {}
        for build in data["assemblies"].values():
            for page in build["manual"]:
                rows = page["objectives"]
                for n, row in enumerate(rows):
                    hold = build["slots"].get(row.get("slots", [""])[0], {}).get("hold")
                    if not hold:
                        continue
                    kept[build["slots"][row["slots"][0]]["accepts"]] = hold["count"]
                    self.assertEqual((len(row["slots"]), len(rows[n + 1]["slots"])), (1, hold["count"]), page["title"])
                    self.assertLessEqual(set(rows[n + 1]["slots"]), set(hold["screws"]))
                    self.assertEqual((rows[n + 2]["machine"], rows[n + 2]["command"]), ("floor_hoist", "unhook"))
        fitted = {slot.get("accepts") for build in data["assemblies"].values() for slot in build["slots"].values()}
        self.assertEqual(kept, {kind: part["held"] for kind, part in self.data["parts"].items() if part.get("held") and part["carry"] == "hoist" and kind in fitted})

    def test_the_neck_goes_together_as_the_design_has_it(self):
        data = json.loads((GAME / "assets/chest/chest-build.json").read_text())
        design = {page["page"]: page["slots"] for page in self.data["order"] if page["sub"] == "neck"}
        made = lambda ident: [slot for page in data["assemblies"][ident]["manual"] for slot in page["slots"]]
        self.assertEqual(made("chest_nest"), [slot for page in ("nest", "flange", "flangebolts", "spoke", "ring") for slot in design[page]])
        # Side by side, its walls first; the foot goes on later.
        self.assertCountEqual(made("chest_neck"), ["chest_nest"] + [slot for page in ("plates", "tray", "sides", "cover", "frontkey", "window") for slot in design[page]])
        self.assertCountEqual(data["assemblies"]["chest_neck"]["milestones"]["boxed"], design["plates"] + ["chest_nest"])
        for ident in ("chest_gear", "chest_nest", "chest_neck"):
            before = []
            for slot in made(ident):
                spec = data["assemblies"][ident]["slots"][slot]
                self.assertLessEqual(set(spec["requires"]), set(before), slot)
                self.assertTrue(spec["requires"] or spec["requires_state"], slot)
                before.append(slot)
            self.assertCountEqual(before, data["assemblies"][ident]["milestones"]["ready"])

    def test_what_is_built_on_the_stands_is_flown_whole(self):
        data = json.loads((GAME / "assets/chest/chest-build.json").read_text())
        base = data["assemblies"]["chest_base"]
        design = {page["page"]: page["slots"] for page in self.data["order"] if page["sub"] == "skeleton"}
        pieces = []
        for ident in data["stands"]:
            whole = data["assemblies"][ident]
            # The front rail has no first piece: either half goes onto the raised stands.
            root = whole.get("root_slot")
            fitted = [root] if root else []
            for page in whole["manual"]:
                self.assertEqual([slot for action in page["objectives"] for slot in action.get("slots", [])], page["slots"], page["title"])
                for slot in page["slots"]:
                    self.assertLessEqual(set(whole["slots"][slot]["requires"]), set(fitted), slot)
                    # Only once its first piece lies on the stands, or they stand ready for one.
                    self.assertEqual(whole["slots"][slot]["requires_state"], {"machine": "chest_stands", "state": {("on_" if root else "ready_") + ident: True}}, slot)
                    fitted.append(slot)
            self.assertCountEqual(whole["milestones"]["ready"], fitted)
            self.assertEqual((base["slots"][ident]["assembly"], base["slots"][ident]["milestone"]), (ident, "ready"))
            pieces += fitted
        ring = [u for page in self.data["order"] if page["sub"] == "dock" and page["page"] in ("ring","bosses","seal") for u in page["slots"]]
        self.assertCountEqual(pieces, design["beam"] + design["bands"] + design["railbuild"] + design["tiebuild"] + ring)

    def mount_pieces(self, data):
        """The design's pieces of the four cockpit mounts that go together on the bench, sorted."""
        return sorted(sid for page in self.data["order"] if page["sub"] == "mounts" and page["page"] != "deck" for sid in page["slots"])

    def test_the_four_mounts_are_one_recipe_with_all_their_pieces(self):
        data = json.loads((GAME / "assets/chest/chest-build.json").read_text())
        mount, base = data["assemblies"]["chest_mount"], data["assemblies"]["chest_base"]
        kind = {item["instance_id"]: item["kind"] for item in data["items"]}
        places = {slot: row for slot, row in base["slots"].items() if row.get("assembly") == "chest_mount"}
        self.assertEqual([build["definition"] for build in data["builds"] if build["definition"] in ("chest_mount", "chest_hub_motor")], ["chest_mount"] * len(places) + ["chest_hub_motor"])
        # Each build's bare base is the one that lies at its place on the floor.
        self.assertEqual([build["base"] for build in data["builds"] if build["definition"] == "chest_mount"], [row["pose_source"] for row in places.values()])
        have = Counter(kind[sid] for sid in self.mount_pieces(data))
        self.assertEqual(have, Counter({k: n * len(places) for k, n in Counter(row["accepts"] for row in mount["slots"].values()).items()}))
        done = [mount["root_slot"]]
        for page in mount["manual"]:
            fitted = [slot for row in page["objectives"] if row["op"] == "fit" for slot in row["slots"]]
            self.assertEqual(fitted, page["slots"], page["title"])
            for slot in fitted:
                self.assertLessEqual(set(mount["slots"][slot]["requires"]), set(done), slot)
                done.append(slot)
        self.assertCountEqual(done, list(mount["slots"]))
        self.assertLess(set(mount["latch"]["moving"]), set(done))

    def test_base_parallel_pages_and_joins(self):
        base = json.loads((GAME / "assets/chest/chest-build.json").read_text())["assemblies"]["chest_base"]
        # The later dock chapter also has a Tie rods page.
        end = next(i for i, page in enumerate(base["manual"]) if page["title"] == "Gap strips")
        pages = {page["title"]: page for page in base["manual"][:end+1]}
        self.assertIn("CH-130__001", pages["Tie rods"]["slots"])
        top = ("Spine dowels", "Ledge treads", "Gap strips")
        # Each branch starts at the same point and both sides must finish before the join.
        for title, needed in {
            "Leg shoes": ["Foot bolts"], "Tie rods": ["Foot bolts"],
            "Ledge brackets": ["Leg head bolts"], "Rear floors": ["Side floor screws", "Spine nuts"],
            "T-nuts": ["Ledge rails"], "Ledge pins": ["Ledge rails"], "Track arms": ["T-nuts", "Ledge pins"],
            **{title: ["Kerb screws"] for title in top},
        }.items():
            own = set(pages[title]["slots"])
            expected = {sid for name in needed for sid in pages[name]["slots"]}
            for sid in own:
                self.assertEqual(set(base["slots"][sid]["requires"]) - own, expected, sid)
        conditions = pages["Send it down"]["completed_by"]["any"]
        self.assertIn({"machine": "chest_lift", "state": {"lowered": True}}, conditions)
        for title in top:
            for sid in pages[title]["slots"]:
                self.assertIn({"owner": "chest_base", "slot": sid}, conditions)
                self.assertEqual(base["slots"][sid]["requires_state"], {"machine": "chest_lift", "state": {"lowered": True}})

    def test_every_piece_of_the_chest_is_in_one_of_the_two_files(self):
        have = Counter(plain(s["family"]) for data in (self.data, self.rest) for s in data["sources"].values())
        want = {k: int(r["qty"]) // (2 if k in HALF else 1) for k, r in self.list.items()}
        self.assertEqual({k: (want.get(k), have[k]) for k in want.keys() | have.keys() if want.get(k) != have[k]}, {})
        self.assertFalse(set(self.data["sources"]) & set(self.rest["sources"]), "no piece in both")
        self.assertFalse(set(self.data["parts"]) & set(self.rest["parts"]), "no kind in both")
        for number in HANDED:
            stem = "CH-337" if number == "CH-337-B" else number
            for side in "RL": self.assertEqual(have[number] // 2, sum(s["family"] == f"{stem}-{side}" for s in self.data["sources"].values()), number)

    def test_every_piece_has_a_kind_a_model_and_one_seat(self):
        for data in (self.data, self.rest):
            nodes = {name: {n["name"] for n in read(GAME / path.removeprefix("res://"))[0]["nodes"]} for name, path in data["models"].items()}
            seated = [uid for page in data["order"] for uid in page["slots"]]
            self.assertEqual(sorted(seated), sorted(data["sources"]))
            for uid, source in data["sources"].items():
                self.assertIn(source["node"], nodes[source["model"]], uid)
                self.assertTrue(source["family"].lower() in self.kinds or source["family"] in data["shared_kinds"], uid)
            for eye in data.get("gear", {}).values(): self.assertIn(eye["node"], nodes[eye["model"]])
            self.assertEqual({s["model"] for s in data["sources"].values()} | {g["model"] for g in data.get("gear", {}).values()}, set(data["models"]))
        self.assertEqual(sorted(i["instance_id"] for i in self.data["items"]), sorted(self.data["sources"]))
        for item in self.data["items"]: self.assertTrue(item["kind"] in self.data["parts"] or self.data["shared_kinds"].get(item["part_id"]) == item["kind"], item)

    def test_the_game_loads_only_what_stands_in_it(self):
        self.assertFalse([p for p in self.data["models"].values() if "/rest/" in p])
        paths = {p for data in (self.data, self.rest) for p in data["models"].values()}
        engine = "res://assets/leg-engine/hardware.glb"
        self.assertEqual({"res://" + str(p.relative_to(GAME)) for p in (GAME / "assets/chest").rglob("*.glb")} | {engine}, paths)
        for data in (self.data, self.rest):
            for source in data["sources"].values():
                if source["family"] == "H-08025":
                    self.assertEqual(data["models"][source["model"]], engine)
        self.assertNotIn("H-08025", {n["name"] for n in read(GAME / "assets/chest/hardware.glb")[0]["nodes"]})
        self.assertIn("assets/chest/rest/*", re.search('exclude_filter="(.*)"', (GAME / "export_presets.cfg").read_text())[1])

    def test_kinds_agree_with_the_parts_list(self):
        off = {}
        for name, kind in self.kinds.items():
            row = self.list[plain(kind["family"])]; box = kind["collision_shapes"][0]
            # The list pockets by size; what weighs over 3.5 kg goes in the hand instead. Nothing else may differ.
            # Nor may another carry than the one author_chest_parts.py gives its reason for.
            carry = BY_HAND.get(kind["family"], "hand" if row["carry"] == "pocket" and kind["kg"] > 3.5 else row["carry"])
            self.assertEqual((name, kind["short_title"].replace("\u00d7", "x"), kind["finish"], kind["carry"]), (kind["family"].lower(), row["name"].replace("\u00d7", "x"), row["finish"], carry))
            low = 1000 * (box["position"][1] - box["size"][1] / 2); high = 1000 * box["size"][1] + low; spec = kind.get("standard_hardware", {})
            if spec.get("form") == "socket_cap_screw": wrong = abs(low + spec["length"]) > .1 or abs(high - spec["head_height"]) > .1      # the origin lies under its head
            elif "length" in spec: wrong = abs(high - low - spec["length"]) > .1
            else:
                have, want = sorted(1000 * v for v in box["size"]), sorted(float(v) for v in row["size_mm"].split("x"))
                wrong = kind["family"] not in OTHER_SIZE and any(abs(a - b) > max(13, .09 * b) for a, b in zip(have, want))
            if wrong: off[name] = (box, row["size_mm"])
        self.assertEqual(off, {})

    def test_the_order_obeys_what_each_page_waits_for(self):
        done, last = set(), {(page["sub"], page["page"]): max(page.get("unit", [0])) for data in (self.data, self.rest) for page in data["order"]}
        for page in self.data["order"] + self.rest["order"]:
            for unit in page.get("unit", [0]):         # a set's ones may wait for a page done fewer times
                for wait in page["waits"]: self.assertTrue((page["sub"], wait, min(unit, last[page["sub"], wait])) in done, (page["sub"], page["page"], unit, wait))
            done |= {(page["sub"], page["page"], unit) for unit in page.get("unit", [0])}

    def test_the_hook_is_flown_clear_only_before_more_work(self):
        """A page is done with its last piece, so a row after that one is never asked for."""
        for ident, build in json.loads((GAME / "assets/chest/chest-build.json").read_text())["assemblies"].items():
            for page in build["manual"]:
                rows = [row.get("command", row["op"]) for row in page["objectives"]]
                if "ride_clear" in rows: self.assertIn("fit", rows[rows.index("ride_clear"):], (ident, page["title"]))

    def test_the_crane_goes_in_the_manuals_order(self):
        build = json.loads((GAME / "assets/chest/chest-build.json").read_text()); trips = [crane["task"] for crane in build["cranes"]]; asked = []
        proof = {"lower_first": "trial_lower_first", "lower_second": "trial_lower_second", "hook_ball": "trial_pull"}
        for chapter in json.loads((GAME / "assets/manual-chapters.json").read_text())["chapters"]:
            for owner, page in chapter.get("steps", []):
                if owner not in build["assemblies"]: continue
                task = build["assemblies"][owner]["manual"][page].get("machine_scope", {}).get("service_crane", {}).get("task", "")
                if task in trips: asked.append(task)
                # A single manual page can send the crane out twice.
                for objective in build["assemblies"][owner]["manual"][page]["objectives"]:
                    if objective.get("command") == "ride_call" and objective["task"] in trips:
                        asked.append(objective["task"])
                    # Socket trials dispatch the crane from the fork control.
                    if objective.get("machine") in ("socket_fork", "left_socket_fork") and objective.get("command") in proof:
                        prefix = "left_" if objective["machine"] == "left_socket_fork" else ""
                        asked.append(prefix + proof[objective["command"]])
        self.assertEqual(trips, list(dict.fromkeys(asked)))

    def test_laid_cables_fit_the_chest(self):
        from chest_assembly_check import Chest, run
        lengths = {uid for uid, src in self.data["sources"].items() if src.get("line")}
        self.assertEqual(len(lengths), 9)
        # The checker builds triangle trees for every supplied source up front.
        # Keep the full assembly order through the last cable and all its obstacles.
        pages = self.data["order"]
        cable_pages = [i for i, page in enumerate(pages) if lengths.intersection(page["slots"])]
        # A cable fitted off the lift could have another job when carried onto it later.
        if cable_pages and all(pages[i]["where"].startswith("lift") for i in cable_pages):
            pages = pages[:cable_pages[-1] + 1]
        sources = {uid: self.data["sources"][uid] for page in pages for uid in page["slots"]}
        chest = Chest(dict(self.data, order=pages, sources=sources))
        findings, checked = run(chest, lambda job: job["uid"] in lengths)
        self.assertEqual(checked, len(lengths))
        self.assertEqual(findings, [])

    def test_the_neck_cables_way_stays_open(self):
        """The cable comes last of all, at the core dock: from the spine header's front hole up the spine and out on top of the beam (dock.py, CH-194)."""
        way = [(.385, -.765, 12.80), (.37, -.80, 12.845), (.33, -.955, 12.848), (.03, -.955, 12.85), (0, -.955, 12.97), (0, -.955, 14.27), (0, -.90, 14.42), (0, -.90, 14.75)]
        way = [(x, z, -y) for x, y, z in way]; points = []
        for a, b in zip(way, way[1:]):
            long = math.dist(a, b); u = [(q - p) / long for p, q in zip(a, b)]; side = (u[1], -u[0], 0) if abs(u[2]) < .9 else (1, 0, 0)
            m = math.hypot(*side); side = [c / m for c in side]; up = [u[k - 2] * side[k - 1] - u[k - 1] * side[k - 2] for k in range(3)]
            for i in range(math.ceil(long / .02)):
                points += [[p + (q - p) * i * .02 / long + .02 * (math.cos(t) * s + math.sin(t) * w) for p, q, s, w in zip(a, b, side, up)] for t in (0, 1.57, 3.14, 4.71)]
        build = json.loads((GAME / "assets/chest/chest-build.json").read_text()); crossed, shut = set(), {}
        files = {model: read(GAME / path.removeprefix("res://")) for model, path in self.data["models"].items()}
        standing = set()
        for page in self.data["order"]:
            if page["sub"] == "dock":
                break
            standing.update(page["slots"])
        for uid in standing:
            source = build["sources"][uid]
            at, q = source["position"], source["quaternion"]
            near = [p for p in points if math.dist(p, at) < 1.7]
            if not near: continue
            data, blob = files[source["model"]]; faces = []
            node = next(n for n in data["nodes"] if n.get("name") == source["node"])
            for piece in data["meshes"][node["mesh"]]["primitives"]:
                rows = []
                for index, form in ((piece["attributes"]["POSITION"], "3f"), (piece["indices"], None)):
                    a = data["accessors"][index]; view = data["bufferViews"][a["bufferView"]]; form = "<" + (form or {5121: "B", 5123: "H", 5125: "I"}[a["componentType"]])
                    start = view.get("byteOffset", 0) + a.get("byteOffset", 0); step = view.get("byteStride", struct.calcsize(form))
                    rows.append([struct.unpack_from(form, blob, start + i * step) for i in range(a["count"])])
                faces += [[rows[0][k[0]] for k in rows[1][i:i + 3]] for i in range(0, len(rows[1]), 3)]
            low, high = ([f(p[k] for face in faces for p in face) for k in range(3)] for f in (min, max))
            local = [turned([-q[0], -q[1], -q[2], q[3]], [p[k] - at[k] for k in range(3)]) for p in near]
            local = [p for p in local if all(low[k] <= p[k] <= high[k] for k in range(3))]
            if not local: continue
            crossed.add(uid)
            inside = sum(count % 2 for count in crossings(faces, local))
            if inside: shut[uid] = inside
        self.assertEqual(shut, {}, "these stand in the cable's way")
        self.assertLessEqual({"CH-202__001", "CH-211__001", "CH-213__001", "CH-213__002", "CH-214__001", "CH-221__001"}, crossed, "it runs through all of these")

    def test_what_nobody_lifts_is_marked_for_a_machine(self):
        for name, part in self.kinds.items():
            self.assertEqual(part["carry_class"] == "equipment", part["carry"] in ("trolley", "hoist", "crane"), name)
            self.assertTrue(part["kg"] > 0, name)
            if part["carry_class"] != "equipment": self.assertLessEqual(part["kg"], 60, name)


if __name__ == "__main__":
    unittest.main()
