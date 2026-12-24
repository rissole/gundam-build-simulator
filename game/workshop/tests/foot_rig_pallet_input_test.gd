extends "res://tests/kit/foot_rig_input_section.gd"
## Sole pallet #1 fetched back once the leg has left (foot T06), worked whole by
## the player's input (foot_rig_input_section.gd): raise, drive, tip, raise,
## drive onto the pallet; then, the foot clamp open, tip upright, drive home,
## lower. From the right leg's start, wound back to before the fetch (the foot
## clamp in on the pallet, the empty foot rig home low); the foot clamp's
## strokes are supplied.

func run() -> void:
	if not await begin("right_leg_build"):finish("FOOT_RIG_PALLET_INPUT");return
	await supply(rail,{"tailstock":"engaged"})
	await supply(carrier,{"withdrawal":1.0})
	var times: Array=carrier.spec.durations;var seat: float=float(carrier.last_phase)
	if not await whole_lift(1,"raise it empty","path",1.0,carrier.RUNS.settle):finish("FOOT_RIG_PALLET_INPUT");return
	if not await whole_drive(1,"drive to the leg rig","path",2.0,times[1]):finish("FOOT_RIG_PALLET_INPUT");return
	if not await whole_tip(1,"tip under the pallet",seat):finish("FOOT_RIG_PALLET_INPUT");return
	if not await whole_lift(1,"raise to the pallet","withdrawal",.5,carrier.RUNS.lower):finish("FOOT_RIG_PALLET_INPUT");return
	if not await whole_drive(1,"drive onto the pallet","withdrawal",0.0,carrier.RUNS.back_off):finish("FOOT_RIG_PALLET_INPUT");return
	expect(carrier.bolted_at_seat(),"the support bolts to the pallet")
	await refused(carrier,"kit:turn","Open the foot clamp first.","the foot clamp still holds it")
	await supply(rail,{"tailstock":"open"})
	ring_clear("with the pallet")
	if not await whole_tip(-1,"tip upright with the pallet",2.0):finish("FOOT_RIG_PALLET_INPUT");return
	if not await whole_drive(-1,"drive the pallet home","path",1.0,times[1]):finish("FOOT_RIG_PALLET_INPUT");return
	if not await whole_lift(-1,"lower to HANDOVER","path",0.0,times[0]):finish("FOOT_RIG_PALLET_INPUT");return
	expect(carrier.at_handover() and carrier.holds_pallet(),"the foot rig is home with sole pallet #1")
	finish("FOOT_RIG_PALLET_INPUT")
