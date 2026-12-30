extends "res://tests/kit/crane_ride_section.gd"
## The crane teleporter (user, 2026-12-25: "a pad you stand on, with a waist-high
## rail and large operation button"): walked onto from the hall by real keys,
## its button pressed with E, the player on the crane platform. The rail stops
## who comes from behind, the floor before the open side is as good a place to
## press from, and no trip's waiting crane hangs over the pad. Its lamps rest
## low, its button answers whether E works, and a press shows before the cut:
## nothing that happens in that quarter second loses the player or the crane.
const Overlap=preload("res://scripts/motion_sweep.gd")
const Cue=preload("res://scripts/manual_cue_marker.gd")
const HEAD_ROOM = .3

func run() -> void:
	summary_label="CRANE_TELEPORTER"
	evidence="res://verification/crane-teleporter.json"
	evidence_scope="real keys and mouse: walked on from the hall, aimed and pressed; the crane's waiting places against the pad for every trip. Look and feel are the user's playtest"
	if not await start("pelvis"):finish();return
	bind();driver=PlayerDriver.new(game);await frames(2)
	await clear_of_the_crane()
	await from_behind()
	for way in [["the hall",Vector3(7.0,.02,20.9)],["the parts side",Vector3(4.6,.02,22.6)],["the lift side",Vector3(10.6,.02,23.0)]]:await walk_on(way[0],way[1])
	await from_the_floor()
	await lights()
	await blocked_in_the_press()
	await saved_in_the_press()
	await press()
	await stepped_off_in_the_press()
	finish()

## From where the player stands in the hall, onto the pad without a jump, the
## button in sight and in reach.
func walk_on(from: String, at: Vector3) -> void:
	driver.stage_pose("in the hall, on "+from,at);await frames(24)
	var floor_y: float=game.player.global_position.y
	expect(await driver.walk(PlayerDriver.on_pad(crane,1.2)) and await driver.walk(PlayerDriver.on_pad(crane)),"from %s the player walks onto the pad: %s"%[from,game.player.global_position])
	var feet: Vector3=game.player.global_position
	expect(feet.y-floor_y>.08 and feet.y<.16 and game.player.is_on_floor(),"and stands on its deck, up the ramped edge: %.3f"%feet.y)
	offered("from the pad, off "+from)

func offered(where: String) -> void:
	driver.look(crane.console_hand.global_position)
	var away: float=game.camera.global_position.distance_to(crane.console_hand.global_position)
	expect(game.target.get("action")=="ride:teleport" and game.targeting.offered_key=="E" and crane.action_error("ride:teleport").is_empty(),"%s the button offers E at %.2f m: %s %s"%[where,away,game.target.get("action"),crane.action_error("ride:teleport")])

## Nobody walks through the rail.
func from_behind() -> void:
	driver.stage_pose("behind the teleporter",PlayerDriver.on_pad(crane,-1.7)*Vector3(1,0,1)+Vector3(0,.02,0));await frames(4)
	expect(not await driver.walk(PlayerDriver.on_pad(crane),150),"from behind, the rail stops the player")
	var gap: Vector3=game.player.global_position-crane.teleporter.global_position;gap.y=0
	expect(gap.length()>.6,"outside the rail: %.2f m from the middle"%gap.length())

## The open side's floor, for hands too full to step up.
func from_the_floor() -> void:
	driver.stage_pose("before the open side",PlayerDriver.on_pad(crane,1.05));await frames(4)
	expect(game.player.global_position.y<.05,"on the floor: %.3f"%game.player.global_position.y)
	offered("from the floor before it")

func burns(which: String) -> float:return crane.teleporter.lamps[which].emission_energy_multiplier

## How far the button stands below its rest, along its own axis.
func sunk() -> float:
	var pad: Node3D=crane.teleporter
	return (pad._button_up.affine_inverse()*pad.button.position).y

func at_rest() -> bool:
	return ["glow","glass"].all(func(which):return is_equal_approx(burns(which),crane.teleporter.IDLE)) and absf(sunk())<.0001

func lights() -> void:
	var pad: Node3D=crane.teleporter
	driver.stage_pose("in the hall, out of reach",Vector3(7.0,.02,19.5));await frames(40)
	expect(not crane.console_access_error().is_empty() and at_rest() and is_equal_approx(burns("button"),pad.IDLE),"with nobody at it every lamp rests low: %.2f %.2f"%[burns("glow"),burns("button")])
	var cue: Color=Cue.AMBER
	expect(absf(pad.GLOW.h-cue.h)*360>10 and pad.GLOW.srgb_to_linear().get_luminance()*pad.IDLE<.25*cue.srgb_to_linear().get_luminance(),"an orange of its own, under a quarter of the manual's cue: %.0f and %.0f degrees"%[pad.GLOW.h*360,cue.h*360])
	driver.stage_pose("on the pad",PlayerDriver.on_pad(crane));await frames(20)
	expect(at_rest() and is_equal_approx(burns("button"),pad.READY),"at it, the button alone lights: %.2f"%burns("button"))

## Something left where the platform comes down.
func obstacle() -> StaticBody3D:
	var machine:=StaticBody3D.new();var shape:=CollisionShape3D.new();shape.shape=BoxShape3D.new();shape.shape.size=Vector3(.6,1,.6)
	machine.add_child(shape);machine.collision_layer=PhysicsLayers.WORLD;machine.set_meta("player_name","Work lift")
	machine.position=ride._boarding(ride.spec.routes[ride.trip()])+Vector3.UP*.5
	game.add_child(machine);return machine

const IN_THE_WAY = "Move the work lift"

func blocked_in_the_press() -> void:
	var pad: Node3D=crane.teleporter
	var machine:=obstacle();await frames(12)
	driver.look(crane.console_hand.global_position)
	expect(burns("button")==0 and crane.action_error("ride:teleport")==IN_THE_WAY and game.targeting.offered_key.is_empty(),"refused, the button is dark and its prompt says why: %.2f %s"%[burns("button"),game.hud.target_label.text.replace("\n"," | ")])
	driver.tap(KEY_E);await frames(6)
	expect(crane.sending==0 and at_rest() and ride.rider()==null,"E does nothing to it")
	machine.free();await frames(12)
	expect(is_equal_approx(burns("button"),pad.READY),"moved away, it lights again")
	driver.look(crane.console_hand.global_position);driver.tap(KEY_E);await frames(3)
	expect(crane.sending>0,"E is taken")
	machine=obstacle();await frames(24)
	expect(ride.rider()==null and ride.phase.is_empty() and crane.sending==0 and game.hud.toast_label.text==IN_THE_WAY,"something put there in the press stops it, with the reason: "+game.hud.toast_label.text)
	machine.free();await frames(40)
	expect(at_rest() and is_equal_approx(burns("button"),pad.READY),"and the button comes back up, ready")

## A save in the press holds the player on the pad and the crane as it was.
func saved_in_the_press() -> void:
	var parked: Dictionary=crane.capture()
	driver.look(crane.console_hand.global_position);driver.tap(KEY_E);await frames(5)
	expect(crane.sending>0 and sunk()<-.001,"the button is going down")
	var file: String=ProjectSettings.globalize_path("res://verification/crane-teleporter-%d.json"%OS.get_process_id())
	var error: String=preload("res://scripts/workshop_save.gd").new(game,file).save_now()
	expect(error.is_empty(),"the workshop saves in the press: "+error)
	game.free();await frames(2)
	game=instantiate_workshop(self,{"save_path":file});await frames(8)
	game.set_paused(false);game.save.path="";game.save_path="";DirAccess.remove_absolute(file)
	stages=Stages.new(game);bind();driver=PlayerDriver.new(game);await frames(24)
	expect(game.restored_save and crane.sending==0 and at_rest() and ride.rider()==null and game.player.global_position.distance_to(PlayerDriver.on_pad(crane))<.1,"it loads with the player on the pad and no press under way: "+str(game.player.global_position))
	expect(JSON.stringify(crane.capture())==JSON.stringify(parked),"and the crane where it was")
	driver.look(crane.console_hand.global_position);driver.tap(KEY_E);await frames(5)
	crane.apply(crane.capture());await frames(30)
	expect(crane.sending==0 and at_rest() and ride.rider()==null,"a press dropped by a restored crane leaves the button up")

func press() -> void:
	var pad: Node3D=crane.teleporter
	expect(current_step()==0 and cued(crane.console_node),"the page's first step cues the button: step "+str(current_step()))
	expect(await driver.walk(PlayerDriver.on_pad(crane)),"onto the pad once more")
	offered("for the press")
	driver.tap(KEY_E);var ticks:=0;var lowest:=0.0;var flare:=[0.0,0.0,0.0]
	while ride.rider()==null and ticks<60:
		await frames(1);ticks+=1
		lowest=minf(lowest,sunk())
		for i in 3:flare[i]=maxf(flare[i],burns(["glow","glass","button"][i]))
		if ticks==6:driver.tap(KEY_E)
	expect(absf(lowest+pad.SINK)<.0005 and flare.all(func(at):return is_equal_approx(at,pad.FLARE)),"the button sinks %.1f mm and every lamp flares: %s"%[-lowest*1000,flare])
	expect(ticks>=12 and ticks<=20,"then the cut, %d ticks from the press"%ticks)
	expect(ride.rider()!=null and game.player.global_position.distance_to(ride._deck_world())<.35,"E stands the player on the crane platform: "+str(game.player.global_position))
	await frames(40)
	expect(not ride.controls_ui.is_open and ride.rider()!=null and at_rest(),"a second E in the press adds nothing, and the lamps are back at rest")
	game.automation.refresh_target()
	expect(game.target.get("action")=="ride:operate","facing Operate: "+str(game.target.get("action")))

## Pressed from the floor and walked away from, it still sends the player.
func stepped_off_in_the_press() -> void:
	driver.stage_pose("before the open side",PlayerDriver.on_pad(crane,1.05));await frames(4)
	driver.look(crane.console_hand.global_position);var from: Vector3=game.player.global_position
	driver.tap(KEY_E);driver.key(KEY_S);await frames(12)
	expect(ride.rider()==null and game.player.global_position.distance_to(from)>.3,"the player walks off in the press: %.2f m"%game.player.global_position.distance_to(from))
	await frames(12)
	expect(ride.rider()!=null and game.player.global_position.distance_to(ride._deck_world())<.35,"and stands on the platform, S still held: "+str(game.player.global_position))
	driver.key(KEY_S,false);await frames(2)

## Every trip's platform, hook block and empty spreader, where they wait, clear
## of a person on the pad by a head.
static func pad_clearance(game: Node, crane: Node) -> StaticBody3D:
	var person:=StaticBody3D.new();var shape:=CollisionShape3D.new();var tall:=CylinderShape3D.new()
	tall.radius=crane.teleporter.RAMP[0][0];tall.height=1.8+HEAD_ROOM;shape.shape=tall;person.add_child(shape)
	person.collision_layer=1<<12;game.add_child(person);person.global_position=crane.teleporter.global_position+Vector3.UP*tall.height/2
	person.force_update_transform()
	return person

func clear_of_the_crane() -> void:
	var person:=pad_clearance(game,crane)
	await frames(2)
	var space: PhysicsDirectSpaceState3D=game.get_world_3d().direct_space_state
	var over: Array=[];var seen: int=0
	for key in ride.spec.routes:
		var data: Dictionary=ride.spec.routes[key]
		var frame: Transform3D=ride._deck_transform(ride._boarding_beam(data),data)
		for entry in ride._footprint(key):
			seen+=1
			if not Overlap.overlap(space,entry.shape,frame*entry.transform,1<<12,[],.001).is_empty():over.append(key)
	expect(seen>200 and over.is_empty(),"no trip's waiting crane hangs over the pad (%d shapes of %d trips): %s"%[seen,ride.spec.routes.size(),over])
	person.free()
