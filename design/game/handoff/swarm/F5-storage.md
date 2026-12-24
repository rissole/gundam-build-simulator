# F5: where the rest of the parts go

Counted by [F5-storage.py](F5-storage.py) from the layout, part lists and game code; nothing was run in the game. Needs are estimates,
±30%. One column is 0.8 m of shelf. All counts assume a third shelf level on the large bays.

**Recommendation: B.** When a section is finished its shelves are already bare, because every stocked part gets fitted. B puts the next
section's parts there. It is the only option with room for the whole robot, and nothing on the floor moves. **It breaks your rule of
22 December, "everything present from the start":** chest, arm, backpack and head parts would not be on show until the foot, hip and legs
are done.

| Columns, running total | Needed (+30%) | A. Longer hall | B. Refill | C. Shelf in staging |
| --- | --- | --- | --- | --- |
| Both legs | 31 (40) | 25 | **40** | 35 |
| Core and chest | 65 (84) | 25 | **133** | 35 |
| Backpack | 78 (102) | 25 | **133** | 35 |
| Both arms | 99 (129) | 25 | **133** | 35 |
| Head | 102 (133) | 88 | **133** | 35 |
| What you notice | | hall 12 m longer, staging gone | shelves and aisle signs change while you look away | a lone shelf by the arm cassette |
| Accepted things it changes | | zone grid, four crane trips | the rule above, aisle signs, undo on finished sections | "no separate areas", the limit on free-standing equipment |
| Work | | 3 packets, after two hand builds | 2 packets, now | 1 packet |
| Going back later | | hard | easy until the chest is stocked | easy |

**Mixing C and B** (C for the legs, B from the chest on) works, but costs both changes and saves only one early shelf move.

## A. Longer parts hall
![A](F5-A.svg)

The room comes too late. The arms need shelves before the aisles can exist, and no packet builds the right foot by hand.

## B. Refill
![B](F5-B.svg)

| Aisle | First | Bare once | Then | Room | Needed (±30%) |
| --- | --- | --- | --- | --- | --- |
| 1 / 2 | Foot | left foot finished / right leg built | Core and chest | 42 | 35 (24–45) |
| 3 / 4 | Hip | hip armour fitted / right leg docked | Arms | 42 | 31 (22–41) |
| 5 / 6 | Legs | right leg docked | Backpack / head | 42 | 26 (18–33) |

- Every aisle is bare before the chest starts, even if the right foot is one day built by hand before the right leg.
- **The legs are the tight part.** They need 44 columns; aisles 5 and 6 have 42, so two go in aisle 4. At +30% they need 53, which fills
  every free column in aisles 1 to 4. At +30% the later sections need 119 of 126, so the chest spills three columns next door.
- Today's 24 columns of shoulder, head, chest and backpack stock move to the second round first.

**How it would work:** the game works out each aisle from what is fitted and stores nothing. A whole aisle and its sign change at once,
only while out of your view. Built that way, the code shows:

| | |
| --- | --- |
| Saves, stage starts | Safe. A save says "on its shelf", never which shelf |
| Undo, put-back | **Needs a rule.** Some hip, forefoot and leg armour parts can still come off after their aisle is bare. Put back, they would be on a hidden shelf. So once an aisle has changed, Z does nothing on the parts it held, as on the supplied right foot today |
| Taking parts | **Needs a fix.** A hidden shelf would still offer its parts and block the view (`targeting.gd` 67, `part_storage.gd` `_bin`) |
| Manual pointer | Skips hidden shelves, so an aisle must change before its new section starts. No page names an aisle |

## C. One shelf in staging
![C](F5-C.svg)

F3 counted 18 columns. The crane platforms for the cassette, right foot and empty pallet land 0.25 m into that shelf, which leaves 10. That
covers the legs, not the chest. It also adds free-standing equipment, so it fits the limit only once the core's stand is gone.

**Not proven:** reaching a third shelf level, and how a changed aisle feels. The big plates need floor stands in every option.
