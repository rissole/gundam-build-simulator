# CH5 and A3: the chest's data with the new shoulder

Everything is on `swarm/A3`, which holds all of `swarm/CH5` (`644ca17a`). Delete this page once it is on main. The arm's own handoff is `A3-handoff.md`.

## What CH5 settles

- **Core frame** at the depth of "Booster frame B" (CH-323, 343, 327), and the fixes for run 11 (CH-906-B, CH-659).
- **Screw numbers:** M12 × 30, 40 and 50 with a socket head are C-12030, C-12040, C-12050, because H- is a hex bolt in the foot, legs, hip and core. `kit.screwno` picks the letter, `kit.check` refuses the wrong one.
- **Weights:** `HEAVY` in `kit.py` says what comes by trolley, hoist or crane; `whole.py fit` weighs every part. Pads and foam panels no longer count as solid metal. The floor hoist is new: not modelled, no place in the hall.
- **Counts:** a cable shared by two screens counts once; whole.csv must add up to the sub-assemblies.

**Checks of the chest without A3, on `460becfa`'s data:** `whole.py fit`: 21 sub-assemblies checked, 0 wrong; weights 0 wrong; supports, plugs, screw tips, clips and pins 0 wrong; 0 overlaps nobody planned; "All checks pass." `coreframe.py tests`, the leg engine and `model_runs.py` exit 0. The chest without A3: 4,058 pieces, 978 part numbers, 510 pages, 649 minutes.

**On GitHub:** run 51789256424 on `d17a0ea3`, before the recheck's fixes, is green. The run for the fixes is the newest one on `swarm/CH5`; its result isn't noted here.

**After the review and its recheck** (both "merge after fixes"; the recheck's fixes haven't been reviewed yet):

- **The check reads the pages itself.** `goes` in `whole.py` finds everything built in one place that goes on in another, or that joins something heavier at the same bench: 57 cases. `units` weighs each separate thing and refuses one over 60 kg unless that page's control names the crane or the hoist, or it rolls (`WHEELED`). The old pages put back are refused: ties 158 kg, neck foot 94, and five more tries.
- **What it found, settled:** each front tie, 158 kg, flies in on one strap round its turnbuckle (page "Ties on", then a new page "Wind the ties"); `sling` tries tie, strap and hook against the chest. The neck stands on the boosters' pair of trestles from page 1 to 15; the crane pulls the foot, 94 kg, up under it in two straps (`trestles` in `whole.py`). The top's nose, 91 kg, is no longer finished first: its back plate goes on (38 kg), then the rest. Top as a whole 2.0 t, back plates 393 kg each: crane already. Seat 59, side screen 59, main screen 44, pedals 13, stick 9: by hand. The neck's flange screws no longer ask to turn 850 kg over.
- **The shoulder.** The ring halves, 318 kg each, go on trial by crane and to their peg by the floor hoist, and the crane lifts the whole socket by the test ball's eye. The rim's cord goes in on the trial page, so "Dust lips" is hand work only. `TO_LIFT` and `TO_RENAME` are gone. The turning joint, 561 kg, stays where it was built (`LEAVES`: the crane sets the cup on it); the motor, 33 kg, goes in by hand.
- **Holes closed in `units`:** a unit put together beside the lift is weighed too, and one that no page fits is refused, also in the cockpit. Tried: ties built beside the lift and fitted by hand, or never; sticks never hung; seat never carried; the neck's foot by hand. All refused. Still let through: a unit built beside the lift on a page that itself waits for another sub-assembly.
- **Finished units over 60 kg, from the first review.** Side cover, 106 kg: crane. Intake, 154 kg: the crane sets it on an empty rolling stand of the front (new chest step "Stand the intakes on the front's stands"), then it is pushed off the forks. `sling` in `whole.py` tries the cover's straps against the chest; with A3 on top it tries them past the new shoulder by itself.
- **Parts trolley:** README.md and the leg engine's README say loading without lifting and sliding across are still to be built, and that reach at the raised lift is unchecked.
- **base.csv:** the eight numbers name one way each; `kit.check` refuses a tool and a carry that disagree.
- **Weights:** 400,000 points between 50 and 70 kg; glass, plastic, nylon and copper no longer count as steel.

**Left open:**

- The hatch's opener is too weak: 368 kg, not 90 ([hatch.md](../../../torso/chest/parts/hatch.md), "Not proven"). Motor, pinion and clutch need a redesign; none here.
- A side screen panel and the seat weigh 59 kg each, right under the limit, and are carried by hand.
- **Workshop's `homes.csv` is still the old one.** `list-sizes.json` is measured again and agrees with the lists, but `plan.py` then stops: "('chest armour', 'r', 'no room')", one rack slot too few on that job's shelves (`FACES`). Until the Workshop lead makes room, C-12030, C-12040, C-12050 and CH-323 and CH-343, right and left, have no home, and CH-908 has an old one.
- The front's rolling stands, the floor hoist and the cover's sling hooks have no model and no place in the hall.
- The neck's trestles, foot straps and four eyes have no model; the Workshop plans the trestles at the booster stand, so their place for the neck is open. Work turned over on a bench isn't checked anywhere.
- By hand estimate only: about 5 kg of push to lean a tie and press it home; the crane's reach over the neck's trestles.
- By hand estimate only, for the shoulder: the test ball, about 20 kg, and its rod under the socket's 2 to 2.5 t; the strap round a ring half isn't drawn. The arm's build has to take both halves off the peg by crane or hoist.
- The pictures still say "M12 × 40 screw" where the lists say "socket screw"; step 6 redraws them.

## The shoulder on top: done and left

Steps 1 to 5 are done. The one full `whole.py fit`, on `7f90f9cb`'s data: 23 sub-assemblies checked, 0 wrong; weights 0 wrong; 2,571 screw holes, 0 wrong; supports, plugs, screw tips, clips and pins 0 wrong; 0 overlaps nobody planned, so the parked ring half 22 mm further out is clear. It still ended in FAILED, for one rule: "Ring on trial" and "Ring on its peg" were both crane pages in a row. The second is now "hoist, then snap". Only its words changed, so after that `sockets.py` and `whole.py` without `fit` were run, both "All checks pass."; the full check wasn't repeated. `coreframe.py tests` and `model_runs.py` exit 0. The chest: 4,426 pieces, 1,022 part numbers, 537 pages, 703 minutes.

**Left, in this order:**

1. In `design/torso/chest/parts`: `python3 NAME.py draw` for turn, hubmotor, sockets, base, skeleton, neck, dock, front, belly, seat. Scan the pictures for home paths. The old ones still say "M12 × 40 screw" where the lists say "socket screw".
2. Push `swarm/A3` for the tests, note the run number here.
3. One fresh reviewer for CH5's last fix and the shoulder together. To name: CH-805 goes in straight down in front of the motor; CH-802 has a round window now.
4. New numbers in `turn` and `hubmotor` are in no Astra run, so `model_runs.py` counts them as made by script. Modelling may want CH-802, 803 and 816 in a run.

## Astra's chest runs

| Run | State |
| --- | --- |
| 11, 18 | Free as soon as CH5's review passes: their data is final here, and A3 touches none of it |
| 6, 5b (823, 839, 849) | Shapes safe; free once the review passes. On A3's branch CH-801, 805, 811..814, 821, 822, 823, 831, 833..835, 838, 839, 841, 842 and 849 are the same solids as on main (20,000 points each) |

Changed by A3, in no Astra run: CH-802, now with a round window, and CH-845, 22 mm longer.
