# RVK2 · Core dock cage · Merge after fixes

Reviewed 304abe3d4 (packet 4893784bf). Report only. No unfinished cage checkpoint.
After one scratch import I played Shoes through Hang the ring to Back hoop at 1280×720.
Keyboard and mouse drove walking, the trolley, teleporter, crane and hands. Nothing supplied within the cage.

## Blocks the merge

1. **9/9 Hang the ring — load loses the draw.** Wind the first rear nut halfway, walk away, save, quit and reload.
   The nut retains 50.8% but the ring moves back 1.02 mm. Repeat with all four tight before releasing.
   The short tube ends at 11.350 m and the ring starts at 11.358 m. Release succeeds with that 8 mm gap.
   Shoulder motor starts with the same mismatch and it persists through core delivery.
   Recompute the mounted ring from all four strokes after component sync and staged fills.
   In thread_wind._draw the missing mesh return precedes the ring update. Test actual poses alongside saved values.
2. **9/9 — the fork hides working targets.** Stand behind the ring at floor X −7.15, Z 12.75.
   Both upper nut sightlines hit the opaque crossbar. Hold E still tightens through it.
   Moving left to X −8.78, Z 12.45 clears both. Include the fork in visibility and guide to clear footing.

## Can follow

- **1 Shoes.** Raise is easy to find on the lit pendant. The reason becomes clear at the exposed flange.
  **2 Cradles.** Both flights cleared the parked hoist at 6 m. Low, “Move the floor hoist” also admits a climb.
  Prefer the existing over-obstacle cue when clear above. Midair reload kept both magnets and steering.
- **3–5 Bows through Short tubes.** One trolley load took both bows. The slide runs after a click.
  Upward pushes took 225 mouse pixels for both 1.5 m and 0.52 m. Shorten the sleeve stroke.
- **6 Rear ring.** Raise the stands. The bearer appears with the bottom quarter and vanishes at pickup.
  It bridges the pads convincingly once present. Show it rising with the stands for this job.
  Beam, bands and rail were gated out. No extra bearer overlap found. Eight lap screws took about
  211 px each around a 90 px radius versus 282 for shoes. Repeats within each set stayed constant.
- **7–8 Bosses through seal.** Pins and bosses take 85 px down. Pressing takes 100 px down for 15 mm
  (3–5 screen pixels). Distinguish a tap from sustained pressure. Keep the short named refusals.
- **9 Hang the ring.** Release C halfway, turn, steer, save and reload. The approach holds and resumes.
  The deck shows the ring moving but the fork masks individual rod entries. Each 2 mm draw projected
  under half a pixel near the nut. Guide to an oblique view of the closing gap.

## Evidence and next steps

Under `$SWARM_SCRATCH/RVK2/`, opening.jpg, cradle.jpg and bows.jpg cover access. stands.jpg shows the bearer.
comparison.jpg and hang.jpg show weaker rod separation than dock-together.jpg. sightlines.jpg and finish.jpg show the hidden nut and small strokes.
Headless mesh projections omit HUD, distant geometry and final lighting. Cues sampled at stops, with display updates skipped during some travel.
Earth strap stayed done on the mounted neck. Motor and six core chapter openers tracked and completed via staging.
No full neighbour playthrough, exhaustive clearance, player verdict or CI result.
Fix restore and staging first, then sightlines, then replay both saves and the last four nuts.
**Question** Should the bearer rise automatically for ring work? I assumed it belongs to the stands.
