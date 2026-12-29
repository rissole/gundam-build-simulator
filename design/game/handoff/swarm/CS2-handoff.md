# CS2 handoff: chest stands and test stud

Branch `swarm/CS1`; the run's worktree is `AR-22`, branch `swarm/AR-22`. **Next:** the coordinator launches; then judge the run's commit (below) and give the step builder the files.

## Settled
- **Design, approved:** two stands that sink into the floor, .844 m on two rams each, a lined shaft closed .28 m down, a T-shaped oil line cover from the lift, one foot pedal for both.
- **Place:** origin at (0.30, 0, 5.0) in the lift's frame, hall (−7.10, 0, 15.40). The 0.30 keeps the hoist 0.10 off the orientation wreck.
- **For the step builder,** all in `spec.json`: `place`, `rise`, `solids`, `stud`, `holes` (the hall floor's picture is cut there, its collision stays whole), `pedal` (node at the hinge, drawn at rest, a press turns +4° about x) and `notes` (when the stands refuse to move).
- **Triangles:** 15,000 for the stands (the reader's literal copy came to 13,224), 3,200 for the stud. The fixed design had 8,000.

## Checks, `models/rigs/chest-stands/`
- `make_spec.py` writes `spec.json`. `dry_run.py blocks | faults | place` needs no Blender: blocks pass, 21 planted faults and 5 planted places are refused.
- `check.py` ran in Blender on the plain blocks: sound blocks pass, 20 faults refused by it and the unknown colour by the kit. It draws the sheet: up, at rest, with beam and hoist, the shaft, the pedal, a pad down.
- It can't judge: whether bolts sit where they hold, the look of the shaft in the hall's own light, the pedal's press.

## Judging the run
1. By eye first, beside `models/rigs/chest-lift/output/contact-sheet.jpg`: girder with pockets and stiffeners, not a box; rams round from a kneeling player's eye; shaft lined and light enough; at rest a yellow edge all round the rubber.
2. Then `check.py` again, `git diff --stat` for files outside `models/rigs/chest-stands/`, and no personal details in `build.py`.
3. Then tell the step builder the commit and the two GLBs.
