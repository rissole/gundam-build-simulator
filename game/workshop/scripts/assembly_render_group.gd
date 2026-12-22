extends Node
## Derived rendering for one rigid frame. Originals retain identity, collision and
## outline geometry; only their render layers change. No gameplay state lives here.
const CELL_SIZE = 1.0
const MAX_MEMBERS = 16
const PROXY_META = "assembly_render_proxy"
## Authored grouping from a detailed model (glTF extras "merge_group", see
## visual_models.gd) or slot data ("merge_group"). Members merge as one batch
## regardless of cell or count.
const MERGE_META = "merge_group"
## Installed meshes of slots authored `"render": "separate"` (moving parts) never
## batch, whenever they are installed.
const SEPARATE_META = "render_separate"
var frame: Node3D
var excluded: Array[MeshInstance3D] = []
## Slot-authored merge groups: group -> its member slot ids. Such a group closes
## when its last member is installed, in any order; until then its members
## batch by cell like untagged pieces, and an undo reopens it.
var closures: Dictionary = {}
var groups: Dictionary = {}
var inputs: Dictionary = {}
var task: int = -1
var job: Dictionary = {}
var pending: Array[String] = []
## Headless test runs that never draw skip a merge's render-only detail: its
## LODs and welded shadow-pass mesh. The merged surfaces are the same. The
## routine runner sets GUNDAM_LEAN_MESHES=1 for every case except those that
## check that detail (test_inventory.py FULL_MESHES); a window never goes lean.
static var lean: bool = DisplayServer.get_name() == "headless" and OS.get_environment("GUNDAM_LEAN_MESHES") == "1"

func setup(parent: Node3D, separate: Array[MeshInstance3D] = [], group_closures: Dictionary = {}) -> void:
	frame = parent
	excluded = separate
	closures = group_closures
	name = "AssemblyRenderGroup"
	parent.add_child(self)
	parent.set_meta("assembly_render_group",self)
	process_mode = Node.PROCESS_MODE_ALWAYS
	refresh()

## Whether an assembly definition batches its frames: the foot builds and FA-
## parts, or any definition authored `"render_groups": true`.
static func enabled_for(owner: String, definition: Dictionary, root_source: String) -> bool:
	return definition.get("render_groups",false) == true or owner in ["foot","right_foot"] or root_source.trim_prefix("R-").begins_with("FA-")

## Slot-authored merge groups of a definition: group -> member slot ids.
static func closures_for(definition: Dictionary) -> Dictionary:
	var result: Dictionary = {}
	var slots: Dictionary = definition.get("slots",{})
	for sid in slots:
		var group := str(slots[sid].get("merge_group",""))
		if group.is_empty() or slots[sid].has("assembly"):continue
		if not result.has(group):result[group] = []
		result[group].append(sid)
	return result

## Render metadata an installed slot mesh carries from its slot data.
static func tag_slot_visual(mesh: MeshInstance3D, slot: Dictionary) -> void:
	if slot.get("render","") == "separate":mesh.set_meta(SEPARATE_META,true)
	var group := str(slot.get("merge_group",""))
	if not group.is_empty():mesh.set_meta(MERGE_META,group)

## Groups in `closures` whose every member slot has an installed mesh.
func closed_groups() -> Dictionary:
	var present: Dictionary = {}
	for child in frame.get_children():
		if child is MeshInstance3D and child.has_meta("slot_id"):present[str(child.get_meta("slot_id"))] = true
	var result: Dictionary = {}
	for group in closures:
		if closures[group].all(func(sid):return present.has(str(sid))):result[group] = true
	return result

func refresh() -> void:
	var cells: Dictionary = {}
	var live: Dictionary = {}
	var closed: Dictionary = closed_groups() if not closures.is_empty() else {}
	for child in frame.get_children():
		if not child is MeshInstance3D or child.has_meta(PROXY_META) or child.has_meta("pickup_outline"):continue
		if child.mesh == null or excluded.has(child):continue
		if child.has_meta(SEPARATE_META):
			if child.has_meta("unbatched_layers"):_set_layers(child,child.get_meta("unbatched_layers"))
			continue
		live[child.get_instance_id()] = true
		if not child.has_meta("unbatched_layers"):child.set_meta("unbatched_layers",child.layers)
		# Unsupported individual effects remain separate. Authored visibility is
		# maintained by enclosure logic, not overridden by the batching system.
		if not child.visible or child.material_overlay != null or child.material_override != null or _has_surface_overrides(child):
			_set_layers(child,child.get_meta("unbatched_layers"))
			continue
		var group := str(child.get_meta(MERGE_META,""))
		var place: String = "merge="+group if not group.is_empty() else ""
		if closures.has(group):
			# A slot-authored group batches by cell until its last member; a
			# model tag that only shares its name stays a separate group.
			if not closures[group].has(str(child.get_meta("slot_id",""))):place = "model="+group
			elif not closed.has(group):place = ""
		if place.is_empty():
			var center: Vector3 = child.transform * child.mesh.get_aabb().get_center()
			place = str(Vector3i((center / CELL_SIZE).floor()))
		var key := "%s:%s:%s" % [place,child.get_meta("unbatched_layers"),child.cast_shadow]
		if not cells.has(key):cells[key] = []
		cells[key].append(child)
	var desired: Dictionary = {}
	for cell in cells:
		var members: Array = cells[cell]
		var limit: int = members.size() if cell.begins_with("merge=") or cell.begins_with("model=") else MAX_MEMBERS
		for start in range(0,members.size(),limit):
			var pieces: Array = members.slice(start,start+limit)
			if pieces.size() < 2:
				for piece in pieces:_set_layers(piece,piece.get_meta("unbatched_layers"))
				continue
			var key: String = cell+":"+str(start/limit)
			var signature: Array = []
			for piece in pieces:signature.append([piece.get_instance_id(),piece.mesh.get_rid(),piece.transform])
			desired[key] = true
			if groups.has(key) and groups[key].signature == signature:continue
			_discard(key)
			groups[key] = {"signature":signature,"pieces":pieces,"proxy":null}
			if not pending.has(key):pending.append(key)
	for key in groups.keys():
		if not desired.has(key):_discard(key)
	# Do not retain source resources from every historical partial build.
	for id in inputs.keys():
		if not live.has(id):inputs.erase(id)
	# Frames process only while merge work is queued or running.
	set_process(busy())

static func _set_layers(piece: MeshInstance3D, layers: int) -> void:
	if piece.layers == layers:return
	# Godot 4.7.2 Forward+ does not unpair lights when changing live geometry
	# masks (godotengine/godot#121989, fixed upstream in #122064). Temporarily
	# withdraw this render instance before changing its mask, then restore it.
	# Do not hide the Node: enclosure visibility and child outlines must survive.
	var live := piece.is_inside_tree()
	if live:RenderingServer.instance_set_visible(piece.get_instance(),false)
	piece.layers = layers
	if live:RenderingServer.instance_set_visible(piece.get_instance(),piece.is_visible_in_tree())

static func _has_surface_overrides(mesh: MeshInstance3D) -> bool:
	for surface in mesh.get_surface_override_material_count():
		if mesh.get_surface_override_material(surface) != null:return true
	return false

func _discard(key: String) -> void:
	if not groups.has(key):return
	var group: Dictionary = groups[key]
	for piece in group.pieces:
		if is_instance_valid(piece):_set_layers(piece,piece.get_meta("unbatched_layers"))
	if is_instance_valid(group.proxy):
		group.proxy.hide()
		group.proxy.queue_free()
	groups.erase(key)

func _process(_delta: float) -> void:
	if task >= 0:
		if not WorkerThreadPool.is_task_completed(task):return
		WorkerThreadPool.wait_for_task_completion(task)
		task = -1
		# An undo can invalidate an in-flight result. Keep originals until the
		# replacement corresponds exactly to the current installed pieces.
		if groups.has(job.key) and groups[job.key].signature == job.signature:
			var group: Dictionary = groups[job.key]
			var proxy := MeshInstance3D.new()
			proxy.name = "RenderBatch"
			proxy.set_meta(PROXY_META,true)
			proxy.mesh = finished(job.mesh,job.shadow)
			proxy.layers = group.pieces[0].get_meta("unbatched_layers")
			proxy.cast_shadow = group.pieces[0].cast_shadow
			frame.add_child(proxy)
			group.proxy = proxy
			for piece in group.pieces:_set_layers(piece,0)
		job = {}
	while not pending.is_empty():
		var key: String = pending.pop_front()
		if not groups.has(key) or is_instance_valid(groups[key].proxy):continue
		var group: Dictionary = groups[key]
		var meshes: Array[ImporterMesh] = []
		var transforms: Array[Transform3D] = []
		for piece in group.pieces:
			var id: int = piece.get_instance_id()
			if not inputs.has(id) or inputs[id].source != piece.mesh:
				inputs[id] = {"source":piece.mesh,"mesh":without_lods(piece.mesh)}
			meshes.append(inputs[id].mesh)
			transforms.append(piece.transform)
		job = {"key":key,"signature":group.signature,"meshes":meshes,"transforms":transforms}
		task = WorkerThreadPool.add_task(_compile.bind(job),false,"Assembly render group")
		break
	if not busy():set_process(false)

static func without_lods(mesh: Mesh) -> ImporterMesh:
	var imported := ImporterMesh.new()
	for surface in mesh.get_surface_count():
		var arrays: Array = mesh.surface_get_arrays(surface)
		var primitive: int = mesh.surface_get_primitive_type(surface) if mesh is ArrayMesh else Mesh.PRIMITIVE_TRIANGLES
		imported.add_surface(primitive,arrays,[],{},mesh.surface_get_material(surface))
	return imported

static func _compile(work: Dictionary) -> void:
	# CPU-only ImporterMesh work off the main thread. GPU resources are created
	# by get_mesh() on the main thread after completion. Native merge discards
	# input LODs, so regenerate them for the bounded merged groups.
	work.mesh = merge_by_material(work.meshes,work.transforms)
	work.shadow = detail(work.mesh)

## Adds LODs to a merged mesh and returns its welded shadow-pass mesh, or null
## when `lean`. CPU-only: safe on a worker.
static func detail(merged: ImporterMesh) -> ImporterMesh:
	if lean:return null
	merged.generate_lods(60,0,[])
	return preload("res://scripts/mirrored_sources.gd").shadow_from_importer(merged)

## The GPU mesh of a merge and its `detail` shadow. Main thread only.
static func finished(merged: ImporterMesh, shadow: ImporterMesh) -> ArrayMesh:
	var mesh := merged.get_mesh()
	if shadow != null:mesh.shadow_mesh = shadow.get_mesh()
	return mesh

## Native merging joins surface N of every input under the first input's
## material, so multi-material pieces with different surface layouts (kit-finished
## models) would swap paint. Merge each material/primitive/format separately instead.
static func merge_by_material(meshes: Array[ImporterMesh], transforms: Array[Transform3D]) -> ImporterMesh:
	var order: Array[String] = []
	var batches: Dictionary = {}
	for index in meshes.size():
		var mesh: ImporterMesh = meshes[index]
		for surface in mesh.get_surface_count():
			var material: Material = mesh.get_surface_material(surface)
			var primitive: int = mesh.get_surface_primitive_type(surface)
			# Native merging garbles arrays when formats differ (e.g. one piece
			# without COLOR_0), so the vertex format is part of the batch too.
			var arrays: Array = mesh.get_surface_arrays(surface)
			var key := "%d:%d:%d" % [material.get_instance_id() if material != null else 0,primitive,array_mask(arrays)]
			if not batches.has(key):
				order.append(key)
				batches[key] = {"material":material,"primitive":primitive,"meshes":[] as Array[ImporterMesh],"transforms":[] as Array[Transform3D]}
			var single := ImporterMesh.new()
			single.add_surface(primitive,arrays,[],{},material)
			batches[key].meshes.append(single)
			batches[key].transforms.append(transforms[index])
	var result := ImporterMesh.new()
	for key in order:
		var batch: Dictionary = batches[key]
		var merged := ImporterMesh.merge_importer_meshes(batch.meshes,batch.transforms)
		for surface in merged.get_surface_count():
			result.add_surface(batch.primitive,merged.get_surface_arrays(surface),[],{},batch.material)
	return result

## Which vertex arrays a surface carries (bit per Mesh.ARRAY_* slot).
static func array_mask(arrays: Array) -> int:
	var mask := 0
	for slot in arrays.size():
		# Every present entry is a packed array (or Array); absent ones are null.
		if arrays[slot] != null and arrays[slot].size() > 0:mask |= 1 << slot
	return mask

func busy() -> bool:
	return task >= 0 or not pending.is_empty()

func _notification(what: int) -> void:
	if what != NOTIFICATION_PREDELETE:return
	# Docking/releasing reparents the entire rigid frame. Keep local batches and
	# CPU work across tree exits; joining here only blocks final destruction.
	if task >= 0:WorkerThreadPool.wait_for_task_completion(task)
	task = -1
	job = {}
	for key in groups.keys():_discard(key)
