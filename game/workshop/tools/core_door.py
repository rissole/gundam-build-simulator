"""Bench order for the pressure door. Repeated copies share a recipe."""
DOOR = "core_door"
TYPES = ("core_hinge", "core_rim_block", "core_grab_block", "core_hinge_block",
         "core_tail", "core_latch", "core_shaft", "core_strut", "core_lever", DOOR)

# Goal, part moved by hand, motion after fitting.
WORK = {
    "Hinge barrels": ("Load the spring and pins, screw in the studs and pinch the pins together.", "PC-510__001", "pinch"),
    "Rim dowels": ("Tap both dowels into the rim block.", "PC-D12X25__017", "tap"),
    "Plate and rim": ("Press the six rim blocks onto the plate.", "rim_block_7", "press"),
    "Grab bar": ("Bolt the grab bar into the block and tap in the dowels.", "PC-D12X25__014", "tap"),
    "Grab block": ("Press the grab block onto the free edge.", "grab_block", "press"),
    "Hinge side": ("Bolt both barrels into the hinge block and tap in the dowels.", "PC-D12X25__026", "tap"),
    "Hinge block": ("Press the hinge block onto the opposite edge.", "hinge_block", "press"),
    "Latch guide": ("Press the bush into the latch guide.", "PC-521__001", "press"),
    "Cam follower": ("Spin the follower into the tail.", "PC-525__001", "spin"),
    "Bolt and spring": ("Slide in the bolt and spring. Squeeze the tail against the spring.", "tail", "squeeze"),
    "Latch dowel": ("Tap the dowel below the foot.", "PC-D12X25__015", "tap"),
    "First latch": ("Seat the first latch and tighten both screws.", "PC-H8X20__024", "spin"),
    "Round the clock": ("Seat the other seven latches and tighten their screws.", "PC-H8X20__038", "spin"),
    "Shaft key": ("Press the key into the shaft.", "PC-532__001", "press"),
    "Lever shaft": ("Press in the bush and slide the shaft through.", "shaft", "slide"),
    "Slotted disc": ("Fit the disc over the rollers and squeeze the ring onto the shaft.", "PC-534__001", "squeeze"),
    "Rim screws": ("Turn the door over and tighten the ten rim screws.", "PC-506__010", "spin"),
    "First window": ("Press the panes and gasket into the recess and seat the frame.", "PC-513__001", "press"),
    "Spring strut": ("Slide the spring and rod into the tube.", "PC-542__001", "slide"),
    "Snatch springs": ("Secure the crank, fit the dowels and squeeze both struts onto the pins.", "strut_2", "squeeze"),
    "Glass and gaskets": ("Press seven more pairs of panes around their gaskets.", "PC-511__015", "press"),
    "Window frames": ("Seat seven frames and tighten the eight shared screws.", "PC-F8X16__044", "spin"),
    "Two rubbers": ("Run a thumb around each seal.", "PC-515__001", "trace"),
    "Front cover": ("Lower the cover over the dowels and tighten the four screws.", "PC-F8X16__048", "spin"),
    "Lever arm": ("Slide the arm into the boss and tighten both long screws.", "H-12050__C004", "spin"),
    "Grip": ("Slide the sleeve and five rings onto the arm. Turn the collar home.", "PC-554__001", "turn"),
    "Lever on": ("Turn the door back. Fit the lever, washer and nut, then bend the tab.", "PC-555__001", "bend"),
    "Bench test": ("Haul the lever down, then lift the lever back up.", "lever", "throw"),
    "Hang the door": ("Push the open door into the hinge pockets on the rear ring.", "door", "hang"),
}


def page(title, slots):
    return {"title": title, "slots": slots}


def prepare(core):
    recipes = core["assemblies"]
    for name, title in (("core_rim_block", "Rim dowels"), ("core_tail", "Cam follower"),
                        ("core_shaft", "Shaft key"), ("core_strut", "Spring strut")):
        recipes[name]["pages"][0]["title"] = title
    latch = recipes["core_latch"]
    parts = latch["pages"][0]["slots"]
    latch["pages"] = [page("Latch guide", parts[:2]), page("Bolt and spring", parts[2:5]), page("Latch dowel", parts[5:])]
    door = recipes[DOOR]
    pages = door["pages"]
    pages[1]["title"], pages[2]["title"] = "Grab block", "Hinge block"
    latches = pages[3]["slots"]
    panes = pages[8]["slots"]
    door["pages"] = pages[:3] + [
        page("First latch", latches[:1]+latches[8:10]),
        page("Round the clock", latches[1:8]+latches[10:])] + pages[4:7] + [
        page("First window", panes[:25:8]), pages[7],
        page("Glass and gaskets", [s for i, s in enumerate(panes[:24]) if i % 8]),
        page("Window frames", panes[25:])] + pages[9:] + [page("Bench test", [])]
    for b in core["builds"]:
        if b["definition"] in TYPES and b.get("parent") != "power_core":
            recipes[b["parent"] if b["parent"] in recipes else "core_latch"]["slots"][b["slot"]]["label"] = recipes[b["definition"]]["title"]


def order():
    out = []

    def copies(kind, numbers, index=0):
        out.extend(["core_"+kind+"_"+str(n), index] for n in numbers)

    copies("hinge", (1, 2))
    copies("rim_block", (1, 2, 3, 5, 6, 7))
    out.extend([[DOOR, 0], ["core_grab_block", 0], [DOOR, 1], ["core_hinge_block", 0], [DOOR, 2]])
    copies("latch", [1])
    copies("tail", [1])
    out.extend([["core_latch_1", 1], ["core_latch_1", 2], [DOOR, 3]])
    copies("latch", range(2, 9))
    copies("tail", range(2, 9))
    for n in range(2, 9):
        copies("latch", [n], 1)
        copies("latch", [n], 2)
    out.extend([[DOOR, 4], ["core_shaft", 0]])
    out.extend([DOOR, i] for i in range(5, 9))
    copies("strut", (1, 2))
    out.extend([DOOR, i] for i in range(9, 14))
    out.extend([["core_lever", 0], ["core_lever", 1], [DOOR, 14], [DOOR, 15], ["power_core", 15]])
    return out
