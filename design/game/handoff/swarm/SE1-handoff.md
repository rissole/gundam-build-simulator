# SE1 — Pilot's seat

Branch `swarm/SE1`, from packet `0dc6d720`. No push. Load **Pilot's seat** with `./play.command -- --stage=cockpit_seat`.

## Done

- `b3f47119` stocks 171 pieces, 66 numbers. The 53 seat numbers use aisle 4 west, hardware uses the bank and existing aisles. The two installation pages wait with their eight floor fasteners. The stage uses the existing Torso picker group and chest module.
- `6f646cc0` builds the back on Workbench 4 and reel on D. Turn the pan, stretch and hook eight straps, wind the spool, pull slowly and jerk, then carry the reel over.
- `bd4c9b64` builds both struts as a pair on E, the slide on Workbench 1. Circle with E held for threads. Lift the yellow bar and push through five detents in one stroke.
- `bbbf02e8` joins frame and slide, fits pads, headrest and harness, then sits, snaps four tongues in and presses the release. The seat stays on Workbench 1. Later stages supply the whole seat. No other chapter requires it.
- [Cue table](../../../../game/workshop/tests/seat-cues.md) records every objective. [Player text and questions](../../robot-workshop-playtest-checklist.md#pilots-seat-on-the-workbenches) follow the manual.

## Evidence

- All 12 named seat input cases passed across the slices, each under 60 s. Each uses the foot fixture with the seat chapter available, supplies earlier pages and places the player on the floor for real input. The reel rejects both wrong pulls. Z was unbound in this branch. It now reverses only the last seat hand movement before the next model change. Tested on pins, bar, headrest and tongue.
- On `bbbf02e8` all 15 split `cue_cockpit_seat_*` walks passed under 60 s each from the real stage. All 127 rows match the table, including controls and sampled green placements. Walks load saves at page and command changes. A save during a partial stroke returns to the last completed action.
- Both shelf aim cases, chest storage, parts hall, picker, core parts, chest data, review rules, manual objectives, manual walk and order, and core shell input passed. No limits raised. Single-job batches warned over 60 s. Both shared fixture jobs and manual order also exceeded that budget individually.
- No full regression, diagnostics or stage sequence here. No human play or rendered game verdict. I read the two approved references. The strap motion uses transforms, so bends and hook contact need a close look. The seated view moves the camera while retaining the standing collision body.

## Pictures for the coordinator

These are paths in the requested GitHub shots directory, pending capture. Each name is also a look place without the extension.
- `shots/seat-start.png` shows the back hoop shelf.
- `shots/seat-tap.png`, `shots/seat-web.png` show the lug and strap.
- `shots/seat-wind.png`, `shots/seat-spring.png`, `shots/seat-tug.png`, `shots/seat-lock.png` show reel controls.
- `shots/seat-piston.png`, `shots/seat-crush.png`, `shots/seat-pins.png` show threads.
- `shots/seat-lift.png`, `shots/seat-push.png`, `shots/seat-guides.png` show slide and guide work.
- `shots/seat-shoulder.png`, `shots/seat-headrest.png`, `shots/seat-front.png` show the rear locks, raised headrest and finished seat.
- `shots/seat-hall.png`, `shots/seat-buckle.png` show the pilot's outward and downward views.

## Next steps

1. Coordinator pushes, runs the full batch and captures the places above. Compare with `design/torso/chest/parts/seat-together.jpg` and `seat-apart.jpg`, especially straps, mallet contact, clearance and eye height.
2. Get an independent review and player feedback. Check the free pull versus lock on a trackpad. The threshold uses mouse event distance.
3. When merging chest work keep the chapter immediately after the last chest chapter and its own stand available. Regenerate with the chest tools.
4. When BPI5 lands, share the circle input in `nut_wind.gd` and the mallet swing in `chamber_build.gd` with `seat_work.gd`. The mallet asset came from that branch. No sound changes.

## Questions

The packet keeps the seat on the bench for the first sit. The design describes the floor. Is the bench view the one to keep once the cockpit is ready?
