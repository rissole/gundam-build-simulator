"""Fit the coupling and dress the pilot-fed cable before closing the bayonet."""
from author_head_stand import cable_shapes


def build(book):
    p = book.page(99, "power")
    ring, grip = p.ids[2], p.ids[-1]
    p.parts(p.ids)
    p.finish("Press the studs into the coupling ring and fit the grip.")

    p = book.page(100, "power")
    cable, boot, nut = p.ids[:3]
    p.load(cable, "offer_neck_cable", "Draw the neck cable", [0, 0, 1], handle=[-.48, .52, -.41])
    p.slots[cable]["collision_shapes"] = list(cable_shapes(p.sources[cable]["position"], neck=True))
    p.parts([boot, nut])
    p.control("thread_neck_cable", "Thread the cable", cable, [0, 0, 1], handle=[-.48, .52, -.49])
    p.parts(p.ids[3:])
    for pin in p.ids[3:8]:
        p.slots[pin]["target_offset"] = [0, 0, .0175]
    for half in p.ids[-2:]:
        p.slots[half]["target_offset"] = [0, .016, 0]
    p.control("wind_cable_nut", "Wind the cable nut", nut, turns=1)
    p.finish("Slide the boot and nut onto the cable. Thread the cable through the grip, fit the five pins and wind the nut home.")

    p = book.page(101, "power")
    p.control("push_neck_plug", "Push the neck plug", grip, [0, 0, 1], handle=[-.48, .563, -.36])
    p.control("couple_neck", "Turn the coupling ring", ring, turns=40/360, handle=[-.48, .563, -.302])
    socket = next(uid for uid in p.slots if p.sources[uid]["family"] == "HD-742")
    plug = [uid for uid, slot in p.slots.items() if slot["page"] == "power" and uid != cable]
    p.finish("Push the neck plug into the socket and turn the coupling ring.", context=[socket, *plug])
