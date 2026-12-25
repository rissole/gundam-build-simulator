# Parts trolley

Packet TR1, 2026-12-25. Optional help: every pickup and every step works without it, exactly as before.

**Why:** pockets already hold the small parts, so nearly every long walk today fetches **one hand part**. On the real
steps, trips before = hand pieces ([measured](#measured)). The trolley takes the walk away and keeps the piece.

![Top and front view, and the trolley in an aisle and at the benches](parts-trolley/plan.svg)

## The one way

**What it is.** A steel cart, 1.30 × 0.70 m, 0.90 m with its side rack, top deck 0.86 m (the benches are 0.80).

| Place | Holds | Size |
| --- | --- | --- |
| Top deck | Large and tall parts | 1.20 × 0.60, up to 0.95 high |
| Lower deck | Flat and heavy parts | 1.20 × 0.60, up to 0.36 high |
| 20 small drawers between the decks | One small kind each, 20 pieces | the shelves' own drawer front with its picture |
| Side rack, on the back | Four long parts, 1.2 to 3.0 m | two arms with four notches |

- **Load a part:** carry it from its shelf. Aim at a deck: its ghost lies where you point, turns green where it fits,
  click sets it down. The same kind stacks. Long parts go to the rack's next notch.
- **Load screws:** take a stack at the drawer as today, then click a trolley drawer: the selected pocket empties into it.
- **Take:** E on a part puts it in your hands, E on a drawer puts the stack in a pocket. Click places and E takes, as everywhere.
- **Push** (a new control, hold E): take the bar at either end and walk. W pushes, S pulls, A and D slide it on its castors, and
  it swings with your view. It gets going and stops with weight. Let go and it stays. Bars at both ends mean you never
  have to turn round in an aisle: walk round and push the other end. It keeps your walking pace, Shift too.
- **Where it fits:** flat floor only. An aisle is 2.85 m, so 1.95 m stays free beside it. Between the two bench rows (1.85 m)
  0.95 m stays free. It doesn't climb stairs or ramps or go on platforms, lifts or cranes. Where the work is up on a walkway, it waits at
  the foot of the stairs and saves the walk to the hall, not the stairs.
- **Where it stands:** its home is a painted outline against the shelving's end between the two foot aisles (x 7.55–8.75,
  z −1.05…−0.35), in line with the end bays. At work, park it anywhere; behind you at the benches both decks, drawers and rack are
  within 2.35 m of where you stand.

**What is still missing, with no new text.** Pick lights, as in a real parts warehouse:

- While the trolley is within 8 m of you, a small amber lamp is lit on every shelf and drawer that the **pages ahead** in the
  current manual still need, until the trolley would be full. It goes out when enough pieces are on the trolley, in your pockets,
  in your hands or fitted. Each aisle's sign has one too, so you see from the hall's mouth which aisles are left.
- The lamp on both push bars is amber while a light is still lit, and green when you can go.
- **Not only the current page or sub-assembly:** the foot's sub-assemblies are small (22 in 83 pages) and one tour for each
  gives 23 tours instead of 6. Lighting pages ahead until the trolley is full makes the load the limit.
- The manual's page, its gold glow and its cone don't change. A part on the trolley counts as a place to get it, so at the bench
  the cone points at the trolley and not back to the hall.

**When things go wrong**

| Case | What happens |
| --- | --- |
| Undo | As today: the part comes to your hands or pocket; put it on the trolley or drop it |
| Save and load | Place, direction, load and drawers are kept. Older saves load with it at home, empty |
| Stage start, Restart | At home, empty |
| In the way of a crane or machine | It is solid. The machine stops and says "Move the parts trolley" as it does for any obstacle |
| Pushed against something | It stops and so do you. It never pushes parts, people or machines |
| Part too big | The ghost stays amber; carry it by hand (12 of 368) |

**Finished sub-assemblies** are carried by hand as today: one trip each, and carrying it over is the reward. A place for one on the
top deck comes later, if players ask for it.

**The kit cart** by the benches can't become this: it is 4.0 m of fixed shelving with permanent bins for the hip cylinders. It stays.

## The alternative, and why not

**A cart that fetches a kit by itself.** Fewest metres, but the game would do the picking, which is part of building from single
pieces. It also needs its own lanes and yields to the player, cranes and rigs.

## Measured

`python3 design/game/parts-trolley/measure_trips.py`: the real manual pages and shelf places, walked by a path search.
"Before" is a careful player: ten pockets filled ahead, one hand part a trip.

| Section | Hand / small pieces | Long trips now | Metres now | Trolley tours + single trips | Metres with it | One tour per sub-assembly |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Left foot | 81 / 550 | 81 | 2,090 | 6 + 2 | 435 | 23 |
| Pitch actuator | 15 / 80 | 15 | 641 | 0 (rides with the foot's load) | 6 | 1 |
| Left leg | 34 / 188 | 34 | 1,600 | 3 + 7 | 576 | 4 |
| Hip frame and waist | 39 / 292 | 41 | 1,128 | 2 + 2 | 211 | 10 |
| Hip cylinders | 54 / 0 | 12 | 372 | 2 | 32 | 2 |
| Power core (its lists; shelves assumed 28 m away) | 145 / 621 | 148 | 8,288 | 8 + 1 | 504 | 10 |
| **All** | **368 / 1,731** | **331** | **14,119** | **21 + 12** | **1,764** | **50** |

- **A tenth of the long trips, an eighth of the metres.** Fetching and handling falls from about 109 to 65 minutes at a walk, or 76 to
  61 if the player always runs: by estimate most of what is left is picking pieces up and setting them down. The gain is fewer
  interruptions more than fewer minutes.
- "With it" includes 192 m of moving the trolley from one work place to the next; those walks aren't counted in "now".
- **Hip cylinders gain little:** their shelves are beside the benches, and two extra handlings a part cost as much as the walk.
- Left out: the boosters (no parts list yet), hip armour and later chapters, 13 finished sub-assemblies carried by hand. Rig machinery is no obstacle in
  the path search. The core's sizes come from its models; what counts as a pocket part (0.20 m or less) is a guess that moves its row.
- The earlier estimate for the core (215 trips, 11.9 km) assumed a less careful player.

- **What it can't show:** time spent looking for parts, and how the pushing feels.
