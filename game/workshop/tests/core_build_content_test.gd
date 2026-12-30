extends "res://tests/kit/harness.gd"
## The core's shell, as far as it is built by hand, and its coils, leads and earth cap
## (assets/power-core/core-build.json, tools/author_core_build.py): every piece has
## stock and one page, each build goes together in page order, the finished poses are
## core-parts.json's, and the core_coils stage leaves the shell on the heavy module rig
## and its bench builds seated for Core delivery.
const Core = preload("res://scripts/core_parts.gd")
const Stages = preload("res://scripts/build_stages.gd")
const BUILD = "res://assets/power-core/core-build.json"
const SHELL = "power_core"
const INNER = "PC-307__001"
const REEL = "PC-307__reel"
const WOUND = "PC-307__wound"

func _initialize() -> void:call_deferred("run")

func run() -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(BUILD))
	pages(data)
	names(data)
	await stage(data)
	var passed=checks.all(func(check):return check.passed)
	print("CORE_BUILD_CONTENT ","PASS " if passed else "FAIL ",checks.size()," checks")
	quit(0 if passed else 1)

## Data and the assembly model only: pages cover each slot once and can be
## followed in order.
func pages(data: Dictionary) -> void:
	var model := AssemblyModel.new()
	# The shell's washers and bolts are the workshop's own standard hardware.
	var hardware: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/pitch-actuator-definitions.json")).parts
	for kind in ["w-12","h-12030","h-12040","h-12050"]:data.parts[kind] = hardware[kind]
	var errors: Array = model.configure(data,{"version":1,"parts":data.items,"parents":[],"builds":data.builds})
	expect(errors.is_empty(),"the playable core data configures: "+str(errors.slice(0,4)))
	if not errors.is_empty():return
	expect(data.items.size() == 770 and data.builds.size() == 54,"770 pieces make 54 builds")
	expect(data.items.filter(func(item):return model.assemblies[SHELL].slots.has(item.instance_id)).size() == 138,"138 direct shell parts")
	var used := 0
	var order: Array = data.builds.duplicate()
	var rank := {"core_latch":1,"core_hinge_block":1,"core_door":2,"power_core":3}
	order.sort_custom(func(a,b):return rank.get(a.definition,0)<rank.get(b.definition,0))
	for build in order:
		var definition: Dictionary = data.assemblies[build.definition]
		var paged: Array = [definition.root_slot]
		for page in definition.manual:paged.append_array(page.slots)
		var once: Array = paged.duplicate();once.sort()
		var slots: Array = definition.slots.keys();slots.sort()
		expect(once == slots,build.id+": every piece is on exactly one page")
		var error: String = model.move_assembly(build.id,"station:core_saddles" if build.id==SHELL else "station:prep")
		for page in definition.manual:
			for objective in page.objectives:
				if objective.op=="seat" and error.is_empty():
					var child: String=build.id.replace("latch","tail") if objective.slot=="tail" else "core_"+objective.slot
					error=model.move_assembly(child,"held")
					if error.is_empty():
						var result=model.install(build.id,objective.slot,child)
						if not result.ok:error=result.error
				for sid in objective.get("slots",[]):
					if error.is_empty():error = fit(model,build.id,sid)
		expect(error.is_empty() and model.milestone(build.id,"ready"),build.id+" goes together in page order "+error)
		used += 1+model.assemblies[build.id].history.size()
		model.move_assembly(build.id,"loose")
	expect(used == 770+53 and data.items.all(func(item):return model.items[item.instance_id].owner != ""),"the 54 builds use every piece")

## A slot and its manual page name a mesh by a source id of their own: an item's
## id draws that item, and the inner winding's stock is a reel.
func names(data: Dictionary) -> void:
	var items := {}
	for item in data.items:items[item.instance_id] = item
	var inner: Array = data.items.filter(func(item):return item.kind == "pc-307").map(func(item):return [item.instance_id,item.source_id])
	expect(inner == [[INNER,REEL],["PC-307__002",REEL],["PC-307__003",REEL],["PC-307__004",REEL]],"the four inner windings keep their ids and are reels in stock "+str(inner))
	var mistaken: Array = []
	var shown := 0
	for name in data.assemblies:
		var definition: Dictionary = data.assemblies[name]
		var named: Array = definition.slots.values().filter(func(slot):return slot.has("pose_source")).map(func(slot):return slot.pose_source)
		for page in definition.manual:
			for view in page.diagram_views:
				named.append_array(view.sources+view.context)
				shown += (view.sources+view.context).count(WOUND)
		for source in named:
			if not data.sources.has(source) or items.get(source,{}).get("source_id",source) != source:mistaken.append(name+"/"+source)
	expect(mistaken.is_empty(),"no slot or diagram names a source a stock item would redraw "+str(mistaken.slice(0,4)))
	expect(data.assemblies.core_coil.slots[INNER].pose_source == WOUND and shown > 1,"the inner winding's slot and diagrams draw the wound layer (%d times)"%shown)

## The mesh a part node draws.
func mesh_of(node: Node) -> Mesh:
	return node.get_children().filter(func(child):return child is MeshInstance3D)[0].mesh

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
	var stocked: Array = data.parts.keys().filter(func(kind):return kind != "pc-309")
	# At this stage the shell is built: its pieces are on it.
	var used: Array = []
	for owner in game.runtime.descendants(SHELL):used.append_array(game.model.assemblies[owner].slots.values())
	var missing: Array = stocked.filter(func(kind):return not game.bins.has(kind) or game.model.count_at(kind,"bin")+game.model.count_at(kind,"pocket") < data.items.filter(func(item):return item.kind == kind and item.instance_id not in used and not data.builds.any(func(build):return build.base == item.instance_id)).size())
	expect(missing.is_empty(),"every piece to fetch is on the core shelves: "+str(missing))
	expect(not game.bins.has("pc-309"),"the outer strip has no shelf place: it comes off the inner one's reel")
	expect(data.parts.keys().all(func(kind):return ResourceLoader.exists("res://assets/part-images/%s.png" % kind)),"every core part has its picture")
	var reel: Mesh = game.source[REEL].mesh
	var wound: Mesh = game.source[WOUND].mesh
	expect(wound == Core.mesh(INNER) and reel != wound and game.source["PC-302__001"].mesh == Core.mesh("PC-302__001"),"the winding stock is a reel; its slot and the other pieces draw the core's models")
	expect(game.source_uid(WOUND) == WOUND and game.source_uid(INNER) == REEL and Core.seat(WOUND).is_equal_approx(Core.seat(INNER)) and Core.pieces(WOUND).size() == 12,"the wound source is the core's inner winding, turns and seat")
	var shelf: MeshInstance3D = game.bins["pc-307"].get_node_or_null("ShelfPart")
	expect(shelf != null and shelf.mesh == reel,"the shelf shows the reel")
	game.components.collect("pc-307")
	var held: String = game.model.held_item()
	expect(not held.is_empty() and mesh_of(game.components.held_body) == reel,"the hand carries the reel")
	game.components.drop()
	expect(game.loose.has(held) and mesh_of(game.loose[held]) == reel,"a dropped one lies as the reel")
	game.components.collect("pc-307",false,held)
	game.components.drop(true)
	await frames(2)
	var stages: RefCounted = Stages.new(game)
	var error: String = await stages.complete("core_coils")
	await frames(60)
	expect(error.is_empty(),"the core_coils stage completes: "+error)
	expect(stages.stage_errors("core_door").is_empty(),"the pressure door starts at the covered nose")
	error = await stages.complete("core_door")
	expect(error.is_empty(),"the door hangs on the rear ring: "+error)
	expect(stages.stage_errors("core_heart").is_empty(),"the heart follows the door")
	error = await stages.complete("core_heart")
	expect(error.is_empty(),"the heart and door are home: "+error)
	expect(stages.stage_errors("core_close").is_empty(),"the lever releases the near panel")
	error = await stages.complete("core_close")
	expect(error.is_empty(),"lid and pads "+error)
	await frames(5)
	var unfinished: Array = []
	var astray: Array = []
	var misplaced: Array = []
	for build in data.builds:
		var assembly: Dictionary = game.model.assemblies[build.id]
		var definition: Dictionary = data.assemblies[build.definition]
		if not game.model.milestone(build.id,"ready"):unfinished.append(build.id)
		var body: Node3D = game.bodies[build.id]
		if build.id!=SHELL and game.model.top_level(build.id)!=SHELL:astray.append(build.id)
		var frame: Transform3D = Transform3D.IDENTITY if build.id==SHELL else Core.seat(definition.slots[definition.root_slot].pose_source)
		for sid in definition.slots:
			if definition.slots[sid].has("assembly"):
				if assembly.slots[sid].is_empty():
					misplaced.append(build.id+"/"+sid)
					continue
				var root: String = game.model.assemblies[assembly.slots[sid]].slots[game.runtime.definition(assembly.slots[sid]).root_slot]
				if sid=="tail":root="PC-524__001" # shared latch template
				var seat: Transform3D = frame*game.runtime.local_slot_pose(build.id,sid,false)
				if seat.origin.distance_to(Core.seat(root).origin)>.00002 or not seat.basis.is_equal_approx(Core.seat(root).basis):misplaced.append(sid)
				continue
			var expected: Transform3D = frame.affine_inverse()*Core.seat(definition.slots[sid].pose_source)
			if not game.runtime.local_slot_pose(build.id,sid,false).is_equal_approx(expected):misplaced.append(build.id+"/"+sid)
	expect(unfinished.is_empty(),"all 54 builds are finished "+str(unfinished))
	expect(astray.is_empty(),"all bench builds are mounted on the shell "+str(astray))
	var saddles: Node = game.equipment.get_equipment("core_saddles")
	expect(game.model.assemblies[SHELL].location == "support:"+saddles.RIG and game.bodies[SHELL].global_transform.is_equal_approx(saddles.places[saddles.RIG]),"and the shell on the heavy module rig: "+str(game.model.assemblies[SHELL].location))
	expect(misplaced.is_empty(),"finished poses match core-parts.json "+str(misplaced.slice(0,4)))
	var reels: Array = []
	for build in data.builds.filter(func(record):return record.definition == "core_coil"):
		var drawn: Array = game.bodies[build.id].get_children().filter(func(child):return child is MeshInstance3D and child.get_meta("slot_id","") == INNER)
		if drawn.size() != 1 or drawn[0].mesh != wound:reels.append(build.id)
	expect(reels.is_empty(),"every finished coil draws its inner layer wound, so it merges so "+str(reels))
	expect(game.model.assemblies.values().all(func(a):return not str(a.location).begins_with("station:prep")),"the workbenches end empty")
	var next: Array[String] = stages.stage_errors("core")
	expect(next.is_empty(),"Core delivery still starts cleanly "+str(next.slice(0,4)))
