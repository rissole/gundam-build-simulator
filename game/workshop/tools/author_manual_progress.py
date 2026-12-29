"""Bind manual machine work to its load and explicit physical completion evidence.

No page-order completion inference is emitted. Transport proof uses the crane's
authored route graph; persistent controls keep their live state requirements.
"""


def state(machine, **values):
    return dict(machine=machine, state=values)


def mounted(owner, slot):
    return dict(owner=owner, slot=slot)


def transport(task, phase):
    return dict(machine="service_crane", task=task, phase=phase)


def bind(recipes, chapters):
    ordered = [recipes[owner]["manual"][index]
               for chapter in chapters for owner, index, *_ in chapter.get("steps", []) if owner in recipes]
    next_delivery = {}
    following_task = ""
    for page in reversed(ordered):
        next_delivery[id(page)] = following_task
        for objective in page.get("objectives", []):
            if objective.get("machine") == "service_crane" and objective.get("command") == "pickup":
                following_task = objective["task"]
    # bind() writes guards into objectives in place, so a dict shared by two
    # objectives would receive the later page's crane task.
    seen = {}
    for page in ordered:
        for objective in page.get("objectives", []):
            assert id(objective) not in seen, ("objective dict reused", seen.get(id(objective)), page["title"])
            seen[id(objective)] = page["title"]
    task = ""
    for chapter in chapters:
        for owner, index, *_ in chapter.get("steps", []):
            if owner not in recipes:
                continue
            page = recipes[owner]["manual"][index]
            objectives = page.get("objectives", [])
            machines = {o.get("machine", o.get("via", {}).get("machine")) for o in objectives}
            for objective in objectives:
                if objective.get("machine") == "service_crane" and objective.get("task"):
                    task = objective["task"]
            scope = {}
            proofs = []
            seat = next((o for o in objectives if o["op"] == "seat" and "via" in o), None)
            if seat:
                # Actual mounting is durable proof of the preceding delivery.
                proofs.append(mounted(owner, seat["slot"]))
                if "foot_carrier" in machines:
                    scope["foot_carrier"] = dict(receiver=owner)
                if "leg_rail" in machines:
                    scope["leg_rail"] = dict(active_assembly=seat["slot"])
            if "service_crane" in machines:
                assert task, (owner, page["title"])
                scope["service_crane"] = dict(task=task)
                # The initial parked pose equals the final parked pose. Require
                # delivery evidence from the receiver-lowering objective onward.
                approaching = False
                delivered = not any(o.get("command") == "pickup" for o in objectives)
                for objective in objectives:
                    if objective.get("machine") != "service_crane":
                        continue
                    if approaching and objective.get("command") == "down":
                        delivered = True
                    if delivered:
                        objective["requires_state"] = transport(task, "arrived")
                    if objective.get("command") == "go:receiver":
                        approaching = True
                phase = "delivered"
                if any(o.get("machine") == "service_crane" and o.get("op") == "detach" and "point" not in o for o in objectives):
                    phase = "released"
                # Raising after the delivery leaves the load behind: the
                # connectors released themselves once it was retained.
                crane_objectives = [o for o in objectives if o.get("machine") == "service_crane"]
                commands = [o.get("command") for o in crane_objectives]
                if commands and commands[-1] == "up" and ("go:receiver" not in commands or commands.index("go:receiver") < len(commands) - 1):
                    phase = "released"
                    crane_objectives[-1]["requires_state"] = transport(task, "released")
                    crane_objectives[-1]["released"] = True
                if any(o.get("command") == "go:park" for o in objectives):
                    phase = "parked"
                proofs.append(transport(task, phase))
            # Persistent operations remain mandatory even after equipment reuse.
            for objective in objectives:
                machine, command = objective.get("machine"), objective.get("command")
                if machine == "module_supports" and command == "insert_pins":
                    proofs.append(state(machine, pins=2))
                elif machine == "module_supports" and command == "close_jaws":
                    proofs.append(state(machine, jaws_closed=4))
                elif machine == "joint_restraints" and command.startswith("engage:"):
                    proofs.append(state(machine, **{command.removeprefix("engage:"): True}))
                elif machine == "core_guide" and command == "secure_bolts":
                    proofs.append(state(machine, **{f"bolt:{i}": True for i in range(4)}))
                elif machine == "core_guide" and command == "connection":
                    proofs.append(state(machine, connected=True))
                elif machine in ("left_shoulder", "right_shoulder"):
                    key = {"check_brakes": "brakes", "transfer_weight": "transferred"}[command]
                    proofs.append(state(machine, **{key: True}))
            if "backpack_hinge" in machines:
                latched = state("backpack_hinge", closed=True, latches=2)
                if any(o.get("command") == "lock_struts" for o in objectives):
                    # Closing deliberately reacquires the same crane task.
                    # The connected services supersede the earlier temporary
                    # detach instruction; required strut retention still applies.
                    services = recipes[owner]["milestones"]["backpack_connected"]
                    # The connectors release themselves once the struts lock.
                    released = transport(task, "released")
                    if "service_crane" in machines:
                        assert proofs.pop() == released
                    connected = dict(all=[mounted(owner, sid) for sid in services])
                    proofs.append(dict(any=[released, connected]))
                    # The services go on only once the struts are locked, and
                    # closing the backpack starts by unlocking them again.
                    proofs.append(dict(any=[state("backpack_hinge", struts=2, locks=2), connected, latched]))
                else:
                    proofs.append(state("backpack_hinge", closed=True, latches=2, covers=2, locks=0))
                    for objective in objectives:
                        if objective.get("command") == "take_weight":
                            objective["completed_by"] = latched
            foot_commands = {o.get("command") for o in objectives if o.get("machine") == "foot_carrier"}
            if "drive:back_off" in foot_commands:
                # Foot T05 (leg holder Revision 3.1; its controls back
                # the foot rig off and send it home): the tailstock holds the
                # pallet and the foot rig is home. The tailstock's later HOLD
                # (D01) and the docked leg are durable proof that it happened.
                proofs.append(dict(any=[dict(all=[state("leg_rail", active_assembly=owner, tailstock="engaged"), state("foot_carrier", bolted=False, stop=0)]),
                                        state("leg_rail", active_assembly=owner, tailstock="hold"),
                                        mounted("pelvis", owner)]))
            if "drive:in" in foot_commands:
                # Foot T06 (Revision 3.2): the fork is open and the foot rig is
                # home bolted to pallet #1 with the right hand selected; the
                # empty pallet's trip to its rest (3.3) and the right foot's
                # delivery are durable proof.
                proofs.append(dict(any=[transport("empty_pallet", "delivered"), transport("right_foot", "delivered"),
                                        dict(all=[state("leg_rail", active_assembly="right_leg", tailstock="open"), state("foot_carrier", bolted=True, stop=0)])]))
            if "leg_rail" in machines and not seat:
                commands = {o.get("command") for o in objectives if o.get("machine") == "leg_rail"}
                if "clamps:release" in commands:
                    side = "left_leg" if "clamps:grab_right" in commands else "right_leg"
                    # The left page ends with the right clamps' grab, which makes
                    # the right leg active as it starts: its rows must hold
                    # through that hold, so only the right page pins the hand.
                    if side == "right_leg":
                        scope["leg_rail"] = dict(active_assembly=side)
                    page["requires_state"] = mounted("pelvis", side)
                    if side == "left_leg":
                        # Receiving the next foot already requires both rigs
                        # reset and the right build selected. Keep that evidence
                        # while the foot subsequently moves toward its leg; the
                        # empty pallet's trip before it (3.3) needs the same.
                        proofs.append(dict(any=[transport("empty_pallet", "delivered"), transport("right_foot", "delivered")]))
                    else:
                        proofs.append(dict(all=[state("leg_rail", active_assembly="right_leg", engaged=False, parked=True),
                                                state("foot_carrier", stop=0)]))
                    proofs.append(mounted("pelvis", side))
                elif "table:park" in commands:
                    proofs.append(state("leg_rail", parked=True))
            # Mounting/parking alone cannot skip a newly authored CLOSE. Once
            # the next load has actually arrived, the same durable reset proof
            # used for shared rigs permits subsequent front reuse.
            front_goals = {}
            for objective in objectives:
                if objective.get("machine") == "workshop_access":
                    front, goal = objective["command"].split("_")
                    front_goals[front] = goal
            for front, goal in front_goals.items():
                if goal != "close":
                    continue
                closed = state("workshop_access", **{front + "_closed": True})
                later = next_delivery[id(page)]
                proof = [closed] + ([transport(later, "delivered")] if later else [])
                if seat and seat["slot"].endswith("_leg"):
                    # The leg's front plate opens it again, once every hip pin is home.
                    proof.append(dict(all=[mounted(owner, slot) for slot in recipes[owner]["milestones"][seat["slot"] + "_secured"]]))
                proofs.append(dict(any=proof) if len(proof) > 1 else closed)
            if scope:
                page["machine_scope"] = scope
            if proofs:
                page["completed_by"] = dict(all=proofs)


def bind_procedures(recipes, chapters, procedures):
    """Tag explicitly selected pages and return the runtime procedure registry.

    Chapter order chooses the first-use tutorial; repeat presentation never changes
    objectives, supplies, completion evidence or machine scope.
    """
    order = [(owner, index) for chapter in chapters
             for owner, index, *_ in chapter.get("steps", [])]
    registry = {}
    used = set()
    for key, spec in procedures.items():
        pages = [tuple(page) for page in spec["pages"]]
        assert pages and len(set(pages)) == len(pages), key
        assert spec["title"] and spec["machines"], key
        assert all(page in order for page in pages), key
        first = min(pages, key=order.index)
        for owner, index in pages:
            assert (owner, index) not in used, (owner, index)
            used.add((owner, index))
            recipes[owner]["manual"][index]["procedure"] = key
        registry[key] = dict(title=spec["title"], machines=list(spec["machines"]),
                             first=list(first))
    return registry
