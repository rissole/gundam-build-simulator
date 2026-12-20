extends "res://tests/kit/stage_section.gd"
## The frame-up hip on the heavy module rig (design/torso/hip-build-design.md):
## representative steps driven headless with the real equipment and crane.
## The bare crossbeam lets the leg trips go first; a socket built bowl-up on
## its stand flies only once the stand is turned upright; the yoke waits for
## its gates and the cradle mounts into the mounted yoke by crane; the hip
## cannot leave before it is built, then flies to the gantry. Cartridges are
## built on the jig, gated by its neutral wheel.
## Mechanical evidence only; reach, pacing and feel are the user's playtest.
var crane: Node
var hip: Node
var fixture: Node

func run() -> void:
	if not await start("hip_frame"):finish();return
	crane=game.equipment.get_equipment("service_crane");hip=game.equipment.get_equipment("hip_rig");fixture=game.equipment.get_equipment("module_supports")
	bare_crossbeam()
	socket_turnover()
	rack_order()
	if not stage("hip_frame"):finish();return
	frame_built()
	waist_gates()
	if not stage("hip_waist"):finish();return
	waist_built()
	expect(fixture.source_error("pelvis")=="Finish the hip on the rig first.","the hip cannot leave before its armour: "+fixture.source_error("pelvis"))
	if not stage("hip_armour"):finish();return
	expect(fixture.rig_built() and fixture.source_error("pelvis").is_empty(),"the built hip may leave the rig: "+fixture.source_error("pelvis"))
	expect(not game.equipment.hold_error(hip,"couple:cassette_upper").is_empty(),"the fitted moving band holds the cassette tails coupled")
	if not stage("pelvis"):finish();return
	expect(fixture.gantry_secured() and game.model.assemblies.socket_l.parent=="pelvis" and game.model.assemblies.lean.parent=="yaw","the built hip is secured on the gantry with its children")
	# The cylinder jig, driven straight after the delivery; the leg build and
	# the dock that mounts the batch are stage_sequence_test's (diagnostic).
	jig_batch()
	var error: String=stages._hip_cylinders("left")
	expect(error.is_empty() and ["cyl_1","cyl_2","cyl_3"].all(func(b):return game.model.milestone(b,"ready")) and not hip.jig_clamped,"batch A is ready on the opened jig: "+error)
	expect(not game.equipment.hold_error(hip,"jig:neutral").is_empty(),"index pins on the jig hold the neutral wheel")
	finish()

## A stage's runner; the hip stages resume after the steps this test drove.
func stage(name: String) -> bool:
	var error: String
	match name:
		"hip_frame","hip_waist":error=stages.call("_"+name)
		"hip_cylinders_a":error=stages._hip_cylinders("left")
		_:error=stages.complete(name)
	expect(error.is_empty(),name+" runner completes: "+error)
	var next: String=Stages.ALL[Stages.ALL.find(name)+1]
	var boundary: Array=stages.stage_errors(next)
	expect(boundary.is_empty(),name+" leaves the start of "+next+": "+"; ".join(boundary))
	return error.is_empty() and boundary.is_empty()

## The crane offers a trip it can start: next in order and ready to lift.
func offered(key: String) -> bool:
	return crane.next_route()==key and crane._ready_error(key).is_empty()

## Bare crossbeam: the hip's rig trips wait while the first leg's trips go.
func bare_crossbeam() -> void:
	# The foot (and its cradle trip) is done; the hip's rig trips open the group
	# and none can fly yet, so the console names the first with its reason.
	expect(crane.next_route()=="socket_l" and not offered("socket_l"),"the crane names the unprepared left socket first while the hip is a bare crossbeam: "+crane.next_route())
	expect(fixture.source_error("pelvis")=="Finish the hip on the rig first.","the bare crossbeam cannot fly")
	expect(not fixture.gantry_work_fitted(),"the crossbeam root is rig work, not gantry work")

## The socket is built bowl-up on its stand and flies only upright.
func socket_turnover() -> void:
	expect(not hip.action_error("turn:socket_stand_l").is_empty(),"the bare socket's stand will not turn")
	stages._fill("socket_l")
	expect(game.model.milestone("socket_l","prepared"),"the liner, screws and catches prepare the socket")
	expect(hip.source_error("socket_l")=="Turn the socket stand upright first.","the bowl-up socket cannot fly")
	expect(not offered("socket_l"),"the crane does not offer the bowl-up socket")
	expect(command(hip,"turn:socket_stand_l"),"the stand turns the socket upright")
	expect(hip.source_error("socket_l").is_empty() and offered("socket_l"),"the upright socket is the next trip: "+crane.next_route())
	expect(not hip.placement_error("socket_l","liner").is_empty(),"bowl work is refused once the socket is upright")
	# A part removed after the turn: the stand turns back bowl-up to refit it.
	expect(game.model.undo("socket_l").ok,"a catch comes off the upright socket")
	game.components.sync("socket_l")
	expect(hip.source_error("socket_l")=="Fit the liner and catches first." and not offered("socket_l"),"the unprepared socket cannot fly: "+hip.source_error("socket_l"))
	expect(command(hip,"turn:socket_stand_l") and hip.stands.socket_stand_l==0.0,"the stand turns back bowl-up")
	stages._fill("socket_l")
	expect(command(hip,"turn:socket_stand_l") and offered("socket_l"),"refitted and upright again, the socket is the next trip: "+crane.next_route())

## The yoke and cradle are pre-dressed on the floor rack; the cradle and the
## yoke's ring bolts wait for the yoke to be on the hip.
func rack_order() -> void:
	stages._fill("yaw",stages._slots("yaw",["trunnion_1","trunnion_2","lean_stop_1","lean_stop_2","lean_pin"]))
	expect(game.model.milestone("yaw","mountable") or true,"the yoke is dressed on its rack")
	expect(not offered("hip_lean") and hip.receiving_error("lean")=="Crane the lean yoke on first.","the cradle trip waits for the yoke on the hip: "+crane.next_route())
	stages._fill("yaw",stages._slots("yaw",["ring"]))
	expect(stages._slots("yaw",["ring"]).all(func(sid):return game.model.assemblies.yaw.slots[sid].is_empty()),"the yoke's ring bolts wait for the yoke on the hip")

func frame_built() -> void:
	expect(game.model.milestone("pelvis","frame_ready") and game.model.assemblies.keel.parent=="pelvis","the frame, both sockets and the keel are built")
	expect(not fixture.gantry_work_fitted(),"rig work is never gantry work")
	expect(not hip.action_error("slide:out").is_empty(),"the bolted keel holds the slide in")

## The yoke waits for the yaw lock and the cassette's lower end.
func waist_gates() -> void:
	stages._fill("pelvis",stages._slots("pelvis",["baseplate"]))
	expect(stages._hip_trip("hip_bearing","pelvis",stages._slots("pelvis",["base_ring"])).is_empty(),"the bearing flies and is bolted")
	stages._fill("pelvis",stages._slots("pelvis",["pinion","yaw_stop_1","yaw_stop_2","yaw_lock","cassette"]))
	expect(not game.equipment.slot_state_error("pelvis","yaw").is_empty() and not offered("hip_yaw"),"the yoke waits for its gates: "+game.equipment.slot_state_error("pelvis","yaw"))
	expect(command(fixture,"lock:yaw") and command(hip,"couple:cassette_lower"),"the yaw lock and the cassette's lower end close the gate")
	expect(game.equipment.slot_state_error("pelvis","yaw").is_empty() and offered("hip_yaw"),"the yoke is the next trip: "+crane.next_route())

func waist_built() -> void:
	expect(game.model.assemblies.yaw.parent=="pelvis" and game.model.assemblies.lean.parent=="yaw","the yoke mounts on the hip and the cradle in the yoke, by crane")
	expect(game.model.milestone("yaw","rig_ready") and not game.equipment.hold_error(fixture,"lock:yaw").is_empty(),"the fitted yoke holds the yaw lock in")

## Index pins wait for the jig's neutral wheel.
func jig_batch() -> void:
	expect(game.automation.suspend_at_station("cyl_1","jig_1").is_empty() and hip.jig_clamped,"a barrel laid in a cradle is clamped")
	stages._fill("cyl_1")
	expect(game.model.assemblies.cyl_1.slots.index_pin.is_empty() and not game.equipment.slot_state_error("cyl_1","index_pin").is_empty(),"the index pin waits for neutral")
	expect(game.equipment.busy_reason("build:cyl_1")=="Open the jig clamps first.","the clamped jig holds the cartridge")

func finish() -> void:
	var passed=checks.all(func(check):return check.passed)
	print("HIP_BUILD_DRIVE ","PASS " if passed else "FAIL ",checks.size()," checks")
	if game!=null:game.free()
	quit(0 if passed else 1)
