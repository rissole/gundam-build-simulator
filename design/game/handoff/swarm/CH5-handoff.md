# CH5: chest data, and how A3's shoulder goes on top

Branches `swarm/CH5` (this one) and `swarm/A3` (paused at `d6675628`, clean). Delete this page once both are on main.

## What CH5 settles

- **Core frame** at the depth of "Booster frame B" (CH-323, 343, 327), and the fixes for run 11 (CH-906-B, CH-659).
- **Screw numbers:** M12 × 30, 40 and 50 with a socket head are C-12030, C-12040, C-12050, because H- is a hex bolt in the foot, legs, hip and core. `kit.screwno` picks the letter, `kit.check` refuses the wrong one. `sockets` alone is let off by `TO_RENAME` in `kit.py` until A3 is on top.
- **Weights:** `HEAVY` in `kit.py` says what comes by trolley, hoist or crane; `whole.py fit` weighs every part. Pads and foam panels no longer count as solid metal. The floor hoist is new: not modelled, no place in the hall.
- **Counts:** a cable shared by two screens counts once; whole.csv must add up to the sub-assemblies.

**Checks, on this commit's data:** `whole.py fit`: 21 sub-assemblies checked, 0 wrong; weights 0 wrong; supports, plugs, screw tips, clips and pins 0 wrong; 0 overlaps nobody planned; "All checks pass." `coreframe.py tests`, the leg engine and `model_runs.py` exit 0. The chest without A3: 4,058 pieces, 978 part numbers, 509 pages, 644 minutes.

**On GitHub:** run 51789256424 on `d17a0ea3` is green: review and all five routine parts; diagnostics skipped. The commit after it only adds this line and isn't pushed.

**After the review** ("merge after fixes"; the recheck is still to come):

- **Finished units over 60 kg.** `units` in `whole.py` weighs whatever is moved without the crane. Side cover, 106 kg: crane. Intake, 154 kg: the crane sets it on an empty rolling stand of the front (new chest step "Stand the intakes on the front's stands"), then it is pushed off the forks. `sling` in `whole.py` tries the cover's straps against the chest; with A3 on top it tries them past the new shoulder by itself.
- **Parts trolley:** README.md and the leg engine's README say loading without lifting and sliding across are still to be built, and that reach at the raised lift is unchecked.
- **base.csv:** the eight numbers name one way each; `kit.check` refuses a tool and a carry that disagree.
- **Weights:** 400,000 points between 50 and 70 kg; glass, plastic, nylon and copper no longer count as steel.

**Left open:**

- The hatch's opener is too weak: 368 kg, not 90 ([hatch.md](../../../torso/chest/parts/hatch.md), "Not proven"). Motor, pinion and clutch need a redesign; none here.
- A side screen panel and the seat weigh 59 kg each, right under the limit, and are carried by hand.
- **Workshop's `homes.csv` is still the old one.** `list-sizes.json` is measured again and agrees with the lists, but `plan.py` then stops: "('chest armour', 'r', 'no room')", one rack slot too few on that job's shelves (`FACES`). Until the Workshop lead makes room, C-12030, C-12040, C-12050 and CH-323 and CH-343, right and left, have no home, and CH-908 has an old one.
- The front's rolling stands, the floor hoist and the cover's sling hooks have no model and no place in the hall.
- `sockets.trial` says "lift the handle: the whole socket comes with it"; that is over 2 t. It is A3's page, so not changed here.
- The pictures still say "M12 × 40 screw" where the lists say "socket screw"; step 6 redraws them.

## A3's shoulder on top, in this order

In the A3 worktree. `hubmotor.py`, `turn.py` and `sockets.py` are A3's alone; CH5 doesn't touch them.

1. `git merge --no-commit --no-ff swarm/CH5`. Three files conflict:
   - `parts/whole.py`: one spot, in `main`. Keep both: CH5's `w = weigh(S)+units(S)...` line, then A3's `joints.holes` line that runs `more` for `("turn", "sockets")`.
   - `parts/whole.csv` and `direction.md`: take A3's. The hand-written text of `direction.md` merges without conflict once the parts between `<!-- ... written by -->` marks are left out; those get regenerated. Don't lose CH5's sentence on the 11 kg corner cover.
2. `CAP12 = "C"` in `turn.py` and `hubmotor.py`. `sockets.py` has none of its own: it takes `turn.cap`.
3. `kit.py`: delete `TO_RENAME` and its use in `check`.
4. `HEAVY`: add 816 (Drum, 84 kg) to the trolley, and to the same row in `parts/README.md`. With that nothing else in the shoulder weighs wrong, and no run of crane or hoist is too long (tried).
5. Tables: `kit.table` for every sub-assembly, `dock.tidy()`; then `whole.py fit`, `coreframe.py tests`, `model_runs.py`. About 20 minutes. New numbers in `turn` and `hubmotor` need a place in `model_runs.py`.
6. `python3 NAME.py draw` for turn, hubmotor, sockets, base, skeleton, neck, dock, front, belly, seat. Scan the pictures for home paths.
7. Commit, naming CH-805's way in (straight down in front of the motor) and that CH-802 changed; one fresh reviewer for CH5 and the shoulder together.

**Not proven:** steps 1 to 4 were done once and backed out; step 5 never finished. A3's last full check had 3 overlaps, ring half CH-841 against CH-803, CH-828 and OR-828. `80e668d5` hangs both halves 22 mm further out; they clear every other piece, but the full check hasn't been rerun.

## Astra's chest runs

| Run | State |
| --- | --- |
| 11, 18 | Free as soon as CH5's review passes: their data is final here, and A3 touches none of it |
| 6, 5b (823, 839, 849) | Shapes safe, release waits for step 5. On A3's branch CH-801, 805, 811..814, 821, 822, 823, 831, 833..835, 838, 839, 841, 842 and 849 are the same solids as on main (20,000 points each) |

Changed by A3, in no Astra run: CH-802, now with a round window, and CH-845, 22 mm longer.
