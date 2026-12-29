# One left arm from the stockroom to the socket

[Part interfaces](README.md) · [Operation order](whole.csv) · [Stock and allocation](whole-stock.csv) · [Generator and checks](whole.py) · [Motion study](whole_fit.md)

Use the approved [C+B, 1A, 2A design](../direction.md). This is the left build in arm axes, drawn outwards along +X and reflected for the game's left side. Keep the present playable arm until the replacement is verified. The other hand waits for player acceptance of the left.

## Stock and time

**2,447 pieces, 527 stock numbers, 502 component pages.** The kit gives 24,259 seconds (6 h 44 min 19 s) of component handling and tests. It charges 5, 9, 16 or 55 seconds per pickup by handling class and 6 seconds per page plus each specified extra. Walking, rig changes and the 80 additional control operations have no measured times. Blanks in the time column mark these operations. The 584 rows include two pages split in two for access. Each split incurs one page allowance. Wrist 30 and lines 32 share one test with separate checks.

| Build | Copies | Pieces in all | Pages in all | Kit seconds | Approximate kg |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Arm bone](bone.md) | 1 | 177 | 16 | 1660 | 758 |
| [Shoulder motor](motor.md) | 3 | 336 | 39 | 2376 | 81 |
| [Roll ring](ring.md) | 1 | 106 | 21 | 990 | 198 |
| [Elbow](elbow.md) | 1 | 100 | 17 | 1424 | 2299 |
| [Frame](frame.md) | 1 | 85 | 20 | 919 | 1089 |
| [Elbow ram](ram.md) | 2 | 96 | 36 | 1212 | 363 |
| [Lines](lines.md) | 1 | 79 | 32 | 941 | 25 |
| [Shells](shells.md) | 1 | 241 | 62 | 2801 | 1530 |
| [Valve tray](tray.md) | 1 | 97 | 21 | 896 | 144 |
| [Cooler](cooler.md) | 1 | 93 | 42 | 998 | 71 |
| [Wrist](wrist.md) | 1 | 91 | 31 | 946 | 276 |
| [Wrist ram](wram.md) | 2 | 104 | 40 | 1336 | 164 |
| [Palm](palm.md) | 1 | 112 | 19 | 932 | 433 |
| [Finger](finger.md) | 2 long, 2 short | 440 | 48 | 3048 | 605 |
| [Thumb](thumb.md) | 1 | 98 | 10 | 676 | 151 |
| [Pauldron](pauldron.md) | 1 | 176 | 42 | 2861 | 1461 |
| [Removable covers](elbow_covers.md) | 1 | 16 | 6 | 243 | 43 |

Allow about **8.19 tonnes on the mast** before rigging and oil, **9.690 tonnes finished**. The pauldron flies separately, about 1.43 tonnes before ear screws, washers and nose plates. The kit samples each source solid at 600 points, increased to 60,000 on the removable covers, thumb lead, dished cap and wrist boot because the small sample missed it entirely. Treat figures as stock estimates. Resolve actual centre of mass, reactions, acceleration and ratings on the modelled equipment.

Keep 1,746 pocket, 508 hand, 107 two-hand and 86 hoist pickups present at the start. Allocate 89 numbers for 1,143 common fasteners, seals and other hardware, 411 for 1,200 individual arm parts and 27 for 104 sealed items. Keep one bin per number at the first station listed under `allocated_to`, with separate slots for later destinations. The list gives source bounds in descending mm. Rotated placements can give several bounds for one stock item. Use the hardware designation for thread and length, and allow the largest listed envelope plus access. Reserve 525 mm minimum for H-10515. Keep large plates upright on stands, flexible forms and hose racks at their benches and prepared repeats next to their own loose stock.

**Bench tool to model and house.** The [centre plug](ring.md#what-holds-the-poles): aluminium, Ø79 × 480 mm, 5.7 kg, for ring pages 14 and 15. It needs its own model and a home of its own on the bench. It is not arm stock: no number, and outside the 2,447 pieces and 527 bins.

The two outer fingers at f ±420 mm take four AR-561 cheeks between them. The fingers at ±140 take four AR-551. Stock two AR-557 leads for the inner fingers and two AR-569 leads for the outer fingers. Suffixes on handed parts identify different pieces within this arm. A repeated use after an @ in source refers to the same bin. Preserve a unique copy, page, placement and fastener identity through all moves and any merge of closed geometry. Repeated motors and fingers are full builds in the estimate. Let players choose the order of compatible repeats and work the remaining drives together after the first. Preserve the mounting, wiring and test for every copy.

## What arrives sealed

Every number below has the AR- prefix. All other joints, including the motor internals outside the small digit drives, are assembled from individual pieces. The stock list gives the quantity, size and reason against every purchase.

| Numbers and counts | Contents and reason |
| --- | --- |
| 102 ×6, 111 ×3, 119 ×3, 215 ×2, 452 ×2 | Screw, front, rear, roll and fan bearings. Ground balls in sealed races keep grit out. |
| 133 ×3, 137 ×6 | Encapsulated magnets and sealed end switch contacts survive the moving guide. |
| 141 ×3, 176 ×5, 180 ×1 | Sealed motor and arm plugs and insulated spring clamps retain separate wire ends. |
| 253 ×2, 264 ×2, 316 ×8 | Spring dry breaks, tested poppets with potted coils, and ball locks with checks keep pressure behind a closed seat. |
| 342, 353, 356, 383, 384, 479 ×1 each | Potted tray contacts, valve and hand branches, tray plug, cooler socket and sprung jumper socket isolate contacts from oil. Fit all wires and terminations separately. |
| 434 ×2, 450 ×1 | Fill couplings tested with their shutoffs and a gas-tight charge valve core. |
| 524 ×4, 525 ×4 | Lapped head and tray swivels keep grit off the seal and retain their collets. |
| 543 ×15, 544 ×15, 566 ×5, 630 ×6 | Cast turn sensors, wound and geared miniature motors, five-contact plugs and sprung sockets. Sealing protects the small drives and insulates contacts. Install the external gears, pins and leads individually. |

## Read across machines

The [order](whole.csv) gives a complete route. Each key names a particular unit and its local page or a separate control. Component lists retain the individual tools, temporary holds and joints. Use the support column for the main load and the local hold for the incoming piece. Highlight the eligible bin, sling or tool with empty hands, then its matching seat with the piece in hand. Light the next control on alignment. Green requires the actual seat, retention or completed motion in the release column. In a paired move check both sides. Keep the unresolved side available if only one succeeds.

### On the mast

1. **Rows 1–62.** Use the [mast controls](../../game/rig-redesign/mast.md) from the named floor and step positions. Press AR-351 after bone 3. Lock the trestles at quarter turns, then rear down. At bone 15a park the plug and leave the junction open. Dock at 0.99 m, pull the handle down, haul until clear and lock upright at 3 m. With each tested motor on its restraint remove and reuse its own AR-163 and two R-40 from bone 8. Pair upper angles 100°, 180°, 260° with lower 145°, 225°, 305°. Hold each eye at t 660 mm with the brake at 900.898 mm span.
2. **63–98.** Bring the split pad under the post, hold through ring 9, then clear the cart. With the bar engaged 180 mm walk from 20° out through 80°, release the peg and return 60° to centre. Stow the bar. Pass AR-227 through the rear gland and AR-352 through the front. Clamp both sets of tails, retain the lower lead on its draw cord, seal the box on bone 15b, then close the cap. At 4.50 m jack the plate up before the blade. Seat all eight H-16045 from below. After elbow 3 wire both coil pairs on lines 3–4 before installing AR-264.
3. **99–137.** Change to the V and 280 × 300 mm heel pad. Crimp the two branches and half of AR-359-E before frame 13. Seat the collets and boots on the separate members. On elbow 6 index the rolling gears, roll 600 mm to the stop and wind the wedge up and back 42.43 mm each. Pin both tables. Press one axle at a time through the slung shafts and pilots. After four nuts hold, lower the V and fold the grip. Load and pin both drum shoes at 90° before dropping the heel. With both followers engaged, use the deck wheel to unpin, turn to 70° and return. Pin at 90°, fit caps and uncouple the wheel. Wind out the folded cart 1.786 m and park it. Move the wheel to the mast drive, prove both followers under load, unpin, lower to straight and pin both shoes.
4. **138–199.** Keep the load pinned while installing both ram sets and the [rolling guides](lines.md). Keep both slings through the four pins. Bond both spring tabs to their sliding heads. Use three 4650 mm blanks, cutting cable to 4572, return to 4517 and pressure to 4559 mm. Release the fitting jig only after both collets and four swages lock. Latch all four ram hoses. Prove both AR-264 shut, pump and coils off, mast mated and rams bearing before withdrawing the shoes. From the button side, clear of the reels, hold Up to 100° then Down to 90°. Re-engage and pin both shoes under load before unloading the drive. Return the empty deck folded, dock, raise and pin the heel under load.
5. **200–355.** Fit shells 1–11 with all rear drivers clear before the tray and cooler. Keep the cooler lead off. On wrist 18 finish the splice to AR-478. Keep the rear and outer wrist rams slung through wrist 28. Feed the outer one down 800 mm at 83 mm offset. Reuse the four AR-525 and four AR-526 from wrist ram pages 14–15. Fit six rim clips and thread the free ends through four liners before closing the second collets. Use the [four cuts and test paddles](services.md). Latch six gates before releasing the comb. Keep the pump shaft blocked and test both directions of all three spools with the elbow held and both isolators closed. Centre and lock. Vent, uncouple and remove the shaft lock before cooler 42. Stretch AR-480 and fit AR-747 on its split form before the palm.
6. **356–433.** Prove both pinned shoes take the entire reaction. Lower the heel, check the deck unloaded and repeat the folded withdrawal **before palm 1**. Use the hand fixture on the cleared or re-equipped cart. Keep the wrist locked. Dock each finger curled at the root and lower the straight thumb last. Palm 13 checks the five mounts already made on the digits' last pages. Latch all leads. Use mast power with mast oil available, both AR-264 shut and the arm pump off for the empty glove test before closing the palm. Reverse the thumb before opening the fingers. Keep First grip unloaded. For any [loaded trial](wram.md#straight-hand-load-for-am26), close the fist before loading and take the load off before opening.
7. **434–493.** Seat AR-728 on its slings, feed four H-10515 through the guides with 5 mm showing, lift 200 mm and tighten. Keep the carrier on through the spine lift. Follow [the shell sequence](armour.md). Keep both stirrups on each leaf through the hinges. Transfer to both 16° stops before clearing the links. Fit 42–52 open, take both slings again and shut the doors. Slide all four latches together through 76 mm. Seat all four locks. Run the cuff 580 mm and back on its support, proving four pins at each stop. Fit the ochre ring and close the latch and heel covers. With cuff extended and wrist locked, curl the thumb tip 30° and sweep 41°. Pin both holders, seat and lock the bar, then close root, middle and tip to contact. Return thumb sweep to 35.18°. Keep the fist and cuff restrained.

### Transfer to the chest

8. **494–510.** Return the load to mast oil, park the shoes, haul to 7.80 m and straighten under power. Prove the travel pin before stopping, venting and withdrawing the mast oil head. Verify both dry breaks shut. Keep the arm pump inhibited pending power and proven open valves. Clear CH-825 and three CH-837 with six chest clips. Leave OR-754 in the rim. Load the four H-24200 and four W-24 into the carriers. Bring the [left rack](../../game/rig-redesign/mast_rack.md) low to its dock before boarding. Keep the backpack shut and neutral and both gantries open. Take the load on both AR-169 toes and the two magnetic stays before opening the jaws. Use the [left flight](../../game/rig-redesign/mast_flight.md) including the drop, forward clearance, turn, 15° tilt and guided 1.13 m seat.
9. **511–526.** Lock the tongs and heels, stop travel, pitch and yaw, then release and reel the magnets. The two complete CH-841 from [socket page 26](../../torso/chest/parts/sockets.md) travel on the rack. Keep both saddles locked as R-40 moves into the tray. Raise the rack. Take the near half to the rear first and the deep half to the front. Grip each with both pilots before opening its saddle. Stow the track, lower the rack and close the upper gantry. From the outer front rope use the [carriers](../../game/rig-redesign/mast_retention.md) for the 590 mm slides, common 12 mm rise and four separate drives. Clear the rope, reopen the gantry and fold the carriers. Connect the arm to CH-849 and the three motor leads to the common CH-839. Once powered, prove both AR-264 open before starting the arm pump unloaded. Keep the travel pin and shoulder lock engaged. Support one motor at a time, release its restraint and extend 18.676 mm to raise its eye 20 mm. Refit its CH-837 and both clips before moving on.
10. **527–584.** Keep the shoulder locked. Clamp the tie, trap both seats and support each holder as its pin leaves. Lift both struts clear. Reverse the grip and take the bar to the lift under positive catches. Stow tools, restore sleeves, lower and retract the toes. Back away along the insertion axis. Support the straight arm at 18.5° with roll centred. At 537–540 fit [E1–E4](elbow_covers.md) on the lift, after the bare bend. Keep both cheek pads loaded until their keepers seat. Clear the lift. On the armour stand keep both feet located through the trusses. Equalise four lifting stems before releasing the stand. Lower the pauldron 300 mm outboard then bring it inward. Keep the lift loaded until all four fresh W-24 and H-24080 seat. Withdraw stems before fitting the two nose plates. Finish the nose screws at 582. Wrap the three guides at 583 and close the hoop ends at 584. Return the empty fixtures and tools. Hold the first working arm motion for the head sequence.

## Verification and open limits

Run `python3 -B design/arms/parts/whole.py` at the repository root. Use `--write` only after a deliberate inventory or order change. It compares sixteen kit sources to their lists, expands the actual repeat counts and both finger lengths, checks the cross-machine dependencies and accounts for every page, placement count, control and second. [Whole-arm motion](whole_fit.md) is a separate sampled design check. **Move the straight arm out to 20° before raising.** At the 18.5° rest angle AR-135 meets CH-918-C during the raise. Keep roll centred and the arm straight on the basic 130° raise. Fold to 140° centred or 125° rolled out only with the shoulder down. Return to straight before changing roll. The earlier head reach needs a new combined path.

At each transfer brake on release or obstruction. Keep the last proven support, both sides of an incomplete transfer, stores, individual screw seats, draw cords, cut lengths, pin and coil states, pressure readings, stopped strokes, latches and actual tool custody across reload. Restore stopped, recheck contact and inhibit drives on an unknown load. Give one corrective action at a refused control. Returning equipment must preserve every retained part.

Before modelling, check the split pad, hand cart, individual slings, tools, cable bends, service ratings, line strain, travel restraint and fork repositioning under real loads. Recheck the complete flights and receiver against the actual workshop. In play test the intended action and blocked order at each transfer, missing pins, one unloaded shoe, pressure loss, occupied routes, a partially wound reel, three of four cuff locks, the hidden bolt, interrupted return and reload. Check reach and sight with real input. These design checks establish neither rendered appearance nor player acceptance.
