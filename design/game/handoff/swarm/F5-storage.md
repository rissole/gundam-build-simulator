# F5: where the rest of the parts go

Measured by [F5-storage.py](F5-storage.py) on the layout, part lists and game code; nothing was run in the game. Needs are F3's
estimates (±30%), in 0.8 m shelf columns with a third deck on the large bays.

**Recommendation: B.** When a section is finished its shelves are already bare: every stocked part gets fitted. B puts the next section's
parts there. It is the only option with enough room, and it moves nothing on the floor. It does change your rule of 22 December, "everything
present from the start": chest, arm, backpack and head parts would not be on show until the foot, hip and legs are done.

| Running total | Needed | A. Longer hall | B. Refill | C. Shelf in staging |
| --- | --- | --- | --- | --- |
| Left leg / right leg | 26 / 31 | 25 | **84** | 27 |
| Core and chest / backpack | 65 / 78 | 25 | **146** | 27 |
| Both arms | 99 | 25 | **146** | 27 |
| Head | 102 | 88 | **146** | 27 |
| What you notice | | hall 12 m longer, staging gone | shelves and aisle signs change while you are away | a lone shelf by the cassette |
| Accepted things it changes | | zone grid, four crane trips | the rule above; aisle signs | "no separate areas"; the limit on separate islands |
| Work | | 3 packets, after two hand builds | 2 packets, now | 1 packet, plus 3 crane trips to rework |
| Undoing it later | | hard | easy until the chest is stocked | easy |

## A. Longer parts hall
![A](F5-A.svg)

The room comes too late. The arms need shelves before the aisles can exist, and no packet builds the right foot by hand.

## B. Refill
![B](F5-B.svg)

| Aisle | First | Bare once | Then | Room | Needed (±30%) |
| --- | --- | --- | --- | --- | --- |
| 1 / 2 | Foot | left foot finished / right leg built | Core, chest | 42 | 35 (24–45) |
| 3 / 4 | Hip | hip armour fitted / right leg docked | Arms | 42 | 31 (22–41) |
| 5, 6 | Legs | right leg docked | Backpack, head | 42 | 26 (18–33) |

- Every aisle is bare before the chest starts. This still holds if the right foot is built by hand before the right leg.
- Before that, both legs need 44 columns in aisles 5 and 6; two go in aisle 4's free ones. Today's 24 columns of shoulder, head, chest and
  backpack stock move to the second round first.
- **The change:** a whole aisle changes at once, with its sign, only while it is out of your view.

**Does it break anything?** Not if the game works out each aisle from what is fitted, and stores nothing.

| Checked in the code | Result |
| --- | --- |
| Saves, stage starts | Safe. A save says "on its shelf", never which shelf. Both would show the right stock |
| Undo, put-back | **Needs a rule.** Parts of the forefoot, ankle ring, hip yoke and cradle, and leg armour can come off after docking. Put back or saved, one would be on a hidden shelf. The rule: the aisle shows its old stock again until that part is refitted |
| Taking parts | **Needs a fix.** The game offers any stocked shelf within reach, even a hidden one (`targeting.gd` 67) |
| Manual pointer | Safe. It skips hidden shelves, and no page names an aisle |
| Tests | The hall test ties each part letter to one aisle; it needs the second list |

## C. One shelf in staging
![C](F5-C.svg)

F3 counted 18 columns, but the crane platforms for the cassette, right foot and empty pallet land on that spot. Two columns are clear of them.

## What L1b and L3 can use now, with no decision

Both fit aisle 5, and the core keeps its columns. L4 (8 columns) is the first packet that needs the answer.

- **Five large places** (L1b needs four, L3 one): a third deck over LG-266-L, LG-271-L and LG-155, only for parts up to 0.7 m tall;
  LG-155's place, once it moves to a drawer in the Legs cabinet; and LG-330's, once it moves to an empty top shelf.
- **L3's small parts:** LG-442 on the other empty top shelf, LG-505 in the Legs cabinet.
- **Big plates** (five for L1b, one for L3) go on the thigh plate stand, made longer, not on a new stand. All three options need this too.

**Not proven:** reaching a third deck, the longer plate stand under the crane, and how a refilled aisle feels. Those need the game.
