extends "res://tests/chamber_bed_test.gd"
## The first chamber's cooling jacket and copper liner by real input, the flare and its rings supplied:
## each from its shelf in aisle 8, upside down onto the low bed for its seals, then into the chamber.
## The jacket goes in between the ring's teeth, is turned home by hand and locked. Half turned and
## finished, it is there again after a load.
const FIRST := "booster_chamber_1"
const Target = preload("res://scripts/rig_target.gd")
var machine: Node

func work_on(id: String) -> void:
	build = id
	station = "chamber_bed_rest"
	bench = {"title":"the low bed","z1":SOUTH}

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_chambers"))
	machine = game.equipment.get_equipment("chamber_build")
	var pages: Array = game.runtime.definition(FIRST).manual
	var error: String = Stages.new(game).fill_whole(FIRST,pages[0].slots+pages[1].slots)
	game.refresh_assembly_collision(FIRST)
	await frames(6)
	expect(error.is_empty(),"setup: "+error)
	var said: String = game.equipment.get_equipment("work_stands").send("chamber_bed_rest")
	expect(said == "Use the low bed","a workbench sends the jacket to the bed: "+said)
	await liner_early()
	if await sealed("booster_jacket_1") and await seated("booster_jacket_1","jacket",2):
		await locks_refused()
		await turned_home()
		if await locked() and await sealed("booster_liner_1") and await seated("booster_liner_1","liner",3):
			expect(game.model.milestone(FIRST,"lined") and tracked() == ["booster_swirler_1",0],"the first chamber is lined: "+str(tracked()))
			await kept("the finished chamber")
			await swapped_with_jacket()
	expect(game.model.integrity_errors().is_empty(),"every piece is in one place: "+str(game.model.integrity_errors()))
	finish("CHAMBER_JACKET")

## The bed takes a liner before the jacket is on. Then the jacket is refused there, and the liner is
## what is lit, once the jacket is out of the hands, until it is off the bed.
func liner_early() -> void:
	if not await hung("booster_liner_2"):return
	var lit_up := func() -> Array:return game.manual_placement_guidance.placements().map(func(place):return place.get("pickup",""))
	expect(tracked() == ["booster_jacket_1",0] and lit_up.call() == ["booster_liner_2"],"the liner on the bed is lit, to be taken off: "+str(lit_up.call()))
	if not await jacket_in_hand("booster_jacket_1"):return
	await to_hold()
	game.hud.toast_time = 0
	click();await frames(3)
	expect(at("booster_jacket_1") == "held" and toast() == "Stand is taken" and game.manual_placement_guidance.placements() == [{"home":"booster_jacket_1","build":"booster_jacket_1"}],"the bed is taken, and the jacket's shelf lit: '%s' %s"%[toast(),game.manual_placement_guidance.placements()])
	await put_aside()
	expect(lit_up.call() == ["booster_liner_2"],"the hands empty, the liner is lit: "+str(lit_up.call()))
	build = "booster_liner_2"
	if await grasped():await put_aside()
	expect(lit_up.call() == ["booster_jacket_1"],"with the liner off, the jacket is lit again: "+str(lit_up.call()))
	# Setup only: both back on their shelves for what follows.
	for id in ["booster_jacket_1","booster_liner_2"]:game.components.place_at_home(id)
	await frames(6)

## The second jacket in the hands goes into the finished second chamber with the rest.
func swapped_with_jacket() -> void:
	var error: String = Stages.new(game)._booster_whole(0)
	game.refresh_assembly_collision(FIRST)
	await frames(6)
	expect(error.is_empty() and game.model.milestone(FIRST,"ready"),"setup: the first chamber is built: "+error)
	if not await jacket_in_hand("booster_jacket_2"):return
	var flare: Node3D = game.runtime.node("booster_chamber_2")
	await aim("beside the low bed, facing the second flare",flare.global_position+Vector3.UP*.29,Vector3(flare.global_position.x,.025,SOUTH+.45))
	await aim("beside the low bed, at its neck",machine._entries("swap:booster_chamber_2")[0].point,Vector3(flare.global_position.x,.025,SOUTH+.45))
	expect(aimed("equipment","action","swap:booster_chamber_2"),"the swap is offered with a jacket in the hands: "+told()+" "+shown().replace("\n"," | "))
	driver.tap(KEY_E);await frames(6)
	expect(game.model.milestone("booster_chamber_2","ready") and game.model.assemblies["booster_jacket_2"].parent == "booster_chamber_2" and not game.model.hands_occupied(),"the jacket in the hands goes in with the rest: "+at("booster_jacket_2")+" "+toast())

## What the hands hold, down on the floor away from the bed.
func put_aside() -> void:
	driver.look_angles(PI,0.0)
	await caught_up(game.bodies[build])
	driver.tap(KEY_Q);await frames(30)
	expect(at(build) == "loose" and game.bodies[build].global_position.z > SOUTH+.6,"Q puts "+build+" down behind: %s %s"%[at(build),game.bodies[build].global_position])

## `id` off its shelf and into the hands.
func jacket_in_hand(id: String) -> bool:
	var point := middle(id)
	await aim("in the aisle, at "+id,point,Vector3(point.x+1.35,.025,point.z))
	driver.tap(KEY_E);await frames(3)
	build = id
	expect(at(id) == "held","E takes it: "+at(id)+" "+toast())
	return at(id) == "held"

func filled_slot(sid: String) -> bool:return filled(FIRST,sid)

## `id` from its shelf onto the bed, wide end down, and its seals stretched on from the floor.
func sealed(id: String) -> bool:
	expect(tracked() == [id,0],"the manual asks for "+id+": "+str(tracked()))
	expect(game.manual_placement_guidance.placements().any(func(place):return place.get("pickup","") == id),id+" is lit on its shelf")
	if not await hung(id):return false
	var up: float = game.bodies[id].global_basis.y.y
	var foot: float = (game.bodies[id].global_transform*preload("res://scripts/solid_handling.gd").bounds(game.bodies[id])).position.y
	expect(up < -.999 and foot > .299 and foot < .304,id+" stands upside down on the bed's deck: %.3f at %.4f"%[up,foot])
	for sid in game.runtime.definition(id).manual[0].slots:
		if not await taken(sid) or (await placed([sid])).is_empty():return false
	expect(page_done(id,0),"its seals are on: "+id)
	return await grasped()

func seated(id: String, sid: String, page: int) -> bool:
	expect(tracked() == [FIRST,page],"the manual asks for "+sid+": "+str(tracked()))
	var point: Vector3 = game.mount_point(sid,FIRST,id)
	await aim("beside the low bed, holding "+id,point,Vector3(point.x,.025,SOUTH+.6))
	await caught_up(game.bodies[id])
	expect(aimed("mount","mount",sid) and target().owner == FIRST and game.ghost.visible,"its place in the chamber shows: "+told())
	click();await frames(4)
	expect(filled_slot(sid) and game.model.assemblies[id].parent == FIRST,"a click lowers it in: "+told()+" "+toast())
	build = FIRST
	return filled_slot(sid)

func angle() -> float:
	var jacket: Node3D = game.runtime.node("booster_jacket_1")
	return rad_to_deg(jacket.basis.get_euler().y)

func locks_refused() -> void:
	expect(absf(angle()+30.0) < .01,"it goes in 30 degrees short of home: %.2f"%angle())
	var lock: String = machine.chambers[FIRST].spec.locks[0]
	if not await taken(lock):return
	var point: Vector3 = game.components.slot_point(FIRST,lock)
	await aim("beside the low bed, at a lock screw's hole",point,Vector3(point.x-.2,.025,NORTH-.45))
	game.hud.toast_time = 0
	click();await frames(2)
	expect(not filled_slot(lock) and toast() == "Turn the cooling jacket","no lock screw before the turn: '%s' %s"%[toast(),told()])

func lit(ready: bool) -> bool:
	var color: Color = machine.ghost.material.get_shader_parameter("glow_color")
	return machine.ghost.is_visible_in_tree() and color.is_equal_approx(Target.GHOST_READY_COLOR if ready else Target.GHOST_COLOR)

## Degrees from the rim's point nearest the player round to the last arrowhead, the way the jacket turns.
func way_left() -> float:
	var frame: Transform3D = game.runtime.node(FIRST).global_transform.affine_inverse()
	var last: Vector3 = frame*machine.ghost.get_child(-1).global_position
	var eye: Vector3 = frame*game.camera.global_position
	return rad_to_deg(wrapf(atan2(last.x,last.z)-atan2(eye.x,eye.z),-PI,PI))

func grip(z: float) -> bool:
	var x: float = game.runtime.node(FIRST).global_position.x
	await aim("beside the low bed, at the jacket's rim",machine._entries("turn:"+FIRST)[0].point,Vector3(x,.025,z))
	driver.look(machine._entries("turn:"+FIRST)[0].point)
	await frames(2)
	return aimed("equipment","action","turn:"+FIRST)

func pull(to: float) -> void:
	var state: Dictionary = machine.chambers[FIRST]
	driver.click();await frames(1)
	for tick in 60:
		if state.turn >= to:break
		var frame: Transform3D = game.runtime.node(FIRST).global_transform
		var tangent := frame.basis.y.cross((game.camera.global_position-frame.origin).slide(frame.basis.y).normalized())
		var event := InputEventMouseMotion.new()
		event.relative = Vector2(tangent.dot(game.camera.global_basis.x),-tangent.dot(game.camera.global_basis.y)).normalized()*8
		game.automation.send(event)
		await frames(1)

func turned_home() -> void:
	var state: Dictionary = machine.chambers[FIRST]
	expect(lit(false) and is_equal_approx(way_left(),30.0) and machine.ghost.get_child_count() == 3,"arrowheads show the turn left: %.1f in %d"%[way_left(),machine.ghost.get_child_count()])
	expect(await grip(NORTH-.45),"its rim is in reach from the north side: "+told())
	expect(await grip(SOUTH+.45),"and from the south side: "+told())
	await hands_full("the jacket")
	await pull(.4)
	driver.click(MOUSE_BUTTON_LEFT,false,false);await frames(4)
	expect(state.turn > .3 and state.turn < .9 and not state.made.has("turn") and absf(angle()+30.0*(1.0-state.turn)) < .01,"let go half way, it stays there: %.2f"%angle())
	expect(lit(false) and tracked() == [FIRST,2] and absf(way_left()-30.0*(1.0-state.turn)) < .5 and machine.ghost.get_child_count() < 3,"and still asks for the rest: %.1f in %d"%[way_left(),machine.ghost.get_child_count()])
	await kept("the jacket half turned")
	expect(await grip(SOUTH+.45),"gripped again: "+told())
	await pull(1.0)
	expect(lit(true) and not state.made.has("turn"),"green at home, before it is let go")
	var saved: Dictionary = machine.capture()
	expect(saved[FIRST].turn == 1.0 and saved[FIRST].made == {"turn":true} and machine.validate(saved).is_empty(),"a save made now has it turned home: "+str(saved[FIRST]))
	driver.click(MOUSE_BUTTON_LEFT,false,false);await frames(4)
	expect(state.made.has("turn") and absf(angle()) < .01 and machine.controls().is_empty(),"let go at home, it is done: %.2f"%angle())

func locked() -> bool:
	for sid in machine.chambers[FIRST].spec.locks:
		if not await taken(sid) or (await placed([sid])).is_empty():return false
	expect(page_done(FIRST,2),"both lock screws are in, from z "+str(sides.keys()))
	return page_done(FIRST,2)

## Saved and loaded, `what` is as it was; `then` looks at the loaded workshop.
func kept(what: String, then := Callable()) -> void:
	path = "user://chamber-jacket-%d.json"%OS.get_process_id()
	game.save.path = path
	var error: String = game.save.save_now()
	var before: Dictionary = Roundtrip.state(game)
	var loaded: Node = await Roundtrip.boot_isolated(self,path)
	var differences: Array = Roundtrip.differences(before,Roundtrip.state(loaded))
	var there: Transform3D = loaded.runtime.node("booster_jacket_1").global_transform
	expect(error.is_empty() and loaded.restored_save and differences.is_empty() and there.is_equal_approx(game.runtime.node("booster_jacket_1").global_transform),what+" is the same after a load: "+error+" "+"; ".join(differences))
	if then.is_valid():then.call(loaded)
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(path)
	await frames(2)
