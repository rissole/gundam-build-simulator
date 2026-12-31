"""Second pass through the shoulder chapters. Keep the kit's own handed
meshes and source frames. Only the work locations are workshop coordinates."""
import chest_racks

# Built where the right one was, which has gone to the chest with its stand cleared away:
# 0.3 m further east, so that the rack's post keeps out of the aisle.
CENTRE = [-.675, 1.10, 6.03]
HALVES = ["socket_half_1", "socket_half_2"]
OWNERS = ["chest_hub_motor", "chest_turn", "chest_cup", *HALVES]
MACHINES = ["hub_drive", "socket_fork", "cup_tools"]
STAGES = OWNERS[:3] + ["chest_bearing", "chest_halves", "chest_trial", "chest_rack",
                      "chest_spine", "chest_forks", "chest_plugs"]


def opposite(at):
    return [round(CENTRE[0] - (at[0] + .975), 6), at[1], round(at[2] + CENTRE[2] - 6.03, 6)]


def build(chest, doc, steps):
    pages = {(p["sub"], p["page"], p["unit"][0]): p["slots"] for p in chest["order"]
             if p["sub"] in ("hubmotor", "turn", "sockets")}
    pair = {}
    for (sub, page, unit), pieces in pages.items():
        if unit == 1:
            pair.update(zip(pieces, pages[sub, page, 2], strict=True))
    stock = {p["instance_id"]: p for p in chest["items"]}
    flown = [c for c in doc["cranes"] if c["owner"] in OWNERS+["socket_ball"]]
    supports = [k for k in doc["supports"] if k.startswith(("cup_", "turn_stand", "socket_half_", "socket_saddle"))]
    names = {s: "left_"+s for s in OWNERS + MACHINES + supports + STAGES + [c["task"] for c in flown]}
    names.update({"support:"+s: "support:left_"+s for s in supports})
    names.update(pair)
    for right, left in pair.items():
        if right not in doc["sources"]:
            continue
        item = stock[left]
        kind = item["kind"]
        if kind != stock[right]["kind"]:
            names[stock[right]["kind"]] = kind
            doc["parts"][kind] = chest["parts"][kind]
            if doc["parts"][kind]["carry"] == "hoist":
                doc["supports"]["floor_hoist"]["parts"].append(kind)
        doc["sources"][left] = chest["sources"][left]
        doc["items"].append(dict(item, location="support:left_socket_saddle_rack" if kind=="ch-805" else "bin"))

    def translate(value):
        if isinstance(value, list):
            return [translate(v) for v in value]
        if isinstance(value, dict):
            return {translate(k): translate(v) for k, v in value.items()}
        return names.get(value, value)

    for owner in OWNERS:
        definition = translate(doc["assemblies"][owner])
        doc["assemblies"][names[owner]] = definition
        for uid, slot in definition["slots"].items():
            if owner == "chest_turn":
                if "target" in slot:
                    slot["target"][0] *= -1
                if "way" in slot:
                    slot["way"][0] *= -1
                if slot.get("accepts") == "ch-846":
                    for shape in slot["collision_shapes"]:
                        for point in shape["points"]:
                            point[0] *= -1
        if owner == "chest_turn":
            definition["joint"]["centre"] = CENTRE
            definition["joint"]["parts"] = {k: v for k,v in pair.items() if v in definition["slots"]}
        if owner in ("chest_turn", "chest_hub_motor"):
            group_screws(definition, owner)
    for name in STAGES:
        title, chapter = steps[name]
        steps[names[name]] = ["Left " + title.lower(), translate(chapter)]
    for key in supports:
        doc["supports"][names[key]] = translate(doc["supports"][key])
    for key in ("assemblies", "assembly_ids"):
        doc["supports"]["socket_sling"][key].extend(map(names.get, HALVES))
        doc["crane_rigging"][key].extend(names[k] for k in OWNERS[1:])
    for key in ("parts","item_ids"):
        doc["crane_rigging"][key].append("ch-805" if key=="parts" else pair["CH-805__001"])
    for key in ("builds","parents"):
        for record in list(doc[key]):
            if record["id"] in OWNERS:
                other = translate(record)
                # Both first pieces lie in one drawer. The right side is built first.
                if record.get("home_shelf"):
                    other["behind"] = record["id"]
                if record["id"]=="chest_turn":
                    other.update(home=CENTRE, rotation_degrees=[0,0,90], frame_offset=[1.6875,-14.4,0])
                doc[key].append(other)
    parents = {p["id"]:p for p in doc["parents"]}
    for right in flown:
        left = translate(right)
        task = right["task"]
        left["hand"] = "left_"
        if task in ("socket_ball","trial_pull"):
            left["load_uid"] = left["owner"] = "socket_ball"
        if task in ("socket_saddle","socket_crown","socket_ball","trial_pull","trial_lower_first","trial_lower_second"):
            left["seat"] = opposite(right["seat"])
        if task=="trial_pull":
            left["position"] = opposite(right["position"])
        if task in ("socket_rim","socket_saddle","socket_crown"):
            left["rotation"][1] = left["seat_rotation"][1] = 0
        if task=="socket_rim":
            left["position"][2] = chest_racks.socket_row()[0]["stock"][1][0]
            left["position"][0] -= .00091
            left["seat"][0] -= .00091
        if task=="socket_crown":
            left["position"][0] -= .00091
        if task=="socket_saddle":
            left["position"][2] = chest_racks.socket_row()[-1]["stock"][1][0]
            load = left["load_uid"]
            doc["crane_parts"][load] = dict(translate(doc["crane_parts"][right["load_uid"]]), stock_position=left["position"])
        if task in HALVES:
            left["position"][2] += 1.56
        if task.startswith("trial_lower"):
            # Flat halves are interchangeable. Keep their open sides and
            # the bore centre, including the 39 mm mesh-origin offset.
            left["seat"][0] = round(left["seat"][0]+(-.078036 if task.endswith("first") else .078036),6)
        if task in HALVES+["socket_rim"]:
            parents[left["load_uid"]].update(home=left["position"], home_rotation_degrees=left["rotation"])
        doc["cranes"].append(left)


def group_screws(definition, owner):
    """One fitted screw is the handle for the rest of a repeated lot."""
    hub = owner == "chest_hub_motor"
    mechanism = definition["hub" if hub else "joint"]
    runs = mechanism["sweeps" if hub else "runs"]
    for page in definition["manual"]:
        rows = []
        for index, row in enumerate(page["objectives"]):
            rows.append(row)
            lot = row.get("slots", [])
            if row["op"] != "fit" or len(lot)<2 or not lot[0].startswith(("H-","C-")):
                continue
            following = page["objectives"][index+1:index+2]
            given = following[0].get("command", "") if following else ""
            tighten = given.endswith("_screws") or given=="drive_ring"
            command = given if tighten else "run_"+lot[0]
            row["slots"] = lot[:1]
            mechanism["trials"][command] = lot[:1]
            runs[command] = lot[1:]
            mechanism["gates"].update(dict.fromkeys(lot[1:],command))
            if tighten:
                following[0]["slots"] = lot[1:]
                continue
            machine = "left_hub_drive" if hub else "left_socket_fork"
            rows.append(dict(op="operate", machine=machine, command=command, slots=lot[1:],
                             completed_by=dict(machine=machine, owner="@self", turned=command)))
        page["objectives"] = rows
