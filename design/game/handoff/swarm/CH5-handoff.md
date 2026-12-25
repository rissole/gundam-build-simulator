# CH5 and A3: the chest's data with the new shoulder

Everything is on `swarm/A3`, which holds all of `swarm/CH5` (`644ca17a`). Delete this page once it is on main. The arm's own handoff is `A3-handoff.md`.

## The shoulder on its stand, and who turns heavy work over

This section outranks what stands further down about the shoulder. The eight findings of the review of `f2dade84` are closed in data and pages; a fresh review is still to come.

**The support: the socket stand,** the "S" the Workshop has already planned (`workshop-upper-body/plan.md:81`, 1.6 x 2.8 x 2.4), a relative of the hip's two socket stands, with the same hand wheel (three turns for half a turn over). Not modelled. One pedestal stands behind the work and a yellow arm turns on it about a line from back to front, through X 1.85, Z 14.40, 1.10 m above the floor (`AXIS`, `STAND_UP` in `sockets.py`).

- **First hold:** a fork with four clamps on the web's tail, from page "Web on the stand" on. **From page "Tongue" on:** the stand's own four M24, from behind, into the tongue head's four threads, as on the chest; the fork folds down.
- **Poses** (`up` on each page): arm side up, chest side up, mouth down (cup goes on), mouth up (liners, ball, ring), as on the robot (peg, ring halves, bridge, lift-off). The joint's long plate and "Shut" now come before the motor, which saves two turns; the lock pin goes in on "The brake holds".
- **Room:** the finished cup and bridge reach 1.07 m to the side of the turning line, so the stand needs about 2.2 m of free width while it turns, not 1.6. Lowest point in any turn 0.65 m, ring halves hanging 0.17 m above the floor.
- **The cup** is built on the neck's two trestles, mouth down. Its eight rim screws go in there, from below (new page), or the rim would stay behind. The crane lifts it by the crown's M20 eye and pushes it into the saddle from outside; no turning in the air.
- **The finished socket** hangs on three M20 eyes: one in the crown, two in the top lid.
- **Trial:** the stand keeps the socket; the crane pulls the ball up to 500 kg. Nothing is lifted by the ball any more.

**One change to a shape, because the lift needs it:** the box lid CH-804 has two M20 holes at Y -0.22 and +0.22 instead of one in the middle. With one, the socket's centre lies 0.08 m beside the line between the eyes and it would tip by about 10 degrees.

CH-804 is made by script (`model-runs.md`, "Flat and straight"): no Astra brief names it, and the drawings show no holes.

**`turnovers` in `whole.py` is mended:** it follows separate things by what a page waits for and what its pieces touch ([README](../../../torso/chest/parts/README.md#how-the-heavy-parts-come)). **The eleven pages elsewhere:**

| Page | Verdict |
| --- | --- |
| hatch.armour-bolts | Real, 267 kg: two straps hold the loose plates, the crane turns it on to the neck's trestles; the recesses go in before |
| backs.b6, e3 | Real, 229 kg: the floor hoist lifts the frame off and lowers it on to its skins |
| neck.flange | Real, a page earlier: the cross webs, 70 kg each, came up from below and nothing held them. With the coordinator's yes the half laps are swapped: slots of CH-351 open upward, of CH-352 downward, CH-353 from above. The top plate shuts the slots; the crane pulls on the long webs through spoke, ring nut and carrier; about 60 MPa at the slot by hand, with a guessed 5 t of head counted twice. Brief 18 names none of the three |
| dock.lips, coreframe.p5, h1, belly.pan, cover | False: separate things on one bench were taken for one |
| front.l2, l3 | False: the front stands upright; its pages say so now (`up`), as do the top's and the neck's |

Over 25 kg a part takes both hands now (`ONE_HAND`), CH-821 and CH-842 among them.

**Sums** (computed: weights, centres, distances; the stresses are hand estimates):

- Finished with joint and motor 2.56 t, centre (2.022, 0.080, 14.306), 62 mm inside the triangle of the eyes: 1,296 kg in front, 363 behind, 901 at the crown. About 53 MPa in the front eye's thread; it needs a swivel eye rated 2.5 t.
- Turning: 949 kg and 0.8 kNm, 1,660 kg and 3.4, 1,811 kg and 4.3. By hand that takes a self-locking worm of about 100:1; three turns are the game's.
- The web alone in the fork with 595 kg: about 55 MPa, clamps 3 to 6 kN each. It can't hang on its three pins alone, hence the clamps.
- Peg, 40 mm: 233 MPa against about 750 yield; its two M12 about 250 MPa.
- Ball rod, 30 mm, at 500 kg: 7 MPa.
- A ring half hangs in an 8 mm rope sling through its bolt hole next to the peg's hole, turned by 21 degrees; the gap between the two halves is 10 mm. Lifted flat, on three eyes through its own holes.

**New equipment, no model:** the socket stand; one pair of timbers for the ring halves. The floor hoist now also lifts CH-802, 812, 813 and 816. **For the Workshop:** `where` has a new value, "socket stand", which `workshop-upper-body/plan.py:698` doesn't know and would take for the lift.

**For the Workshop:** [equipment without a model](../../../torso/chest/parts/README.md#equipment-without-a-model), with sizes. The socket stand needs 2.2 m of width while it turns; the plan has 1.6. `workshop-upper-body/plan.md` doesn't link to that list yet.

**Passed on this state:** `whole.py turns`; each own check of `turn`, `hubmotor`, `sockets`, `neck`, `hatch`, `backs`, `top`, `front`, `skeleton`, `dock`. The same check refuses the old pages of `f2dade84`: `turn` teeth, outer, carrier, tongue; `hubmotor.m11`; `sockets` crown and lid. `sockets.py more` ran before the last edits, which touch no shape of the socket. **Not run:** `whole.py fit` (so weights, holes, overlaps between sub-assemblies and the neck's trestles are unproven after the lap swap), `cage.py` by itself (one `up` added), `coreframe.py tests`, `model_runs.py`. Redrawn: `turn`, `sockets`, `hubmotor`, `neck`; only `neck-apart.jpg` came out different.

**Next:** `cd design/torso/chest/parts && python3 whole.py fit` (about 20 minutes; the coordinator runs it), then `python3 coreframe.py tests` and `python3 model_runs.py`; then a fresh review.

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
- The neck's trestles, foot straps and four eyes have no model; the Workshop plans the trestles at the booster stand, so their place for the neck is open.
- By hand estimate only: about 5 kg of push to lean a tie and press it home; the crane's reach over the neck's trestles.
- By hand estimate only, for the shoulder: the test ball, about 20 kg, and its rod under the socket's 2 to 2.5 t; the strap round a ring half isn't drawn. The arm's build has to take both halves off the peg by crane or hoist.

## The shoulder on top: done and left

Merged, renumbered, weighed, checked and redrawn. The one full `whole.py fit`, on `7f90f9cb`'s data: 23 sub-assemblies checked, 0 wrong; weights 0 wrong; 2,571 screw holes, 0 wrong; supports, plugs, screw tips, clips and pins 0 wrong; 0 overlaps nobody planned, so the parked ring half 22 mm further out is clear. It still ended in FAILED, for one rule: "Ring on trial" and "Ring on its peg" were both crane pages in a row. The second is now "hoist, then snap". Only its words changed, so after that `sockets.py` and `whole.py` without `fit` were run, both "All checks pass."; the full check wasn't repeated. `coreframe.py tests` and `model_runs.py` exit 0. The chest: 4,426 pieces, 1,022 part numbers, 537 pages, 703 minutes.

**Left, in this order:**

1. The tests on GitHub: the newest run on `swarm/A3`.
2. One fresh reviewer for CH5's last fix and the shoulder together. To name: CH-805 goes in straight down in front of the motor; CH-802 has a round window now.
3. New numbers in `turn` and `hubmotor` are in no Astra run, so `model_runs.py` counts them as made by script. Modelling may want CH-802, 803 and 816 in a run.

## Astra's chest runs

| Run | State |
| --- | --- |
| 11, 18 | Free as soon as CH5's review passes: their data is final here, and A3 touches none of it |
| 6, 5b (823, 839, 849) | Shapes safe; free once the review passes. On A3's branch CH-801, 805, 811..814, 821, 822, 823, 831, 833..835, 838, 839, 841, 842 and 849 are the same solids as on main (20,000 points each) |

Changed by A3, in no Astra run: CH-802, now with a round window, and CH-845, 22 mm longer.
