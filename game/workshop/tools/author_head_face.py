"""Pages 102–109. Two separate bench rests and one hoist, in the neck frame."""
from math import atan, degrees, hypot


def panels(source, mask):
    """Collision follows each fold, leaving both the hollow back and the pin bores open."""
    def panel(point, size, yaw=0):
        return dict(type="box", position=[round(a-b, 6) for a, b in zip(point, source["position"])],
                    size=size, rotation_degrees=[0, round(degrees(yaw), 5), 0])

    for side in (-1, 1):
        if mask:
            yield panel([side*.47, .60, -.67], [round(.54*hypot(1, .46), 6), .515, .012], -side*atan(.46))
            yield panel([side*.775, .65, -.491], [.058, .295, .105])
        else:
            yield panel([side*.3175, .819, -.6545], [round(.635*hypot(1, .30), 6), .478, .010], -side*atan(.30))
            yield panel([side*.63, .988, -.492], [.010, .139, .145])
    if mask:
        yield panel([0, .56, -.955], [.250, .47, .020])
        yield panel([0, .915, -.912], [.126, .26, .050])
        yield panel([0, .32, -.768], [.56, .045, .193])


def build(book):
    p = book.page(102, "face_mask")
    mask, mask_right, mask_left = p.ids[:3]
    nose = [.038, .656, -.978]
    p.load(mask, "offer_mask", "Lower the mask", [0,-1,0], handle=nose)
    p.slots[mask]["collision_shapes"] = list(panels(p.sources[mask], True))
    for side in (0, 1):
        p.parts([p.ids[1+side]] + p.ids[3+side::2])
    p.finish("Lower the mask and screw on both forks.")

    p = book.page(103, "face_mask")
    cheek = p.ids[7]
    # The drawing alternates right and left. Finish each cheek on its own
    # standoffs and keep its three nuts accessible behind the open mask.
    for side in (0, 1):
        tray = p.ids[6+side]
        p.parts(p.ids[side:6:2] + [tray])
        # A square box over the sloping tray fills both sides of the
        # lower hole. Follow the bent sheet, leaving the nut accessible.
        p.slots[tray]["collision_shapes"] = [
            dict(type="box", size=[.45, .533, .034], position=[0, 0, 0],
                 rotation_degrees=[0, round(degrees(atan(.46)) * (2*side-1), 5), 0])]

        for start in (8, 12, 16):
            p.parts([p.ids[start+side], p.ids[start+side+2]])
    p.finish("Fit the standoffs and bolt on each cheek plate.")

    p = book.page(104, "face_plate")
    plate = p.ids[0]
    plate_right, plate_left = p.ids[3:5]
    rim = [.18, .809, -.701]
    p.load(plate, "offer_faceplate", "Lower the faceplate", [0,-1,0], handle=rim)
    p.slots[plate]["collision_shapes"] = list(panels(p.sources[plate], False))
    p.parts(p.ids[1:3])
    for side in (0, 1):
        p.parts([p.ids[3+side]] + p.ids[5+side::2])
    p.finish("Lower the faceplate, fit both light guides and screw on the forks.")

    p = book.page(105, "face_plate")
    strap = p.ids[0]
    p.parts(p.ids)
    p.finish("Thread the pull strap and press on the bar.")

    p = book.page(106, "face_plate")
    p.control("hang_plate", "Lift the faceplate", plate, [0,1,0], handle=rim)
    for side in (0, 1):
        pin, lock = p.ids[side], p.ids[2+side]
        p.parts([pin, lock])
        p.slots[pin]["target_offset"] = [0,.077,0]
        p.slots[lock]["target_offset"] = [0,.010,0]
    # Hang the lighter half first. Its outer edge would obstruct the mask
    # if left open during the next transfer.
    p.control("clear_mask", "Pull the strap", strap, [-1,0,1])
    upper = "HD-541__HD_latch_1_001"
    p.finish("Hang the faceplate, lock both pins and pull the strap.",
             context=[plate, plate_right, plate_left, upper, strap])

    p = book.page(107, "face_mask")
    tab = "HD-548__HD_latch_1_001"
    knob = "HD-567__HD_latch_1_001"
    p.control("lower_hook", "Press the tab", tab, [0,-1,0], handle=[.697,.537,-.540])
    p.control("hang_mask", "Lift the mask", mask, [0,1,0], handle=nose)
    # Left pin goes in after the swing so the lower catch stays open.
    p.parts([p.ids[0], p.ids[2]])
    p.control("free_plate", "Pull the faceplate release", knob, [0,0,-1])
    p.control("open_pair", "Swing the mask out", mask, [1,0,-1], handle=nose)
    p.parts([p.ids[1], p.ids[3]])
    for pin in p.ids[:2]:
        p.slots[pin]["target_offset"] = [0,-.098,0]
    for screw in p.ids[2:]:
        p.slots[screw]["target_offset"] = [0,.010,0]
    lower = "HD-542__HD_latch_1_001"
    p.finish("Press the tab and pin the mask. Release the faceplate, swing both open and fit the second pin.",
             direction=[.45, -.65, -1], context=[mask, mask_right, mask_left, lower, tab])

    p = book.page(108, "face_stop")
    p.parts(p.ids)
    p.slots[p.ids[0]]["target_offset"] = [0,.139,0]
    p.finish("Screw the stop rod through both lugs.", context=[upper, lower, plate_right, mask_right])

    p = book.page(109, "face_shut")
    p.control("shut_plate", "Pull the strap", strap, [-1,0,1])
    p.control("free_mask", "Press the tab", tab, [0,-1,0], handle=[.697,.537,-.540])
    p.control("shut_mask", "Draw the left cheek", cheek, [-1,0,1], handle=[-.72,.676,-.596])
    p.finish("Pull the strap, press the yellow tab, then draw the mask by the left cheek.",
             context=[plate, mask, upper, lower])
