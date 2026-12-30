extends "res://tests/kit/crane_ride_section.gd"
## Riding the crane hook on the hip delivery, first half: teleport aboard,
## camera-relative driving, pickup snap, the magnet switch's engage and the
## held lift into free flight.
## crane_ride_landing_test continues from free flight. Mechanical: held keys
## are scripted and the rider is placed on the deck. The platform switches are
## aimed with mouse look and pressed with E through the desktop adapter while
## the drive stays open. Walking, visibility and feel are the user's playtest.

func run() -> void:
	evidence_scope="mechanical crane hook ride on the hip delivery, teleport to free flight; scripted keys, placed rider; centre aim checks, no walking or player review"
	if not await start("pelvis"):finish();return
	bind()
	# The waist locks went in on the rig with the yoke and cradle (frame-up hip).
	expect(fixture.locks.yaw and fixture.locks.lean,"the built hip arrives with both waist locks in")
	# Pins out, the foot was the first load that could go; the next tick swaps the
	# parked rig to the now-ready hip's.
	await frames(2)
	expect(ride.visible and crane.next_route()=="pelvis","platform hangs on the hook while the hip waits")
	if not await teleport_and_board():finish();return
	await camera_relative()
	await pick_up()
	finish()

func teleport_and_board() -> bool:
	rig_clear("while parked")
	expect(crane.task=="pelvis","parked crane carries the hip's rig while the hip waits")
	var console: Vector3=crane.teleporter.global_position
	driver=PlayerDriver.new(game)
	await driver.aim_at_teleporter()
	expect(current_step()==0 and cued(crane.console_node),"the first step cues the crane teleporter: step "+str(current_step()))
	expect(not ride.ghost.visible,"no pickup ghost before the player goes to the crane")
	driver.look(crane.console_hand.global_position)
	expect(game.target.get("action")=="ride:teleport" and game.target.get("label")=="Crane teleporter" and game.target.get("verb")=="Teleport to crane" and game.targeting.offered_key=="E","the console's one prompt teleports to the crane: "+str(game.target.get("action"))+" "+str(game.target.get("verb")))
	await driver.press_teleporter()
	expect(not game.desktop_input.modal_active(),"the console opens no menu")
	var deck: Vector3=ride._deck_world()
	expect(ride.rider()!=null and game.player.global_position.distance_to(deck)<.35,"E stands the player on the crane platform: "+str(game.player.global_position))
	expect(Vector2(deck.x-console.x,deck.z-console.z).length()<3.7,"the platform waits beside the teleporter: "+str(deck))
	rig_clear("at boarding")
	expect(ride.phase=="fly" and deck.distance_to(AssemblyRuntime.vec(ride.route().boarding))<.02,"the deck rests on its boarding spot: "+str(deck))
	expect(crane.task=="pelvis" and crane.station=="park","the crane serves the hip route")
	expect(not ride.platform.has_node("Gate") and not ride.body.has_node("Collision_Gate"),"the platform has no gate: its outboard side is open")
	expect(ride.ghost.visible and ride.ghost.global_transform.origin.distance_to(ride._deck_transform(ride._pickup_beam()).origin)<.01,"a ghost platform shows where the hook seats on the hip")
	game.automation.refresh_target()
	expect(game.target.get("action")=="ride:operate","the player arrives facing the Operate cap: "+str(game.target.get("action")))
	driver.stage_pose("on the floor beside the platform",deck+Vector3(0,.02,1.6));await frames(4)
	expect(not ride.request("operate").is_empty(),"Operate refuses a rider who is not aboard")
	expect(current_step()==1 and cued(ride.operate_cap) and not cued(crane.console_node),"the ride step cues the Operate cap from the floor beside it: step "+str(current_step()))
	expect(ride.ghost.visible,"the pickup ghost shows while the platform waits to be boarded")
	game.player.global_position=deck+Vector3(0,.05,0);await frames(4)
	expect(ride.rider()!=null,"player standing on the grating rides the platform")
	expect(ride.operate_cap.global_position.distance_to(ride.upper_cap.global_position)>=.3,"ride caps have distinct aim points")
	driver.look(ride.upper_cap.global_position)
	expect(game.target.get("action")=="ride:upper","aiming at the gantry switch selects it from deck centre")
	driver.look(ride.operate_cap.global_position)
	expect(game.target.get("action")=="ride:operate","aiming at Operate selects it from deck centre")
	var error: String=ride.request("operate")
	if not error.is_empty():
		expect(false,"Operate cap within reach of the rider: "+error)
		error=ride.controls_ui.open()
	expect(ride.controls_ui.is_open and game.desktop_input.modal_active(),"Operate takes the hook controls")
	return ride.controls_ui.is_open

## W moves where the rider looks, whatever the hangar axes.
func camera_relative() -> void:
	await hold([KEY_SPACE],70)
	var lifted: Vector3=crane._beam_pose().origin
	expect(lifted.y>1.6,"Space raises the hook: "+str(lifted.y))
	game.player.rotation.y=PI/2
	await hold([KEY_W],40)
	await frames(30)
	var moved: Vector3=crane._beam_pose().origin-lifted
	expect(moved.x<-.5 and absf(moved.z)<.05,"W drives toward the view (west): "+str(moved))
	expect(ride.rider()!=null and game.player.global_position.distance_to(ride._deck_world())<1.0,"rider travels with the deck")

func pick_up() -> bool:
	var target: Transform3D=ride._pickup_beam()
	var at: Vector3=crane._beam_pose().origin
	if not await fly_to(Vector3(at.x,target.origin.y+.7,at.z),false):return false
	if not await fly_to(target.origin+Vector3(0,.7,0),false):return false
	expect(ride.ghost_material.get_shader_parameter("glow_color")==ride.GHOST_READY,"the ghost turns green inside the pickup zone")
	expect(ride.in_pickup_zone() and crane.markers.values().any(func(marker):return marker.visible and marker.material_override==ride.glow),"lifting points glow inside the pickup zone")
	expect(current_step()==PICKUP_STEP and ride.action_error("magnets")=="Lower the crane","above the hip, the manual is on the pickup and the magnet switch refuses to engage: "+ride.action_error("magnets"))
	game.scripted_controls[KEY_C]=true
	for tick in 300:
		if ride.phase=="":break
		await frames(1)
	release_keys();await frames(2)
	# Playtest 2026-12-22 (user): engaging the magnets is its own switch and step.
	expect(crane.station=="source" and not crane.raised and crane.attached_count()==0 and ride.docked(),"lowering in the zone seats the spreader with the magnets off: "+str(crane.attached_count()))
	expect(crane._beam_pose().origin.distance_to(target.origin)<.01,"spreader seats on the lifting points")
	expect(current_step()==ENGAGE_STEP and cued(ride.magnets_cap),"the manual moves on to engaging the magnets and cues the magnet switch: step "+str(current_step()))
	expect(crane.validate(crane.capture()).is_empty(),"a save with the spreader seated, magnets off, validates: "+str(crane.validate(crane.capture())))
	game.scripted_controls[KEY_SPACE]=true;await frames(20)
	expect(crane.attached_count()==0 and crane.station=="source" and not crane.raised and crane.motion.is_empty() and ride.blocked_reason=="Engage the magnets","Space before the magnets engage lifts nothing and says why: "+ride.blocked_reason)
	expect(ride.controls_ui.panel.visible and ride.controls_ui.reason.text=="Engage the magnets","the drive panel shows the refusal")
	release_keys();await frames(2)
	driver.look(ride.magnets_cap.global_position)
	expect(game.target.get("action")=="ride:magnets" and game.target.get("label")=="Magnets · Engage" and game.targeting.offered_key=="E","while driving, the magnet switch offers to engage: "+str(game.target.get("label")))
	driver.tap(KEY_E)
	await frames(2)
	expect(crane.attached_count()==crane.required_ends and ride.controls_ui.is_open,"E at the magnet switch clamps all four magnets on without leaving the drive: "+str(crane.attached_count()))
	expect(current_step()==UPPER_STEP,"the manual moves on past the engage: step "+str(current_step()))
	game.automation.refresh_target()
	expect(game.target.get("label")=="Magnets · Release","the engaged switch now offers the release: "+str(game.target.get("label")))
	expect(ride.ghost.visible and ride.load_ghost.visible,"the landing ghost shows as soon as the magnets clamp on, before any lift")
	rig_clear("at pickup")
	game.scripted_controls[KEY_SPACE]=true
	for tick in 400:
		if ride.phase=="fly":break
		await frames(1)
	release_keys();await frames(2)
	expect(ride.carrying() and crane._crane_owned() and game.model.assemblies.pelvis.location=="support:crane_rigging","held Space lifts the hip off its rig into free flight")
	rig_clear("carrying")
	expect(crane.validate(crane.capture()).is_empty(),"a save in free flight validates: "+str(crane.validate(crane.capture())))
	var hung: Transform3D=ride.load_frame
	crane.apply(crane.capture());await frames(2)
	expect(ride.carrying() and ride.load_frame.is_equal_approx(hung) and game.runtime.node("pelvis").global_transform.is_equal_approx(hung),"a reloaded save keeps the hip hanging where it was")
	var reopen: String=ride.request("operate")
	if not reopen.is_empty():ride.controls_ui.open()
	await hold([KEY_C],90)
	expect(crane._waiting("pelvis") and not crane.raised and fixture.source_release==0,"the hip sits back in closed jaws")
	expect(ride.request("magnets").is_empty() and ride.docked(),"release on the heavy module rig")
	expect(ride.request("magnets").is_empty(),"engage the returned hip")
	await hold([KEY_SPACE],90)
	expect(ride.carrying() and ride.load_frame.origin.y>hung.origin.y,"lift again and fly above the rig")
	return ride.carrying()
