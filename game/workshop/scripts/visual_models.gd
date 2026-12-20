extends RefCounted
## Detailed Blender models standing in for blockout visuals, part by part.
## Data: res://assets/robot-look/visual-models.json (format in its README).
## A registered part keeps its item identity, collision profile, slot pose and
## source mesh (aim points, ghosts and collision read the source); only the
## rendered mesh changes. Unregistered parts keep their blockout.
## Attachments are visual-only model groups shown on an assembly slot: no
## collision, no pickup refinement and no part identity in the build.
const REGISTRY = "res://assets/robot-look/visual-models.json"
const Finish = preload("res://scripts/robot_kit_finish.gd")
const RenderGroup = preload("res://scripts/assembly_render_group.gd")
const MERGE_META = "merge_group"
const VISUAL_ONLY_META = "visual_only"
const ATTACHMENT_META = "visual_attachment"
const VisualModelsScript = preload("res://scripts/visual_models.gd")

static var _registry = null
static var _scenes: Dictionary = {}
static var _meshes: Dictionary = {}
static var _merged: Dictionary = {}
static var _merging: Dictionary = {}

## The shipped registry, loaded once.
static func registry() -> Dictionary:
	if _registry == null:_registry = read(REGISTRY)
	return _registry

static func read(path: String) -> Dictionary:
	var file := FileAccess.open(path,FileAccess.READ)
	if file == null:return {}
	var data = JSON.parse_string(file.get_as_text())
	return data if data is Dictionary else {}

## Static checks plus every named model node resolved in its source GLB.
static func errors(data: Dictionary) -> Array[String]:
	var found: Array[String] = []
	if data.get("version",0) != 1:return ["Unsupported visual model registry."]
	for id in data.get("sources",{}):
		var path: String = data.sources[id].get("path","")
		if not ResourceLoader.exists(path):found.append("Missing model source: "+id)
	for table in ["parts","instances"]:
		for key in data.get(table,{}):
			var entry: Dictionary = data[table][key]
			if not data.get("sources",{}).has(entry.get("source","")):found.append("Unknown model source for "+key);continue
			if not ["source","local"].has(entry.get("frame","source")):found.append("Unknown model frame for "+key)
			if model_node(data,entry.source,entry.get("node","")).is_empty():found.append("Missing model node for "+key+": "+str(entry.get("node","")))
	for entry in data.get("attachments",[]):
		if not data.get("sources",{}).has(entry.get("source","")):found.append("Unknown attachment source: "+str(entry.get("id","")));continue
		if entry.get("assembly","").is_empty() or entry.get("slot","").is_empty():found.append("Attachment needs an assembly slot: "+str(entry.get("id","")))
		if not ["source","slot"].has(entry.get("frame","source")):found.append("Unknown attachment frame: "+str(entry.get("id","")))
		if _selected(data,entry).is_empty():found.append("Attachment selects no model nodes: "+str(entry.get("id","")))
	return found

## Attachment references checked against assembly definitions
## ({definition id: definition}, as in robot/leg definitions JSON).
static func definition_errors(data: Dictionary, definitions: Dictionary) -> Array[String]:
	var found: Array[String] = []
	for entry in data.get("attachments",[]):
		var id := str(entry.get("id",""))
		var definition: Dictionary = definitions.get(entry.get("assembly",""),{})
		if definition.is_empty():found.append("Unknown attachment assembly: "+id);continue
		if not definition.get("slots",{}).has(entry.get("slot","")):found.append("Unknown attachment slot: "+id)
		var milestone := str(entry.get("milestone",""))
		if not milestone.is_empty() and not definition.get("milestones",{}).has(milestone) and not definition.get("supplied_milestones",[]).has(milestone):found.append("Unknown attachment milestone: "+id)
		var parent := str(entry.get("parent_assembly",""))
		if not parent.is_empty() and not definitions.has(parent):found.append("Unknown attachment parent assembly: "+id)
	return found

## Model records of one source GLB, keyed by glTF extras instance_id (else
## node name): {name, mesh, transform (GLB space), extras}. Loaded once.
static func source_nodes(data: Dictionary, source_id: String) -> Dictionary:
	var path: String = data.get("sources",{}).get(source_id,{}).get("path","")
	if path.is_empty() or not ResourceLoader.exists(path):return {}
	if not _scenes.has(path):
		var scene: Node = load(path).instantiate()
		var index: Dictionary = {}
		for node in scene.find_children("*","MeshInstance3D",true,false):
			if node.mesh == null:continue
			var info: Dictionary = node.get_meta("extras",{})
			var pose: Transform3D = node.transform
			var parent: Node = node.get_parent()
			while parent is Node3D and parent != scene:
				pose = parent.transform*pose
				parent = parent.get_parent()
			index[str(info.get("instance_id",node.name))] = {"name":String(node.name),"mesh":node.mesh,"transform":pose,"extras":info}
		# Only the mesh resources are kept; the scene instance is not.
		scene.free()
		_scenes[path] = index
	return _scenes[path]

static func model_node(data: Dictionary, source_id: String, node_name: String) -> Dictionary:
	return source_nodes(data,source_id).get(node_name,{})

## The model mesh with kit materials bound as surface materials (not overrides,
## so assembly render groups can merge it). Without an offset the imported mesh
## is bound in place: no copy and no GPU read-back; its placeholder K.* materials
## have no other use. `offset` re-bases the vertices into a new mesh.
## Cached: every instance of one model shares one mesh.
static func finished_mesh(source: Mesh, offset := Transform3D.IDENTITY) -> Mesh:
	var key := "%d|%s" % [source.get_instance_id(),offset]
	if _meshes.has(key):return _meshes[key]
	var made: Mesh
	if offset.is_equal_approx(Transform3D.IDENTITY):
		made = source
		for surface in made.get_surface_count():made.surface_set_material(surface,_kit(source.surface_get_material(surface)))
	else:
		var imported := RenderGroup.without_lods(source)
		for surface in imported.get_surface_count():imported.set_surface_material(surface,_kit(imported.get_surface_material(surface)))
		var placed := RenderGroup.merge_by_material([imported] as Array[ImporterMesh],[offset] as Array[Transform3D])
		placed.generate_lods(60,0,[])
		var shadow: ImporterMesh = preload("res://scripts/mirrored_sources.gd").shadow_from_importer(placed)
		made = placed.get_mesh()
		made.shadow_mesh = shadow.get_mesh()
		made.resource_name = source.resource_name
	_meshes[key] = made
	return made

static func _kit(material: Material) -> Material:
	if material != null and Finish.FINISHES.has(material.resource_name):return Finish.material(material.resource_name)
	return material

## The registry entry for one physical source, by instance then part number.
static func part_entry(data: Dictionary, source_uid: String, part_id: String) -> Dictionary:
	var entry: Dictionary = data.get("instances",{}).get(source_uid,{})
	if entry.is_empty():entry = data.get("parts",{}).get(part_id,{})
	return entry

static func has_part_models(data: Dictionary) -> bool:
	return not data.get("parts",{}).is_empty() or not data.get("instances",{}).is_empty()

## Swap a blockout visual's mesh for its registered model. `source_transform`
## is the part's source pose in the model's coordinates ("frame": "source").
## Returns false and leaves the blockout when no model is registered or found.
static func apply_part(visual: MeshInstance3D, source_uid: String, part_id: String, source_transform: Transform3D, data: Dictionary = registry()) -> bool:
	var entry := part_entry(data,source_uid,part_id)
	if entry.is_empty():return false
	var node := model_node(data,entry.get("source",""),entry.get("node",""))
	if node.is_empty():return false
	var offset := Transform3D.IDENTITY
	if entry.get("frame","source") == "source":offset = source_transform.affine_inverse()*node.transform
	visual.mesh = finished_mesh(node.mesh,offset)
	_tag(visual,node,entry.source)
	return true

static func _tag(visual: MeshInstance3D, node: Dictionary, source_id: String) -> void:
	var info: Dictionary = node.extras
	visual.set_meta("visual_model",source_id+":"+str(info.get("instance_id",node.name)))
	if not str(info.get(MERGE_META,"")).is_empty():visual.set_meta(MERGE_META,str(info[MERGE_META]))

static func _selected(data: Dictionary, entry: Dictionary) -> Array:
	var nodes := source_nodes(data,entry.get("source",""))
	var wanted: Array = entry.get("nodes",[])
	var groups: Array = entry.get("merge_groups",[])
	var result: Array = []
	for id in nodes:
		if not wanted.is_empty() and not wanted.has(id):continue
		if not groups.is_empty() and not groups.has(str(nodes[id].extras.get(MERGE_META,""))):continue
		result.append(nodes[id])
	return result

## Assemblies in `model` whose definition carries an attachment.
static func attachment_owners(model: AssemblyModel, data: Dictionary) -> Array[String]:
	var result: Array[String] = []
	if data.get("attachments",[]).is_empty():return result
	for id in model.assemblies:
		if not attachments(data,model.assemblies[id].definition).is_empty():result.append(id)
	return result

static func attachments(data: Dictionary, definition_id: String) -> Array:
	return data.get("attachments",[]).filter(func(entry):return entry.get("assembly","") == definition_id)

## One visual-only group: a container in the source's coordinates holding one
## merged mesh per GLB merge_group. Merged meshes are cached for the session, so
## showing the group again costs nothing. The first build shows the individual
## kit-finished pieces until its worker merge lands, then frees them.
static func build_attachment(data: Dictionary, entry: Dictionary) -> Node3D:
	var container := Node3D.new()
	container.name = "VisualModel_"+str(entry.get("id","")).to_pascal_case()
	container.set_meta(ATTACHMENT_META,str(entry.get("id","")))
	container.set_meta(VISUAL_ONLY_META,true)
	var groups: Dictionary = {}
	for node in _selected(data,entry):
		var group := str(node.extras.get(MERGE_META,""))
		if not groups.has(group):groups[group] = []
		groups[group].append(node)
	var waiting: Dictionary = {}
	for group in groups:
		var key := merge_key(entry.source,group,groups[group])
		if _merged.has(key):
			container.add_child(_merged_instance(key,group))
			continue
		_request_merge(key,groups[group])
		var pieces: Array = []
		for node in groups[group]:
			var visual := MeshInstance3D.new()
			visual.name = node.name
			visual.mesh = finished_mesh(node.mesh)
			visual.transform = node.transform
			_tag(visual,node,entry.source)
			container.add_child(visual)
			pieces.append(visual)
		waiting[key] = {"group":group,"pieces":pieces}
	if not waiting.is_empty():
		var builder := Builder.new()
		builder.name = "MergeWait"
		builder.waiting = waiting
		container.add_child(builder)
	return container

static func merge_key(source_id: String, group: String, nodes: Array) -> String:
	var ids: Array = nodes.map(func(node):return str(node.extras.get("instance_id",node.name)))
	return "%s|%s|%d" % [source_id,group,ids.hash()]

static func merged_mesh(key: String) -> Mesh:
	return _merged.get(key)

static func merging() -> bool:
	return not _merging.is_empty()

static func _merged_instance(key: String, group: String) -> MeshInstance3D:
	var visual := MeshInstance3D.new()
	visual.name = "Merged_"+(group if not group.is_empty() else "ungrouped").to_pascal_case()
	visual.mesh = _merged[key]
	if not group.is_empty():visual.set_meta(MERGE_META,group)
	return visual

## Read the pieces back once (main thread), merge and build LODs on a worker.
static func _request_merge(key: String, nodes: Array) -> void:
	if _merged.has(key) or _merging.has(key):return
	var meshes: Array[ImporterMesh] = []
	var transforms: Array[Transform3D] = []
	for node in nodes:
		meshes.append(RenderGroup.without_lods(finished_mesh(node.mesh)))
		transforms.append(node.transform)
	var work := {"meshes":meshes,"transforms":transforms}
	_merging[key] = {"task":WorkerThreadPool.add_task(RenderGroup._compile.bind(work),false,"Visual model merge"),"work":work}

## Main thread: finish a completed merge into the cache. `wait` blocks.
static func _collect(key: String, wait := false) -> bool:
	if _merged.has(key):return true
	if not _merging.has(key):return false
	var job: Dictionary = _merging[key]
	if not wait and not WorkerThreadPool.is_task_completed(job.task):return false
	WorkerThreadPool.wait_for_task_completion(job.task)
	_merging.erase(key)
	var mesh: ArrayMesh = job.work.mesh.get_mesh()
	mesh.shadow_mesh = job.work.shadow.get_mesh()
	_merged[key] = mesh
	return true

## Swaps a container's individual pieces for the cached merged meshes once ready.
class Builder extends Node:
	var waiting: Dictionary = {}

	func _ready() -> void:
		process_mode = Node.PROCESS_MODE_ALWAYS

	func _process(_delta: float) -> void:
		for key in waiting.keys():
			if not VisualModelsScript._collect(key):continue
			_swap(key)
		if waiting.is_empty():queue_free()

	func _swap(key: String) -> void:
		var parent := get_parent()
		for piece in waiting[key].pieces:
			if is_instance_valid(piece):parent.remove_child(piece);piece.queue_free()
		parent.add_child(VisualModelsScript._merged_instance(key,waiting[key].group))
		waiting.erase(key)

	func _notification(what: int) -> void:
		# Never leave a worker task unjoined when the container goes away.
		if what == NOTIFICATION_PREDELETE:
			for key in waiting:VisualModelsScript._collect(key,true)

## Add or remove each attachment of `body`'s assembly definition. `shown(entry)`
## says whether it belongs now; `anchor(entry)` is its pose in body space.
static func sync_attachments(body: Node3D, definition_id: String, shown: Callable, anchor: Callable, data: Dictionary = registry()) -> bool:
	var changed := false
	var existing: Dictionary = {}
	for child in body.get_children():
		if child.has_meta(ATTACHMENT_META):existing[child.get_meta(ATTACHMENT_META)] = child
	for entry in attachments(data,definition_id):
		var id: String = entry.get("id","")
		var present: Node3D = existing.get(id)
		existing.erase(id)
		if not shown.call(entry):
			if present != null:body.remove_child(present);present.queue_free();changed = true
			continue
		if present == null:
			present = build_attachment(data,entry)
			body.add_child(present)
			changed = true
		present.transform = anchor.call(entry)
	for stale in existing.values():
		body.remove_child(stale);stale.queue_free();changed = true
	return changed
