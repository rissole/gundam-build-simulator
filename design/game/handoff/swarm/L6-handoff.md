# L6a handoff: the service block, service loop and both manifolds are playable

Branch `swarm/L6`. **Plays:** Left-leg construction, now 63 pages (was 59): 19 "Service block", 20 "Service loop" (H04, H05), 22 "Cradle and knee manifold, inner side" (V01), 36 "Feed manifold" (C04), 37 "Inner lower knee bracket" (K02).

## What was found
- **Test sight with the part itself on.** A first version of the test passed only because the manifold was missing from its own sight check. With it there, the feed manifold's bolts
  show from nowhere at LOW, and at HIGH two show from each side; the knee manifold is the same, by symmetry for one pair. The model brief never checked this. So each side is bolted from its own walkway at HIGH.
- **The ride plan.** One hand part goes up in a ride, so two brackets and two manifolds need at least four rides: inner side with the knee manifold, outer with its bracket,
  then the outer knee cylinder, outer with the feed manifold, inner with its bracket, then the inner cylinder. Before, page 22 took the inner bracket. The step list and its generator say the same.
- **The service block** needs both walkways at LOW, for the same reason. The service loop and clips show from the inner one alone.
- `gen_leg_steps.py` had missed the hand-edited rows of the knee cylinder works (B01 to B07, LG-355 to 365): running it dropped them. They are in it now.

## How it works
- `author_leg_armour.py`: `ridden_up` writes every page worked from HIGH. Its "walkway down" row stays done once a later page has used that walkway (`done_with`), or the manual would step back.
  `by_hand(last=...)`: a part that covers its page's own bolts. `facing_up` names the walkways.
- `author_knee_cylinders.py` `AFTER`: one page for each cylinder.
- `author_visual_models.py` `LATER`: models whose other parts neither leg has yet (`thigh-channel`, `knee-crossover`). L6b and L6c take each out of it when its parts are built. The right leg shows the block,
  loop and manifolds with its other ready-made parts.
- The loop's way in (0.025 m out, 0.33 m along the leg, then up) is checked on the real triangles by `leg_armour_test`. The game itself leaves the receiving leg out of a carried part's path, so the player just puts it in.
- `build_stages.gd`: the stage runner now fits rear-up parts only while the leg is rear up. LG-500 needs only the beam, so it went on front up with the crane still attached.
- `geometry_snapshot.gd` (a review check, changed): its places are 0.25 m apart and it tries parts standing only, so it found nowhere to fit LG-500, 25 mm out of reach. On a raised walkway with no such place in reach it now steps
  from the nearest ones towards the seat. The game's click must still take the part. In play LG-500 goes on standing from the 0.2 m of walkway nearest the leg, or crouched from further back.
- Tests: `service_block_input_test`, `manifold_input_test` (the second pair of rides), `rear_up_ride_test` (the first pair).

## Proposal for Build Sequence: single pieces
All four arrive as one lump each. To meet [build detail](../../build-detail.md):

| Part | A real one is | New pieces (about) |
| --- | --- | --- |
| LG-250-L service block | Three modules (power and data, hydraulic, propellant) on a base plate; four round couplings with seals; five pipe stubs with unions; a port ring. The model already draws the three modules and their grooves | 25 to 30, 14 part numbers; built on the bench, then carried up as now |
| LG-255 service loop | Ribbed sleeve, plug, socket, dust cap, two clamp bands, and the hoses and cable inside | 10, 8 part numbers |
| LG-256 clip | Foot, hinged hook, latch pin | 3 each; the loop is then clipped shut, not laid in |
| LG-500, LG-505 manifolds | Block, port unions with seals, blank plugs, a relief valve (LG-500), a filter (LG-505) | 12 to 15 each |

It needs new models, with the outside shape, holes and ports unchanged, so nothing on the leg moves.

## Not proven
With the left leg docked and the hip at rest, the block and loop clear everything outside the leg by at least 10 mm each way (a one-off check on the real triangles). Not over the hip's travel.
Look and feel (nothing rendered or played); minutes; the whole trip from shelf to walkway as one unbroken walk; the loop coupled to the hip (HL-17); `stage_sequence_test`.
