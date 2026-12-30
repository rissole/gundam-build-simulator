# RVK1 · Core dock cables · Merge after fixes

Reviewed 33e1b15d1 on 69420f390. Report only. Imported once in scratch.
Walked from spawn and drove the platform with desktop input events at 1280×720
headless. Fitted all 88 parts without staging inside the dock. Reached `cabled`
and Back hoop. Read DK1 and dock.md afterwards.

## Blocks the merge · fix in order

1. **2 The first plug, 7 Branches, 3 and 6 slides.** Holding E alone does nothing.
   One pixel down completes the 26 mm contact press. A short right drag shut the
   jaws. An isolated check confirmed one pixel shuts both clamps and seats both
   sleeves and both front plugs. `thread_wind.gd:181` divides by zero turns.
   Apply linear travel directly. Test partial strokes, reversal, release and reload.
2. **5 Front sockets.** Fit the inner magnets from the floor. At the third magnet,
   “Can't see from here” leaves the arrow on the hidden seat. Nothing names the deck.
   Teach the mobile platform here and cue Operate. After magnet three the arrow
   sends you across the pit though the near socket can be finished. Guide one side
   through tightening first. Both sides worked at 1.78 m. Retest from parking via
   the back of the heavy module rig. Reverse clear of the pit before crossing
   and turn short of the stairs.
3. **1 Neck cable.** Fit CH-194 from behind. Pull halfway. The grip stays at the
   outlet while the exposed cable ends 2.08 m below it initially and 1.44 m below
   halfway. The slack shader stretches a 147 mm mesh edge to 325 mm.
   Start with a visible tip, feed length from below and keep the cue on the tip.
   Recheck the final collar turn as slack retracts.

## Can follow

- **1–2.** The drawer arrow led diagonally into a dead aisle. Point through the
  cross-aisle first. Replace “Screw it in” with “Screw the collar up” and trim
  the repeated goal. The contact spans about six pixels from the rear.
- **3–8.** Later plugs skip the press and tightening but need three pocket selections.
  Group the trio as designed. Rings and magnets use clicks. Pull, sideways draw,
  turns and winding respond progressively. The sight refusal matches the shared
  wording. Crouching helped on the last plugs.

## Evidence and limits

Released the neck pull, walked away, saved, quit and reloaded at 41%. Dropped
and recovered a backpack coil. Drawers cleared the walked routes. Separate staged
input checks passed for the neck flight, turning brake and one page per core stage.

Under `$SWARM_SCRATCH/RVK1/dock/`, `hands.jpg` shows the tiny plug and jaw change.
`route.jpg` shows floor and deck views and crowded lower runs beside the reference.
Both are false-colour camera projections. `feed.png` reconstructs the shader cutoff.
Nine seated centrelines cleared 812 nearby meshes. Final HUD, glow, tooth contact
and continuous moving clearance remain unproven.

**Questions** · None outstanding. Retest the three blockers before merging.
