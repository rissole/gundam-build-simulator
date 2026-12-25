extends "res://tests/kit/harness.gd"
## The buildable coils, leads and earth cap (assets/power-core/core-build.json,
## tools/author_core_build.py): every piece has stock and one page, each build
## goes together in page order, the finished poses are core-parts.json's, and the
## core_coils stage leaves the nine builds finished at home for Core delivery.
const Core = preload("res://scripts/core_parts.gd")
const Stages = preload("res://scripts/build_stages.gd")
const SolidHandling = preload("res://scripts/solid_handling.gd")
const BUILD = "res://assets/power-core/core-build.json"

func _initialize() -> void:call_deferred("run")

func run() -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(BUILD))
	pages(data)
	await stage(data)
	var passed=checks.all(func(check):return check.passed)
	print("CORE_BUILD_CONTENT ","PASS " if passed else "FAIL ",checks.size()," checks")
	quit(0 if passed else 1)

## Data and the assembly model only: pages cover each slot once and can be
## followed in order; a wound layer undone goes back to stock.
func pages(data: Dictionary) -> void:
	var model := AssemblyModel.new()
	var errors: Array = model.configure(data,{"version":1,"parts":data.items,"parents":[],"builds":data.builds})
	expect(errors.is_empty(),"the playable core data configures: "+str(errors.slice(0,4)))
	if not errors.is_empty():return
	expect(data.items.size() == 117 and data.builds.size() == 9,"117 pieces make nine builds")
	var used := 0
	for build in data.builds:
		var definition: Dictionary = data.assemblies[build.definition]
		var paged: Array = [definition.root_slot]
		for page in definition.manual:paged.append_array(page.slots)
		var once: Array = paged.duplicate();once.sort()
		var slots: Array = definition.slots.keys();slots.sort()
		expect(once == slots,build.id+": every piece is on exactly one page")
		var error: String = model.move_assembly(build.id,"station:prep")
		for page in definition.manual:
			for objective in page.objectives:
				for sid in objective.get("slots",[]):
					if error.is_empty():error = fit(model,build.id,sid)
		expect(error.is_empty() and model.milestone(build.id,"ready"),build.id+" goes together in page order "+error)
		used += 1+model.assemblies[build.id].history.size()
		model.move_assembly(build.id,"loose")
	expect(used == 117 and data.items.all(func(item):return model.items[item.instance_id].owner != ""),"the nine builds use every piece")
	model.move_assembly("core_coil_1","station:prep")
	var outer: String = model.assemblies.core_coil_1.slots["PC-309__001"]
	while not model.assemblies.core_coil_1.slots["PC-309__001"].is_empty():
		if not model.undo("core_coil_1").ok:break
	expect(model.items[outer].location == "bin","an undone wound layer goes back to stock, never loose")

func fit(model: AssemblyModel, owner: String, sid: String) -> String:
	var kind: String = model.slot_definition(owner,sid).accepts
	var uid := ""
	if model.definitions.parts[kind].carry_class == "pocket":
		if model.pocket_for(kind) < 0:
			var stocked: Dictionary = model.stock_pocket(kind)
			if not stocked.ok:return str(stocked.error)
		uid = model.find_item(kind,"pocket")
	else:
		uid = model.find_item(kind,"bin")
		var carried: String = model.carry_item(uid)
		if not carried.is_empty():return carried
	var result: Dictionary = model.install(owner,sid,uid)
	return "" if result.ok else str(result.error)

func stage(data: Dictionary) -> void:
	var game: Node = await boot_workshop("core_coils")
	var stocked: Array = data.parts.keys().filter(func(kind):return kind not in data.unstocked)
	var missing: Array = stocked.filter(func(kind):return not game.bins.has(kind) or game.model.count_at(kind,"bin")+game.model.count_at(kind,"pocket") != data.items.filter(func(item):return item.kind == kind).size())
	expect(missing.is_empty(),"every piece to fetch is on the core shelves: "+str(missing))
	expect(data.unstocked.all(func(kind):return not game.bins.has(kind)),"the outer strip and the build bases have no shelf place")
	expect(data.parts.keys().all(func(kind):return ResourceLoader.exists("res://assets/part-images/%s.png" % kind)),"every core part has its picture")
	expect(game.source[game.type_sources["pc-307"]].mesh != game.source["PC-307__001"].mesh and game.source["PC-302__001"].mesh == Core.mesh("PC-302__001"),"the winding stock is a reel; other pieces draw one model")
	var stages: RefCounted = Stages.new(game)
	var error: String = await stages.complete("core_coils")
	await frames(60)
	expect(error.is_empty(),"the core_coils stage completes: "+error)
	var unfinished: Array = []
	var astray: Array = []
	var misplaced: Array = []
	for build in data.builds:
		var assembly: Dictionary = game.model.assemblies[build.id]
		var definition: Dictionary = data.assemblies[build.definition]
		if not game.model.milestone(build.id,"ready"):unfinished.append(build.id)
		var body: Node3D = game.bodies[build.id]
		var root: Transform3D = body.global_transform*game.runtime.local_slot_pose(build.id,definition.root_slot)
		# Each shape on its own: the body's one box over a turned shape reads low.
		var bottom: float = SolidHandling.shapes(body).map(func(shape):return (shape.global_transform*shape.shape.get_debug_mesh().get_aabb()).position.y).min()
		if assembly.location != "loose" or absf(root.origin.x-build.home[0]) > .03 or absf(root.origin.z-build.home[2]) > .03 or absf(bottom-.8) > .03:
			astray.append("%s %s bottom %.3f" % [build.id,str(root.origin),bottom])
		var frame: Transform3D = Core.seat(definition.slots[definition.root_slot].pose_source)
		for sid in definition.slots:
			var expected: Transform3D = frame.affine_inverse()*Core.seat(definition.slots[sid].pose_source)
			if not game.runtime.local_slot_pose(build.id,sid).is_equal_approx(expected):misplaced.append(build.id+"/"+sid)
	expect(unfinished.is_empty(),"all nine builds are finished "+str(unfinished))
	expect(astray.is_empty(),"and rest at home on the core table "+str(astray))
	expect(misplaced.is_empty(),"finished poses match core-parts.json "+str(misplaced.slice(0,4)))
	expect(game.model.assemblies.values().all(func(a):return not str(a.location).begins_with("station:prep")),"the workbenches end empty")
	var next: Array[String] = stages.stage_errors("core")
	expect(next.is_empty(),"Core delivery still starts cleanly "+str(next.slice(0,4)))
