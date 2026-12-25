extends "res://tests/kit/foot_rig_input_section.gd"
## The foot rig off the seated foot and home (foot T05), worked whole by the
## player's input (foot_rig_input_section.gd): back off, down, tip upright,
## drive home, down. Supplied: the foot's seat, the shin, the foot clamp in.

func run() -> void:
	if not await begin("left_leg_build"):finish("FOOT_RIG_HOME_INPUT");return
	var docked: String=stages.dock_foot(carrier)
	expect(docked.is_empty() and game.model.assemblies.foot.parent=="left_leg","supplied: the foot is seated: "+docked)
	if not await supply_member("left_leg","shin"):finish("FOOT_RIG_HOME_INPUT");return
	await supply(rail,{"tailstock":"engaged"})
	var times: Array=carrier.spec.durations
	if not await whole_drive(-1,"back off the pallet","withdrawal",.5,carrier.RUNS.back_off):finish("FOOT_RIG_HOME_INPUT");return
	if not await whole_lift(-1,"lower under the clamp","withdrawal",1.0,carrier.RUNS.lower):finish("FOOT_RIG_HOME_INPUT");return
	await refused(carrier,"kit:down","Tip the foot rig upright.","at the bottom: down")
	ring_clear("empty, low at the leg rig")
	if not await whole_tip(-1,"tip upright",2.0):finish("FOOT_RIG_HOME_INPUT");return
	if not await whole_drive(-1,"drive home","path",1.0,times[1]):finish("FOOT_RIG_HOME_INPUT");return
	if not await whole_lift(-1,"lower at home","path",0.0,carrier.RUNS.settle):finish("FOOT_RIG_HOME_INPUT");return
	expect(carrier.clear_of_leg() and rail.tail_latched and game.model.assemblies.foot.parent=="left_leg","home; the foot clamp keeps the pallet and the foot stays on the leg")
	finish("FOOT_RIG_HOME_INPUT")
