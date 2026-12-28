extends "res://tests/kit/crane_ride_section.gd"
## Riding the crane hook on the hip delivery, from the hip hanging in free
## flight (the pelvis_flight fixture, stage_recipes.gd): the closed upper
## gantry holds the hook, the platform switch opens it, landing capture,
## seating and the release on the magnet switch. crane_ride_release_test
## continues from the released hip. Mechanical: held keys are scripted and the
## rider is placed on the deck. Walking, visibility and feel are the user's playtest.

const Refusal=preload("res://scripts/refusal.gd")

func run() -> void:
	summary_label="CRANE_RIDE_LANDING"
	evidence="res://verification/crane-ride-landing.json"
	evidence_scope="mechanical crane hook ride on the hip delivery, free flight to the release; scripted keys, placed rider; centre aim checks, no walking or player review"
	if not await start("pelvis_flight"):finish();return
	bind()
	expect(ride.carrying() and crane._crane_owned() and game.model.assemblies.pelvis.location=="support:crane_rigging","the hip hangs on the hook in free flight")
	lamps_stand("while the hip hangs on the hook")
	game.player.global_position=ride._deck_world()+Vector3(0,.05,0);await frames(4)
	expect(ride.rider()!=null,"the rider stands on the platform")
	driver=PlayerDriver.new(game)
	var error: String=ride.request("operate")
	expect(error.is_empty() and ride.controls_ui.is_open,"Operate takes the hook controls in flight: "+error)
	if not ride.controls_ui.is_open:finish();return
	await carry_and_land()
	finish()

## The crane controls the last refusal shown still lights.
func refusal_lights() -> Array:
	var guide: Node=game.manual_control_guidance
	return game.equipment.refusal_controls(guide.lit_reason).map(func(entry):return entry.action) if guide.lit_left>0.0 else []

func carry_and_land() -> bool:
	var route: Array=crane.route
	var high: Vector3=route[route.size()-3].origin
	var lift=high.y+.3
	var access=game.equipment.get_equipment("workshop_access")
	if not await fly_to(Vector3(ride.load_frame.origin.x,lift,ride.load_frame.origin.z),true):return false
	if not await fly_to(Vector3(route[2].origin.x,lift,route[2].origin.z),true):return false
	# Toward the gantry with the leaves shut: the hook holds before the band.
	var held_short: bool=not await fly_to(Vector3(high.x,lift,high.z),true,.12,400,false)
	expect(held_short and ride.blocked_reason.contains("upper gantry") and ride.load_frame.origin.z<UPPER_BAND_Z,"closed upper gantry holds the hook short of its leaves: "+ride.blocked_reason+" at "+str(ride.load_frame.origin))
	expect(current_step()==UPPER_STEP and cued(ride.upper_cap) and cued_machine_control("workshop_access"),"the open-gantry step cues the platform switch as well as the gantry's own panel")
	# The cue glows while the rider is still driving; the switch next to Operate
	# is in view, not yet aimed at (an aimed control shows its focus instead).
	driver.look(ride.operate_cap.global_position);await frames(3)
	expect(ride.controls_ui.is_open and drawn_cue(ride.upper_cap),"the gantry switch glows while the hook controls are open")
	# Hold C through the press: E operates the aimed switch and the drive keeps going.
	game.scripted_controls[KEY_C]=true;await frames(12)
	driver.look(ride.upper_cap.global_position)
	expect(game.target.get("action")=="ride:upper" and game.targeting.offered_key=="E" and game.hud.target_panel.visible,"while driving, aiming at the gantry switch shows its E prompt")
	var before_y: float=ride.load_frame.origin.y
	driver.tap(KEY_E)
	await frames(10)
	expect(ride.controls_ui.is_open and game.scripted_controls.get(KEY_C,false) and ride.velocity.y<0 and ride.load_frame.origin.y<before_y,"E at the gantry switch keeps the drive open and C still lowers: "+str(ride.velocity))
	release_keys()
	if access.channels["20.6"].goal<.5:
		expect(false,"E at the platform switch sets the upper gantry opening")
		access.request("upper_open")
	for tick in 60:
		if access.front_opened("upper"):break
		await frames(1)
	# The step ticks and the hook may cross as soon as the leaves start to
	# open, not when they stop (user decision, 2026-12-19).
	expect(access.front_opened("upper") and not access.front_open("upper") and current_step()==CARRY_STEP,"platform switch starts the upper gantry and the manual moves on at once, to carrying the hip into position: step "+str(current_step()))
	expect(not cued(ride.operate_cap) and crane.manual_target({"command":"ride_carry"}) is AABB,"while driving, the carry step's marker targets the landing ghost")
	watch_crossing(access)
	if not await fly_to(Vector3(high.x,lift,high.z),true):return false
	expect(crossed_while_opening,"the hook crosses the band while the leaves are still opening")
	expect(ride.in_landing_zone() and ride.lamp_state=="amber","receiver lamps go amber in the landing zone")
	# Playtest 2026-12-22 (user): position first, then hold C.
	expect(current_step()==LAND_STEP,"in the landing zone the carry step ticks and the manual asks to hold C: step "+str(current_step()))
	expect(ride.ghost.visible and ride.load_ghost.visible and ride.ghost_material.get_shader_parameter("glow_color")==ride.GHOST_READY,"ghost platform and ghost hip mark the landing, green in the zone")
	var target: Variant=crane.manual_target({"command":"ride_land"})
	expect(target is AABB and target.has_point(ride.load_ghost.global_position),"while driving, the manual's marker targets the ghost, not a control")
	game.scripted_controls[KEY_C]=true
	var lowest: int=LAND_STEP
	var seat_ghost: bool=false
	for tick in 900:
		if crane._installed():break
		await frames(1)
		if tick%10==0:lowest=mini(lowest,current_step())
		if ride.seating() and ride.ghost.visible and ride.load_ghost.visible and not ride.ghost_ready and ride.load_ghost.global_position.distance_to(crane.route.back().origin)<.01:seat_ghost=true
	release_keys();await frames(3)
	expect(seat_ghost,"after the landing snap, a cyan ghost marks the seat, so holding C on is clearly needed")
	expect(not ride.ghost.visible and not ride.load_ghost.visible,"the ghost goes once the hip is seated")
	expect(lowest==LAND_STEP,"the manual stays on the landing step all the way down (lowest step %d)"%lowest)
	expect(crane._installed() and game.model.assemblies.pelvis.location=="support:pelvis_gantry","held C plays the final approach and seats the hip on its bearings")
	expect(ride.lamp_state=="green","lamps go green on seating")
	lamps_stand("on the seated hip")
	rig_clear("seated")
	expect(crane.attached_count()==crane.required_ends and current_step()==RELEASE_STEP,"the hip stays on the magnets until released; the manual asks for the release: step "+str(current_step()))
	expect(cued(ride.magnets_cap),"the release step cues the platform's magnet switch")
	driver.look(ride.operate_cap.global_position);await frames(3)
	expect(ride.controls_ui.is_open and drawn_cue(ride.magnets_cap),"the magnet switch glows while the hook controls are open")
	game.scripted_controls[KEY_SPACE]=true;await frames(20)
	expect(ride.phase!="fly" and ride.blocked_reason=="Release the magnets","Space before the release says to release the magnets: "+ride.blocked_reason)
	expect(refusal_lights()==["ride:magnets"],"which lights the magnet switch up here: "+str(refusal_lights()))
	# The same words from a machine on the floor lead to the crane teleporter, and back.
	game.hud.toast(Refusal.crane(Refusal.MAGNETS_OFF))
	expect(refusal_lights()==["ride:teleport"],"a floor machine's own light the teleporter: "+str(refusal_lights()))
	await frames(2)
	expect(refusal_lights()==["ride:magnets"],"the rider's own words again, the switch: "+str(refusal_lights()))
	release_keys();await frames(2)
	driver.look(ride.magnets_cap.global_position)
	expect(game.target.get("action")=="ride:magnets" and game.targeting.offered_key=="E","while driving, aiming at the magnet switch offers E")
	driver.tap(KEY_E)
	await frames(2)
	expect(crane.attached_count()==0 and not crane._crane_owned() and ride.controls_ui.is_open,"E at the magnet switch lets the seated hip go without leaving the drive")
	expect(current_step()==JAWS_STEP,"the manual moves on to the jaws: step "+str(current_step()))
	return crane._installed()
