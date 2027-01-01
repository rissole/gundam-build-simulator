extends "res://tests/kit/rig_input_section.gd"
## With both legs on the robot and the chest next, the empty leg and foot rigs say nothing when looked at
## (user, 2027-01-01: "Why is it yelling at me"). Pressing one still gets a short answer, which no longer
## asks for the leg or the foot. A rig that the step uses speaks at a glance: leg_rig_dock_input_test.

func run() -> void:
	if not await begin("chest"):finish("QUIET_RIGS_INPUT");return
	for look in [["leg_rail","kit:clamps_right"],["leg_rail","kit:tower_right"],["foot_jig","kit:toe"],["foot_carrier","kit:turn"]]:
		await quiet(game.equipment.get_equipment(look[0]),look[1])
	finish("QUIET_RIGS_INPUT")

func quiet(machine: Node, action: String) -> void:
	var label: String=machine.equipment_id+" "+action
	driver.stage_pose(label,stand_for(machine,action));await frames(1)
	driver.look(control(machine,action).point);await frames(30)
	expect(game.target.get("controller")==machine and game.target.get("action","")==action,label+" is aimed at: "+str(game.target.get("action","")))
	expect(not game.targeting.hushed.is_empty() and not game.hud.target_panel.visible,label+" says nothing at a glance: "+game.hud.target_label.text.replace("\n"," | "))
	expect(game.manual_control_guidance.lit_left<=0.0 and not game.hud.refusal_tag.visible,label+" lights nothing and raises no tag")
	var before: Dictionary=machine.capture()
	for press in ["E","a click"]:
		if press=="E":driver.tap(KEY_E)
		else:driver.click()
		await frames(3)
		expect(game.hud.refusal_tag.visible and game.hud.toast_label.text=="Already fitted",label+": "+press+" is answered: "+game.hud.toast_label.text)
		for tick in 600:
			if not game.hud.refusal_tag.visible:break
			await frames(1)
	expect(not machine.moving and machine.capture()==before,label+": nothing moved")
