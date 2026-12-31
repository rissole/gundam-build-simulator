# Chest pages from data

## Stock at the start

Under `game/workshop/scripts`, `desktop_input.gd` owns capture and release.
Placement uses the assembly slots, hands and target selection. An ordinary
fit already needs no controller. A press can mean a button (`equipment_button`),
a straight stroke or a machine cycle. Keep those distinct.

* `seat_work` repeats signed pixel travel for lower, lift, push (the slide),
  stretch and tap. The reel's gentle pull and jerk discriminate by event size.
  Sit, snap and release click. The bar, webbing and seated view have their own poses.
* `pedal_bench` pushes the piston along its projected axis, turns the screw
  right and stomps down. Same bounded stroke, different rate and spring return.
  `head_drive` and `finger_drive` also project a stroke with different travel.
* `nut_wind` already measures circles for the seat, `thread_wind` and
  `line_couplings`. A neck thread saves fractional turns. A seat stroke saves
  the finished piece. `mallet` strikes, `pump_drive` cycles, `core_controls`
  squeezes or traces in stages and `rig_ring` pulls with play and end stops.
  `turn_rig`, `service_crane` and `floor_hoist` own turnover, suspended travel
  and chain state. These need their machine constraints and refusal paths.
* Authors write slot groups, goals, prerequisites, commands and proof in
  `tools/chest_seat.py`, `chest_pedals.py` and the neck authoring code.
  New mechanisms still need grip points, poses and persistence. Even repeated
  actions have hand-written setup, aiming, input and assertions in stage cases.
  `tests/kit/manual_walk.gd` follows cues but normally supplies the work.
