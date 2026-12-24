extends "res://tests/kit/crane_ride_section.gd"
## The player's report (playtest 2026-12-24) by real input: "i can pick up the
## leg, jump out of the crane, and then not be able to reach it again". The
## structural shin is picked up, the player walks off the platform at height,
## walks to the crane console, presses E and lands the shin. Keys and mouse
## only; the hook's long crossings are placed, their clearance is the ride
## tests'. Look and feel are the user's playtest.
const OWNER := "left_leg"
const TITLE := "Deliver the structural shin"
const ENGAGE := 2
const CARRY := 3
const SEAT := 4

var page := -1

func run() -> void:
	summary_label="CRANE_TELEPORT_INPUT"
	evidence="res://verification/crane-teleport-input.json"
	evidence_scope="real keys and mouse: the shin picked up, the platform left at height, the console, E, and the shin landed; the hook's crossings are placed"
	if not await start("left_leg_build"):finish();return
	bind();driver=PlayerDriver.new(game)
	dock(carrier);pin_page()
	if await pick_up_shin():
		await jump_off()
		if await reload() and await walk_back():await land_shin()
	finish()

func pin_page() -> void:
	var manual: Array=game.runtime.definition(OWNER).manual
	for i in manual.size():
		if manual[i].title==TITLE:page=i
	game.manual_progress.pinned={"authored":OWNER,"page":page}

## The player saves there and comes back later: the shin hanging, the player on
## the floor.
func reload() -> bool:
	var hung: Transform3D=ride.load_frame;var feet: Vector3=game.player.global_position
	var file: String=ProjectSettings.globalize_path("res://verification/crane-teleport-%d.json"%OS.get_process_id())
	var error: String=preload("res://scripts/workshop_save.gd").new(game,file).save_now()
	expect(error.is_empty(),"the workshop saves with the shin hanging: "+error)
	game.free();await frames(2)
	game=instantiate_workshop(self,{"save_path":file});await frames(8)
	game.set_paused(false);game.save.path="";game.save_path="";DirAccess.remove_absolute(file)
	stages=Stages.new(game);bind();driver=PlayerDriver.new(game);pin_page()
	expect(game.restored_save and ride.carrying() and ride.load_frame.is_equal_approx(hung) and game.player.global_position.distance_to(feet)<.1,"it loads as it was left")
	expect(ride.out_of_reach() and marked()==crane.console_node,"the manual still points at the crane console: "+str(marked()))
	return game.restored_save and ride.carrying()

func step() -> int:
	game.manual_progress.refresh()
	return int(game.manual_progress.evaluation(OWNER,page).get("current",-1))

## Holds a key, as the player does, until something happens.
func press_until(code: Key, until: Callable, limit: int = 900) -> bool:
	driver.key(code)
	for tick in limit:
		if until.call():break
		await frames(1)
	driver.key(code,false);await frames(2)
	return until.call()

## What the manual points at: its marker's control.
func marked() -> Node3D:
	game.manual_control_guidance.refresh();game.manual_control_guidance.update()
	return game.manual_control_guidance.marked

func use_console() -> void:
	driver.look(crane.console_node.global_position)
	expect(game.target.get("action")=="ride:teleport" and game.targeting.offered_key=="E" and crane.action_error("ride:teleport").is_empty(),"the console offers E: "+str(game.target.get("action"))+" "+crane.action_error("ride:teleport"))
	driver.tap(KEY_E);await frames(3)
	expect(ride.rider()!=null,"E stands the player on the crane platform")

func pick_up_shin() -> bool:
	var console: Vector3=crane.console_node.global_position
	driver.stage_pose("on the floor near the crane console",Vector3(5.5,.02,24.0));await frames(4)
	expect(await driver.walk(Vector3(console.x,0,console.z+.9)),"the player walks to the crane console")
	expect(marked()==crane.console_node,"the manual points at the console: "+str(marked()))
	await use_console()
	expect(crane.task=="shin" and ride.phase=="fly","the platform waits with the shin's spreader")
	driver.look(ride.operate_cap.global_position);driver.tap(KEY_E);await frames(2)
	expect(ride.controls_ui.is_open,"E at Operate takes the hook controls")
	var start_y: float=ride.hook.y
	await press_until(KEY_SPACE,func():return ride.hook.y>start_y+1.0)
	await place_hook(ride._pickup_beam().origin+Vector3.UP*.5)
	await press_until(KEY_C,func():return ride.docked())
	expect(ride.docked() and step()==ENGAGE,"held C seats the spreader on the shin: "+ride.blocked_reason+", step "+str(step()))
	driver.look(ride.magnets_cap.global_position);driver.tap(KEY_E);await frames(2)
	expect(crane.attached_count()==crane.required_ends,"E at the switch engages the magnets")
	await press_until(KEY_SPACE,func():return ride.phase=="fly" and ride._deck_world().y>4.0)
	expect(ride.carrying() and ride._deck_world().y>4.0 and step()==CARRY,"held Space lifts the shin: deck at "+str(ride._deck_world().y)+", step "+str(step()))
	return ride.carrying()

## A placed crossing: the hook, or the load on it, and the rider with the deck.
## The jump lets go of the hook controls; E at Operate takes them again.
func place_hook(at: Vector3) -> void:
	var stood: Vector3=game.player.global_position-ride._deck_world()
	if crane._crane_owned():ride.load_frame.origin=at
	else:ride.hook=at
	ride.velocity=Vector3.ZERO;crane._refresh();ride._pose()
	game.player.global_position=ride._deck_world()+stood;game.player.velocity=Vector3.ZERO;await frames(3)
	if not ride.controls_ui.is_open:driver.look(ride.operate_cap.global_position);driver.tap(KEY_E);await frames(2)

## Q leaves the controls, W walks off the open side.
func jump_off() -> void:
	driver.tap(KEY_Q);await frames(3)
	expect(not ride.controls_ui.is_open,"Q lets go of the hook controls")
	var out: Vector3=ride._yaw()*Vector3.RIGHT
	driver.look_angles(atan2(-out.x,-out.z))
	var fell: bool=await press_until(KEY_W,func():return ride.rider()==null and game.player.global_position.y<ride._deck_world().y-1.0,240)
	expect(fell,"W walks the player off the platform: "+str(game.player.global_position))
	for tick in 240:
		if game.player.is_on_floor():break
		await frames(1)
	expect(game.player.is_on_floor() and game.player.global_position.y<.2,"the player lands on the floor: "+str(game.player.global_position))
	expect(ride.out_of_reach() and step()==CARRY,"the platform hangs out of reach with the shin on it")
	expect(marked()==crane.console_node,"the manual points at the crane console, not the cap in the air: "+str(marked()))

func walk_back() -> bool:
	var hung: Transform3D=ride.load_frame
	var console: Vector3=crane.console_node.global_position
	for point in [Vector3(-3.25,0,23.25),Vector3(-1.25,0,23.25),Vector3(.25,0,21.75),Vector3(5.5,0,21.75),Vector3(console.x,0,console.z+.9)]:
		if not await driver.walk(point):
			expect(false,"the player walks from the rack to the console: stopped at "+str(game.player.global_position));return false
	expect(ride.load_frame.is_equal_approx(hung),"the shin hangs still while the player walks")
	await use_console()
	expect(ride.load_frame.is_equal_approx(hung) and crane.load_body.global_transform.is_equal_approx(hung) and ride.carrying(),"the shin has not moved")
	expect(ride.rider()!=null and game.player.global_position.distance_to(ride._deck_world())<.35 and game.player.global_position.y>3.5,"the player is back up on the platform: "+str(game.player.global_position))
	marked()
	expect(drawn_cue(ride.operate_cap) and not drawn_cue(crane.console_node),"the manual is back on the Operate cap")
	game.automation.refresh_target()
	expect(game.target.get("action")=="ride:operate","the player already faces it")
	driver.tap(KEY_E);await frames(2)
	expect(ride.controls_ui.is_open,"E takes the hook controls again")
	return ride.controls_ui.is_open

func land_shin() -> void:
	var before: Vector3=ride.load_frame.origin
	await press_until(KEY_SPACE,func():return ride.load_frame.origin.y>before.y+.3,240)
	expect(ride.load_frame.origin.y>before.y+.2,"Space raises the shin again")
	await place_hook(crane.route[crane.route.size()-3].origin+Vector3(0,.2,0))
	expect(ride.in_landing_zone() and step()==SEAT,"the shin hangs in its landing zone: step "+str(step()))
	await press_until(KEY_C,func():return crane.motion=="down" and crane.progress>.1)
	expect(crane.motion=="down","held C starts the landing: "+ride.blocked_reason+crane.blocked_reason)
	crane.progress=maxf(crane.progress,.8) # the middle of the descent is the ride tests'
	await press_until(KEY_C,func():return crane._installed() and crane.motion.is_empty())
	expect(crane._installed() and game.model.assemblies[OWNER].slots.shin==crane.tasks.shin.load_uid,"held C lands the shin on the leg rig: "+ride.blocked_reason+" "+crane.blocked_reason)
	if crane._installed():await release_and_undo()

## E at the magnet switch lets the seated shin go. The rider stays over it, a
## bolt goes in and Z asks for it back: the magnets engage only at a pickup, so
## the refusal may not ask for the crane (review, 2026-12-24).
func release_and_undo() -> void:
	if not ride.controls_ui.is_open:driver.look(ride.operate_cap.global_position);driver.tap(KEY_E);await frames(2)
	driver.look(ride.magnets_cap.global_position);driver.tap(KEY_E);await frames(2)
	expect(crane.attached_count()==0 and crane._installed() and ride.controls_ui.is_open,"E at the magnet switch releases the seated shin")
	driver.tap(KEY_Q);await frames(2)
	var bolt: String=game.leg_content.robot.security_slots.shin[0]
	stages._fill(OWNER,[bolt]);await frames(2)
	var fitted: String=str(game.model.assemblies[OWNER].slots[bolt])
	expect(not fitted.is_empty(),"a shin bolt is in: "+bolt)
	expect(ride.request("magnets")=="Lower onto the lifting points first.","the magnets cannot take the shin again")
	var undo: Dictionary=crane._journey_undo(OWNER)
	expect(undo.handled and undo.error.begins_with("Leave the ") and undo.error.ends_with(" in place. The crane cannot take it back."),"Z says to leave the shin, not to attach the crane: "+str(undo.error))
	driver.tap(KEY_Z);await frames(3)
	expect(game.model.assemblies[OWNER].slots[bolt]==fitted and crane._installed(),"the bolt and the shin stay where they are")
