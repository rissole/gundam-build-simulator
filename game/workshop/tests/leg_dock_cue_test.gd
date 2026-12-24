extends "res://tests/kit/rig_input_section.gd"
## The left leg's docking chapter cues the control that does each rig row
## (playtest 2026-12-23: "i couldnt dock the leg because there was no leg
## control box"). From the left_leg_dock boundary, row by row through "Seat the
## leg in the hip assembly", "Release the leg rig" and "Recover the sole
## pallet": the tracked row cues a visible control; with the player across the
## hangar and not aiming at it, the cone points at that control (not at the
## leg's ghost down the lane); and from where a person works it, aiming picks
## it with a prompt that offers E. Each row's motion and the hip work between
## the pages are then supplied by the stage runner. Cue and reach evidence
## only: the rig's motions are leg_rig_input_test's.
const AWAY = Vector3(8,.05,4)

func run() -> void:
	if not await begin("left_leg_dock"):finish("LEG_DOCK_CUE");return
	var side: String="left"
	var supply_row: Dictionary={
		"support:away":func():return stages.tail_stroke(rail,"away"),
		"table:hip":func():return stages.index_to(rail,float(rail.spec.lanes[side])),
		"gallery_l:stow":func():return stages.gallery_to(rail,"gallery_l",0),
		"travel:bay":func():return stages.jog(rail,"travel+"),
		"lower_open":func():return stages.gantry_front("lower",true),
		"rise":func():return stages.seat_leg(rail),
		"lower_close":func():return stages.gantry_front("lower",false),
		"clamps:release":func():return stages.command(rail,"clamps"),
		"lower":func():return stages.jog(rail,"rise-"),
		"travel:home":func():return stages.jog(rail,"travel-"),
		"table:build":func():return stages.index_to(rail,float(rail.spec.station_x)),
		"clamps:grab_right":func():return stages.grab_next_leg(rail),
		"support:under":func():return stages.tail_stroke(rail,"in"),
		"support:open":func():return stages.tail_stroke(rail,"open"),
		"carriage:raise":func():return stages.jog(rail,"carriage+"),
		"lift:travel":func():return stages.jog(carrier,"lift+"),
		"drive:rig":func():return stages.jog(carrier,"drive+"),
		"turn:under":func():return stages.jog(carrier,"turn+"),
		"lift:pallet":func():return stages.jog(carrier,"lift+"),
		"drive:in":func():return stages.jog(carrier,"drive+"),
		"turn:upright":func():return stages.jog(carrier,"turn-"),
		"drive:home":func():return stages.jog(carrier,"drive-"),
		"lift:handover":func():return stages.jog(carrier,"lift-"),
	}
	var pages_done: Array=[]
	var cued_commands: Array=[]
	var hip_work_done: bool=false
	for guard in 80:
		var row: Dictionary=await tracked_row()
		if row.is_empty():break
		if not pages_done.has(row.title):pages_done.append(row.title)
		var command: String=str(row.objective.get("command",""))
		if row.objective.get("op","")=="fit" or row.objective.get("machine","")=="captive_controls":
			# Hip retention and cylinders between the seat and the release.
			if hip_work_done:
				expect(false,"the hip work was supplied but the manual still tracks "+row.title)
				break
			hip_work_done=true
			await step_off()
			stages._fill("pelvis")
			expect(stages._mount_cylinders(side).is_empty(),"supplied: the left cylinders")
			stages._fill("pelvis")
			var locks=game.equipment.get_equipment("captive_controls")
			for id in locks.specs:
				if id.begins_with(side+"_"):locks.request(id)
			stages.settle(game.equipment.get_equipment("workshop_access"))
			continue
		if not supply_row.has(command):
			expect(false,row.title+": no supplied motion for the row "+command)
			break
		await check_cue(row,row.title+" · "+command)
		cued_commands.append(command)
		await step_off()
		var error: String=supply_row[command].call()
		expect(error.is_empty(),row.title+" · "+command+": supplied: "+error)
		if not error.is_empty():break
		# The braces carry the leg to the hip: no Pull once it is on its way.
		var braces=game.equipment.get_equipment("joint_restraints")
		var outer: Dictionary=braces._fixture(side+"_leg:ankle:outboard")
		if command=="support:away":
			expect(braces.kit_error(outer.kit_id,-1)=="Push the foot clamp in first.","foot clamp back for the dock: the outer ankle brace refuses Pull: "+braces.kit_error(outer.kit_id,-1))
		elif command=="rise":
			expect(braces.kit_error(outer.kit_id,-1)=="Return the "+side+" leg to the build station first.","seated in the hip: the outer ankle brace refuses Pull: "+braces.kit_error(outer.kit_id,-1))
	for title in ["Seat the leg in the hip assembly","Release the leg rig","Recover the sole pallet"]:
		expect(pages_done.has(title),"the chapter's rig page \""+title+"\" was cued row by row")
	# T06: the fork opens low, then the foot clamp lift's own row raises it.
	var open_at: int=cued_commands.find("support:open")
	expect(open_at>=0 and cued_commands.find("carriage:raise")==open_at+1,"the recovery cues the foot clamp lift up right after the fork opens: "+str(cued_commands))
	finish("LEG_DOCK_CUE")

## A control on a raised deck (the LOWER GANTRY station at 8.4 m): the shared
## stand, dropped onto the walkable surface under it rather than the floor.
func stand_for(machine: Node, action: String) -> Vector3:
	var feet: Vector3=super(machine,action)
	if machine==rail or machine==carrier:return feet
	var at: Vector3=control(machine,action).point
	var space=game.get_world_3d().direct_space_state
	var query=PhysicsRayQueryParameters3D.create(Vector3(feet.x,at.y,feet.z),Vector3(feet.x,at.y-2.5,feet.z),game.WORLD_MASK)
	query.exclude=[game.player.get_rid()]
	var hit: Dictionary=space.intersect_ray(query)
	return Vector3(feet.x,float(hit.position.y)+.05,feet.z) if not hit.is_empty() else feet

## The docking chapter's tracked page and row, or {} once it is done.
func tracked_row() -> Dictionary:
	await frames(1)
	game.manual_progress.refresh()
	var step: Dictionary=game.manual_progress.tracked()
	if step.is_empty() or str(game.manual_progress.status(str(step.owner),int(step.page)))=="locked":return {}
	var title: String=str(step.definition.get("title",""))
	# The plates on the hanging leg are cued as parts (leg_armour_gantry_test).
	if str(step.owner)=="left_leg" and title!="Recover the sole pallet" and stages.hang_armour("left").is_empty():return await tracked_row()
	if str(step.owner) not in ["pelvis","left_leg"] or (str(step.owner)=="left_leg" and title!="Recover the sole pallet"):return {}
	var index: int=int(game.manual_progress.evaluation(str(step.owner),int(step.page)).get("current",-1))
	var objectives: Array=step.definition.get("objectives",[])
	if index<0 or index>=objectives.size():return {}
	var objective: Dictionary=objectives[index]
	if objective.get("op","")=="seat" and objective.get("via") is Dictionary:objective=objective.via
	return {"title":title,"objective":objective}

## The row's control glows, the cone points at it from across the hangar, and
## it can be aimed from its stand with an E prompt.
func check_cue(row: Dictionary, label: String) -> void:
	var guide=game.manual_control_guidance
	guide.refresh()
	var machine=guide.machine
	expect(is_instance_valid(machine) and str(guide.objective.get("command",""))==str(row.objective.get("command","")),label+": the guidance follows the row, got "+str(guide.objective))
	if not is_instance_valid(machine):return
	var cued: Array=machine.manual_control_entries(guide.objective)
	cued.append_array(guide._performing_entries())
	cued=cued.filter(func(e):return is_instance_valid(e.get("node")) and e.node.is_visible_in_tree())
	expect(not cued.is_empty(),label+": a visible control glows for the row")
	if cued.is_empty():return
	# Across the hangar, looking at the floor: the cone marks a cued control.
	driver.stage_pose(label+": across the hangar",AWAY)
	driver.look(AWAY+Vector3(0,-1.5,1.5))
	await frames(1)
	guide.update()
	expect(guide.marked!=null and cued.any(func(e):return e.node==guide.marked),label+": the cone points at the cued control ("+str(cued[0].get("label",""))+"), got "+(str(guide.marked.get_path()) if guide.marked!=null else "the ghost or nothing"))
	var entry: Dictionary=cued[0]
	if await approach(machine,str(entry.action),label):
		var p: Dictionary=prompt()
		expect(p.key in ["E","Hold E"] and p.detail.is_empty(),label+": aimed from its stand, the prompt offers E, got "+str(p))
