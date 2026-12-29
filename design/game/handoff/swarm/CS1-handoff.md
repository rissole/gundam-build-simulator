# CS1 handoff: chest stands and test stud

Branch `swarm/CS1`. **Next:** turn the fixed stands into sinking ones (below) in `make_spec.py` ("parts", "poses"), `dry_run.py` and the brief's section 1; try `check.py` in Blender; one fresh reader; commit; send the launch arguments. Nothing has run in Blender yet, no GLB exists.

## Why sinking
The hall is over its island limit (coordinator). The stands may add none, and must look and work like part of the lift. So at rest both pads lie flush with the floor, and for beam, bands and rail they rise on rams, as the lift's own head does. Fixed stands with a strip to the lift are rejected. A fold-down stand would leave a hole to step into; standing beside the lift fails because the finished chest reaches 2.99 m to each side.

## Settled
- **Place:** model's origin, the middle between the stands on the floor, at (0.30, 0, 5.0) in the lift's frame, hall (−7.10, 0, 15.40). Stands at x ±.787, pads .20 × .70, tops at .85 when up. The 0.30 keeps the hoist 0.10 off the orientation wreck when it brings the left shoulder block. The floor is free on the layout's list (WS3); the coordinator says the place holds.
- **Why so far back:** the furthest hoist way in, for the backpack rails, puts the player at z 4.25 (step builder); the pads begin at 4.65.
- **Sinking stands and one foot pedal for both:** the step builder agrees and reads `place`, `rise`, `solids`, `stud` from `spec.json`; these four already hold the new design. Tell them if a key changes name. They want the pads plain to find when down (yellow edge) and the pedal clear of the hoist's way in and of the player at the beam's middle.
- **Stud and socket:** final. In its socket the stud stands as drawn, origin .004 up. The rubbed ring is a `graphite` ring let into the head's upper face.

## The new stands, metres, from the model's origin (x0 = ±.787), drawn up
My numbers; only the step builder has seen the idea.

| Node | Room | What |
| --- | --- | --- |
| `Ground`, fixed | x0 ±.16, y −.03….005, z ±.41 | `yellow` curb .04 wide round an opening .22 × .72, inside it a flat `deep_slate` shutter at .003 with flush wiper rings: the floor itself stays uncut |
| `Ground` | x ±.64, z ±.10; x ±.10, z −3.43…−.09; y −.03….005 | flush oil line cover, a T from the pit's curb to both stands, as the lift's own hose cover |
| `Stand_L`, `Stand_R` at (∓.787, 0, 0) | rams x0 ±.06, y −.14….74, z ±.17….31; saddle x0 ±.10, y .66….826, z ±.35 | two bright rams each, radius .05; `yellow` saddle, bent plate and ribs like the lift's head. Move −.844 in y: pad's top .006 above the floor |
| `Pad_L/R`, `Seat_L/R` | as in the spec now | children of the stands |
| `Pedal`, own mesh | x ±.12, y 0….05, z −.95…−.65 | `yellow` foot pedal on the cover, turns 12° about x |

- **Keep free:** x0 ±.10, y .03….66, |z| .18; |x−x0| .1005….18, y .04….90.
- **New checks, each with a planted fault:** pads and seats are children of their stand; nothing of `Ground` over .0055 in a stand's opening; everything of a stand fits x0 ±.101, |z| .351; down, nothing over .05 m (island count starts there).
- `check.py`: a "down" picture, moving the two stand nodes, not the whole file.
- `place`: replace the strip rules by "cover meets the curb's outer edge, lift z 1.57".
- Collision: one box a stand, both on one moving body; the rest none. Refusals: no rising under a player, hoist or trolley; no sinking under a load.
- Keep from the reader's list: bent plate shows its thickness, gussets reach what they hold, pad .001 into the plate, `loft`'s bevel, kit lines 86–326.

## State of the files, `models/rigs/chest-stands/`
- `make_spec.py` writes `spec.json`. `dry_run.py blocks | faults | place`: all pass, 13 planted faults and 5 planted places refused; `blocks` and `faults` **still for the fixed design.**
- `check.py` is adapted from `rig_check.py` (commit fe0c0582) and has never run.
- The first reader said "don't launch until" 6 points were in; its corrections are in the text, not reread.

## For the launch
- Arguments: `CS1 chest-stands models/rigs/chest-stands/brief.md 'models/rigs/chest-stands/(build\.py|output/|work/)'`
- `blender-slot` gives Astra's priority only to worktrees named AR-, RM1-, A27-bench or HR-. In `CS1` the run would queue like a lead's; my own trial never got a slot.
