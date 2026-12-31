"""Bench operations in the design's order. A trial names the part under the hand.
Repeated units use the same fittings and shorter groups in chest_cockpit.py.
"""
STICKS = {}
SCREENS = {}
DOOR = {}
STICKS["bearing"] = ("Set the first cheek on stand C. Tap the bearing flush.", [('Tap', 'bearing', 'CH-753')])
STICKS["shaft"] = ("Drop in the pivot shaft and clip the ring behind the bearing.", [])
STICKS["pillars"] = ("Screw the four pillars into the feet through the cheek.", [])
STICKS["arms"] = ("Tap in the fixed pin. Alternate three washers with two centring arms.", [])
STICKS["springs"] = ("Hook both springs across the arms.", [('Stretch', 'stretch', 'CH-757')])
STICKS["yoke"] = ("Set the key in the shaft. Slide on the yoke and tap in the moving pin.", [])
STICKS["push"] = ("Push the yoke and let go. Watch the arm on the moving pin.", [('Push', 'push', 'CH-758')])
STICKS["sleeves"] = ("Press a rubber sleeve over each high pillar.", [])
STICKS["cheek"] = ("Fit the bearing and fasten the second cheek with four screws.", [('Tighten', 'screw', 'H-08020')])
STICKS["click"] = ("Drop in the ball and spring. Screw in the plug and rock the yoke to the click.", [('Rock', 'click', 'CH-758')])
STICKS["drag"] = ("Stack the ring, disc and spring. Tighten the nut, try the yoke, then loosen the nut.", [('Tighten', 'tight', 'CH-769'), ('Push', 'heavy', 'CH-758'), ('Loosen', 'loose', 'CH-769')])
STICKS["sensor"] = ("Screw the angle sensor to the back of the first cheek.", [])
STICKS["sector"] = ("Mesh the sector with the sensor gear and clamp the split hub.", [])
STICKS["plate"] = ("Screw the wall plate onto all four feet.", [])
STICKS["tube"] = ("Point the bend towards the front of the cockpit and drive the pin through the tube.", [('Drive', 'pin', 'D-08050')])
STICKS["swing"] = ("Pull the tube to one stop, let go, then push to the other stop.", [('Pull', 'pull', 'CH-773'), ('Push', 'forward', 'CH-773')])
STICKS["wires"] = ("Plug in the unit lead and feed the grip wire through the tube.", [])
STICKS["ends"] = ("Hang both covers by their lips.", [])
STICKS["top"] = ("Slide the top over the tube and tighten the four screws.", [])
STICKS["boot"] = ("Stretch the boot over the rim and press the ring home.", [])
STICKS["trigger"] = ("Set the switches, button and trigger in the grip half and pin the trigger.", [('Squeeze', 'trigger', 'CH-775')])
STICKS["grip"] = ("Close the grip, tighten both screws and send the stick to the rack.", [('Send', 'store', 'CH-774-B')])
SCREENS["frame"] = ("Lay the rails on Workbench 2. Fit the corner keys and tighten all eight screws.", [('Tighten', 'screw', 'H-06012')])
SCREENS["tongue"] = ("Drive three pins through the tongue and press in both rubber feet.", [])
SCREENS["latch"] = ("Fit the knobs, drag rings, arms and spring rings. Turn a knob a quarter turn.", [('Turn', 'latch', 'CH-655')])
SCREENS["back"] = ("Fasten the back plate and turn the frame face up.", [('Turn', 'flip', 'CH-658')])
SCREENS["works"] = ("Plug in the leads. Fit the posts, driver board, fan, rubber buttons and sockets.", [])
SCREENS["bar"] = ("Seat the feed bar and hook in all five tile rails.", [])
