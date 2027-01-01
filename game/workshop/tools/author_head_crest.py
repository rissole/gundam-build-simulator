"""Shut the roof on the stand. Join the crest on the tilting bed and leave it there."""
import math


def roof(book):
    page = book.page(110, "crest_roof")
    plate, front, rear, *hardware = page.ids
    screws, studs = hardware[:12], hardware[12:]
    page.load(plate, "offer_roof", "Lower the roof plate", [0, -1, 0],
              handle=[.2, 2.15, .14], pick=[0, 2.15, .20])
    # Keep both lifting eye recesses open until each lid is installed.
    page.slots[plate]["collision_shapes"] = [
        dict(type="box", size=[width, .0095, depth], position=[x, 0, round(z-.135, 5)])
        for x, z, width, depth in [
            (.221, .135, .232, .60), (-.221, .135, .232, .60),
            (0, -.168, .210, .146), (0, .200, .210, .290), (0, .507, .210, .028)]]
    # Follow the perimeter instead of crossing the plate for each mirror pair.
    page.parts(screws[::2] + screws[1::2][::-1])
    for uid in screws:
        x, _, z = page.sources[uid]["position"]
        page.slots[uid]["target"] = [x, 2.15, z]
    for lid, pair in ((front, studs[:2]), (rear, studs[2:])):
        page.parts([lid])
        for stud in pair:
            page.parts([stud])
            cmd = "lid_" + stud[-3:]
            page.control(cmd, "Turn the lid stud", stud)
            page.slots[stud]["stroke"] = cmd
    page.finish("Lower the roof plate from the mobile platform. Fit the screws and lids. Turn each stud.",
                direction=[.17, 1, -.28],
                context=[uid for uid in page.slots if page.sources[uid]["family"] in ("HD-592", "HD-576")])


def blade_point(side, x, depth):
    # design/head/parts/crest.py, in the head frame (stand top at 15.4 m).
    y = 1.656 + (x-.200)*.853
    return [side*x, round(y, 6), round(-.878 + .28*(y-1.586) + depth, 6)]


def blade(page, uid, side, name, handle, pick, depth, thickness):
    cmd = "offer_" + name.replace(" ", "_") + ("_r" if side > 0 else "_l")
    page.load(uid, cmd, "Lower the " + name, [0, -1, 0], handle=blade_point(side, *handle),
              pick=blade_point(side, *pick))
    # A box along the blade leaves the air between the arms of the V clear.
    yaw = -math.atan(.28*.853)
    roll = math.atan(.853*math.cos(yaw))
    position = [round(v-origin, 6) for v, origin in
                zip(blade_point(side, .694, depth), page.sources[uid]["position"])]
    page.slots[uid]["collision_shapes"] = [
        dict(type="box", size=[1.52, .16, thickness], position=position,
             rotation_degrees=[0, side*math.degrees(yaw), side*math.degrees(roll)])]


def build(book):
    roof(book)
    page = book.page(111, "crest_blades")
    for i, side in enumerate((1, -1)):
        blade(page, page.ids[i+2], side, "front skin", (.44, .036), (.66, .036), -.049, .024)
        blade(page, page.ids[i], side, "blade core", (.55, .0368), (.77, .0368), 0, .0736)
    page.finish("Lower each front skin onto the bed, then lay the core inside.", direction=[.1, .48, 1])

    page = book.page(112, "crest_blades")
    for i, side in enumerate((1, -1)):
        blade(page, page.ids[i], side, "rear skin", (.54, .045), (.77, .045), .041, .008)
        screws = page.ids[i+2::2]
        page.parts(screws)
        for uid in screws:
            page.slots[uid]["target_offset"] = [0, .024, 0]
    page.finish("Lower each rear skin onto the core and fit the four screws.", direction=[.1, .48, 1])

    page = book.page(113, "crest_blades")
    yoke, *screws = page.ids
    page.load(yoke, "offer_yoke", "Lower the yoke", [0, -1, 0],
              handle=[.185, 1.63, -.795], pick=[-.145, 1.63, -.79468])
    # Once seated, the arm is buried inside the yoke's bounding box.
    # Lift at the exposed bottom lip of the saddle from the aisle.
    page.control("tilt_yoke", "Lift the yoke", yoke, [0, 1, 0], handle=[.08, 1.48, -.835])
    page.parts(screws[::2] + screws[1::2][::-1])
    for uid in screws:
        page.slots[uid]["target_offset"] = [0, .052, 0]
    page.finish("Lower the yoke across both blades. Lift the yoke to tilt the bed, then fit the screws from the front.",
                direction=[.15, .4, -1])
