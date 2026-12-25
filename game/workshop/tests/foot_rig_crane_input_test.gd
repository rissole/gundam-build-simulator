extends "res://tests/kit/rig_input_section.gd"
## "Dock the prepared foot" on the right leg with the crane left over the foot rig: E on
## Raise, the rig stops under the crane, and the refusal the player is shown lights the crane
## console, whose E takes the crane away so the same press finishes. Supplied: the pages
## before it, and the walks between the two stands.
const Walk=preload("res://tests/kit/manual_walk.gd")
const Sweep=preload("res://scripts/motion_sweep.gd")

func run() -> void:
	if await begin("right_leg_build"):await stopped()
	finish("FOOT_RIG_CRANE_INPUT")

func stopped() -> void:
	var walk:=Walk.new(game)
	await walk.walk("right_leg_build",999,2)
	var guide: Node=game.manual_control_guidance
	var crane: Node=game.equipment.get_equipment("service_crane")
	expect(str(game.manual_progress.tracked().get("title",""))=="Dock the prepared foot","supplied up to the page: "+str(game.manual_progress.tracked().get("title","")))
	if not await press(carrier,"kit:up","the crane over the rig","Raise"):return
	await travel(1200,func():return not carrier.moving)
	var said: String=game.hud.toast_label.text
	expect("Move the crane" in carrier.blocked_reason and said==carrier.blocked_reason,"the rig stops under the crane and says so: '%s', toast '%s'"%[carrier.blocked_reason,said])
	driver.look(crane.console_node.global_position);await frames(4)
	expect(crane.console_node in guide.visible_controls,"the crane console glows: "+str(guide.visible_controls.map(func(node):return str(node.name))))
	# The other machine that stops for the crane in its own words.
	var beams: String=game.equipment.get_equipment("foot_jig")._beams_obstacle({"kind":"structure","collider":crane})
	expect(game.equipment.refusal_controls(beams).any(func(entry):return entry.controller==crane),"so it does for the foot cradle's clamp beams: "+beams)
	# And for the rigs that sweep a load along its way (core, backpack, shoulders, arms): the hanging crane met.
	var hung: Array=crane.find_children("*","CollisionShape3D",true,false).filter(func(shape):return not shape.disabled and shape.is_visible_in_tree())
	var swept: String=""
	if not hung.is_empty():swept=str(Sweep.sweep(game.get_world_3d().direct_space_state,[{"shapes":[{"shape":hung[0].shape,"transform":Transform3D.IDENTITY}],"margin":.001,"error":"Clear the guided core path ({collider})."}],1,func(_p):return hung[0].global_transform,0x7fffffff,[] as Array[RID]).get("error",""))
	expect(swept=="The crane blocks the guided core path. Move the crane clear." and game.equipment.refusal_controls(swept).any(func(entry):return entry.controller==crane),"so it does for the core's way: "+swept)
	var at: Vector3=crane.console_node.global_position
	driver.stage_aim("at the crane console",at,Vector3(at.x,.05,at.z+1.2))
	await frames(6)
	expect(game.target.get("action","")=="ride:teleport","the console is aimed at: "+str(game.target.get("action",game.hud.target_label.text)))
	driver.tap(KEY_E);await frames(6)
	if not await press(carrier,"kit:up","the crane gone","Raise"):return
	await travel(1600,func():return not carrier.moving)
	walk.sync()
	expect(carrier.blocked_reason.is_empty() and walk.current().index>0,"the rig rises to its stop and the page goes on: '%s', objective %d"%[carrier.blocked_reason,walk.current().index+1])
