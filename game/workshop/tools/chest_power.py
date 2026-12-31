"""Electrical fittings on the raised dock. Leave the end-making pages to the cable run."""
from chest_cage import BASE, hand

STAGE = "chest_dock_power"
TITLE = "Core dock power"


def build(rows, slots, gate, page, test):
    def install(title, goal, groups, previous, moves, rear=False):
        step = page(BASE, title, goal, groups, rows[previous], (.35, .3, 1 if rear else -1))
        actions = []
        # Give each screw its own turn before the next head can obstruct it.
        waits = []
        for uid in step["slots"]:
            spec = slots[uid]
            if waits:
                spec["requires_state"] = {"all": [dict(gate[0], refusal=gate[1]), *waits]}
            actions.append(dict(op="fit", slots=[uid]))
            if uid.startswith("H-"):
                move = ("wind", "Tighten", [0, 1, 0], .016, .375, .007)
                spec["target_offset"] = [0, .005, 0]
            else:
                move = moves.get(uid)
            if not move:
                continue
            hand(spec, *move)
            done = dict(machine="thread_wind", state={"wound:"+BASE+"."+uid: True})
            actions.append(dict(op="operate", machine="thread_wind", command=move[0], completed_by=done))
            step["completed_by"]["all"].append(done)
            reason = {"wind": "Screw in the post" if uid.startswith("CH-189") else "Tighten the screw",
                      "press": "Press the breaker in", "slide": "Slide the box on"}
            waits.append(dict(done, refusal=reason[move[0]]))
        step["objectives"] = actions

    switch, lamp, a, b, c, d, strap, e, f = rows["service"]
    install("Switch, lamp and earth", "Screw the switch and lamp to the rear ring. Fasten the earth strap to the cradle and shoe.",
            [[switch], [a, b], [lamp], [c, d], [strap], [e, f]], "strips", {}, rear=True)
    slots[lamp]["render"] = "separate"

    post, box, *bolts = rows["box"]
    install("Junction box", "Screw in the post. Slide the box onto the post and bolt both ears and the lower edge.",
            [[post], [box], bolts], "service", {
                post: ("wind", "Screw in", [0, 0, -1], .020, .75, .012),
                box: ("slide", "Slide on", [0, 0, -1], .14, 0, .065)})
    slots[box]["wind"]["at"] = [0, .04]

    rail, a, b, back, comb, left, right, *screws = rows["bars"]
    install("Copper bars", "Screw in the breaker rail. Fit the return bar and comb, then screw both feed bars to the contacts.",
            [[rail], [a, b], [back], [comb], [left, right], screws], "box", {})

    # Insert ends, waist and combs here once the loose coils can feed the box.
    install("Breakers", "Press each breaker onto the rail under the comb.",
            [[uid] for uid in rows["breakers"]], "bars",
            {uid: ("press", "Press in", [0, 0, -1], .068, 0, .028) for uid in rows["breakers"]})

    lid, low_a, high_a, low_b, high_b = rows["lid"]
    install("Box lid", "Set the lid over the buttons. Tighten both top screws before the bottom pair.",
            [[lid], [high_a, high_b], [low_a, low_b]], "breakers", {})
    slots[lid]["requires_state"] = {"all": [dict(gate[0], refusal=gate[1]), *[
        dict(machine="thread_wind", state={"wound:"+BASE+"."+uid: True}, refusal="Press the breakers in")
        for uid in rows["breakers"]]]}

    test("First light", "Push the powered gauge in. Press the three breakers at the front, then pull the gauge out.",
         ["feed", "breaker_1", "breaker_2", "breaker_3", "withdraw"])
