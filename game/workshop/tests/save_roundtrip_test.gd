extends "res://tests/kit/harness.gd"
## Workshop save round trip from a fresh boot: manual saving, build state, machine
## stops, the player's position, pockets, the crane stopped mid-delivery and deletion of
## invalid files. Later stages: save_roundtrip_stages_test.
const Save = preload("res://scripts/workshop_save.gd")
const Stages = preload("res://scripts/build_stages.gd")
const Roundtrip = preload("res://tests/kit/save_roundtrip.gd")
# Per-process file: parallel runs (worktrees, --jobs) share one user:// folder.
var PATH := "user://save-roundtrip-test-%d.json" % OS.get_process_id()
func _initialize() -> void:call_deferred("run")
func run() -> void:
	Save.delete(PATH)
	var game = await boot_workshop("",8,{"save_path":PATH})
	expect(game.save.enabled() and not FileAccess.file_exists(PATH) and not game.save.unsaved(),"an opted-in fresh workshop writes nothing and has no unsaved changes")
	var fresh_crane = game.equipment.get_equipment("service_crane")
	# Nothing can go yet (sockets unprepared, foot frame unbuilt): the first waiting load, the left hip socket.
	expect(fresh_crane.task == fresh_crane.next_route() and fresh_crane.next_route() == "socket_l","a fresh start hangs the rig of the first waiting load: "+str(fresh_crane.task))
	expect(game.automation.suspend_at_station("roll_drive","prep4").is_empty() and game.automation.fill("roll_drive",2) == 2,"the roll actuator sits at a station with two fitted parts")
	await frames(2,false)
	expect(not FileAccess.file_exists(PATH) and game.save.unsaved(),"setting a component does not save; it is an unsaved change")
	var mobile = game.equipment.get_equipment("mobile_platform")
	mobile.drive(Vector2(0,-1),.05);mobile.drive(Vector2(1,0),.05);mobile.halt()
	expect(not mobile.position.is_equal_approx(AssemblyRuntime.vec(mobile.spec.parking)),"free-driven platform stops at an arbitrary position before saving")
	expect(game.save.save_now().is_empty() and FileAccess.file_exists(PATH) and not game.save.unsaved(),"Save writes the workshop")
	var stands = game.equipment.get_equipment("work_stands")
	stands.drag("turn:prep4",Vector2(100,0))
	expect(not game.save.unsaved() and not game.save.snapshot().equipment.has("work_stands"),"Work angles stay transient without changing the machine schema")
	var jig = game.equipment.get_equipment("foot_jig")
	var jogged: String = Stages.new(game).jog(jig,"prop+")
	expect(jogged.is_empty() and jig.prop_stop() == "prep","the empty foot jig core prop jogs past the pin line to PREP: "+jogged+" "+jig.prop_stop())
	# The clamp beams' lever was let go part way up (supplied: the empty, open
	# cradle with its toe carriage stowed).
	var beams_state: Dictionary = jig.capture()
	beams_state.carriage = float(jig.spec.carriage.offsets.stow)
	jig.apply(beams_state)
	# The beams rise only once the foot has left the cradle: handed to the
	# raised sole support (supplied).
	var sole = game.equipment.get_equipment("foot_carrier")
	var raised: Dictionary = sole.capture()
	raised.park = 0.0
	sole.apply(raised)
	var handed: String = sole.take_from("foot_jig")
	expect(handed.is_empty() and not jig.foot_on_jig() and jig.action_error("beams+").is_empty(),"supplied: the foot stands on the raised sole support, and the beams may go up: "+handed+jig.action_error("beams+"))
	Stages.new(game).jog(jig,"beams+",34)
	jig.set_jog("")
	var tipped: float = jig.beams_deg
	expect(tipped > 20.0 and tipped < 70.0 and jig.beams_stop() == "between" and not jig.moving,"the clamp beams stop part way up when their lever is let go: %.2f°" % tipped)
	await frames(2)
	expect(Stages.new(game).gantry_front("lower",true).is_empty(),"player opens lower front before the snapshot")
	var lift = game.equipment.get_equipment("left_lift")
	var lift_rest: String = JSON.stringify(lift.capture())
	# Ride the lift: a mid-ride save stands the player back on the deck at its stop.
	game.player.global_position = lift.deck.global_position+Vector3.UP*.4
	game.player.rotation.y = .7
	game.camera.rotation.x = -.3
	await frames(30)
	var pose: Transform3D = game.player.global_transform
	expect(lift.rider() != null,"the player stands on the left lift deck")
	expect(lift.request("up").is_empty() and lift.moving,"the left lift starts moving")
	expect(game.automation.fill("roll_drive",1) == 1,"a part is fitted while the lift moves")
	await frames(2,false)
	var undone: Dictionary = game.model.undo("roll_drive")
	game.components.sync("roll_drive")
	expect(undone.ok,"an undo is saved like any other change")
	await frames(2,false)
	await frames(20)
	expect(lift.moving and lift.rider() != null and game.player.global_position.y > pose.origin.y+.05,"the lift is still carrying the player up when the save is written: moving="+str(lift.moving)+" riding="+str(lift.rider() != null)+" rise="+str(game.player.global_position.y-pose.origin.y))
	var pocket_kind: String = ""
	for item in game.model.items.values():
		if item.location == "bin" and game.model.definitions.parts[item.kind].carry_class == "pocket":
			pocket_kind = item.kind
			break
	var stocked: Dictionary = game.model.stock_pocket(pocket_kind)
	var pocket_index: int = game.model.pocket_for(pocket_kind)
	var pocket_count: int = game.model.pocket_size(pocket_index)
	expect(stocked.ok and pocket_count > 0 and game.save.unsaved(),"filling a pocket is an unsaved change")
	expect(game.save.save_now().is_empty(),"Save writes mid-ride")
	var file: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(PATH))
	expect(JSON.stringify(Save.coerce(file.equipment.left_lift,lift.capture())) == lift_rest,"a moving machine is saved at its last stop")
	expect(file.equipment.has("service_crane") and file.equipment.service_crane.station == "park","the parked crane is saved")
	expect(file.equipment.workshop_access.version==2 and not file.equipment.workshop_access.has("mode") and file.equipment.workshop_access.channels.rear.value==1 and file.equipment.workshop_access.channels["20.6"].value==0,"save keeps independent fronts in version 2")
	# Compare the other poses in their saved frames. Work angles reset on reload.
	stands.drag("turn:prep4",Vector2.ZERO,true)
	var saved: Dictionary = Roundtrip.state(game)
	game.free()
	await frames(2)
	var loaded = await boot_workshop("",8,{"save_path":PATH})
	expect(loaded.bodies.roll_drive.get_parent()==loaded.stations.prep4 and loaded.stations.prep4.basis.is_equal_approx(loaded.PREP_BASIS),"Stand D keeps its build and reloads at zero angles")
	var differences: Array[String] = Roundtrip.differences(saved,Roundtrip.state(loaded))
	expect(differences.is_empty(),"the reload matches the saved workshop: "+"; ".join(differences))
	expect(loaded.player.global_position.distance_to(pose.origin) < .05 and is_equal_approx(loaded.player.rotation.y,.7) and is_equal_approx(loaded.camera.rotation.x,-.3) and not loaded.save.unsaved(),"the player reloads on the deck at the lift's last stop, looking the same way, with nothing unsaved")
	var crane = loaded.equipment.get_equipment("service_crane")
	expect(crane.station == "park" and crane.attached_count() == 0,"the crane reloads parked with its ends stowed")
	var cradle = loaded.equipment.get_equipment("foot_jig")
	var beam: Node3D = cradle.solids.filter(func(body):return body.name == "ClampBeamCollision")[0]
	expect(cradle.beams_deg == tipped and cradle.beams.transform.is_equal_approx(cradle.tip_transform(tipped)) and beam.global_position.y > 1.5 and not cradle.moving,"the clamp beams reload part way up, drawn and solid there: %.2f°, beam centre %.2f m up" % [cradle.beams_deg,beam.global_position.y])
	expect(loaded.model.integrity_errors().is_empty() and loaded.model.held_item().is_empty() and loaded.held_build().is_empty() and loaded.model.pocket_for(pocket_kind) == pocket_index and loaded.model.pocket_size(pocket_index) == pocket_count and loaded.model.selected_pocket == pocket_index,"the reload is valid with empty hands and the same pockets")
	expect(Save.notice.begins_with("Restored"),"the pause menu notice reports the restore")
	# Invalid files are deleted before anything live changes.
	var good: String = FileAccess.get_file_as_string(PATH)
	var before: String = JSON.stringify(loaded.save.normalised_model())
	var wrong_format: Dictionary = JSON.parse_string(good)
	wrong_format.format = 999
	var unknown: Dictionary = JSON.parse_string(good)
	unknown.model.items["ghost"] = unknown.model.items.values()[0]
	var renamed: Dictionary = JSON.parse_string(good)
	renamed.equipment.left_lift["renamed"] = 1
	var old_access: Dictionary = JSON.parse_string(good)
	old_access.equipment.workshop_access.version=1
	old_access.equipment.workshop_access.mode="work"
	# The Foot cradle's state from before its clamp beams tipped up (shape 1).
	var old_cradle: Dictionary = JSON.parse_string(good)
	old_cradle.equipment.foot_jig.version = 1
	old_cradle.equipment.foot_jig.erase("beams_deg")
	for case in [["old foot cradle shape",JSON.stringify(old_cradle)],["old access version",JSON.stringify(old_access)],["truncated JSON",good.substr(0,good.length()/2)],["wrong format",JSON.stringify(wrong_format)],["unknown identity",JSON.stringify(unknown)],["changed machine fields",JSON.stringify(renamed)]]:
		var out = FileAccess.open(PATH,FileAccess.WRITE)
		out.store_string(case[1])
		out.close()
		Save.notice = ""
		expect(not loaded.save.load_saved() and not FileAccess.file_exists(PATH) and Save.notice.begins_with("Your saved workshop") and JSON.stringify(loaded.save.normalised_model()) == before,"discarded without changes: "+case[0])
	# A save mid-delivery keeps the crane stopped where it was, its load hanging.
	# The first trip that can go: the left hip socket, prepared and turned upright on its stand.
	var runner = Stages.new(loaded)
	runner._fill("socket_l")
	expect(runner.command(loaded.equipment.get_equipment("hip_rig"),"turn:socket_stand_l").is_empty() and crane.next_route() == "socket_l" and runner.command(crane,"pickup").is_empty() and runner.command(crane,"down").is_empty(),"the crane is down over the left socket: "+crane.next_route())
	runner.supply_rig(crane,true)
	expect(crane.request("up").is_empty(),"the crane starts lifting the socket")
	for tick in range(200):
		if not crane.moving or crane.progress >= .5:break
		loaded.equipment.get_equipment("workshop_access").physics(.1)
		crane.physics(.1)
	expect(crane.moving and loaded.model.assemblies.socket_l.location == "support:crane_rigging","the socket hangs on the moving crane")
	expect(loaded.save.save_now().is_empty(),"Save writes mid-delivery")
	var lifted: Dictionary = Roundtrip.state(loaded)
	var progress: float = crane.progress
	loaded.free()
	await frames(2)
	var resumed = await boot_workshop("",8,{"save_path":PATH})
	differences = Roundtrip.differences(lifted,Roundtrip.state(resumed))
	expect(differences.is_empty(),"the mid-delivery reload matches: "+"; ".join(differences))
	var halted = resumed.equipment.get_equipment("service_crane")
	expect(not halted.moving and halted.station == "source" and halted.motion == "up" and is_equal_approx(halted.progress,progress) and halted.attached_count() == halted.required_ends,"the crane reloads stopped mid-lift with its ends attached")
	expect(halted.request("resume").is_empty() and halted.moving,"Resume continues the lift")
	resumed.free()
	Save.delete(PATH)
	var passed = checks.all(func(c):return c.passed)
	print("SAVE_ROUNDTRIP ","PASS " if passed else "FAIL ",checks.size()," checks")
	quit(0 if passed else 1)
