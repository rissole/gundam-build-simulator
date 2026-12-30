extends "res://tests/kit/crane_ride_section.gd"
## The crane teleporter's one control always brings the player back to the crane
## platform (playtest 2026-12-24: the leg was picked up, the player jumped off
## and could not reach the crane again). The hip's trip is left at every phase,
## live and through a save: the console then stands the player on the platform
## with the hook and load exactly where they hung, and held keys still drive it
## on. Also what the player holds, and what may stand in the way. Mechanical:
## the player is staged at the console and the hook is placed between phases;
## crane_teleport_input_test walks and flies.
const Save=preload("res://scripts/workshop_save.gd")
const Names=preload("res://scripts/player_names.gd")
const AWAY := Vector3(5.5,.02,26.5)

func run() -> void:
	summary_label="CRANE_TELEPORT"
	evidence="res://verification/crane-teleport.json"
	evidence_scope="mechanical: the crane teleporter's teleport at every phase of the hip's trip, live and reloaded; staged player, placed hook"
	if not await start("pelvis"):finish();return
	bind();driver=PlayerDriver.new(game)
	guided_saves()
	await in_the_way()
	await parked()
	await what_the_player_holds()
	if await hip_trip():await next_trip()
	finish()

## Steps off to the floor away from the crane, then uses the console. `again`
## first reloads the crane from a save of that moment.
func back(when: String, again: bool = false) -> void:
	when+=" (reloaded)" if again else ""
	driver.stage_pose("off the platform",AWAY);await frames(3)
	expect(not ride.controls_ui.is_open and ride.rider()==null,when+": the drive lets go of a player who left")
	var error: String="; ".join(crane.validate(crane.capture()))
	expect(error.is_empty(),when+": the moment saves: "+error)
	if again:
		var saved: Dictionary=crane.capture()
		crane.apply(Save.coerce(JSON.parse_string(JSON.stringify(saved)),saved));await frames(2)
	var beam: Transform3D=crane._beam_pose();var hung: Transform3D=crane.load_body.global_transform
	await frames(6)
	expect(crane._beam_pose().is_equal_approx(beam) and crane.load_body.global_transform.is_equal_approx(hung),when+": nothing moves with nobody aboard")
	if ride.out_of_reach():
		var cues: Array=_cue_entries().map(func(entry):return entry.node)
		expect(cues.has(crane.console_node) and not cues.any(func(node):return node in [ride.operate_cap,ride.magnets_cap,ride.upper_cap]),when+": the manual cues the console, no cap in the air: "+str(cues))
	error=await teleport_to_crane()
	expect(error.is_empty() and ride.rider()!=null and game.player.global_position.distance_to(ride._deck_world())<.35,when+": the console brings the player aboard: "+error)
	expect(crane._beam_pose().is_equal_approx(beam) and crane.load_body.global_transform.is_equal_approx(hung),when+": the hook and load stay exactly where they hung")
	game.automation.refresh_target()
	expect(game.target.get("action")=="ride:operate" and game.targeting.offered_key=="E",when+": the player faces Operate: "+str(game.target.get("action")))
	driver.tap(KEY_E);await frames(2)
	expect(ride.controls_ui.is_open,when+": E there takes the hook controls")

## Leaves and returns, then the same again through a save.
func back_twice(when: String) -> void:
	await back(when);await back(when,true)

## Skips most of the travel a held key is playing: its middle is the ride tests'.
func skip(mover: Node) -> void:
	if mover==ride:ride.weight=maxf(ride.weight,.9)
	else:crane.progress=maxf(crane.progress,.9)

func hold_until(code: Key, until: Callable, limit: int = 900) -> bool:
	driver.key(code)
	for tick in limit:
		if until.call():break
		await frames(1)
	driver.key(code,false);await frames(2)
	return until.call()

## Places the hook, or the hung load, as a flight there would leave it.
func place(at: Vector3) -> void:
	if crane._crane_owned():ride.load_frame.origin=at
	else:ride.hook=at
	ride.velocity=Vector3.ZERO;crane._refresh();ride._pose()
	driver.stage_pose("aboard",ride._deck_world()+Vector3(0,.02,0));await frames(3)
	if not ride.controls_ui.is_open:ride.request("operate")

func parked() -> void:
	expect(crane.station=="park" and ride.phase=="","the crane starts parked")
	var error: String=await teleport_to_crane()
	expect(error.is_empty() and ride.rider()!=null and ride.phase=="fly" and crane.task=="pelvis","from the parking bay, the console brings the platform and the player together at once: "+error)
	expect(ride._deck_world().distance_to(ride._boarding(ride.route()))<.02,"the platform rests on the hip's boarding spot")
	# Aboard at the console, the same press changes nothing.
	var beam: Transform3D=crane._beam_pose()
	ride.teleport();await frames(3)
	expect(ride.rider()!=null and crane._beam_pose().is_equal_approx(beam),"already aboard, the player stays aboard and the hook stays")

func hip_trip() -> bool:
	# The hip's load path has no upend: its second leg stands in for an arm's,
	# so the held lift phase is left and resumed too.
	ride.spec.routes.pelvis["lift_through"]=2
	ride.request("operate")
	await hold_until(KEY_SPACE,func():return ride._deck_world().y>2.5)
	await back_twice("flying empty")
	await place(ride._pickup_beam().origin+Vector3.UP*.7)
	await hold_until(KEY_C,func():return ride.phase=="dock" and ride.weight>.3)
	expect(ride.phase=="dock","the snap onto the lifting points is under way")
	await back("half way through the pickup snap")
	await hold_until(KEY_C,func():return ride.phase=="dock" and ride.weight>.6)
	await back("later in the pickup snap",true)
	await hold_until(KEY_C,func():return ride.docked())
	expect(ride.docked(),"held C still seats the spreader: "+ride.blocked_reason)
	await back_twice("seated on the lifting points")
	expect(ride.request("magnets").is_empty() and crane.attached_count()==crane.required_ends,"the magnets engage")
	await back_twice("magnets engaged, not lifted")
	await hold_until(KEY_SPACE,func():return ride.held_motion=="up" and crane.progress>.3)
	expect(crane.motion=="up","the lift off the rig is under way")
	await back_twice("half way through the lift")
	skip(crane)
	await hold_until(KEY_SPACE,func():return ride.phase=="lift" and ride.weight>.3)
	expect(ride.phase=="lift","held Space plays the lift on: "+ride.phase+" "+ride.blocked_reason+crane.blocked_reason)
	await back_twice("half way through the turn")
	skip(ride)
	await hold_until(KEY_SPACE,func():return ride.phase=="fly")
	expect(ride.carrying() and ride.phase=="fly","held Space lifts the hip into free flight: "+ride.blocked_reason)
	await back_twice("loaded in flight, upper gantry closed")
	# The core of the report: nothing on the floor could bring the player back.
	expect(not crane.request("pickup").is_empty() and crane._crane_owned(),"the hip still hangs on the magnets")
	expect(stages.gantry_front("upper",true).is_empty(),"the upper gantry opens")
	await place(crane.route[crane.route.size()-3].origin)
	expect(ride.in_landing_zone(),"the hip hangs in its landing zone")
	await place(crane.route[crane.route.size()-3].origin+Vector3(.4,.3,0))
	await hold_until(KEY_C,func():return ride.phase=="approach" and ride.weight>.3)
	expect(ride.phase=="approach","the landing snap is under way: "+ride.blocked_reason)
	await back_twice("half way through the landing snap")
	await hold_until(KEY_C,func():return crane.motion=="down" and crane.progress>.3)
	expect(crane.motion=="down","the final approach is under way: "+ride.blocked_reason+crane.blocked_reason)
	await back_twice("half way down onto the seat")
	# Loaded from a save aboard, Operate alone takes the same descent on.
	crane.apply(crane.capture());await frames(2)
	expect(ride.rider()!=null and ride.request("operate").is_empty(),"a player reloaded aboard takes the controls")
	skip(crane)
	await hold_until(KEY_C,func():return crane._installed() and crane.motion.is_empty())
	expect(crane._installed(),"held C lands the hip: "+ride.blocked_reason+" "+crane.blocked_reason)
	await back_twice("landed, magnets on")
	expect(ride.request("magnets").is_empty() and crane.attached_count()==0,"the magnets let the landed hip go")
	return crane._installed()

## Released on the hip, the next trip needs another spreader: the crane goes
## straight to its boarding spot.
func next_trip() -> void:
	var next: String=ride.trip()
	expect(next!="pelvis" and ride.ridden(next),"the console serves the trip after the hip: "+next)
	var error: String=await teleport_to_crane()
	expect(error.is_empty() and crane.task==next and ride.rider()!=null and ride._deck_world().distance_to(ride._boarding(ride.route()))<.02,"the next trip's platform and rider wait beside the console: "+error+" "+crane.task)
	expect(crane.rig_size.is_equal_approx(crane.spreader_bounds(crane.config).size),"with the next trip's spreader")
	rig_clear("on the next trip")
	expect(game.model.assemblies.pelvis.location=="support:pelvis_gantry","the hip stays on its gantry")

func in_the_way() -> void:
	var spot: Vector3=ride._boarding(ride.spec.routes.pelvis)
	var platform=game.equipment.get_equipment("mobile_platform");var home: Transform3D=platform.global_transform
	platform.global_position=Vector3(spot.x,home.origin.y,spot.z);await frames(3)
	var error: String=await teleport_to_crane()
	expect(error=="Move the mobile platform" and ride.rider()==null and ride.phase=="","a mobile platform on the boarding spot refuses, by name: "+error)
	platform.global_transform=home;await frames(3)
	var part: Node3D=loose_part(spot+Vector3(0,.4,0));await frames(20)
	error=await teleport_to_crane()
	var named: String=Names.brief(Names.part(game.model,game.model.items[part.uid].kind))
	expect(error=="Move the "+named and ride.rider()==null,"so does a part lying there, the %s: %s"%[named,error])
	clear_part(part);await frames(3)

func loose_part(at: Vector3) -> Node3D:
	var uid: String=game.model.find_item("rail_outer" if game.model.definitions.parts.has("rail_outer") else heavy_kind(),"bin")
	game.model.set_item_location(uid,"loose");game._spawn_loose(uid)
	var part: Node3D=game.loose[uid];part.global_position=at;part.linear_velocity=Vector3.ZERO
	return part

func clear_part(part: Node3D) -> void:
	game.loose.erase(part.uid);game.model.set_item_location(part.uid,"bin");part.free()

## A hand-carried kind that still waits in its bin.
func heavy_kind() -> String:
	for kind in game.model.definitions.parts:
		var spec: Dictionary=game.model.definitions.parts[kind]
		if spec.get("carry_class","") not in ["pocket","equipment"] and not game.model.find_item(kind,"bin").is_empty():return kind
	return ""

## Hands, pockets, a crouch, a rope and keys held on the way in.
func what_the_player_holds() -> void:
	ride.request("operate")
	await place(ride.hook+Vector3.UP*4.0)
	driver.stage_pose("off the platform",AWAY);await frames(3)
	var pockets: Array=game.model.pockets.duplicate()
	var kind: String=heavy_kind()
	game.components.collect(kind);await frames(10)
	var held: Node3D=game.components.held_body
	expect(is_instance_valid(held) and held.held,"the player carries a "+kind)
	game.player_controller.crouch_on=true;await frames(5)
	expect(game.crouched,"and crouches")
	# Walks up with W held, as a player does, and presses E.
	await driver.aim_at_teleporter()
	driver.key(KEY_W);await driver.press_teleporter();await frames(20)
	expect(ride.rider()!=null and game.player.global_position.distance_to(ride._deck_world())<.35,"W still held from the walk does not walk the player off the platform: "+str(game.player.global_position-ride._deck_world()))
	driver.key(KEY_W,false);await frames(2)
	expect(not game.crouched and not game.player_controller.crouch_on and absf(game.camera.position.y-1.63)<.01,"the player arrives standing")
	expect(game.components.held_body==held and held.held and held.global_position.distance_to(game.camera.global_position)<2.0,"the "+kind+" is still in the player's hands: "+str(held.global_position.distance_to(game.camera.global_position)))
	expect(game.model.pockets==pockets,"the pockets are untouched")
	driver.key(KEY_W);await frames(4);driver.key(KEY_W,false)
	expect(game.player.global_position.distance_to(ride._deck_world())>.05,"a fresh press walks as usual")
	# Put down on the platform, the part does not keep the next arrival off it.
	game.drop_selected();await frames(10)
	expect(game.components.held_body==null,"the "+kind+" is put down")
	held.global_position=ride._deck_world()+Vector3(0,.3,0);held.linear_velocity=Vector3.ZERO
	driver.stage_pose("off the platform",AWAY);await frames(30)
	var error: String=await teleport_to_crane();await frames(10)
	expect(error.is_empty() and ride.rider()!=null,"a part lying on the platform leaves room for the player: "+error)
	clear_part(held)
	var rope=game.equipment.get_equipment("rope_access");var id: String=rope.stations.keys()[0]
	rope.attachment=id;rope.hanging=true;rope.ropes[id]={"deployed":true,"length":8.0}
	game.player.global_position=rope.anchor(id)-Vector3(0,8.0+rope.HARNESS,0);await frames(2)
	ride.teleport();await frames(5)
	expect(not rope.attached() and not rope.hanging and ride.rider()!=null,"off a rope, the player stands on the platform unclipped")
	expect(rope.validate(rope.capture(),null,{"player":[]}).is_empty(),"the rope is left as an unclip leaves it")
	ride.controls_ui.shut();ride.end_flight();await frames(3)

func _stage_load(id: String, location: String) -> void:
	if game.model.items.has(id):game.model.set_item_location(id,location)
	else:game.model.assemblies[id].location = location

## Stage each authored turning load on its magnets without advancing the
## manual. Round-trip the crane while the model still owns the same load.
func guided_saves() -> void:
	var parked_state: Dictionary = crane.capture()
	var trips := 0
	for key in ride.spec.routes:
		if ride.spec.routes[key].get("lift_through",1) <= 1:continue
		trips += 1
		crane._select_route(key)
		var record: Dictionary = crane._record()
		var location: String = record.location
		_stage_load(crane.uid,"support:"+crane.support)
		crane.station = "source"
		for i in crane.required_ends:
			var point: String = crane.POINT_IDS[i]
			var end: String = crane.config.spec.get("point_ends",{}).get(point,crane.END_IDS[i])
			crane.endpoints[end] = {"state":"attached","point":point}
		for moment in [0.0,.23,.5,.78,.999]:
			ride.phase = "lift"
			ride.weight = moment
			var pose: Transform3D = ride.load_pose()
			var saved: Dictionary = JSON.parse_string(JSON.stringify(crane.capture()))
			var label := "%s at %s" % [key,moment]
			for stale in [false,true]:
				if stale:saved.ride.lift = 1.5
				var errors: Array = crane.validate(saved)
				expect(errors.is_empty(),label+" saves "+str(errors))
				ride.phase = ""
				crane.apply(saved)
				expect(ride.phase=="lift" and is_equal_approx(ride.weight,moment) and ride.load_pose().is_equal_approx(pose),label+" resumes in place, stale "+str(stale))
		_stage_load(crane.uid,location)
	expect(trips>0,"tested guided trips")
	crane.apply(parked_state)
