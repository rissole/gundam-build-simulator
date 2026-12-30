# SE3 · Pilot's seat and Pilot's pedals

## Done on swarm/SE1

- d146c3571 uses the render mask helper and splits Cockpit mounts into pages 17–24 and 25–32 for the last two walks.
- f8a13e634 gives both pedals and both rod strokes Push, puts the slow instruction in First puff and prefers Wrong side for opposite handed parts.
- 2a75a5131 preserves hidden material on listed destinations. f4d58b3c4 tests the sensor screw from both sides of the obstruction.
- 9f0a8720a makes the parked seat solid, takes E from the front, restores the entry view through shared modal hooks and allows Esc to resume. ca613f383 clears collision exceptions when loose parts go away.
- The seat moved 4 cm towards Workbench 2's end. That keeps the hall view, leaves C and D accessible and reduces the gap to about 3 cm. With inserts the layout counted 68 islands and 9 narrow gaps.
- f75d62e8b moves the webbing grip onto the loose half. 04ca8e29b gates bench stroke outlines, stops and chevrons on reach and sight. A clear step takes priority over the turn arc.
- 633fb6f81 refreshes sightlines after a change of view and tests dark and lit views. 3cc3a6811 and f8a13e634 update the playtest checklist.

## Evidence

- All four reported failures passed. The knee case passed 292 checks. The core case timed out without a staged save, then passed 59 checks from its fixture under the original limit. The webbing walk passed twice after the sightline change.
- All 12 seat and 7 pedal tests, 18 cockpit cue walks and both split mount walks passed. Shared checks covered targeting, guidance, saves, refusals, bench turns, mounts, rig targets, stand clearance, masks, chest data and wording. Cases ran serially, with targeted reruns after fixes.
- Desktop input from the completed mounts on the lowered lift, without the picker cleanup. Only the predecessor was prepared. All 34 seat pages in one run, then all 15 pedal pages from its saved end. See `$SWARM_SCRATCH/SE3/chain.log` and `$SWARM_SCRATCH/SE3/pedals.log`.
- 766 seat checks and 367 pedal checks. Saved during 33 seat actions and 5 pedal actions and reloaded into a separate physics world while continuing the original run. Completed work survived, partial strokes reset. The jerk and sit are instantaneous, sampled before release or just after entry. Tongues and buckle were sampled during motion.
- Walked into the pan and stopped, entered, pressed Esc to pause and again to resume, buckled out and walked to C, D and back. Checked a blocked exit separately with a temporary obstacle. Both strut steps worked from the indicated floor spot.

## Pictures and limits

Reviewed the supplied running-game views under `$SWARM_SCRATCH/SE2look/` in `sheet.jpg`. They predate the fixes.
- `seat-front.png` and `seat-shoulder.png` show taut shoulder runs hanging forward of the back pad. They look suspended. `seat-buckle.png` shows the button clearly between the worn straps.
- `seat-hall.png` shows the aisle. `seat-web.png` shows horizontal stretch chevrons. In `seat-tug.png` the cyan up chevrons are partly covered by the much stronger downward yellow pointer. The pull direction is easy to misread.
- In `pedals-puff.png` the arrow locates the tiny yellow screw, but its head is hard to distinguish without the highlight. `pedals-stomp.png` clearly shows down.
- Feet were staged for pickups and fits, with carry settling. Continuous walking of every route, first-time comprehension and post-fix rendering remain unproven. The exit search samples clear floor every 5 cm out to 4 m. The full run stays with GitHub.

## Next steps

1. Run the normal GitHub batch on integration. Keep the existing case limits.
2. After both branches land, follow `9e76a687e` in `tools/author_eye.py`. Its tiny pin uses a one-time scroll hint in the goal. Wheel and trackpad zoom already exist. No eye code was merged.
3. Add the hint at the first tiny job of each independently loaded chapter in `tools/chest_seat.py` and `tools/chest_pedals.py`, regenerate the chest build and check the checklist and cue walks. Verify the pawl, rail screws, small seals, air screws and nuts at normal and narrow fields of view.

## Questions

Should the standing straps fall back onto the pad, and should the locator move aside during a pull? Kept the approved geometry and existing marker style pending a look decision.
