extends "res://tests/kit/core_bench_input.gd"
## The core shell by real input from the floors the player stands on: INSERT, the
## narrow keel rail from its shelf onto the saddles and off again, every piece of the
## three pages by hand, the refusals on the way, undo down to the bare rail, save and load.
const Saddles = preload("res://scripts/core_saddles.gd")
const Save = preload("res://scripts/workshop_save.gd")
const SHELL := "power_core"
const NARROW := "PC-201__001"
const WIDE := "PC-202__001"
var saddles: Node
var supports: Node
var stand: Vector3

func _initialize() -> void:call_deferred("run")

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("core_shell"))
	saddles = game.equipment.get_equipment("core_saddles")
	supports = game.equipment.get_equipment("module_supports")
	await keel_rails()
	# Without both rails on the rig nothing after them can be fitted.
	if not page_done(SHELL,0):finish("CORE_SHELL_INPUT");return
	for page in [1,2]:
		for sid in game.runtime.definition(SHELL).manual[page].objectives.map(func(row):return row.slots).reduce(func(a,b):return a+b,[]):await put(sid)
		expect(page_done(SHELL,page),"page %d is done"%(page+1))
	expect(game.build_label(SHELL) == "Core shell","the finished shell goes by its name alone: "+game.build_label(SHELL))
	await saved("the finished shell")
	await on_its_stand()
	finish("CORE_SHELL_INPUT")

func tracked() -> Dictionary:
	var step: Dictionary = game.manual_progress.tracked()
	return step if step.get("owner","") == SHELL else {}

func cue() -> Dictionary:
	await frames(3)
	return {"work":game.manual_placement_guidance.current_objective(game.manual_progress.tracked()).get("command",""),
		"fetch":game.manual_placement_guidance.pickup_sources(),"place":game.manual_placement_guidance.placements()}

## INSERT, wherever on the floor in front of it the prompt names it.
func insert() -> void:
	var button: Dictionary = supports.controls().filter(func(entry):return entry.get("cycle_templates",false))[0]
	await aim("in front of INSERT",button.point,Vector3(-1.05,.05,12.0))
	driver.tap(KEY_E);await frames(4)

## Whether the manual's cue is on INSERT.
func insert_lit() -> bool:
	return game.manual_control_guidance.asked_entries().any(func(entry):return entry.get("cycle_templates",false))

func aim_rail() -> bool:
	var body: Node3D = game.bodies[SHELL]
	var bin: Node3D = game.bins["pc-201"]
	for out in [1.2,.9,1.5]:
		var point: Vector3 = (body.global_transform*SolidHandling.bounds(body)).get_center()
		await aim("at the narrow keel rail's shelf",point,Vector3(point.x,.025,point.z)+bin.global_basis.z*out)
		if target().get("type","") == "assembly" and target().get("build","") == SHELL:return true
	return false

## The floors round the rig, or the shell's stand, nearest the point first.
func floors(point: Vector3) -> Array:
	var found: Array = []
	var middle: Vector3 = saddles.places[Saddles.STAND if at(SHELL) == "support:"+Saddles.STAND else Saddles.RIG].origin
	for x in [-1.75,-1.45,-1.15,1.15,1.45,1.75]:
		for z in [-1.5,-1.0,-.5,0.0,.5,1.0,1.5]:found.append(Vector3(middle.x+.31+x,.05,middle.z+z))
	found.sort_custom(func(a,b):return a.distance_squared_to(point) < b.distance_squared_to(point))
	return found

func aim_from_floor(label: String, point: Callable, seen: Callable) -> bool:
	if stand != Vector3.ZERO:
		await aim(label,point.call(),stand)
		if seen.call():return true
	for feet in floors(point.call()):
		var probe := PhysicsShapeQueryParameters3D.new()
		probe.shape = CapsuleShape3D.new();probe.shape.radius = .3;probe.shape.height = 1.7
		probe.transform = Transform3D(Basis.IDENTITY,feet+Vector3.UP*.95);probe.collision_mask = PhysicsLayers.WORLD
		if not game.get_world_3d().direct_space_state.intersect_shape(probe,1).is_empty():continue
		await aim(label,point.call(),feet)
		if seen.call():stand = feet;return true
	return false

func aim_saddles() -> bool:
	return await aim_from_floor("beside the rig, at the saddles",func():return saddles.places[Saddles.RIG].origin,func():return target().get("type","") == "prep" and target().get("station","") == Saddles.RIG)

func put(sid: String) -> void:
	var kind: String = game.model.slot_definition(SHELL,sid).accepts
	var held: String = game.model.held_item()
	if held.is_empty() or game.model.items[held].kind != kind:
		if not await fetch(kind):return
	var here := func(row):return row.get("owner","") == SHELL and row.get("sid","") == sid
	var lit := await cue()
	# The manual turns to a new page by itself, in its own time: 3 s at most.
	for wait in 60:
		if lit.place.any(here):break
		lit = await cue()
	expect(lit.place.any(here),sid+": its place glows with the part in hand "+str(lit.place).left(160))
	var seen := await aim_from_floor("beside the rig, at "+sid,func():return game.components.slot_point(SHELL,sid),func():
		var found := target()
		return found.get("type","") == "component" and found.get("owner","") == SHELL and found.get("sid","") == sid and game.automation.access_error().is_empty())
	expect(seen,sid+": in sight and in reach from the floor beside the rig "+shown())
	if not seen:return
	expect(game.ghost.visible and game.ghost_material.albedo_color.is_equal_approx(game.SNAP_READY_COLOR),sid+": its ghost is green")
	click();await frames(3)
	expect(filled(SHELL,sid),sid+": a click fits it "+toast())

## Z takes the last piece off the build whose manual is open.
func undo() -> void:
	game.hud.open_manual(SHELL)
	driver.tap(KEY_Z);await frames(4)

func saved(what: String) -> void:
	var before := [at(SHELL),game.model.assemblies[SHELL].slots.duplicate(),game.runtime.node(SHELL).global_transform]
	var path := "user://core_shell_input_test.json"
	game.save = Save.new(game,path)
	expect(game.save.save_now().is_empty(),what+" saves")
	expect(game.save.load_saved(),what+" loads "+str(Save.notice))
	Save.delete(path)
	await frames(6)
	expect(at(SHELL) == before[0] and game.model.assemblies[SHELL].slots == before[1] and game.runtime.node(SHELL).global_transform.is_equal_approx(before[2]),what+" stands as it was saved: "+at(SHELL))

## The prepared core on the rig (setup: as the crane leaves it) sends the shell to the
## stand; there Z takes its last screw off, and a click puts it back.
func on_its_stand() -> void:
	expect(game.equipment.get_equipment("core_clamps").action_error("kit:bar") == game.equipment.get_equipment("core_clamps").CORE_FIRST,"the lid clamps keep off the shell on the rig")
	game.model.assemblies.core.location = "support:bulky_fixture";supports.source_release = 0.0;supports._pose()
	stand = Vector3.ZERO
	await frames(6)
	expect(at(SHELL) == "support:"+Saddles.STAND and game.runtime.node(SHELL).global_transform.is_equal_approx(saddles.places[Saddles.STAND]),"with the prepared core on the rig the shell stands on the stand: "+at(SHELL))
	var last: String = game.model.assemblies[SHELL].history.back().slot
	expect(await aim_from_floor("beside the stand, at the shell",func():return middle(SHELL),func():return target().get("undoes","") == SHELL and key_line() == "Z Undo"),"the shell can be aimed at on the stand and offers Z "+shown()+" / "+key_line())
	driver.tap(KEY_Z);await frames(4)
	expect(not filled(SHELL,last) and at(SHELL) == "support:"+Saddles.STAND,"Z takes off its last piece there: "+last+" "+toast())
	await put(last)
	expect(game.model.milestone(SHELL,"ready"),"and it is whole again")
	game.model.assemblies.core.location = "support:core_store";supports.source_release = 1.0;supports._pose()
	await frames(6)
	expect(at(SHELL) == "support:"+Saddles.RIG,"the core back on its stand, the shell is back on the rig: "+at(SHELL))

func keel_rails() -> void:
	var home: Transform3D = game.bodies[SHELL].global_transform
	await frames(60)
	expect(game.bodies[SHELL].global_transform.is_equal_approx(home),"the bare rail stands still on its shelf")
	expect(game.components.shelf_of(SHELL) == game.bins["pc-201"],"and that is its own place on the shelf, not the floor in front "+str(home.origin))
	expect((await cue()).work == "template:core" and insert_lit(),"INSERT is the first thing to do, and glows")
	expect(saddles.station_error() == Saddles.INSERT_FIRST and saddles.refusal_controls(Saddles.INSERT_FIRST).size() == 1,"without the core supports the saddles refuse, and INSERT lights")
	expect(await aim_rail(),"the rail can be aimed at on its shelf: "+shown())
	expect(shown() == "PC-201 · Narrow keel rail" and key_line() == "E Carry","there it is a part like any other: "+shown().replace("\n"," | ")+" / "+key_line())
	driver.tap(KEY_E);await frames(3)
	expect(at(SHELL) == "held","E takes it "+toast()+" "+game.automation.access_error()+" "+str(target()).left(400))
	# Taken before INSERT is pressed (review 2026-12-26: nothing was lit then).
	expect(insert_lit(),"with the rail in hand already, INSERT still glows")
	expect(await aim_saddles() and shown() == "Heavy module rig\n"+Saddles.INSERT_FIRST,"the saddles send its bearer to INSERT: "+shown().replace("\n"," | "))
	await insert()
	expect(supports.template == "core" and at(SHELL) == "held","E at INSERT fits the core supports, the rail still in hand: "+shown())
	var lit := await cue()
	expect(lit.place.any(func(row):return row.get("station","") == Saddles.RIG),"with it in hand the saddles glow")
	expect(["prep","wing"].all(func(id):return not game.station_accepts(id,SHELL)),"no bench stand takes it")
	expect(await aim_saddles(),"the saddles can be aimed at from the floor: "+shown())
	click();await frames(4)
	expect(at(SHELL) == "station:"+Saddles.RIG and game.runtime.node(SHELL).global_transform.is_equal_approx(saddles.places[Saddles.RIG]),"a click lays it on the saddles: "+at(SHELL)+" "+toast())
	expect(supports.action_error("template:chest") == Saddles.OFF_FIRST and supports.receiving_error("core","bulky_fixture") == Saddles.RAIL_FIRST,"INSERT and the crane name the rail in the way")
	await saved("the bare rail on the saddles")
	expect(await aim_from_floor("at the rail on the saddles",func():return game.runtime.node(SHELL).global_position,func():return target().get("type","") == "assembly"),"it can be aimed at there "+shown())
	driver.tap(KEY_E);await frames(3)
	expect(at(SHELL) == "held","and E takes it off again "+toast())
	expect(await aim_saddles(),"back at the saddles");click();await frames(4)
	await put(WIDE)
	expect(at(SHELL) == "support:"+Saddles.RIG and page_done(SHELL,0),"with the wide rail on, the rig holds both and page 1 is done: "+at(SHELL))
	expect(not game.model.move_assembly(SHELL,"held").is_empty(),"the pair can't be carried off")
	await saved("both rails")
	await undo()
	expect(at(SHELL) == "station:"+Saddles.RIG and not filled(SHELL,WIDE),"undone, the narrow rail lies loose on the saddles: "+at(SHELL)+" "+toast())
	await put(WIDE)
