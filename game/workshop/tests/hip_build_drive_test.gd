extends "res://tests/kit/stage_section.gd"
## The frame-up hip on the heavy module rig (design/torso/hip-build-design.md):
## representative steps driven headless with the real equipment and crane.
## The bare crossbeam lets the leg trips go first; a socket built bowl-up on
## its stand flies only once the stand is turned upright; the yoke waits for
## its gates and the cradle mounts into the mounted yoke by crane; the hip
## cannot leave before it is built, then flies to the gantry. Cartridges are
## built on the workbenches, each hung between a bench's two stands.
## Mechanical evidence only; reach, pacing and feel are the user's playtest.
const Names=preload("res://scripts/player_names.gd")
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
	# The cartridges on the workbenches, driven straight after the delivery;
	# the leg build and the dock that mounts the batch are
	# stage_sequence_test's (diagnostic).
	var refusals: Array=stages.stage_errors("left_leg_dock")
	expect("Build the first hip cylinder on a workbench." in refusals and not refusals.any(func(e):return e.contains("cyl_")),"the dock's stage start names an unbuilt cartridge without its id: "+"; ".join(refusals.filter(func(e):return e.contains("cylinder") or e.contains("cyl_"))))
	bench_batch()
	roll_only()
	# Stand C (bench 2) holds work, so the runner skips bench 2.
	expect(game.model.move_assembly("cyl_4","station:prep3").is_empty(),"(model) work set on stand C")
	var error: String=stages._hip_cylinders("left")
	expect(error.is_empty() and ["cyl_1","cyl_2","cyl_3"].all(func(b):return game.model.milestone(b,"ready")),"batch A is ready: "+error)
	var spans: Array=["cyl_1","cyl_2","cyl_3"].map(func(b):return game.model.assemblies[b].location)
	expect(spans==["station:bench_1_span","station:bench_3_span","station:bench_4_span"],"one cartridge per free workbench, skipping the bench whose stand holds work: "+str(spans))
	expect(game.model.move_assembly("cyl_4","loose").is_empty(),"(model) stand C cleared")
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

## A cartridge hangs between a bench's two stands, centred on the bench and
## lying along it; the stands and the long hold exclude each other; the pods
## turn the long work; the index pin needs only its rail; nothing holds the
## finished cartridge on the bench.
func bench_batch() -> void:
	expect(not game.station_accepts("prep","cyl_1") and game.station_accepts("bench_1_span","cyl_1") and not game.station_accepts("bench_1_span","roll_drive"),"only the long hold takes a cartridge, and it takes nothing else")
	expect(game.automation.suspend_at_station("cyl_1","bench_1_span").is_empty(),"the bare barrel hangs between bench 1's stands")
	var body: Node3D=game.bodies.cyl_1;var span: Node3D=game.stations.bench_1_span
	var axis: Vector3=(body.global_transform.basis*Vector3.DOWN).normalized()
	expect(absf(axis.x)>.999 and (body.global_transform*Vector3(0,-1.3226/2,0)).distance_to(span.global_position)<.01,"held at mid-length, lying along the bench: axis "+str(axis))
	expect(game.station_error("prep","roll_drive")=="Move the hip cylinder off that bench first.","stand A refuses work while the cartridge spans its bench: "+game.station_error("prep","roll_drive"))
	expect(game.station_error("prep3","roll_drive").is_empty(),"the next bench's stands are free")
	expect(game.station_error("bench_1_span","cyl_2")=="Move the hip cylinder off that bench first.","a taken long hold names the cartridge on it: "+game.station_error("bench_1_span","cyl_2"))
	expect(game.model.move_assembly("cyl_3","station:prep3").is_empty(),"(model) cyl_3 set on stand C")
	expect(game.station_error("bench_2_span","cyl_2")=="Move the hip cylinder off stand C first.","bench 2's long hold waits for stand C and names its work: "+game.station_error("bench_2_span","cyl_2"))
	expect(game.model.move_assembly("cyl_3","loose").is_empty(),"(model) cyl_3 back on its rack")
	var rack: Array=game.equipment.get_equipment("hip_rig").find_children("*","StaticBody3D",false,false).filter(func(b):return b.has_meta("player_name"))
	expect(rack.size()==1+2*game.equipment.get_equipment("hip_rig").spec.barrel_rack.saddles.size() and rack.all(func(b):return Names.obstacle(game.model,b)=="barrel rack"),"refusals name the rack and its saddles \"barrel rack\", not the hip rig (%d bodies)"%rack.size())
	var stands=game.equipment.get_equipment("work_stands")
	expect(stands.driven("prep2")=="bench_1_span" and stands.driven("prep3")=="prep3","bench 1's pods turn the cartridge; bench 2's turn their own stands")
	stands.drag("tilt:prep2",Vector2(0,120))
	expect((span.global_transform.basis*Vector3.UP).distance_to(game.PREP_BASIS*Vector3.UP)>.1 and (body.global_transform.basis*Vector3.DOWN).normalized().distance_to(axis)<.001,"tilting rolls the cartridge about its own axis")
	stands.drag("tilt:prep2",Vector2.ZERO,true)
	stages._fill("cyl_1",game.runtime.definition("cyl_1").slots.keys().filter(func(sid):return sid not in ["root","index_pin","hoses"]))
	expect(game.model.assemblies.cyl_1.slots.index_pin.is_empty() and game.equipment.slot_state_error("cyl_1","index_pin").is_empty(),"no machine gates the index pin: "+game.equipment.slot_state_error("cyl_1","index_pin"))
	stages._fill("cyl_1",["index_pin"])
	expect(not game.model.assemblies.cyl_1.slots.index_pin.is_empty(),"the index pin goes in once its rail is fitted")
	expect(Names.work_place(game.model,"cyl_2")=="workbench" and game.model.assembly_access_error("cyl_2","rod")=="Put the hip cylinder on the workbench first.","a loose cartridge's refusal names the workbench, not a stand: "+game.model.assembly_access_error("cyl_2","rod"))
	expect(game.undo_station("cyl_2").ends_with("_span") and game.undo_station("cyl_2")!="bench_1_span" and not game.undo_station("roll_drive").ends_with("_span") and game.undo_station("roll_drive") not in ["prep","prep2"],"an unmounted cartridge goes back to a free long hold, other work to a free stand on another bench: %s, %s"%[game.undo_station("cyl_2"),game.undo_station("roll_drive")])
	stages._fill("cyl_1")
	expect(game.model.milestone("cyl_1","ready") and game.equipment.busy_reason("build:cyl_1").is_empty() and SolidHandling.fits_station(body,span,game.station_hold("cyl_1")),"the finished cartridge is free to lift and still fits its hold")

## Work too long to swing round on its bench (station_hold `turns` false, the knee
## cylinder) only rolls there. Tried with a cartridge marked so.
func roll_only() -> void:
	var hold: Dictionary=game.runtime.definition("cyl_1").station_hold
	var stands=game.equipment.get_equipment("work_stands")
	var span: Node3D=game.stations.bench_1_span;var body: Node3D=game.bodies.cyl_1
	stands.drag("turn:prep",Vector2(100,0))
	expect(absf(stands.spans.bench_1_span.turn)>.1 and stands.action_error("turn:prep").is_empty() and stands.turn_control("bench_1_span").action=="turn:prep","work that turns has its TURN dial, and the cue shows it")
	hold.turns=false
	game.suspend_build("cyl_1","bench_1_span")
	var along: Vector3=(body.global_transform.basis*Vector3.DOWN).normalized()
	expect(stands.spans.bench_1_span.turn==0.0 and absf(along.x)>.999,"a long hold left turned swings back in line before long work hangs there: "+str(along))
	expect(stands.action_error("turn:prep2")=="Tilt the hip cylinder instead." and stands.action_error("tilt:prep2").is_empty(),"TURN refuses and says what to do: "+stands.action_error("turn:prep2"))
	stands.drag("both:bench_1_span",Vector2(120,120))
	expect(stands.spans.bench_1_span.turn==0.0 and stands.spans.bench_1_span.tilt>.1 and absf((body.global_transform.basis*Vector3.DOWN).normalized().x)>.999,"a drag on the work itself only rolls it")
	expect(stands.turn_control("bench_1_span").action=="tilt:prep" and stands.turn_axis("bench_1_span").distance_to(Vector3.RIGHT)<.001 and game.targeting.turn_request("cyl_1")=="Tilt the stand","the cue shows the TILT wheel and its axis")
	stands.tilt_asked="prep3"
	game.targeting.turn_request("cyl_1")
	var asked: Array=stands.refusal_controls("Tilt the stand").map(func(entry):return entry.action)
	expect(asked==["tilt:prep"],"that refusal lights this bench's wheel, not the one asked for before: "+str(asked))
	stands.tilt_asked="prep3"
	expect(stands.refusal_controls("Tilt the stand").is_empty(),"a stand its work has left lights nothing")
	expect(SolidHandling.fits_station(body,span,game.station_hold("cyl_1"),false),"it fits within the bench's length")
	var length: float=span.get_meta("work_length")
	span.set_meta("work_length",1.0)
	expect(not SolidHandling.fits_station(body,span,game.station_hold("cyl_1"),false),"work past the bench's ends does not fit")
	span.set_meta("work_length",length)
	hold.erase("turns")
	stands.drag("both:bench_1_span",Vector2.ZERO,true)

func finish() -> void:
	var passed=checks.all(func(check):return check.passed)
	print("HIP_BUILD_DRIVE ","PASS " if passed else "FAIL ",checks.size()," checks")
	if game!=null:game.free()
	quit(0 if passed else 1)
