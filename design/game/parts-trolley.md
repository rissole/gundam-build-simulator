# Parts trolley

Packet TR1, 2026-12-25. Optional help: every pickup and every step works without it, exactly as before.
**In the game** as `game/workshop/scripts/parts_trolley.gd` (cart, load, push, save) and `pick_lights.gd` (lamps), drawn with its
[own model](../../models/parts-trolley/NOTES.md) (the game's copy: `assets/rig-kit/parts_trolley.glb`; after a new build of the model, copy it
over). Its casters swivel, trail and roll as it is pushed. Tests: `parts_trolley_*_test`; what they can't show is how it feels to push.

**Why:** pockets already hold the small parts, so nearly every long walk today fetches **one hand part**. On the real
steps, trips before = hand pieces ([measured](#measured)). The trolley takes the walk away and keeps the piece.

![Top and front view, and the trolley in an aisle and at the benches](parts-trolley/plan.svg)

## The one way

**What it is.** A steel cart, 1.30 × 0.70 m, 0.90 m with its side rack, top deck 0.86 m (the benches are 0.80).

| Place | Holds | Size |
| --- | --- | --- |
| Top deck | Large and tall parts | 1.20 × 0.60, up to 0.95 high |
| Lower deck | Flat and heavy parts, reached between the decks | 1.20 × 0.60, up to 0.52 high |
| Side rack, on the back | Up to four long parts, 1.2 to 3.0 m, 1.06 m of height between them | two arms under each, pinned where it lies |

Small parts stay in the ten pockets. **Twenty small drawers** under the top deck would save about 10 of 32 tours but only 3 minutes, and they hide the
lower deck from a standing player. They wait until the user has played it, unless the core's 28 small kinds a module make them worth it.

- **Load a part:** carry it from its shelf. Aim at a deck: its ghost lies where you point, turns green where it fits,
  click sets it down. The same kind stacks. Long parts go to the rack's lowest free place.
- **Take:** E on a part puts it in your hands. Click places and E takes, as everywhere.
- **Push** (a new control, hold E): take the bar at either end. **W pushes, S pulls, A and D steer, and the mouse only looks,** so you can
  search the shelves while you walk. You go with it. It gets going and stops with weight, at your walking pace, and Shift goes faster. It
  glides along what it brushes and steps aside from an edge that catches it by up to 8 cm; met squarely, it stops. Let
  go and it stays. Bars at both ends mean you never have to turn round in an aisle: walk round and push the other end.
- **It is solid, load and all:** long parts and tall ones stop at shelves and benches, as in your hands.
- **Where it fits:** flat floor only. An aisle is 2.85 m, so 1.95 m stays free beside it. Between the two bench rows (1.85 m)
  0.95 m stays free. It doesn't climb stairs or ramps or go on platforms, lifts or cranes. Where the work is up on a walkway, it waits at
  the foot of the stairs and saves the walk to the hall, not the stairs.
- **From the foot to the workbenches** it goes between the foot cradle's roll head and the parked arm rig, with 0.4 m to spare either side.
  The arm rig stands against the back wall, so its rails were cut 0.7 m shorter at the front instead of moving it. The other way, past the
  leg rig's plinth, leaves 5 cm.
- **Where it stands:** its home is a painted outline, 1.6 × 0.95 m, against the shelving's end between the two foot aisles (centre
  x 8.15, z −0.58), its side rack facing the open floor. At work, park it anywhere. Behind you at the benches both decks and the rack
  are within the 2.35 m reach; for the lower deck you crouch (C) or step back, as the top one hides it.

**What is still missing, with no new text.** Pick lights, as in a real parts warehouse:

- While the trolley is within 8 m of you, a small **white** lamp is lit on every shelf and drawer that the **pages ahead** in the
  current manual still need, until the trolley would be full. It goes out when enough pieces are on the trolley, in your pockets,
  in your hands or fitted. Each aisle's sign has one too, so you see from the hall's mouth which aisles are left. White, because gold is
  the manual's and red and green belong to machines.
- The lamp on both push bars turns green when every light is out: you can go.
- **Not only the current page or sub-assembly:** the foot's sub-assemblies are small (22 in 83 pages), and one tour for each gives 25 tours
  instead of 10. Lighting pages ahead until the trolley is full makes the load the limit.
- The manual's page doesn't change. Its gold glow and cone point at a kind's shelf while more of it are wanted, though some are loaded. Once
  enough are loaded they show nothing while the white lamps are on in the hall, and the piece on the trolley anywhere else.

**When things go wrong**

| Case | What happens |
| --- | --- |
| Undo | A small part goes to your pocket, as today. A hand part that came off the trolley goes back where it lay on it, if that place is still free and the trolley still stands there (within 8 m of where it stood then); else loose before its own shelf, as today. Saves keep it |
| Save and load | Place, direction and load are kept. Older saves load with it at home, empty |
| Stage start, Restart | At home, empty |
| In the way of a crane or machine | It is solid: the machine stops short and says "Move the parts trolley clear.", then goes on when it is. Tried with the foot rig, leg cart, mobile platform, hip rig drawer, crane, crane teleporter and work lift |
| Pushed against something | It stops and so do you. It never pushes parts, people or machines |
| Part too big | The ghost stays amber; carry it by hand (10 of 368) |

**Costs** on the development Mac: a push 0.14 ms a tick and 0.19 ms fully blocked, aiming 0.05 ms, a lamp recompute 0.5 to 2.2 ms against a
2 ms aim (it runs only when the build or the page changes; the high end was with other jobs running).

**Not tried:** the crane carrying a load onto it (its empty platform stops), the hip rig's drawer by the player's own bar (its sweep stops), the
transfer table moving under it, the gantry fronts, backpack hinge, arm and core rigs, the player's own loose parts in its way, the web build.

**Finished sub-assemblies** are carried by hand as today: one trip each, and carrying it over is the reward. A place for one on the
top deck comes later, if players ask for it.

**The hip cylinders' parts** are at aisle 3's mouth (V4p; they had a shelf by the benches). One trip takes all 27 parts for three cylinders. The bare
barrels are builds, so they go by hand like any sub-assembly.

## The alternative, and why not

**A cart that fetches a kit by itself.** Fewest metres, but the game would do the picking, which is part of building from single
pieces. It also needs its own lanes and yields to the player, cranes and rigs.

## Measured

`python3 design/game/parts-trolley/measure_trips.py`: the real manual pages and shelf places, walked by a path search.
"Before" is a careful player: ten pockets filled ahead, one hand part a trip.

| Section | Hand / small pieces | Long trips now | Metres now | Trolley tours + single trips | Metres with it |
| --- | ---: | ---: | ---: | ---: | ---: |
| Left foot | 81 / 550 | 81 | 2,090 | 10 + 2 | 594 |
| Pitch actuator | 15 / 80 | 15 | 641 | 2 | 104 |
| Left leg | 34 / 188 | 34 | 1,600 | 2 + 7 | 515 |
| Hip frame and waist | 39 / 292 | 41 | 1,128 | 4 | 198 |
| Hip cylinders | 54 / 0 | 12 | 372 | 2 | 32 |
| Power core (its lists; shelves assumed 28 m away) | 145 / 621 | 148 | 8,288 | 12 + 1 | 728 |
| **All** | **368 / 1,731** | **331** | **14,119** | **32 + 10** | **2,170** |

- **An eighth of the long trips and under a sixth of the metres.** With the 20 drawers it is a tenth (22 + 10, 1,685 m).
- **Minutes, by estimate:** fetching and handling falls from about 109 to 67 at a walk, and much less for a player who always runs. The core gives most of
  it (59 to 26); today's foot, leg and hip go from 50 to about 41. Most of what is left is picking pieces up and setting them down,
  so the gain is fewer interruptions more than fewer minutes.
- "With it" includes 192 m of moving the trolley from one work place to the next; those walks aren't counted in "now".
- **Hip cylinders gain little:** their shelves are beside the benches, and two extra handlings a part cost as much as the walk.
- Left out: the boosters (no parts list yet), hip armour and later chapters, 13 finished sub-assemblies carried by hand. Rig machinery is no obstacle in
  the path search. The core's sizes come from its models; what counts as a pocket part (0.20 m or less) is a guess that moves its row.
- The earlier estimate for the core (215 trips, 11.9 km) assumed a less careful player.

- **What it can't show:** time spent looking for parts, and how the pushing feels.
