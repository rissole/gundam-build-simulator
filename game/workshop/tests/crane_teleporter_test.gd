extends "res://tests/kit/crane_ride_section.gd"
## The crane teleporter (user, 2026-12-25: "a pad you stand on, with a waist-high
## rail and large operation button"): walked onto from the hall by real keys,
## its button pressed with E, the player on the crane platform. The rail stops
## who comes from behind, the floor before the open side is as good a place to
## press from, and no trip's waiting crane hangs over the pad.
const Overlap=preload("res://scripts/motion_sweep.gd")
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
	await press()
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

func press() -> void:
	expect(current_step()==0 and cued(crane.console_node),"the page's first step cues the button: step "+str(current_step()))
	expect(await driver.walk(PlayerDriver.on_pad(crane)),"onto the pad once more")
	offered("for the press")
	driver.tap(KEY_E);await frames(20)
	expect(ride.rider()!=null and game.player.global_position.distance_to(ride._deck_world())<.35,"E stands the player on the crane platform: "+str(game.player.global_position))
	game.automation.refresh_target()
	expect(game.target.get("action")=="ride:operate","facing Operate: "+str(game.target.get("action")))

## Every trip's platform, hook block and empty spreader, where they wait, clear
## of a person on the pad by a head.
func clear_of_the_crane() -> void:
	var person:=StaticBody3D.new();var shape:=CollisionShape3D.new();var tall:=CylinderShape3D.new()
	tall.radius=crane.teleporter.RAMP[0][0];tall.height=1.8+HEAD_ROOM;shape.shape=tall;person.add_child(shape)
	person.collision_layer=1<<12;game.add_child(person);person.global_position=crane.teleporter.global_position+Vector3.UP*tall.height/2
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
