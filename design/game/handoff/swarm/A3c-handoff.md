# A3c lower arm design

Recover from [Current shift](board.md#current-shift) and [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) in the main checkout. Respect pauses and the 35% weekly reserve. R1, swarm/A3c from 399a1fed. Keep the [A3b handoff](A3b-handoff.md), [C+B, 1A and 2A](../../../arms/direction.md) and [arm interfaces](../../../arms/parts/README.md#forearm-connections).

## Checked in design/arms/parts

Use at most two kit processes. Run `python3 -B NAME.py draw` for each machine, plus `python3 -B ram.py more` and `python3 -B frame_fit.py`. Numbers include shared fasteners. Counts are per machine. Each arm takes two rams, for 372 pieces on 104 pages, 96 distinct numbers and roughly 3,943 kg here.

| Machine | Pieces / numbers / pages | Evidence |
| --- | --- | --- |
| [elbow](../../../arms/parts/elbow.md) | 100 / 21 / 17 | Ring seats, 32 gear screws, 101 phases per pitch, 0.113 mm minimum sampled tooth gap. 33 poses with the actual rams. A 158 mm waist behind each full drum rim clears the gland above 130°. |
| [ram](../../../arms/parts/ram.md) | 48 / 21 / 18 | Both sides at 29 bends and 30 entry stations. Eye spacing 1184.567–1903.895 mm. Use 1180–1904 mm mechanical limits. Pins, hoses and socket entry checked. |
| [frame](../../../arms/parts/frame.md) | 85 / 25 / 20 | Six oil paths. Shifted the bridge bolts clear of the cooler gallery and bent the wrist feed around the Ø160 cable bore. Checked tray and cooler gauges at 61 positions each. |
| [wrist](../../../arms/parts/wrist.md) | 91 / 30 / 31 | 121 wrist poses, 242 future ram spans 1.01257–1.51594 m. Minimum sample clearance to neck 21.7 mm. Actual palm screws and fixed cuff interference measured. |

[Combined check](../../../arms/parts/frame_fit.py) passes 121 approach stations at 90°, 48 elbow paths on the bent frame, all wrist entries, 63 wrist poses with ram envelopes and 29 elbow bends from 0 to 140° with actual wrist and palm. Only the cart pad, future docks, wrist ram envelopes and free routes for the flexible lines stand in for unbuilt parts. Use 100° on the mast and 125° when rolled out.

## Oil correction after review

AR-264 closes the two forearm branches at AR-252 before the first charge. Each M24 seat now faces the hose at f −0.476. Fit both frame lines and test both closed seats before the upper shells. The forward and reverse probes reach neither open dock on mast oil. The [handover](../../../arms/parts/frame.md#oil-changeover) requires mechanical support, venting with both mast lines still connected, remote breakaway withdrawal, confirmation that both dry breaks have shut, a complete sealed arm loop and both arm valves open before pump start. The design check rejects 105 missing confirmations and out-of-order actions. Workshop still needs the coupling head, rear opening, feedback wiring and pressure checks.

## Next work

- At ball height 4.50 m bring the geared frame in level. The last move is 42.43 mm up and back. Keep the cart and mandrels under load while joining the links and pressing the shafts. Hand turn to 70° and back, cap the drums and support the descent to straight. Sling both rams on page 17, secure the elbow pins and plug both sets of ram hoses on page 18. Complete the oil checks above before charging the mast.
- Build tray, cooler and wrist rams against the actual pilots, socket positions and pressure ports. Keep both tray grab bars, the flange relief and the cooler intake. Check driver access and timing with the upper shells installed. Test the cart under the frame and rolling gears, then verify press clearance, supports and withdrawal on actual rig geometry.
- The line gauges through the link leave at least 10 mm between lines and 11 mm to other solids outside the seats. The routes change length by up to 1.50 m. A fixed cut length still needs take-up, bend radii and guard checks. Keep these open for the full arm.
- The straight cuff hits AR-621 during bend. Test sliding it and the skirt back 580 mm before full flex. Keep the tie holes at t 5.40 when extended, remove the bar first and centre the wrist before extending the cuff. Check the folded boot, curled digits and the shell guides.
- **Shell appearance and boot.** Keep the fixed three-vane intake and ochre trim ending at t 4.70. Only 20 mm separates that edge from the retracted cuff. The six shallow folds on AR-480 span 270 mm. Retraction increases the straight span from 300 to 880 mm. Provide stored bellows length or a sliding inner sleeve. Test the bead carrier between the 430 mm boot radius and 580 mm cuff bore against both moving ram sockets.
- Keep each stock piece separate in modelling. Preserve recessed driver holes, drilled shoulders, ring grooves, cable bore, dark drum caps and the ochre tray pilots. Check both mirrored assemblies. In play verify support cues, alignment refusal, first motion and loads after save and restore. No models, rendered review or player acceptance in this packet.
