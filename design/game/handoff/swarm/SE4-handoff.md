# SE4 · Seat and pedals on swarm/SE1

## Done

- 248ed43fc merged fcebd7d2d. Resolved all 13 conflicts and regenerated 648 chest pieces. The design puts the skeleton before the seat. The picker, supplied starts and manual run Cockpit mounts → Ribs and spine → Pilot's seat → Pilot's pedals (22–25 of 44). Kept the established bench sequence. The ribs pass the base over.
- 1dfd72484 lets the manual take Escape before ordinary resume. A paused drive still resumes with Escape. Ring levelling checks whether the machine requested a ghost, independently of reach. Positioning cannot re-enter refresh.
- 0b146d50c keeps the full bake's final model for shared h-10035 in filtered runs too. The chest and chamber had overwritten one PNG with different fingerprints.
- 8027145ef gives the offered R turn priority over a step and lights its grip. Stops and stroke arrows wait for reach and sight. Either grip of one action can expose its stop.
- The band test checks darkness at distance, the stop before dragging, unchanged progress and the stop again on return from the other band. Stand E moved 91 cm. The strut test lines up with the grip again and checks both obstructed and clear views.
- ecfaf0e7e caps both insert checks at 68 islands and 10 gaps. Measured 65 and 9 at startup, 63 and 8 during clamp work.
- 14b31ca27 checks a hidden glow against the exact offered turn, verifies a feasible turn and dark stroke targets, then requires a real outline from reachable floor.

## Evidence and limits

- Reviewed the accepted pre-merge game sheet at `$SWARM_SCRATCH/SE3look/sheet.jpg`. The red harness and buckle stand out against the dark pan. The yellow locator dominates the much smaller air screw and can compete with the stroke arrows. No new render or post-merge player verdict.
- Imports, catalogue and lettering generation and checks completed. Final main...HEAD review passed data, text and 13 generator checks with regressions and geometry skipped there. No conflict markers found.
- Passed orientation_test (119), orientation_playthrough_test (20 beats), cue_booster_rings, band_guide_test (74) and leg_engine_chamber_test (73). The strut case passed 67 checks. work_turn_input_test timed out once and passed 193 checks on rerun.
- Serial runs used 180 s per case. The routine budget warned. The coordinator stopped group 6 and reserved the remainder for GitHub. No push or remote result.
- Of 198 selected cases, 154 distinct passes in group logs, plus rig_target_test earlier, test_chest_parts directly and the corrected cue_cockpit_seat_1 and cue_booster_bands in isolated scratch walks. The orientation diagnostic is additional. No complete final revision run.
- Logs and lists under `$SWARM_SCRATCH/SE4/` include results0–6, orient, finalreview, names and remaining. Removed fixture saves and local caches.

## Next steps

1. Check the integration run for the 40 outstanding names in `$SWARM_SCRATCH/SE4/remaining`, especially pedal inputs and reload, seat slide and web, work arrow and turned load.
2. Confirm the two corrected walks in the standard runner and review any timeouts at the unchanged limit.
3. Use the existing seat and pedal checklist for post-merge player feedback.

## Questions

- None blocking. Kept accepted models and wording. The real cockpit installation remains outside these bench chapters.
