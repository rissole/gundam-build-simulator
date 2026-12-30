"""The 18 bench pages and the three controls at the rear of the rig."""
WORK = {
    "Rear drum": ("Bolt the copper carrier to the three lugs.", "H-12030__C015", "spin"),
    "Rear electrode": ("Seat the electrode and capsule, then press the graphite ring home.", "PC-405__001", "press"),
    "Three posts": ("Spin the three posts into the hub.", "PC-406__003", "spin"),
    "Rings and spacers": ("Slide three spacers between each ring and the getter.", "PC-407__012", "slide"),
    "Spring the stack": ("Fit the plate and springs. Tighten each nut to the shoulder.", "PC-412__003", "turn"),
    "Arc tube": ("Push the arc tube through the rings to the rear electrode.", "PC-413__001", "push"),
    "Front electrode": ("Press the electrode into the ring and clip the sleeves onto the posts.", "PC-418__003", "press"),
    "Glass tube": ("Fit the seal and walk the glass tube home. Fit the front seal and head.", "PC-416__001", "glass"),
    "Tie bars": ("Hook the bars into the drum and tighten the screws in opposite pairs.", "H-12050__C010", "spin"),
    "Hoops": ("Snap the hoops over the bars and fasten each hoop.", "PC-F8X16__054", "tap"),
    "Rear glass": ("Press the seal and glass into the drum. Turn the retaining ring home.", "PC-428__001", "turn"),
    "Feed-through": ("Seat the seal and bolt the ceramic feed-through to the head.", "H-12030__C016", "spin"),
    "Starter socket": ("Press the socket onto the spring and squeeze the ring into the groove.", "PC-426__001", "squeeze"),
    "Grab bar": ("Push the grab bar into the rear drum and tighten the four screws.", "H-12030__C020", "spin"),
    "Front sleeve": ("Thread the pillars into the head and push the sleeve home.", "PC-432__001", "press"),
    "Gas flask": ("Spin the flask into the head beside the socket.", "PC-430__001", "spin"),
    "Ring contact": ("Screw the face onto the pillars and press the contact into the groove.", "PC-F12X25__020", "turn"),
    "First glow": ("Push the starter cartridge in and turn clockwise a quarter turn.", "PC-435__001", "start"),
    "Push the heart": ("Set the heart in the bore. Hold the grab bar and lean forward through three coils.", "heart", "lean"),
    "Swing the door": ("Shove the heavy door shut by the grab bar.", "door", "shove"),
    "Throw the lever": ("Pull the lever down until the eight bolts snap home.", "door", "lock"),
}


def order():
    return [["core_heart", i] for i in range(18)] + [["power_core", i] for i in (16, 17, 18)]

# The drum, ceramic and sleeve have open ends. A single box seals the bores.
BORES = {"pc-401": (.15, .18, .28), "pc-422": (.042, .09, .192), "pc-432": (.144, .18, .185)}
TARGETS = {"pc-415": [0, .144, 0], "pc-421": [0, .175, 0], "pc-427": [0, 0, .009],
           "pc-424": [0, 0, -.087], "pc-430": [0, 0, -.072], "pc-435": [0, 0, -.0685]}


def walls(kind):
    import math
    inside, outside, length = BORES[kind]
    mid = (inside+outside)/2
    return [{"type": "box", "rotation_degrees": [0, 0, i*30],
             "position": [round(mid*math.cos(i*math.pi/6), 6), round(mid*math.sin(i*math.pi/6), 6), 0],
             "size": [round(outside-inside, 6), round(2*outside*math.tan(math.pi/12), 6), length]}
            for i in range(12)]
