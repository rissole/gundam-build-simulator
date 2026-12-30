extends RefCounted
## What a workshop reload must reproduce: the normalised model, every saved
## machine's state, and the pose of every placed (non-loose) assembly body.
const Save = preload("res://scripts/workshop_save.gd")

static func state(game: Node) -> Dictionary:
	var poses = {}
	for id in game.runtime.nodes:
		var a: Dictionary = game.model.assemblies.get(id,{})
		# Loose builds reset to their home pose and settle under physics.
		if a.is_empty() or (a.parent.is_empty() and a.location == "loose"):continue
		var node: Node3D = game.runtime.node(id)
		if is_instance_valid(node):poses[id] = node.global_transform
	return {"model":JSON.stringify(game.save.normalised_model()),"equipment":game.equipment.save_capture(),"poses":poses}

## Differences between a saved workshop's state and its reload, as messages.
static func differences(saved: Dictionary, loaded: Dictionary) -> Array[String]:
	var errors: Array[String] = []
	if saved.model != loaded.model:errors.append("model differs")
	for id in saved.equipment:
		var a: String = JSON.stringify(saved.equipment[id])
		var b: String = JSON.stringify(loaded.equipment.get(id))
		if a != b:errors.append(id+" differs: "+a+" vs "+b)
	for id in saved.poses:
		var a: Transform3D = saved.poses[id]
		var b: Transform3D = loaded.poses.get(id,Transform3D())
		if a.origin.distance_to(b.origin) > .001 or not a.basis.is_equal_approx(b.basis):errors.append(id+" body moved: "+str(a.origin)+" vs "+str(b.origin))
	return errors

## A second workshop in its own physics world, so it never collides with one still
## under test. Free it with `workshop.get_parent().free()`.
static func boot_isolated(tree: SceneTree, path: String) -> Node:
	var viewport = SubViewport.new()
	viewport.own_world_3d = true
	tree.root.add_child(viewport)
	var workshop = load("res://scenes/workshop.tscn").instantiate()
	workshop.automated_test = true
	# Match the stock used by the harness that wrote the fixture.
	workshop.include_head_arms = true
	workshop.save_path = path
	viewport.add_child(workshop)
	for tick in range(8):await tree.physics_frame
	workshop.set_paused(false)
	return workshop

## Read-only boundary check. Prepared structures have their own context shapes.
## Fitted pieces contribute to the top body's compound, even when mounted.
static func missing_solids(game: Node) -> Array[String]:
	var problems: Array[String] = []
	for id in game.runtime.nodes:
		if game.model.top_level(id) != id:continue
		var body: CollisionObject3D = game.runtime.node(id)
		var enabled := false
		var fitted := {}
		for col in body.get_children():
			if not col is CollisionShape3D or col.disabled or col.shape == null:continue
			enabled = true
			if col.has_meta("physical_uid"):fitted[col.get_meta("physical_uid")] = true
		if not enabled and body.find_children("*","MeshInstance3D",true,false).any(func(m):return m.mesh and m.is_visible_in_tree()):
			problems.append(id+" has no enabled shape at "+game.model.assemblies[id].location)
		for piece in game._wanted_solids(id):
			if not fitted.has(piece.uid):
				problems.append("%s missing solid for %s" % [id,piece.uid if piece.uid else "unowned mesh"])
				break
	return problems

## Builds whose solids aren't what their parts make from nothing: one missing, left
## over or out of place. Every build is made again to compare (workshop.gd
## refresh_assembly_collision keeps solids it finds unchanged), piece by piece: a kept one
## stands before one made later.
static func stale_solids(game: Node) -> Array:
	var stale: Array = []
	for id in game.model.assemblies:
		if game.model.top_level(id) != id or not game.runtime.nodes.has(id):continue
		var body: CollisionObject3D = game.runtime.node(id)
		var was: Array = _solids(body)
		body.remove_meta("solids_made")
		game.refresh_assembly_collision(id)
		var now: Array = _solids(body)
		if was.size() != now.size() or not range(was.size()).all(func(i):return was[i][0] == now[i][0] and was[i][1] == now[i][1] and was[i][2].is_equal_approx(now[i][2])):stale.append("%s: %d solids, %d made afresh"%[id,was.size(),now.size()])
		for member in game.runtime.descendants(id):
			if member != id and not _solids(game.runtime.node(member)).is_empty():stale.append(member+" carries solids of its own in "+id)
	return stale

static func _solids(body: Node) -> Array:
	var made: Dictionary = {}
	for col in body.get_children():
		if not col is CollisionShape3D or not (body is WorkshopPart or col.has_meta("assembly_collision")):continue
		var uid := str(col.get_meta("physical_uid",""))
		made.get_or_add(uid,[]).append([uid,col.shape.get_debug_mesh().get_aabb(),col.transform])
	var uids: Array = made.keys();uids.sort()
	var result: Array = []
	for uid in uids:result.append_array(made[uid])
	return result
