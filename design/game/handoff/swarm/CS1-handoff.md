# CS1 · Chest shoulders

## Decisions before building

- The two existing socket pivots in hip-workshop.json are (1.05, 1.10, 8.60) and (5.45, 1.10, 8.60). They hold socket_l and socket_r only. Neither holds a web today.
- plan.md reserves a single chest stand S at (−0.975, 5.65), 2.2 m clear width, axis 1.10 up. Use it successively. The fork's four jaws hold CH-803 through page 14, then four rear M24 hold CH-801. No chest stand model in models/rigs.
- homes.csv covers all 372 pieces. CH motor families and small joint parts are planned in 3E, hardware in 6W and the bank. Use the live aisle-6.json equivalents where the hall moved them. C1 takes CH-802-L/R, 803, 808, 816 and 827-L/R.
- Offer a finished second motor after the first powered turn and a finished opposite joint after the first locks. Keep the motors identical and the long and turning plates handed.

## Done at the context stop

- 3fb024bbb recorded the decisions above. The finished second units remain a design decision only.
- 32ea81fc2 stocked both motors. bf4437a05 added Shoulder motor (`chest_hub_motor`), 66 pieces on stand D through page 10. Detents, brake and yellow release, twist cap, flip and bench power. The sun runs.
- 9afe73e49 stocked both joints. ae0397ae0 added Shoulder joint (`chest_turn`), the first right joint on a new fork at S. Both stages follow the chest beam. Five look places each.
- Joint steps 1–15 follow turn, step 16 is motor page 11 with the six screws, step 17 is turn page 16. The player swings the joint, fits the pin and leaves the right joint locked on S with D free.
- 679 playable chest pieces. Keep tools/chest_hub.py and tools/chest_turn.py calls together when reconciling the other chest lanes.

## Picture

- `$SWARM_SCRATCH/CS1/shoulders.jpg` pairs the approved drawings with Blender views of the existing motor and right joint GLBs. The cap, flange, hollow gear and lock line up. Sun teeth and button read less clearly, yellow looks flat and the plate and tongue have recessed outlines absent in the drawing. No mesh edits.

## Checks and limits

- Stock, trolley, hall, chest parts, stage picker and review rules passed. Targeted headless input cases passed across both chapters, including both hoist loads, carrier, release, lock and saves during gestures. Cue walks passed for motor (39 objectives, 17 reloads) and joint (78, 27).
- Cases ran separately with supplied earlier work and prepared saves. An earlier shared setup timed out. The final routine setup passed both halves with the 60 s warning. No limit changes. The first default runner started concurrent cases and wrote verification logs locally. Moved those logs to scratch and ran serially thereafter.
- No continuous player run, in-game visual inspection or full clearance proof for moving fork, hoist routes, stock and trays. Only the first motor and right joint are buildable. No finished-copy offer for either second unit.

## Next in order

1. Verify stand clearance through the flip and handover to the four bolts, and trace both load routes under player control.
2. Provide the second motor after power and opposite joint after locking, with separate stock, handed plates and save checks. Resolve occupancy first. Keep the first joint on S meanwhile.
3. Next design page in the later socket packet is sockets.md page 1, Rim, mouth down by crane on the trestles.

## Questions

Where should a locked joint wait if S is needed again before its socket goes onto the chest? Should the second joint become available only when the first socket leaves S?
