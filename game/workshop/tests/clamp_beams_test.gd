extends "res://tests/kit/clamp_beams_section.gd"
## The Foot cradle's clamp beams go up by themselves when the rear clamps let
## the foot go to the sole support, and stand up while a foot waits between
## them (rig redesign controls.md, round three), from the foot_sole boundary:
## 1. No control of their own, and the cradle saves what it always did.
## 2. The Rear clamps handle by the player's input, from its stand: it waits
##    for the stowed toe carriage; pulled open, the hand is let go, and after
##    a beat the beams rise by themselves, eased at both ends, past the
##    player at the handle. While they swing the armour and a loaded foot
##    rig wait, with one reason.
## 3. A player standing on a beam, a loose part lying on one, then the crane
##    left down over the cradle, when the beams are let go (supplied: the
##    beams latched down again): they hold with one reason that names the
##    obstacle, nobody is lifted, and they go on once it is clear.
## 4. The drawn pieces through the tip, every 5 degrees: what tips (beams,
##    cross member, lugs, shelves, jaws, toe carriage, handles, both spring
##    struts) against what stands (roll head, yoke, hinge tube, horns, pit,
##    kit table), the foot rig, sole pallet #1 and the bare foot on it; the
##    struts against the frame they ride; the armoured foot from HANDOVER to
##    TRAVEL past the raised beams; and the rolled cradle's added pieces
##    against the floor and the fixed frame. Nothing nearer than MIN_GAP but
##    the joints listed in JOINTS. The tightest gaps are printed.
## 5. Crane routes against the beams' solids: down, no load touches them; up,
##    only the right arm's trip does, and it will not start.
## 6. Saves written before the clamps open, with the beams held at the latch,
##    in mid swing and up all load with the beams at rest where they belong.
## The beams coming back down: clamp_beams_return_test.
## Mechanical evidence only.

func run() -> void:
	if not await begin("foot_sole"):finish("CLAMP_BEAMS");return
	jig=game.equipment.get_equipment("foot_jig")
	var t0:=Time.get_ticks_msec()
	var armour: String=stages._step_slots("foot",["A01"])[0]
	var stand: Vector3=jig.kit.stand("clamps")

	# 1. Down under the clamped foot, with nothing of their own to work or save.
	expect(jig.beams_stop()=="down" and jig.foot_on_jig() and not jig.moving and jig.controls().size()==5 and not jig.kit.parts.has("beams"),"foot_sole: the foot is in the clamps, the beams lie down, and they have no control of their own")
	expect(jig.capture().keys()==SAVED and jig.save_version()==1 and int(jig.capture().version)==1,"the cradle saves what it did before the beams tipped up: "+str(jig.capture().keys()))
	expect(not game.equipment.slot_state_error("foot",armour).is_empty() and game.equipment.placement_error("foot",armour).is_empty(),"with the foot in the clamps the armour waits for the rear clamps: "+game.equipment.slot_state_error("foot",armour))
	rolled()
	keep("the foot in the clamps",{"beams":"down","rear_clamps_closed":true})
	# The clamps open under a foot the sole support cannot take yet (as at the
	# start of the build): the beams stay latched.
	await supply(jig,{"rear_clamps_closed":false})
	await frames(50)
	expect(jig.beams_stop()=="down" and not jig.moving and jig.beams_goal()==0.0,"the rear clamps open round a foot still on the cradle: the beams stay down")
	await supply(jig,{"rear_clamps_closed":true})

	# The sole goes on and the sole support comes up under it (supplied).
	for step in [func():return stages.jog(jig,"roll+"),func():return stages._foot_fill("foot",["P"]),func():return stages.jog(jig,"roll-"),func():return stages.jog(carrier,"lift+")]:
		var error: String=step.call()
		expect(error.is_empty(),"supplied sole and sole support: "+error)
	await frames(2)

	# 2. The Rear clamps handle. Let go, the beams go at once: the toe carriage
	# rides them, so it is stowed first.
	var stow: float=float(jig.spec.carriage.offsets.stow)
	await supply(jig,{"carriage":float(jig.spec.carriage.offsets.build)})
	await refused(jig,"kit:clamps","Stow the toe carriage first.","rear clamps with the toe carriage out",true)
	await supply(jig,{"carriage":stow})
	var release: Dictionary={}
	if await take_from(stand,"clamps","R02 rear clamps","Open"):
		var frame: Transform3D=handle_frame(jig,"clamps")
		var to: Vector3=frame.origin+frame.basis.y*.35+frame.basis.x*.05
		var eye: Vector3=game.camera.global_position
		var from: Vector3=eye-game.camera.global_basis.z*eye.distance_to(to)
		for step in 60:
			if step<10:driver.look(from.lerp(to,float(step+1)/10))
			await frames(1)
			if not jig.rear_clamps_closed:break
		var stood: Vector3=game.player.global_position
		expect(not jig.rear_clamps_closed and game.model.assemblies.foot.location=="support:foot_carrier" and jig.kit.grab.get("spent",false) and jig.beams_deg==0.0 and jig.moving,
			"R02: pulled open, the rear clamps hand the foot to the sole support and let the hand go; the beams have not moved yet")
		# Half way: everything that needs them up waits, with one reason.
		var waited: Array=[]
		release=await watch("up",150)
		expect(release.held.is_empty() and jig.beams_deg>5.0 and jig.beams_deg<60.0,"R02: 2.5 s on the beams are on their way up (%.1f°), held by nothing"%jig.beams_deg)
		# (The foot rig names the unfinished foot first; its own rule for a loaded lift is read here.)
		waited=[game.equipment.placement_error("foot",armour),carrier._beams_error()]
		expect(waited.all(func(reason):return reason=="Wait for the clamp beams to stop."),"while they swing the armour and a loaded foot rig wait for them: "+str(waited))
		expect(lamp()==0 and toast().is_empty(),"nothing is said while they swing (lamp %d, toast '%s')"%[lamp(),toast()])
		keep("the beams in mid swing on their way up",{"beams":"up"})
		var rest: Dictionary=await watch("up")
		await let_go()
		var beat: float=release.beat;var swing: float=release.swing+rest.swing
		expect(jig.beams_stop()=="up" and not jig.moving and rest.held.is_empty() and absf(beat-float(jig.BEAMS.beat))<=.04 and absf(swing-float(jig.BEAMS.swing))<=.05,
			"R02: a beat (%.2f s), then the beams rise by themselves in %.2f s and stand up"%[beat,swing])
		expect(release.first<1.0 and rest.last<1.0 and maxf(release.peak,rest.peak)>30.0 and maxf(release.peak,rest.peak)<36.0,
			"they ease away from the latch and onto their stop: %.2f° in the first 0.2 s, %.2f° in the last, %.1f°/s at most"%[release.first,rest.last,maxf(release.peak,rest.peak)])
		expect(game.player.global_position.distance_to(stood)<.01 and stood.distance_to(stand)<.3,"the player at the handle's stand is not in their way, and is not moved")
	await step_off()
	expect(game.equipment.placement_error("foot",armour).is_empty() and carrier._beams_error().is_empty() and game.equipment.slot_state_error("foot",armour).is_empty(),
		"up, the armour and the foot rig are free: "+game.equipment.placement_error("foot",armour)+carrier._beams_error())
	var tracked: Dictionary=game.manual_progress.tracked()
	var page: Dictionary=game.runtime.definition("foot").manual[int(tracked.get("page",0))] if tracked.get("owner","")=="foot" else {}
	expect(page.get("step","")=="A01" and not game.runtime.definition("foot").manual.any(func(p):return p.get("objectives",[]).any(func(o):return str(o.get("command","")).begins_with("beams"))),
		"the manual goes from the rear clamps straight to the heel cover, with no row for the beams: "+str(page.get("title",tracked)))
	keep("the beams up over the waiting foot",{"beams":"up"})
	# Up, what rides the beams is out of reach and says where the work is.
	for action in ["roll+","toe","clamps"]:
		expect(said(jig,action)=="The foot is on the sole support. Use the foot rig.","up over the waiting foot, "+action+" points at the foot rig: "+said(jig,action))
	expect(said(jig,"carriage-")=="Take the foot to the leg rig first." and not said(jig,"prop+").begins_with("Take"),"up, the toe carriage wheel waits; the core prop stands on its own: "+said(jig,"carriage-"))

	# 3. Let go again (supplied: the beams latched down as the handle left them)
	# with the player standing on the west beam: held, named, nobody lifted.
	driver.stage_pose("standing on the west clamp beam",on_beam(-1.0,4.4))
	await frames(6)
	beams_at(0.0)
	var stood_on: Vector3=game.player.global_position
	var held: Dictionary=await watch("up",90)
	expect(held.held=="Step away from the clamp beams." and jig.beams_deg==0.0 and jig.moving and game.player.global_position.y<=stood_on.y+.002 and game.player.global_position.distance_to(stood_on)<.05,
		"a player on a beam when it is let go holds the beams at the latch with one reason, and is not lifted: '%s' at %.1f°, the player %.3f m from where they stood"%[held.held,jig.beams_deg,game.player.global_position.distance_to(stood_on)])
	await frames(2)
	expect(toast()=="Step away from the clamp beams." and lamp()==-1 and jig.blocked_reason==held.held,"the hold shows once as a toast, and the Rear clamps lamp is red (toast '%s', lamp %d)"%[toast(),lamp()])
	expect(game.equipment.placement_error("foot",armour)==held.held and carrier._beams_error()==held.held,"what waits for the beams gives the same reason: "+game.equipment.placement_error("foot",armour))
	# (On reload the beams stand up. The player was saved touching the foot, to within the hair's breadth
	# it settles by: they drop clear where they were, or start at the spawn.)
	keep("the beams held at the latch by the player on one",{"beams":"up","either":true})
	var asked: Array=await prompt_from(game.player.global_position,"clamps","the Rear clamps handle from the beam, while the beams are held")
	expect(asked[0]=="Step away from the clamp beams." and asked[1].is_empty() and jig.beams_deg==0.0,"held, the Rear clamps handle's prompt gives the reason and no key: "+str(asked))
	# Stepped off to the handle's stand: they go, after picking up speed.
	driver.stage_pose("the rear clamps' stand",stand)
	var freed: Dictionary=await watch("up")
	expect(jig.beams_stop()=="up" and freed.held.is_empty() and freed.swing>float(jig.BEAMS.swing) and freed.swing<float(jig.BEAMS.swing)+.5 and freed.first<1.0,
		"stepped off, the beams go on up by themselves (%.2f s, %.2f° in the first 0.2 s)"%[freed.swing,freed.first])
	expect(lamp()==0 and jig.blocked_reason.is_empty(),"the lamp and the hold clear")
	# A loose part lying across the east beam.
	await step_off()
	var kind: String="fa-402"
	var named: String=Names.inline(Names.part(game.model,kind))
	var part: WorkshopPart=loose_part(kind,on_beam(1.0,5.0)+Vector3(0,.08,0),Vector3(.4,.1,.3))
	await frames(2)
	beams_at(0.0)
	held=await watch("up",90)
	await frames(2)
	expect(held.held=="Move the %s away from the clamp beams."%named and jig.beams_deg==0.0 and toast()==held.held and game.equipment.obstruction_target()==part,
		"a loose part on a beam holds them, named and outlined: '%s' (toast '%s')"%[held.held,toast()])
	# Taken away (it stays in the workshop: the outline still knows it).
	part.global_position=Vector3(8,.3,4)
	await frames(2)
	expect(await goes_on("up") and game.equipment.obstruction_target()==null,"the part taken away, the beams go on up")

	# A player west of the roll head, where the toe clamp's handle swings past
	# on the west beam, clear of the beams themselves (supplied: the beams
	# part way up again).
	driver.stage_pose("west of the roll head, in the toe clamp handle's way",Vector3(13.0,.05,1.6))
	await frames(6)
	var beside: Vector3=game.player.global_position
	beams_at(55.0)
	expect(jig.motion_error("beams_deg",55.0,90.0).is_empty(),"the beams' own solids pass that player by")
	held=await watch("up",400)
	await frames(2)
	expect(held.held=="Step away from the clamp beams." and jig.beams_deg>=55.0 and jig.beams_deg<89.0 and game.player.global_position.distance_to(beside)<.01,
		"a player where the toe clamp's handle comes up holds the beams short of them (%.1f°), not pushed: '%s'"%[jig.beams_deg,held.held])
	await step_off()
	expect(await goes_on("up"),"stepped away, the beams go on up")

	# The crane left down over the cradle since it set the ankle cradle on the
	# foot (supplied): the beams wait for it to lift, and never hold it.
	var crane: Node=game.equipment.get_equipment("service_crane")
	var crane_rest: Dictionary=crane.capture()
	expect(crane.request("task:foot_cradle").is_empty(),"supplied: the crane's route is the ankle cradle's")
	var low: Dictionary=crane.capture();low.station="receiver";low.raised=false
	crane.apply(low)
	await frames(2)
	beams_at(0.0)
	held=await watch("up",90)
	await frames(2)
	expect(held.held=="Raise the crane first." and jig.beams_deg==0.0 and toast()==held.held and lamp()==-1 and crane.action_error("up").is_empty(),
		"the crane down over the cradle holds the beams at the latch, and may lift: '%s' (toast '%s', crane up: '%s')"%[held.held,toast(),crane.action_error("up")])
	var lifted: String=stages.command(crane,"up")
	# (Held before their beat, they take it now.)
	expect(lifted.is_empty() and crane.raised and await goes_on("up",90),"the crane raised, the beams go on up: "+lifted)
	crane.apply(crane_rest)

	# 4. The drawn pieces through the tip, the bare foot waiting.
	swept(true)
	expect(jig.beams_stop()=="up" and not jig.moving,"the measuring done, the beams stand up again")

	# Armour on, then the foot rises past the raised beams.
	var error: String=stages._foot_fill("foot",["A"])
	expect(error.is_empty() and game.model.milestone("foot","complete"),"supplied armour with the beams up: "+error)
	await frames(2)
	risen()
	error=stages.jog(carrier,"lift+")
	expect(error.is_empty() and carrier.axis_stop("lift")!="handover","the armoured foot lifts to TRAVEL past the beams: "+error)

	# 5. The crane's routes against the beams.
	routes()

	# The foot on its way: the beams stay up until both feet are on their legs.
	for at in [[1.0,"Take the foot to the leg rig first."],[1.5,"Take the foot to the leg rig first."],[2.0,"Fit both feet to their legs first."]]:
		await supply(carrier,{"path":at[0]})
		await frames(20)
		expect(jig.beams_stop()=="up" and not jig.moving and jig.crossing_error()==at[1],"the foot at path %.1f: the beams stand up, and a trip across the cradle hears \"%s\" (got \"%s\")"%[at[0],at[1],jig.crossing_error()])
	expect(game.equipment.placement_error("foot",armour).is_empty() and said(carrier,"drive-").is_empty(),"at the leg rig the armour no longer asks for the beams, and the foot may come back between them")
	print_gaps("CLAMP_BEAMS")
	await reload_kept()
	print("CLAMP_BEAMS %d ms"%(Time.get_ticks_msec()-t0))
	finish("CLAMP_BEAMS")

# Crane ------------------------------------------------------------------------
## Every crane route's load, as its own collision shapes placed along the
## route, against the clamp beams' solids.
func routes() -> void:
	var crane=game.equipment.get_equipment("service_crane")
	var space: PhysicsDirectSpaceState3D=game.get_world_3d().direct_space_state
	var beams: Array=jig.solids.filter(func(body):return _tips(body))
	var rids: Dictionary={}
	for body in beams:rids[body.get_rid()]=body
	var hits: Dictionary={"down":[],"up":[]}
	var struck: Node=null
	for state in ["up","down"]:
		jig.beams_deg=90.0 if state=="up" else 0.0;jig._pose()
		for task in crane.tasks.keys():
			var contract: Dictionary=game.leg_layout.crane_contract(task)
			var load_uid: String=str(contract.spec.get("load_uid",""))
			if not game.model.assemblies.has(load_uid) or load_uid in ["foot","sole_pallet"]:continue
			var node: Node3D=game.runtime.node(load_uid)
			var solids: Array[Dictionary]=[]
			preload("res://scripts/motion_sweep.gd").collect_shapes(node,node.global_transform.affine_inverse(),solids)
			var route: Array=contract.route
			var hit:=false
			for leg in range(route.size()-1):
				for t in [0.0,.25,.5,.75,1.0]:
					var pose: Transform3D=route[leg].interpolate_with(route[leg+1],t)
					for entry in solids:
						var q:=PhysicsShapeQueryParameters3D.new()
						q.shape=entry.shape;q.transform=pose*entry.transform;q.collision_mask=PhysicsLayers.ALL;q.margin=.001
						for found in space.intersect_shape(q,32):
							if rids.has(found.rid):hit=true;struck=rids[found.rid]
			if hit:hits[state].append(task)
	print("CLAMP_BEAMS_ROUTES up: ",hits.up," down: ",hits.down)
	# Down, only the right foot's landing between the beams meets them: they
	# stand up at rest from the first foot's hand-over until both feet are on
	# their legs, so that landing always finds them up. Up, only the right
	# arm's trip to the arm rig does: it names the cradle as a crossing and
	# will not start until the beams are down for good.
	expect(hits.down==["right_foot"],"beams down, only the right foot's landing between them meets them: "+str(hits.down))
	expect(hits.up==["right_arm_store"],"beams up, only the right arm's trip meets them: "+str(hits.up))
	var crossing: Array=crane.tasks.keys().filter(func(task):return str(crane.tasks[task].get("crossing_equipment",""))=="foot_jig")
	expect(crossing==hits.up,"the trips that name the cradle as a crossing are the ones that meet its raised beams: "+str(crossing))
	var crane_rest: Dictionary=crane.capture()
	expect(crane.request("task:right_arm_store").is_empty() and crane.task=="right_arm_store","supplied: the crane's route is the right arm's")
	for state in [[90.0,"Take the foot to the leg rig first."],[40.0,"Take the foot to the leg rig first."],[0.0,""]]:
		jig.beams_deg=state[0]
		var answers: Array=[crane._ready_error("right_arm_store"),crane.action_error("go:source"),crane.action_error("go:receiver")]
		if state[1].is_empty():expect(not answers.any(func(answer):return "clamp beams" in answer or answer.begins_with("Take the foot") or answer.begins_with("Fit both feet")),"beams down, the right arm's trip does not ask for them: "+str(answers))
		else:expect(answers.all(func(answer):return answer==state[1]),"beams at %d° over the waiting foot, the right arm's trip will not start: %s"%[state[0],str(answers)])
	crane.apply(crane_rest)
	jig.apply(jig.capture())
	if struck!=null:
		var hold: Dictionary=Motion.describe(crane,{"collider":struck})
		expect(hold.get("error","")=="The crane hits the clamp beam. Send it back.","the crane's hold names the clamp beam: "+str(hold.get("error","")))
		crane.motion_obstruction={}
