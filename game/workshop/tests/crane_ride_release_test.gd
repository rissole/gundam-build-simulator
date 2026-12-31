extends "res://tests/kit/crane_ride_section.gd"
## Riding the crane hook on the hip delivery, last part, from the hip released
## on the gantry (the pelvis_seated fixture, stage_recipes.gd): the empty hook
## lifts off over the hip and returns to the floor, the rider leaves the drive
## and steps off, the upper gantry closes and the jaws close, and the console
## moves on to the shin. Mechanical: held keys are scripted and the rider is
## placed on the deck. Walking, visibility and feel are the user's playtest.

func run() -> void:
	summary_label="CRANE_RIDE_RELEASE"
	evidence="res://verification/crane-ride-release.json"
	evidence_scope="mechanical crane hook ride on the hip delivery, released hip to the closed jaws; scripted keys, placed rider; centre aim checks, no walking or player review"
	if not await start("pelvis_seated"):finish();return
	bind()
	expect(crane._installed() and crane.attached_count()==0 and current_step()==JAWS_STEP,"the released hip sits on the gantry and the manual is on the jaws: step "+str(current_step()))
	game.player.global_position=ride._deck_world()+Vector3(0,.05,0);await frames(4)
	expect(ride.rider()!=null,"the rider stands on the platform")
	driver=PlayerDriver.new(game)
	var error: String=ride.request("operate")
	expect(error.is_empty() and ride.controls_ui.is_open,"Operate takes the hook controls over the seated hip: "+error)
	if not ride.controls_ui.is_open:finish();return
	await release_and_leave()
	finish()

## The seated hip holds itself: the magnets let go, the rider rides the empty
## hook down and gets out, then closes the jaws as the next step.
func release_and_leave() -> void:
	expect(not fixture.support_secured(),"jaws are still open after release")
	# The side deck must also pass over the top of the installed hip on retreat.
	game.scripted_controls[KEY_SPACE]=true;await frames(110);release_keys();await frames(2)
	expect(ride.phase=="fly" and ride._deck_world().y>13.1,"Space lifts the empty hook off the hip")
	expect(lamps_drawn().is_empty(),"with the hip down and the hook away, no landing lamp is drawn")
	# Every trip once left its housings where its load had landed (playtest 2026-12-29, PT14).
	for trip in 3:ride._configure_route()
	var kept: Array=ride.get_children().filter(func(node):return node is MeshInstance3D and node.mesh==ride.lamp_model.mesh and not node.is_queued_for_deletion())
	expect(kept.size()==2,"going from trip to trip leaves only the current one's two lamps: "+str(kept.size()))
	# Set down on the station lane, clear of both leg rig galleries' end rails.
	var off: Vector3=Vector3(14.6,0,22.25)-ride._deck_offset()
	var at: Vector3=crane._beam_pose().origin
	if not await fly_to(Vector3(off.x,at.y,off.z),false):return
	# The forward davits now sweep the old parking spot. Closing here
	# must refuse before the rider flies clear and sets down.
	var access=game.equipment.get_equipment("workshop_access")
	expect(access.request("upper_close")=="Move the crane" and current_step()==JAWS_STEP,"keep the upper leaves off the rider")
	off.z-=.30
	if not await fly_to(Vector3(off.x,at.y,off.z),false):return
	if not await fly_to(Vector3(off.x,off.y+ride.DECK_REST+.3,off.z),false):return
	game.scripted_controls[KEY_C]=true;await frames(60);release_keys();await frames(3)
	expect(absf(ride._deck_world().y-ride.DECK_REST)<.01,"empty hook sets the deck on the floor")
	expect(not ride.ghost.visible and not ride.load_ghost.visible,"no ghost once the load is delivered")
	# E at the Operate cap hands the controls back; E at nothing usable leaves too.
	driver.look(ride.operate_cap.global_position)
	expect(game.target.get("action")=="ride:operate" and game.target.get("label")=="Stop operating","driving, the Operate cap is still aimable and offers to stop")
	driver.tap(KEY_E);await frames(2)
	expect(not ride.controls_ui.is_open and not game.desktop_input.modal_active(),"E at Operate leaves the drive")
	game.automation.refresh_target()
	expect(game.target.get("label")=="Operate","off the drive, the cap offers Operate again")
	driver.tap(KEY_E);await frames(2)
	expect(ride.controls_ui.is_open,"E at Operate takes the controls again")
	driver.look_angles(game.player.rotation.y,1.3);game.automation.refresh_target()
	if game.targeting.offered_key.is_empty():
		driver.tap(KEY_E);await frames(2)
		expect(not ride.controls_ui.is_open,"E aimed at nothing usable leaves the drive")
	else:expect(false,"looking up from the deck aims at nothing usable: "+str(game.target.get("action")))
	ride.controls_ui.shut();game.player.global_position=ride._deck_world()+Vector3(0,.05,1.6);await frames(4)
	expect(ride.rider()==null,"player steps off the open side")
	var page: Dictionary=game.runtime.definition("pelvis").manual[0]
	var Objectives=preload("res://scripts/manual_objectives.gd")
	var before: Dictionary=Objectives.evaluate(game,"pelvis",page)
	expect(before.ticked==[true,true,true,true,true,true,true,false],"crane work stays ticked while the jaws are open: "+str(before.ticked))
	# Playtest 2026-12-19: closing the upper gantry once the hip is down sent
	# the manual back to "Upper gantry: Open".
	var shut: String=access.request("upper_close")
	await frames(2)
	expect(shut.is_empty() and current_step()==JAWS_STEP,"closing the upper gantry after the release keeps the manual on the jaws: "+shut+" step "+str(current_step()))
	for tick in 600:
		if access.front_closed("upper"):break
		await frames(1)
	expect(access.front_closed("upper") and current_step()==JAWS_STEP,"the closed upper gantry keeps the manual on the jaws: step "+str(current_step()))
	for index in range(3):command(fixture,"jaw:"+str(index))
	# The last jaw ticks as it starts to close, not when it is home.
	var last: String=fixture.request("jaw:3")
	await frames(2)
	expect(last.is_empty() and fixture.moving and not fixture.support_secured() and int(Objectives.evaluate(game,"pelvis",page).current)==-1,"the last jaw starting to close completes the hip delivery step: "+last)
	expect(settle(fixture) and fixture.support_secured(),"the jaws finish closing")
	# The left foot was built on the foot rig; driving it to the leg opens the shin trip.
	var carrier=game.equipment.get_equipment("foot_carrier")
	var docked: String=preload("res://scripts/build_stages.gd").new(game).dock_foot(carrier)
	var error: String=await teleport_to_crane()
	expect(docked.is_empty() and error.is_empty() and crane.task=="shin" and ride.rider()!=null,"the console brings the next load's rig, with the player aboard: "+docked+error)
	# Stage setup still drives the crane's movement commands from code.
	error=crane.request("pickup")
	expect(error.is_empty() and ride.phase=="" and crane.task=="shin","scripted travel takes the hook back for the shin: "+error)
	await frames(2)
	expect(ride.visible and ride.route()==ride.spec.routes.shin,"the platform stays on the hook, set for the shin's ridden route")
