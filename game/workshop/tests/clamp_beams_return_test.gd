extends "res://tests/kit/clamp_beams_section.gd"
## The Foot cradle's clamp beams draw back down by themselves once both feet
## are on their legs, from the right_leg_build boundary (the left foot on its
## leg, the beams up, pallet #1 home on the foot rig):
## 1. The crane lifts pallet #1 off the foot rig between the raised beams:
##    they stand still, and never hold the crane.
## 2. The right foot, craned onto the foot rig (supplied), rises past the
##    raised beams: its drawn pieces, the pallet's and the foot rig's.
## 3. The foot rig seats the right foot on its leg (supplied): after a beat
##    the beams come down by themselves. A player who walks in where one
##    lands holds them above their head with one reason and is not pushed; a loose
##    part lying there holds them by name; each time they go on once it is
##    clear. Then the whole swing down, timed.
## 4. Down for good: the right arm's trip across the cradle is free, the bare
##    foot rig comes home under them, and no drawn piece meets another on the
##    way down.
## 5. Saves written with the beams up, held on their way down and down all
##    load with the beams at rest where they belong.
## Mechanical evidence only.

func run() -> void:
	if not await begin("right_leg_build"):finish("CLAMP_BEAMS_RETURN");return
	jig=game.equipment.get_equipment("foot_jig")
	var crane: Node=game.equipment.get_equipment("service_crane")
	var t0:=Time.get_ticks_msec()
	expect(jig.beams_stop()=="up" and not jig.moving and game.model.assemblies.foot.parent=="left_leg" and game.model.assemblies.right_foot.parent!="right_leg",
		"right_leg_build: the left foot is on its leg and the right foot is to come: the beams stand up")
	expect(jig.crossing_error()=="Fit both feet to their legs first." and crane._crossing_error(crane.tasks.right_arm_store)==jig.crossing_error(),"until then a trip across the cradle is refused: "+jig.crossing_error())
	expect(not game.runtime.definition("right_leg").manual.any(func(p):return p.get("objectives",[]).any(func(o):return str(o.get("command","")).begins_with("beams"))),"the right leg's pages have no row for the beams")
	keep("the beams up, the right foot to come",{"beams":"up"})

	# 1. The crane lifts pallet #1 off the foot rig between the raised beams.
	await crane_at_foot_rig(crane)

	# 2. Supplied: the right foot craned onto the foot rig; the crane parks.
	var error: String=str(stages._park())
	if error.is_empty():error=str(stages._transfer("right_foot"))
	if error.is_empty():error=str(stages._park())
	expect(error.is_empty() and carrier.carrying() and jig.beams_stop()=="up" and jig.crossing_error()=="Take the foot to the leg rig first.","supplied: the right foot stands on the foot rig between the raised beams: "+error+jig.crossing_error())
	risen("right_foot")

	# 3. The foot rig seats the right foot on its leg (supplied); the player
	# walks in where the west beam lands (the floor plate over the pit, free
	# now that the foot rig is away).
	error=stages.dock_foot(carrier)
	expect(error.is_empty() and game.model.assemblies.right_foot.parent=="right_leg" and jig.beams_goal()==0.0 and jig.beams_deg==90.0 and jig.moving,
		"supplied: the right foot is on its leg; the beams are due down and have not moved yet: "+error)
	driver.stage_pose("standing where the west beam comes down",under_beam(-1.0,4.4))
	await frames(6)
	var stood: Vector3=game.player.global_position
	var held: Dictionary=await watch("down",400)
	await frames(2)
	expect(held.held=="Step away from the clamp beams." and held.beat>.3 and jig.beams_deg>5.0 and jig.beams_deg<85.0 and stood.distance_to(under_beam(-1.0,4.4))<.1 and game.player.global_position.distance_to(stood)<.01,
		"after a beat the beams come down by themselves; a player where one lands holds them over their head (%.1f°) with one reason and is not pushed: '%s'"%[jig.beams_deg,held.held])
	expect(toast()==held.held and lamp()==-1 and jig.crossing_error()==held.held,"the hold shows once as a toast, the Rear clamps lamp is red, and the trip across hears the same (toast '%s', lamp %d)"%[toast(),lamp()])
	keep("the beams held over the player on their way down",{"beams":"down","moved":true})
	await step_off()
	var down: Dictionary=await watch("down")
	expect(jig.beams_stop()=="down" and not jig.moving and down.held.is_empty() and lamp()==0 and jig.blocked_reason.is_empty(),"stepped away, the beams go on down and lie latched (%.2f s more)"%down.swing)

	# The whole swing down (supplied: the beams up again as they stood).
	beams_at(90.0)
	down=await watch("down")
	expect(jig.beams_stop()=="down" and down.held.is_empty() and absf(down.beat-float(jig.BEAMS.beat))<=.04 and absf(down.swing-float(jig.BEAMS.swing))<=.05 and down.first<1.0 and down.last<1.0 and down.peak>30.0 and down.peak<36.0,
		"they draw down as they rose: a beat (%.2f s), %.2f s, eased at both ends (%.2f° and %.2f° in the first and last 0.2 s, %.1f°/s at most)"%[down.beat,down.swing,down.first,down.last,down.peak])
	# A loose part lying where the east beam lands (supplied: the beams most of the way down).
	var named: String=Names.inline(Names.part(game.model,"fa-402"))
	var part: WorkshopPart=loose_part("fa-402",on_beam(1.0,5.0)-Vector3(0,.2,0),Vector3(.4,.1,.3))
	await frames(2)
	beams_at(25.0)
	held=await watch("down",200)
	await frames(2)
	expect(held.held=="Move the %s away from the clamp beams."%named and jig.beams_deg>1.0 and jig.beams_deg<30.0 and toast()==held.held and game.equipment.obstruction_target()==part,
		"a loose part where a beam lands holds them short of it (%.1f°), named and outlined: '%s'"%[jig.beams_deg,held.held])
	# Taken away (it stays in the workshop: the outline still knows it).
	part.global_position=Vector3(8,.3,4)
	await frames(2)
	expect(await goes_on("down") and game.equipment.obstruction_target()==null,"the part taken away, the beams go on down")

	# 4. Down for good.
	expect(jig.crossing_error().is_empty() and crane._crossing_error(crane.tasks.right_arm_store).is_empty(),"both feet on their legs and the beams down, the trip across the cradle is free: "+jig.crossing_error())
	keep("both feet on their legs, the beams down",{"beams":"down"})
	# Supplied: the shin delivered and bolted, the foot clamp in, the foot rig home.
	error=str(stages._transfer("right_shin"))
	expect(error.is_empty(),"supplied right shin: "+error)
	stages._fill("right_leg",game.runtime.definition("right_leg").slots.keys().filter(func(sid):return sid not in ["shin","fork","spar"]))
	var braces=game.equipment.get_equipment("joint_restraints")
	for fixture in braces.fixtures:
		if fixture.owner=="right_leg" and fixture.spec.milestone=="shin_secured":expect(stages.command(braces,"engage:"+fixture.id).is_empty(),"supplied shin brace "+fixture.id)
	expect(str(stages._park()).is_empty(),"supplied: the crane parks")
	for step in [func():return stages.jog(rail,"carriage-"),func():return stages.tail_stroke(rail,"in"),func():return stages._carrier_jogs(carrier,["drive-","lift-","turn-","drive-","lift-"])]:
		error=str(step.call())
		expect(error.is_empty(),"supplied foot clamp and foot rig home: "+error)
	await frames(30)
	expect(carrier.path<=.0001 and not carrier.carrying() and jig.beams_stop()=="down" and not jig.moving and jig.blocked_reason.is_empty() and game.model.assemblies.right_foot.parent=="right_leg",
		"the bare foot rig is home under the lowered beams, and they stay down")
	swept(false)
	print_gaps("CLAMP_BEAMS_RETURN")
	await reload_kept()
	print("CLAMP_BEAMS_RETURN %d ms"%(Time.get_ticks_msec()-t0))
	finish("CLAMP_BEAMS_RETURN")

## The crane lifts pallet #1 off the foot rig between the raised beams
## (supplied trip): its spreader hangs where they tip, and they stand still.
func crane_at_foot_rig(crane: Node) -> void:
	expect(crane.next_route()=="empty_pallet" and jig._crane_error().is_empty(),"the crane parked, with pallet #1 next: nothing of it is in the beams' way")
	var error: String=stages.gantry_front("upper",true)
	if error.is_empty():error=stages._commands(crane,["pickup","down"])
	await frames(30)
	expect(error.is_empty() and not crane.raised and jig._crane_error()=="Raise the crane first." and jig.beams_stop()=="up" and not jig.moving and jig.blocked_reason.is_empty(),
		"the crane comes down over the foot rig between the raised beams; they stand still and hold nothing: "+error+jig.blocked_reason)
	stages.supply_rig(crane,true)
	error=stages._commands(crane,["up","go:receiver","down"])
	await frames(30)
	expect(error.is_empty() and jig.beams_stop()=="up" and not jig.moving and jig.blocked_reason.is_empty(),"it lifts pallet #1 out between them and sets it on its rest: "+error+jig.blocked_reason)
