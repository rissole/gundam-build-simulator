# Red cases of the joined chest (`swarm/chest-join`)

From full run 52883627278 on `ef65d0c75`: 15 jobs red, 22 cut off at 20 minutes, so this list isn't complete.
Run 52890054892 on `9a91152d6` follows, with the first cause fixed.

**Fixed, `9a91152d6`:** the proof ball back in its cradle counted as a waiting crane load. The crane never went on to
the booster, so every stage from Booster chamber rings to the head stopped or ran out of time. Taken from SK3 (`3eb2db9a7`),
whose version replaces it when that branch joins.

**Still open, not caused by it**
1. Hatch and intakes: `HATCH-reds.md` (packet HX1).
2. `chest_frame_side_1` to `_4_input_test`: skin, ribs, plate screws, hanger: "Wrong side" from every place in front of the
   bench. Same words as on the hatch: look for one cause first.
3. `chest_rails_wide_input_test`: `dock_wide` refused, "Clear stand G". Something of the joined builds stands on G.
4. `chest_rails_shutter_input_test`, `cue_chest_dock_rails_6`: script error, key 'press' on a Dictionary.
5. `chest_cage_rear_input_test`: `cradle_rear` can't be set down, "Move the chest base".
6. `crane_ride_clearance_test`: `socket_half_1`, `_2` blocked by the storage rack at the pickup and the knee fork at the seat
   (foot world); `hatch_over` as in HATCH-reds.
7. `pedal_save_test`, `pedal_stage_test`: supplied work doesn't load; "the shoulder motor follows the pedals".
8. `parts_hall_test`: ch-879-d drawer, ch-153 and ch-170 deeper than the shelf, C-12030 x44 too many for its drawer, lean rails
   (ch-551, ch-892-a, ch-895-a, -c, ch-337-b), tall bays.
9. `workshop_paint_test`: two paints share a face (1).
10. `core_recovery_test`: return with closing clamps doesn't validate. May be a follow-on: check in the new run.
11. `test_leg_engine_parts`, data rules: stale `author_booster_parts.py`, run it last.
12. `test_chest_parts`, geometry review: read in the new run.
