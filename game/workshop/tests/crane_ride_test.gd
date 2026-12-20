extends "res://tests/kit/stage_section.gd"
## Riding the crane hook on the hip delivery: call, board, camera-relative
## driving, pickup snap, held lift, free travel, landing capture, release and
## leaving. Mechanical: held keys are scripted and the rider is placed on the
## deck. The platform switches are aimed with mouse look and pressed with E
## through the desktop adapter while the drive stays open. Walking, visibility
## and feel are the user's playtest.
var crane: Node
var ride: Node3D
var fixture: Node
var driver: RefCounted
const UPPER_BAND_Z = 23.4

func run() -> void:
	if not await start("pelvis"):finish();return
	crane=game.equipment.get_equipment("service_crane");ride=crane.ride
	fixture=game.equipment.get_equipment("module_supports")
	# The waist locks went in on the rig with the yoke and cradle (frame-up hip).
	expect(fixture.locks.yaw and fixture.locks.lean,"the built hip arrives with both waist locks in")
	# Pins out, the foot was the first load that could go; the next tick swaps the
	# parked rig to the now-ready hip's.
	await frames(2)
	expect(ride.visible and crane.next_route()=="pelvis","platform hangs on the hook while the hip waits")
	expect(not crane.menu_options().any(func(option):return option.action=="pickup"),"console does not offer the ridden pickup")
	if not await call_and_board():finish();return
	await camera_relative()
	if not await pick_up():finish();return
	if not await carry_and_land():finish();return
	await release_and_leave()
	finish()

func hold(keys: Array, count: int) -> void:
	for code in keys:game.scripted_controls[code]=true
	await frames(count)
	for code in keys:game.scripted_controls[code]=false
	await frames(2)

func release_keys() -> void:
	for code in [KEY_W,KEY_A,KEY_S,KEY_D,KEY_SPACE,KEY_C]:game.scripted_controls[code]=false

## Steer by eye: face the goal and hold W, braking in time; Space/C for height.
func fly_to(goal: Vector3, loaded: bool, tolerance: float = .12, limit: int = 1500, required: bool = true) -> bool:
	for tick in limit:
		var at: Vector3=ride.load_frame.origin if loaded else crane._beam_pose().origin
		var gap: Vector3=goal-at
		var flat=Vector2(gap.x,gap.z)
		var speed=Vector2(ride.velocity.x,ride.velocity.z).length()
		if flat.length()<tolerance and absf(gap.y)<tolerance:
			release_keys()
			if ride.velocity.length()<.01:return true
		else:
			if flat.length()>.02:game.player.rotation.y=atan2(-gap.x,-gap.z)
			game.scripted_controls[KEY_W]=flat.length()>tolerance*.5+speed*speed/(2*float(ride.spec.braking))
			var rise=absf(ride.velocity.y)
			game.scripted_controls[KEY_SPACE]=gap.y>tolerance*.5+rise*rise/(2*float(ride.spec.braking))
			game.scripted_controls[KEY_C]=gap.y<-tolerance*.5-rise*rise/(2*float(ride.spec.braking))
		await frames(1)
	release_keys()
	if required:expect(false,"rider reaches "+str(goal)+" from "+str(ride.load_frame.origin if loaded else crane._beam_pose().origin)+": "+ride.blocked_reason)
	return false

## No crane rig part may pass through the platform where the rider stands.
func rig_clear(when: String) -> void:
	var deck: Vector3=ride._deck_world()
	var room=AABB(deck-Vector3(.74,0,.74),Vector3(1.48,2.0,1.48))
	var parts: Array=[]
	var spreader: Array=crane.rig_bar.find_children("*","MeshInstance3D",true,false)
	var hanger: Array=ride.root.get_node("Hanger").find_children("*","MeshInstance3D",true,false)
	var hook: Array=[ride.root.get_node("HookBlock"),ride.root.get_node("HookBlock/FloorSpot")]
	for node in spreader+crane.end_nodes.values()+crane.cables.values()+[crane.mast_cable]+hanger+hook:
		if node.is_visible_in_tree() and (node.global_transform*node.get_aabb()).intersects(room):parts.append(str(node.name))
	expect(parts.is_empty(),"crane rig stays out of the platform "+when+": "+str(parts))

func call_and_board() -> bool:
	rig_clear("while parked")
	expect(crane.task=="pelvis","parked crane carries the hip's rig while the hip waits")
	var console: Vector3=crane.console_node.global_position
	game.player.global_position=Vector3(console.x,0,console.z+.9);await frames(2)
	expect(crane.menu_options().any(func(option):return option.action=="ride:call"),"crane console offers Call platform")
	expect(current_step()==0 and cued(crane.console_node),"the call step cues the crane console: step "+str(current_step()))
	expect(not ride.ghost.visible,"no pickup ghost before the platform is called")
	# A player launch builds the world over several frames, after the game's
	# ready signal: the console must build its panel on first use.
	if is_instance_valid(crane.console.backdrop):crane.console.backdrop.free()
	crane.console.panel=null
	game.player.rotation.y=0;game.camera.rotation.x=-.4;await frames(2)
	var error: String=crane.request("open_console")
	expect(error.is_empty() and crane.console.is_open and is_instance_valid(crane.console.panel),"console opens and builds its panel on first use: "+error)
	error=crane.request_console("ride:call")
	expect(error.is_empty() and ride.phase=="call","Call platform on the console sends the platform: "+error)
	crane.console.shut()
	for tick in 900:
		if ride.phase!="call":break
		await frames(1)
	var deck: Vector3=ride._deck_world()
	expect(Vector2(deck.x-console.x,deck.z-console.z).length()<3.0,"platform lands beside the console: "+str(deck))
	rig_clear("at boarding")
	expect(crane.menu_options().size()==1 and crane.action_error("ride:call")=="The platform is here.","the console's only option, Call platform, says the platform is here")
	expect(ride.phase=="fly" and deck.distance_to(AssemblyRuntime.vec(ride.route().boarding))<.02,"hook lowers the deck onto its boarding spot: "+str(deck))
	expect(crane.task=="pelvis" and crane.station=="park","called crane serves the hip route")
	expect(not ride.platform.has_node("Gate") and not ride.body.has_node("Collision_Gate"),"the platform has no gate: its outboard side is open")
	expect(ride.ghost.visible and ride.ghost.global_transform.origin.distance_to(ride._deck_transform(ride._pickup_beam()).origin)<.01,"a ghost platform shows where the hook seats on the hip")
	expect(not ride.request("operate").is_empty(),"Operate refuses a rider who is not aboard")
	expect(current_step()==1 and cued(ride.operate_cap),"the ride step cues the Operate cap from the floor: step "+str(current_step()))
	expect(ride.ghost.visible,"the pickup ghost shows while the platform waits to be boarded")
	game.player.global_position=deck+Vector3(0,.05,0);await frames(4)
	expect(ride.rider()!=null,"player standing on the grating rides the platform")
	expect(ride.operate_cap.global_position.distance_to(ride.upper_cap.global_position)>=.3,"ride caps have distinct aim points")
	driver=PlayerDriver.new(game)
	driver.look(ride.upper_cap.global_position)
	expect(game.target.get("action")=="ride:upper","aiming at the gantry switch selects it from deck centre")
	driver.look(ride.operate_cap.global_position)
	expect(game.target.get("action")=="ride:operate","aiming at Operate selects it from deck centre")
	error=ride.request("operate")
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
	game.scripted_controls[KEY_C]=true
	for tick in 300:
		if ride.phase=="":break
		await frames(1)
	release_keys();await frames(2)
	expect(crane.station=="source" and not crane.raised and crane.attached_count()==crane.required_ends,"lowering in the zone snaps all four magnets on: "+str(crane.attached_count()))
	expect(crane._beam_pose().origin.distance_to(target.origin)<.01,"spreader seats on the lifting points")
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
	return ride.carrying()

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
	expect(access.front_opened("upper") and not access.front_open("upper") and current_step()==LAND_STEP,"platform switch starts the upper gantry and the manual moves on at once: step "+str(current_step()))
	watch_crossing(access)
	if not await fly_to(Vector3(high.x,lift,high.z),true):return false
	expect(crossed_while_opening,"the hook crosses the band while the leaves are still opening")
	expect(ride.in_landing_zone() and ride.lamp_state=="amber","receiver lamps go amber in the landing zone")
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
	rig_clear("seated")
	expect(crane.attached_count()==crane.required_ends and current_step()==RELEASE_STEP,"the hip stays on the magnets until released; the manual asks for the release: step "+str(current_step()))
	expect(cued(ride.magnets_cap),"the release step cues the platform's magnet switch")
	driver.look(ride.operate_cap.global_position);await frames(3)
	expect(ride.controls_ui.is_open and drawn_cue(ride.magnets_cap),"the magnet switch glows while the hook controls are open")
	game.scripted_controls[KEY_SPACE]=true;await frames(20)
	expect(ride.phase!="fly" and ride.blocked_reason=="Release the magnets first.","Space before the release says to release the magnets: "+ride.blocked_reason)
	release_keys();await frames(2)
	driver.look(ride.magnets_cap.global_position)
	expect(game.target.get("action")=="ride:magnets" and game.targeting.offered_key=="E","while driving, aiming at the magnet switch offers E")
	driver.tap(KEY_E)
	await frames(2)
	expect(crane.attached_count()==0 and not crane._crane_owned() and ride.controls_ui.is_open,"E at the magnet switch lets the seated hip go without leaving the drive")
	expect(current_step()==JAWS_STEP,"the manual moves on to the jaws: step "+str(current_step()))
	return crane._installed()

## The seated hip holds itself: the magnets let go, the rider rides the empty
## hook down and gets out, then closes the jaws as the next step.
func release_and_leave() -> void:
	expect(not fixture.support_secured(),"jaws are still open after release")
	# The side deck must also pass over the top of the installed hip on retreat.
	game.scripted_controls[KEY_SPACE]=true;await frames(110);release_keys();await frames(2)
	expect(ride.phase=="fly" and ride._deck_world().y>13.1,"Space lifts the empty hook off the hip")
	var off: Vector3=Vector3(13,0,22.25)-ride._deck_offset()
	var at: Vector3=crane._beam_pose().origin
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
	expect(before.ticked==[true,true,true,true,true,false],"crane work stays ticked while the jaws are open: "+str(before.ticked))
	# Playtest 2026-12-19: closing the upper gantry once the hip is down sent
	# the manual back to "Upper gantry: Open".
	var access=game.equipment.get_equipment("workshop_access")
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
	var docked: String=preload("res://scripts/build_stages.gd").new(game)._commands(carrier,["advance","advance","advance"])
	expect(docked.is_empty() and crane.next_route()=="shin" and crane.menu_options().size()==1 and crane.menu_options()[0].action=="ride:call","the console calls the platform for the next load: "+docked)
	# Stage setup still drives the console's movement commands from code.
	var error: String=crane.request("pickup")
	expect(error.is_empty() and ride.phase=="" and crane.task=="shin","scripted console travel takes the hook back for the shin: "+error)
	await frames(2)
	expect(ride.visible and ride.route()==ride.spec.routes.shin,"the platform stays on the hook, set for the shin's ridden route")

var crossed_while_opening := false
## Records whether the load enters the leaf band before the leaves stop.
func watch_crossing(access: Node) -> void:
	while not access.front_open("upper"):
		if ride.load_frame.origin.z>=UPPER_BAND_Z:crossed_while_opening=true
		await frames(1)

const UPPER_STEP = 2
const LAND_STEP = 3
const RELEASE_STEP = 4
const JAWS_STEP = 5

func current_step() -> int:
	return int(preload("res://scripts/manual_objectives.gd").evaluate(game,"pelvis",game.runtime.definition("pelvis").manual[0]).current)

func _cue_entries() -> Array:
	game.manual_progress.refresh()
	var guidance=game.manual_control_guidance
	guidance.refresh()
	var entries: Array=guidance.machine.manual_control_entries(guidance.objective) if is_instance_valid(guidance.machine) else []
	entries.append_array(guidance._performing_entries())
	return entries

## Whether the manual's current step cues this control (at any distance).
func cued(node: Node3D) -> bool:
	return _cue_entries().any(func(entry):return entry.node==node)

## Whether the guidance actually draws this control's glow this frame.
func drawn_cue(node: Node3D) -> bool:
	return game.manual_control_guidance.visible_controls.has(node)

func cued_machine_control(id: String) -> bool:
	var machine=game.equipment.get_equipment(id)
	return _cue_entries().any(func(entry):return machine.is_ancestor_of(entry.node) or machine.controls().any(func(own):return own.node==entry.node))

func finish() -> void:
	var passed=checks.all(func(check):return check.passed)
	write_evidence("res://verification/crane-ride.json",{"scope":"mechanical crane hook ride on the hip delivery; scripted keys, placed rider; centre aim checks, no walking or player review","checks":checks})
	print("CRANE_RIDE ","PASS " if passed else "FAIL ",checks.size()," checks")
	if game!=null:game.free()
	quit(0 if passed else 1)
