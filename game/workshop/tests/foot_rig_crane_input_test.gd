extends "res://tests/kit/rig_input_section.gd"
## "Dock the prepared foot" on the right leg with the crane left over the foot rig: E on
## Raise, the rig stops under the crane, and the refusal the player is shown lights the crane
## console, whose E takes the crane away so the same press finishes. Supplied: the pages
## before it, and the walks between the two stands.
const Walk=preload("res://tests/kit/manual_walk.gd")
const Sweep=preload("res://scripts/motion_sweep.gd")
const Names=preload("res://scripts/player_names.gd")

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
	var swept: String=met(crane)
	expect(swept=="The crane blocks the guided core path. Move the crane clear." and game.equipment.refusal_controls(swept).any(func(entry):return entry.controller==crane),"so it does for the core's way: "+swept)
	# A crane load on its stand is the part it is, hanging it is the crane; a build is named too.
	var stood: Array=crane.stock_bodies.keys().filter(func(uid):return game.model.items.has(uid) and crane.stock_bodies[uid].visible)
	expect(not stood.is_empty(),"a crane load stands on its stand: "+str(stood))
	if not stood.is_empty():
		var name: String=Names.inline(Names.part(game.model,game.model.items[stood[0]].kind))
		swept=met(crane.stock_bodies[stood[0]])
		expect(swept=="The %s blocks the guided core path. Move the %s clear."%[name,name],"a load on its stand is named, not the crane: "+swept)
		var record: Dictionary=game.model.items[stood[0]];var location: String=record.location
		game.model.set_item_location(stood[0],"support:crane_rigging");swept=met(crane.stock_bodies[stood[0]]);game.model.set_item_location(stood[0],location)
		expect(swept=="The crane blocks the guided core path. Move the crane clear.","the same load on the hook is the crane: "+swept)
	var names: Dictionary={}
	for id in game.model.assemblies:
		var body: Node=game.runtime.node(id)
		if not body is CollisionObject3D:continue
		var root: String=game.model.top_level(id);var where: String=game.model.assemblies[root].location
		var kind: String="machine" if where.begins_with("support:") and where!="support:crane_rigging" else "crane" if where.begins_with("support:") else "free"
		if names.has(kind):continue
		names[kind]=Sweep._report("Clear the guided core path ({collider}).",body,0,"test").error
		var name: String=Names.inline(Names.assembly(game.model,root))
		expect(names[kind]==("The %s blocks the guided core path. Move the %s clear."%[name,name] if kind=="free" else "Clear the guided core path." if kind=="machine" else swept),"a build met, %s (%s): %s"%[id,where,names[kind]])
	expect(names.has("machine"),"a build held by a machine was met: "+str(names.keys()))
	var at: Vector3=crane.console_node.global_position
	driver.stage_aim("at the crane console",at,Vector3(at.x,.05,at.z+1.2))
	await frames(6)
	expect(game.target.get("action","")=="ride:teleport","the console is aimed at: "+str(game.target.get("action",game.hud.target_label.text)))
	driver.tap(KEY_E);await frames(6)
	if not await press(carrier,"kit:up","the crane gone","Raise"):return
	await travel(1600,func():return not carrier.moving)
	walk.sync()
	expect(carrier.blocked_reason.is_empty() and walk.current().index>0,"the rig rises to its stop and the page goes on: '%s', objective %d"%[carrier.blocked_reason,walk.current().index+1])

## What a rig's sweep of its load says when it meets `node`, tried at each of its solids: the crane's
## own ones, not a load of its on a stand, and past those another machine touches first.
func met(node: Node) -> String:
	var said: String=""
	for solid in node.find_children("*","CollisionShape3D",true,false):
		var body: Node=solid.get_parent()
		if solid.disabled or not solid.is_visible_in_tree() or body.collision_layer==0 or body!=node and body.has_meta("equipment_item_uid"):continue
		said=str(Sweep.sweep(game.get_world_3d().direct_space_state,[{"shapes":[{"shape":solid.shape,"transform":Transform3D.IDENTITY}],"margin":.001,"error":"Clear the guided core path ({collider})."}],1,func(_p):return solid.global_transform,0x7fffffff,[] as Array[RID]).get("error",""))
		if " blocks " in said:break
	return said
