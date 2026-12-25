# TR1 build: handoff

Design: [parts-trolley.md](../../parts-trolley.md). The trolley works by real keys and mouse; the packet isn't finished. Branch `swarm/TR1`.

## Built

- `scripts/parts_trolley.gd` (cart, load, aim, push, save), `scripts/pick_lights.gd` (white lamps), and one or a few lines each in `equipment_factory.gd`,
  `workshop_save.gd` `_check`, `assembly_model.gd` (`load_trolley`, `unload_trolley`), `manual_placement_guidance.gd` (`_part_sources`, `_previewed`),
  `equipment_motion.gd`, `player_names.gd`, `tools/test_inventory.py`. `service_crane.gd`, `targeting.gd`, `component_interaction.gd` and `workshop.gd` are untouched.
- `tests/parts_trolley_test.gd` (30 checks) and `tests/parts_trolley_input_test.gd` (38 checks): about 25 and 30 s here.

Changed from the plan:

- The four fixed notches held only two of the thick frame rails. Each long part now lies on its own two arms at the lowest free height
  (1.06 m in all, four parts at most): both rails and a cross-member fit. The measurement counted any four, so the foot may need more than 10 tours.
- The manual cues nothing for a loaded kind only while the trolley **and the player** are in the hall. A player at the work is sent to the trolley wherever it stands.
- A bar is offered only from behind it. The pusher slides along what they brush, up to 0.40 m off their place; without that they wedged behind the bar.
- Its place is 3 cm from the shelving (centre z −0.58): at 8 cm it added a narrow gap and an island, over the layout limits. The limits file is unchanged.
- `equipment.gd`'s `moving` is not used: a save during a push would have kept an old load.

## Proven by the tests

Load by click on both decks and the rack, push, pull, steer, free look, roll-on, stop at a shelf without a tremble and come away, hall to the foot's
work (ends at x 12.85, z 1.09), take off by E, easing out when something closes in, pause lets go, save data round trip, older save, stage start
at home and empty, home clear, lamps out when a kind is covered. Costs here with another Godot running: aim 0.05 ms, push 0.14 ms (p95 0.24), lamps 0.5 to 1.8 ms a recompute (budget 2).

## Next, in order

1. **Machines at a parked trolley: not tested at all.** Park it (`trolley._stand`) in the way of the foot rig, leg rail, mobile platform, a work lift and a crane load, and run each by
   its own control. Expect a stop short of it and "Move the parts trolley clear." (`equipment_motion.gd`). The foot rig has its own wording: "The parts trolley blocks
   the foot rig. Move the parts trolley clear." If the crane needs `service_crane.gd`, stop and tell the coordinator.
2. **Fitting and undoing a part from the trolley is not proven.** `fitting()` in the input test skips it without failing, because fa-104-b has no open seat before the rails are on: supply the rails first and make a missing seat fail.
   Also not yet by real input: a whole save and load through the menu with a load on it; walking between shelf and trolley (placed in the test); pits, steps and ramps
   (only `_floored` rays guard them; the floor over the foot pit is unchecked); Shift; benches; the trolley pushed at the player's own loose parts.
3. The fit check runs every tick of a push with new query objects: reuse them if a slower machine shows it.
4. Astra look brief, by `design/game/astra-ways-of-working.md`. Sizes: constants at the top of `parts_trolley.gd`. Keep 0.52 m clear under the top deck: 20 drawers may come later.
   Reuse the rig kit's lamp, grab handles and casters (`models/rig-kit/NOTES.md`).
5. Run 51720700602 is green on `171bcbc7`; this file changed after it. A fresh `swarm-reviewer` (none yet), playtest checklist entries, then delete this file.

## New player text

"Parts trolley" (Click Place; Hold E Push; in hand W A S D Push). Refusals: "Aim at a free spot on the trolley.", "Take a part off the trolley first.", "Take a long part off the trolley's
rack first.", "Put the ‹part› on the top deck.", "Carry the ‹part› by hand.", "Step back from the parts trolley.", "Pull the parts trolley clear of the ‹thing› first.", "Move the parts trolley into the open
first.", "Move the parts trolley clear.", "Hold E on the parts trolley's bar to push."

## Playtest items

- **Load:** "Left-foot frame" (`./play.command -- --stage=foot`). **Go to:** as it loads; the trolley stands between the two foot aisles. **Judge:** does pushing it to the foot and steering feel like a cart
  with weight, or a chore?
- Same place. **Judge:** do the white lamps tell you what to fetch without reading the manual?
- Same place, trolley out of the hall. **Judge:** is it plain that the gold glow on the trolley means "take this one"?
