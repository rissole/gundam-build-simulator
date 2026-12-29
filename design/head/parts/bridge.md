# Bridge: the drawer that carries the eyes

[bridge.py](bridge.py), [bridge.csv](bridge.csv). Pictures: [apart](bridge-apart.jpg), [together](bridge-together.jpg). 141 pieces, 29 own numbers (HD-701..729), 13 pages, about 16 minutes of handling. 17 kg alone, 42 kg with both cameras and the range finder.

**How it works.** A drawer for instruments, as in a control cabinet. A thin aluminium **plate** is stiff because two **ribs** stand under it; three thick **pads** give the cameras' lugs and the range finder's screws something to bite. The plate floats on four **rubber mounts**: rubber below and above, a steel bush through the middle, a steel cup over it that lets the plate rise 2 mm and no more. Under the mounts two **runners** slide on plastic **shoes** along the frame's rails, held down by a steel **keeper**, so the bridge can be drawn out 280 mm and stay there. At the back a **plug** finds the signal box by itself: two bronze mouths catch the box's guide pins 24 mm before home, the ten contacts follow at 17. In front on each side a bevelled **bolt**, like a door's, rides along the rail's edge and snaps into a window in it.

## Pages

To fetch, the first piece named glows. "Place" is what glows then.

| Page | Where | Control | What goes on, and its joint | Held until then by | Place | Green pose | What you see |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 Keepers | Stand | Screws | Rubber stop pulled through the keeper's bent end; keeper with five sunk screws, both sides | The rail's edge | The rail's edge | Bent end behind the rail, holes in line | Two bright strips over the rails |
| 2 Ribs | Bench | Rivet gun | Two ribs, alike, twelve rivets | Your other hand | Rivet holes in the plate | Flange over its holes | The floppy sheet is stiff |
| 3 Camera pads and handles | Bench | Bolts | Two camera pads, range finder's pad, ten screws through the ribs; two yellow handles, two screws each from below | The plate; a hand | The big holes; the handles' holes | Slots in line with the plate's | Three thick seats, and you can lift it |
| 4 Runners | Bench | Press | Three shoes and a top shoe on each, two studs a shoe | The press fit | Stud holes | Shoe flat on the runner | They glide along the bench |
| 5 Latches | Bench | Push in, then snap | Housing with two long screws; spring, bolt, wing shaft, cover with two screws; yellow wing with a cross pin | Its bore | Housing's bore | Bevel to the rear; wing level | **Push the bolt: the wing tilts and snaps back level** |
| 6 Rubber mounts | Bench | Stack, then bolt | Cup and tall rubber on the runner, plate down over them, bush, flat rubber, cup, one bolt; four times | It sits in the cup | Next bolt hole | Neck in the plate's hole | Press the plate: it gives and comes back |
| 7 Rear plug | Bench | Press on | Bronze mouths pressed in, plug to the plate's rear edge, four cable clips; three cables, ten pins pressed on, cap snapped over them | A hand; the clips | Next hole in the plug | Pin's shoulder in its hole | Ten bright pins between two bronze mouths |
| 8 Cables | Bench | Snap | Yellow shell threaded on each cable, insert snapped in | The cable | Cable's end | Nose square to the cable | Three yellow plugs on three black cables |
| 9 Eyes on the bridge | Bench | Drop in and turn | Each camera down through its three slots, 30 degrees to the right, its pin drops | Its lugs | Slots | Camera 30 degrees to the left | Two clicks, two eyes |
| 10 Range finder on the bridge | Bench | Lay down, then bolts | Pull the yellow mast release knob and lay the mast down; range finder on its pad, four low screws | Its own foot | The range finder pad with its four threads | Foot flat on the pad, socket over the round hole, mast lying to the rear | The mast lies flat between the two eyes |
| 11 Into the rails | Stand | Both hands | From the parts trolley by the two handles, runners' ends into the rails, push on until it stays by itself | See below | Mouths of both rails | Runners in line with the rails | **You let go and it stays, drawn out** |
| 12 Three plugs | Stand | Plug in | Three yellow plugs up into cameras and range finder | The socket's grip | Socket from below | Nose under its socket | Three clicks overhead |
| 13 Bridge home | Stand | Push | Push both handles | The rails | The handles | Home | **The wings tilt, both snap level;** the plug went in by itself |

- **Free order:** page 1 any time before 11; 4 and 5 before or after 2 and 3; 7 and 8 before or after 6; 9 and 10 either way round.
- **Clips.** One part for all four: three slots side by side under the middle; turned a quarter, a camera's cable lies in its middle slot. On page 12 the plugs hang about 50 mm low and the cables bend up from there.
- **Range finder.** `range.py` leaves its mast up, so page 10 starts by laying it down: the yellow knob glows, pull it and swing the mast back. To fetch: then the whole range finder glows, after it each screw. Place: the pad with its four threads, then each screw's hole. Green pose: foot flat on the pad, socket over the round hole, mast lying to the rear. The mast stays down until the bridge is home; swinging it up is a try after that.
- **Out again:** turn both yellow wings, pull the handles.

## On the way in: what bears it

| Runners' ends | What bears the 42 kg |
| --- | --- |
| At the stand | The parts trolley's deck, 0.86 high. The bridge is 1.29 wide, the deck 1.20: it lies on its ribs, on two strips of felt 10 mm thick, not on its runners |
| 750 to 410 mm before home | You, with both hands, up by 0.69 to 1.55 m over the floor. Its middle lies between the two handles' feet, below your hands, so it hangs level |
| 410 to 280 | The rails take its rear end, you the front |
| 280, drawn out | The rails and keepers alone: 128 mm of runner still in them, each keeper pulled up with about 680 N on two M6 screws or more. You let go |
| 280 to 0 | Rails and keepers; at 0 its middle is over the rails |

Trolley and not hoist: a strap from above can't reach. The brow stands out to Y+0.98 all across, and the bridge's middle passes under it before the runners are in. 42 kg is over the trolley's 25 and under the 60 that two hands may lift; the pilot's seat, 59 kg, goes the same way.

## The latch: caught or not

Wing level: caught. Tilted 41 degrees, outer end down: the bolt is still held in by the rail's edge. Level too while the bridge is in front of the rails, so the game should light the wing green only at home. You see it from in front, under the plate's front edge, 1.52 m over the floor.

## What moves

`SLIDE`, `PLUG`, `LATCH` with `WING`, `latch_at` (the bolt as the bridge comes in) at the top of the file. `OUT_T` is SLIDE at the drawn-out place.

## Ready-made

Angle plug insert, 24 mm across: contacts gilded and moulded in. The cables come cut to length.

## What others need

**Frame** (`TAPS`, `HOLES` in bridge.py; `rails()` draws both rails):

- Rails as in the README. In the top of each edge, Z16.165, five threads M6, 18 deep, at |X| 0.654, Y−0.006, +0.090, +0.185, +0.280, +0.365.
- A window right through each edge: Y+0.3915..+0.4085, Z16.1470..16.1585. The edge's front end, Y+0.42, square and smooth: the bolt's bevel climbs on it.
- Free behind the rails: 60 mm, if the keeper is to go in from behind; from above it needs nothing.
- Free below the rails in front of Y+0.42 for a hand with a plug, Z16.05..16.14, while the bridge is drawn out.

**Range finder:** the plug's nose ends at Z16.189, like the cameras'. **Trolley:** two felt strips.

## Not proven

- Stiffness and damping of the rubber, strength of rivets, keeper and thin plate: only the keeper's load is estimated.
- That one person lifts 42 kg by 0.69 m is the game's rule, not good practice.
- The cables' bend from hanging to plugged, and the wires between pins and cables, aren't drawn. Snap noses aren't either.
- The cameras count as the README's block, 10 kg each at Y+0.39. The range finder is the real one, without its cables.
- Overlaps up to 1.5 mm count as touching in the kit, so thin fits are by calculation only.
- The drawings show no holes.
