# DK3 handoff

Stopped at the packet's context checkpoint after item 5. The first merge point is
3d5fc4782 in `$SWARM_SCRATCH/DK3/cables.txt`. No rails stage or picker entry yet.

## Done
- b57248c92 kept the division guard, applied linear travel directly and allowed reverse on pins.
  Real input checked one pixel, half, reverse, release, restore and completion against pixel
  budgets for pull, press, drive, slide, squeeze and across, including cage pins, rods and bosses.
- a02683a8c and df59b39ee cue Operate after inner magnets, finish each side before crossing.
  Drove the parked deck behind the heavy rig to both lifts, starting aboard with inners supplied.
- cd6fe82cd and 52ca71c5e expose 50 mm above the neck foot, keep grip and cue on the tip,
  feed from below and retract on the last turn. Checked pull and collar by input.
- 48d0da80b routes the cable drawer arrow through the aisle, uses “Screw the collar up”
  and fits stocked pocket trios together. Player findings and wording are in the checklist.
- 8328355bc, 8f658b579, a1bea6dbf and 3d5fc4782 split input and cue walks. Second halves
  supply prior objectives on cage 2, 4 and 8. Page 9 replays hanging to keep the crane attached.
- Targeted headless input passed across cable pages 1–7 and cage hang, draw, rods, bows and
  bosses. Both halves of cage cue 2, 4, 8, 9 and cable cue 5 passed with save loads.
  Rechecked all three changed second halves. Stage fixture generation passed 97 checks.

## Pictures
Compared offline mesh projections by eye with dock-together.jpg. Both are outside the repo.
- `$SWARM_SCRATCH/DK3/neck.jpg` shows initial, half, full and seated. The rigid tip stays
  continuous with the run. Terminal detail is dark and contact small. Neck hardware omitted.
- `$SWARM_SCRATCH/DK3/rails.jpg` previews 18, 21, 23 and 28 from existing meshes only.
  Channels, bronze strips and four holes read close up. Chairs blend in and bolt heads and
  strips are fainter than the reference. Surrounding chest, cables and moving gauge omitted.

## Unproven
- Partial stroke restore used serialized equipment state. Full saves were checked separately.
- No GPU view of feed clipping, player replay, drawer walk, eight-coil replay or GitHub budget result.
- No rail code or stock changes landed. All rail drafts are unrun and need review.

## Next in order
1. Read DK2-packet.md and dock.md. Review drafts in `$SWARM_SCRATCH/DK3` before using any.
   The planned back wall slots overlap Head. Audit places.py and stock.py against live stock,
   drawer cards, clearance and routes. Check splitting the shoulder bay for handed 1650 mm rails.
2. Start at 18. Review rails.py, gen and b19 through b28 for chairs, bench work, rail insertion
   and contacts. Commit and check each page under DK2 rules. Keep accepted assets unchanged.
3. Check shutter travel and contacts by input, then nose arms and socket. Draft shutter opens
   22.5 degrees in the first 36 mm of 65. Last 20 mm moves contacts. Check collisions and saves.
4. Review gauge, addgauge, gaugetest and tighttest for bind, reversal, 2 mm shift, free run,
   tightening and withdrawal. Finish strips at 28 before enabling picker. Recheck privacy and hand off.

## Questions
- Keep separate bench steps for each rail and its lip screws within each width?
- Should the gauge rest attach to the rear ring as drafted or stand on the floor?
