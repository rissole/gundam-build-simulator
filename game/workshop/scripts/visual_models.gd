extends RefCounted
## Detailed Blender models standing in for blockout visuals, part by part.
## Data: res://assets/robot-look/visual-models.json (format in its README).
## A registered part keeps its item identity, collision profile, slot pose and
## source mesh (aim points, ghosts and collision read the source); only the
## rendered mesh changes. Unregistered parts keep their blockout.
## Attachments are visual-only model groups shown on an assembly slot: no
## collision, no pickup refinement and no part identity in the build.
## `"mirror": true` (an R- source, or an attachment on the right leg) shows the
## left-hand model reflected across X, the way mirrored_sources.gd makes R-
## blockouts: the reflection is baked into the vertices, so node transforms
## stay rotations (no negative scale reaches the renderer).
const REGISTRY = "res://assets/robot-look/visual-models.json"
const Finish = preload("res://scripts/robot_kit_finish.gd")
const RenderGroup = preload("res://scripts/assembly_render_group.gd")
const MERGE_META = "merge_group"
const VISUAL_ONLY_META = "visual_only"
const ATTACHMENT_META = "visual_attachment"
const INSTALLED_META = "visual_model_installed"
const MIRROR_META = "visual_model_mirrored"
const Mirror = preload("res://scripts/mirrored_sources.gd")
const VisualModelsScript = preload("res://scripts/visual_models.gd")

static var _registry = null
static var _scenes: Dictionary = {}
static var _meshes: Dictionary = {}
static var _merged: Dictionary = {}
static var _merging: Dictionary = {}
static var _wholes: Dictionary = {}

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
		var lod := installed_source(data,id)
		if not lod.is_empty() and (not data.sources.has(lod) or installed_in(data,id).is_empty()):found.append("Installed variant needs a source and an assembly: "+id)
		if data.sources[id].get("offset",[0,0,0]).size() != 3:found.append("Source offset needs x, y, z: "+id)
	for table in ["parts","instances"]:
		for key in data.get(table,{}):
			var entry: Dictionary = data[table][key]
			if not data.get("sources",{}).has(entry.get("source","")):found.append("Unknown model source for "+key);continue
			if not ["source","local"].has(entry.get("frame","source")):found.append("Unknown model frame for "+key)
			if entry.get("mirror",false) and not str(key).begins_with("R-"):found.append("Mirrored model needs an R- source: "+key)
			for node in [entry.get("node","")]+entry.get("with",[])+([entry.fitted_node] if entry.has("fitted_node") else []):
				if model_node(data,entry.source,node).is_empty():found.append("Missing model node for "+key+": "+str(node))
	for entry in data.get("attachments",[]):
		if not data.get("sources",{}).has(entry.get("source","")):found.append("Unknown attachment source: "+str(entry.get("id","")));continue
		if entry.get("assembly","").is_empty() or entry.get("slot","").is_empty():found.append("Attachment needs an assembly slot: "+str(entry.get("id","")))
		if not ["source","slot"].has(entry.get("frame","source")):found.append("Unknown attachment frame: "+str(entry.get("id","")))
		if _selected(data,entry).is_empty():found.append("Attachment selects no model nodes: "+str(entry.get("id","")))
		var nodes := source_nodes(data,entry.source)
		for id in entry.get("nodes",[]):
			if model_node(data,entry.source,str(id)).is_empty():found.append("Missing attachment node for "+str(entry.get("id",""))+": "+str(id))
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
## node name): {name, mesh, transform, extras}. Loaded once. `transform` is in
## the game's source space: the GLB pose, then the source's optional `offset`
## ([x, y, z] metres, GLB space to the assembly's source space).
## Split parts (`blender_export.py --split`): the instance node is an empty and
## its pieces carry only merge/motion/render tags. A piece inherits the
## instance's extras (its own keys win) and is keyed `<instance_id>.<piece>`;
## the whole part is still found by its instance id (see model_node).
static func source_nodes(data: Dictionary, source_id: String) -> Dictionary:
	var path: String = data.get("sources",{}).get(source_id,{}).get("path","")
	if path.is_empty() or not ResourceLoader.exists(path):return {}
	if not _scenes.has(path):
		var scene: Node = load(path).instantiate()
		var index: Dictionary = {}
		for node in scene.find_children("*","MeshInstance3D",true,false):
			if node.mesh == null:continue
			var info: Dictionary = node.get_meta("extras",{})
			var key := str(info.get("instance_id",node.name))
			var pose: Transform3D = node.transform
			var parent: Node = node.get_parent()
			var owner_node: Node = null
			while parent is Node3D and parent != scene:
				if owner_node == null and not info.has("instance_id") and parent.get_meta("extras",{}).has("instance_id"):owner_node = parent
				pose = parent.transform*pose
				parent = parent.get_parent()
			if owner_node != null:
				var inherited: Dictionary = owner_node.get_meta("extras",{}).duplicate()
				inherited.merge(info,true)
				info = inherited
				var piece := String(node.name).trim_prefix(String(owner_node.name)+"_")
				key = str(info.instance_id)+"."+piece
				info["piece"] = piece
			index[key] = {"name":String(node.name),"mesh":node.mesh,"transform":pose,"extras":info}
		# Only the mesh resources are kept; the scene instance is not.
		scene.free()
		_scenes[path] = index
	var offset := source_offset(data,source_id)
	var frames: Dictionary = data.get("sources",{}).get(source_id,{}).get("frame_offsets",{})
	if offset == Transform3D.IDENTITY and frames.is_empty():return _scenes[path]
	var key := path+"|"+str(offset)+"|"+str(frames)
	if not _scenes.has(key):
		var moved: Dictionary = {}
		for id in _scenes[path]:
			var record: Dictionary = _scenes[path][id].duplicate()
			var frame := str(record.extras.get("render_frame",""))
			record.transform = (_shift(frames[frame]) if frames.has(frame) else offset)*record.transform
			moved[id] = record
		_scenes[key] = moved
	return _scenes[key]

## GLB space to the assembly's source space (`offset` on the source entry).
## `frame_offsets` ({render_frame: [x, y, z]}) replaces it for the nodes of a
## child assembly whose sources sit in their own frame (the hip's lean cradle).
static func source_offset(data: Dictionary, source_id: String) -> Transform3D:
	return _shift(data.get("sources",{}).get(source_id,{}).get("offset",[0,0,0]))

static func _shift(values: Array) -> Transform3D:
	return Transform3D(Basis.IDENTITY,Vector3(values[0],values[1],values[2]))

## One model record by key. An instance id of a split part, whose pieces are
## indexed as `<id>.<piece>`, resolves to all its pieces merged into one mesh
## (built once, about the first piece's pose). `with` (an entry's `with`) names
## more instances of the GLB drawn as one with it.
## `whole` with only what `cuts[name]` cuts out (_shells), or for "body" the rest.
static func _cut(key: String, whole: Dictionary, cuts: Dictionary, name: String) -> Dictionary:
	var made := ArrayMesh.new();var mesh: Mesh = whole.mesh
	var wanted: int = 0 if name=="body" else cuts.keys().find(name)+1
	if not _shell_marks.has(key):_shell_marks[key] = _shells(whole,cuts.values())
	for surface in mesh.get_surface_count():
		var arrays := mesh.surface_get_arrays(surface)
		var order: PackedInt32Array = arrays[Mesh.ARRAY_INDEX];var marks: PackedByteArray = _shell_marks[key][surface];var kept := PackedInt32Array()
		for n in marks.size():
			if marks[n]==wanted:kept.append_array([order[n*3],order[n*3+1],order[n*3+2]])
		if kept.is_empty():continue
		arrays[Mesh.ARRAY_INDEX] = kept
		# Only the corners it uses, or its box would be the whole part's.
		var tool := SurfaceTool.new();tool.create_from_arrays(arrays);tool.deindex();tool.index();tool.commit(made)
		made.surface_set_material(made.get_surface_count()-1,mesh.surface_get_material(surface))
	made.resource_name = str(mesh.resource_name)+"."+name
	return whole.merged({"mesh":made},true)

static var _shell_marks: Dictionary = {}
## Each surface's triangles marked with the box (1 up; 0 for none) their closed shell lies wholly inside.
## A nut is a shell of its own round its pipe, so it comes away whole and the pipe stays whole.
static func _shells(whole: Dictionary, boxes: Array) -> Array:
	var mesh: Mesh = whole.mesh;var places := {};var parent := PackedInt32Array();var corners: Array = []
	for surface in mesh.get_surface_count():
		var arrays := mesh.surface_get_arrays(surface);var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var place := PackedInt32Array()
		for p in points:
			var at := p.snapped(Vector3.ONE*.00005)
			if not places.has(at):places[at] = parent.size();parent.append(parent.size())
			place.append(places[at])
		var corner := PackedInt32Array()
		for n in arrays[Mesh.ARRAY_INDEX]:corner.append(place[n])
		corners.append(corner)
		for n in range(0,corner.size(),3):
			for k in 2:
				var a := _root(parent,corner[n]);var b := _root(parent,corner[n+k+1])
				if a!=b:parent[a] = b
	var inside: Array = boxes.map(func(box):
		var lo := Vector3(box[0][0],box[0][1],box[0][2])
		return AABB(lo,Vector3(box[1][0],box[1][1],box[1][2])-lo))
	var mark := {}
	for at in places:
		var root := _root(parent,places[at]);var p: Vector3 = whole.transform*at
		var here: int = inside.find_custom(func(box):return box.has_point(p))+1
		if mark.get(root,here)!=here:here = 0
		mark[root] = here
	return corners.map(func(corner):
		var marks := PackedByteArray()
		for n in range(0,corner.size(),3):marks.append(mark[_root(parent,corner[n])])
		return marks)

static func _root(parent: PackedInt32Array, n: int) -> int:
	while parent[n]!=n:n = parent[n]
	return n

static func model_node(data: Dictionary, source_id: String, node_name: String, with: Array = []) -> Dictionary:
	var nodes := source_nodes(data,source_id)
	if with.is_empty() and nodes.has(node_name) or node_name.is_empty():return nodes.get(node_name,{})
	var key := source_id+"|"+node_name+("" if with.is_empty() else "|"+"|".join(with))
	if _wholes.has(key):return _wholes[key]
	# A part's loose ends (line_couplings.gd): "<node>.body" without them, "<node>.<end>" each alone.
	var part := node_name.get_basename();var cuts: Dictionary = data.get("sources",{}).get(source_id,{}).get("cuts",{}).get(part,{})
	if not cuts.is_empty() and (node_name.get_extension()=="body" or cuts.has(node_name.get_extension())):
		_wholes[key] = _cut(source_id+"|"+part,model_node(data,source_id,part),cuts,node_name.get_extension());return _wholes[key]
	var pieces: Array = []
	if nodes.has(node_name):
		pieces.append(nodes[node_name])
		for id in with:
			if nodes.has(id):pieces.append(nodes[id])
	for id in nodes:
		if id.begins_with(node_name+".") and nodes[id].extras.has("piece"):pieces.append(nodes[id])
	if pieces.is_empty():return {}
	var base: Transform3D = pieces[0].transform
	var meshes: Array[ImporterMesh] = []
	var transforms: Array[Transform3D] = []
	for piece in pieces:
		meshes.append(RenderGroup.without_lods(finished_mesh(piece.mesh)))
		transforms.append(base.affine_inverse()*piece.transform)
	var merged := RenderGroup.merge_by_material(meshes,transforms)
	var mesh := RenderGroup.finished(merged,RenderGroup.detail(merged))
	mesh.resource_name = node_name
	var extras: Dictionary = pieces[0].extras.duplicate()
	extras.erase("piece")
	# Pieces may move separately (motion_group); merged, the part is rigid.
	extras[MERGE_META] = ""
	_wholes[key] = {"name":node_name,"mesh":mesh,"transform":base,"extras":extras}
	return _wholes[key]

## The model mesh with kit materials bound as surface materials (not overrides,
## so assembly render groups can merge it). Without an offset the imported mesh
## is bound in place: no copy and no GPU read-back; its placeholder K.* materials
## have no other use. `offset` re-bases the vertices into a new mesh.
## Cached: every instance of one model shares one mesh.
## `mirror` first reflects the source across X through mirrored_sources.gd
## (vertices, normals and tangents reflected; winding and imported LOD indices
## reversed). The reflection is kept only as the result at the identity offset;
## a re-based copy keeps none of it.
static func finished_mesh(source: Mesh, offset := Transform3D.IDENTITY, mirror := false) -> Mesh:
	var key := _mesh_key(source,offset,mirror)
	if _meshes.has(key):return _meshes[key]
	var made: Mesh
	if mirror:
		var named := source.resource_name
		source = Mirror.reflect_mesh(source,false)
		source.resource_name = named
	if offset.is_equal_approx(Transform3D.IDENTITY):
		made = source
		for surface in made.get_surface_count():made.surface_set_material(surface,_kit(source.surface_get_material(surface)))
	else:
		var imported := RenderGroup.without_lods(source)
		for surface in imported.get_surface_count():imported.set_surface_material(surface,_kit(imported.get_surface_material(surface)))
		var placed := RenderGroup.merge_by_material([imported] as Array[ImporterMesh],[offset] as Array[Transform3D])
		made = RenderGroup.finished(placed,RenderGroup.detail(placed))
		made.resource_name = source.resource_name
	_meshes[key] = made
	return made

static func _mesh_key(source: Mesh, offset: Transform3D, mirror: bool) -> String:
	return "%d|%s|%s" % [source.get_instance_id(),offset,mirror]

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
## `installed`: the part sits in an assembly mounted in its source's
## `installed.in` assembly (e.g. a cartridge in the pelvis), which then shows
## the `installed.source` model (an authored LOD) when it has the same node.
static func apply_part(visual: MeshInstance3D, source_uid: String, part_id: String, source_transform: Transform3D, data: Dictionary = registry(), installed := false) -> bool:
	var entry := part_entry(data,source_uid,part_id)
	if entry.is_empty():return false
	var source_id: String = entry.get("source","")
	var lod: String = installed_source(data,source_id) if installed else ""
	var node := model_node(data,lod,entry.get("node","")) if not lod.is_empty() else {}
	# A fitted part whose moving piece a machine draws shows the rest alone.
	if installed and entry.has("fitted_node"):lod = source_id;node = model_node(data,source_id,entry.fitted_node)
	if node.is_empty():node = model_node(data,source_id,entry.get("node",""),entry.get("with",[]))
	else:source_id = lod
	if node.is_empty():return false
	var mirror: bool = entry.get("mirror",false)
	if mirror:node = mirrored(node)
	var offset := Transform3D.IDENTITY
	if entry.get("frame","source") == "source":offset = source_transform.affine_inverse()*node.transform
	visual.mesh = finished_mesh(node.mesh,offset,mirror)
	_tag(visual,node,source_id)
	visual.set_meta(INSTALLED_META,not lod.is_empty() and source_id == lod)
	visual.set_meta(MIRROR_META,mirror)
	return true

## A model record reflected across its source space's X = 0 plane: the pose
## conjugated so it stays a rotation (an R- source's pose is its original's
## conjugated the same way) and `mirror` set, so finished_mesh reflects the
## mesh. A reflected mesh has no welded shadow mesh (a re-based copy builds
## one, and a mesh without one shadows with itself).
static func mirrored(node: Dictionary) -> Dictionary:
	if node.is_empty():return node
	var flip := Transform3D(Basis.FLIP_X,Vector3.ZERO)
	var record := node.duplicate()
	record.transform = flip*node.transform*flip
	record["mirror"] = true
	return record

## The installed-variant source of a model source, or "".
static func installed_source(data: Dictionary, source_id: String) -> String:
	return str(data.get("sources",{}).get(source_id,{}).get("installed",{}).get("source",""))

## The assembly definition whose mounted parts use the installed variant, or "".
static func installed_in(data: Dictionary, source_id: String) -> String:
	return str(data.get("sources",{}).get(source_id,{}).get("installed",{}).get("in",""))

## The installed-variant condition for a stock source (its registry entry's
## source), or "" when it has no variant.
static func variant_assembly(data: Dictionary, source_uid: String, part_id: String) -> String:
	var entry := part_entry(data,source_uid,part_id)
	return "" if entry.is_empty() else str(entry.get("fitted_in",installed_in(data,entry.get("source",""))))

static func _tag(visual: MeshInstance3D, node: Dictionary, source_id: String) -> void:
	var info: Dictionary = node.extras
	var piece := str(info.get("piece",""))
	visual.set_meta("visual_model",source_id+":"+str(info.get("instance_id",node.name))+("" if piece.is_empty() else "."+piece))
	if not str(info.get(MERGE_META,"")).is_empty():visual.set_meta(MERGE_META,str(info[MERGE_META]))

static func _selected(data: Dictionary, entry: Dictionary) -> Array:
	var nodes := source_nodes(data,entry.get("source",""))
	var wanted: Array = entry.get("nodes",[])
	var groups: Array = entry.get("merge_groups",[])
	var result: Array = []
	for id in nodes:
		# A part in pieces that move apart is listed by its own name: every piece of it.
		if not wanted.is_empty() and not wanted.has(id) and not (nodes[id].extras.has("piece") and wanted.has(id.get_basename())):continue
		if not groups.is_empty() and not groups.has(str(nodes[id].extras.get(MERGE_META,""))):continue
		result.append(mirrored(nodes[id]) if entry.get("mirror",false) else nodes[id])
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
		var key := merge_key(entry.source+("|mirror" if entry.get("mirror",false) else ""),group,groups[group])
		if _merged.has(key):
			container.add_child(_merged_instance(key,group))
			continue
		_request_merge(key,groups[group])
		var pieces: Array = []
		for node in groups[group]:
			var visual := MeshInstance3D.new()
			visual.name = node.name
			visual.mesh = finished_mesh(node.mesh,Transform3D.IDENTITY,node.get("mirror",false))
			visual.transform = node.transform
			_tag(visual,node,entry.source)
			visual.set_meta(MIRROR_META,entry.get("mirror",false))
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
	var ids: Array = nodes.map(func(node):return str(node.extras.get("instance_id",node.name))+"."+str(node.extras.get("piece","")))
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
	# Reflected pieces only stand in until the merge lands: dropped from the cache then.
	var drop: Array[String] = []
	for node in nodes:
		var mirror: bool = node.get("mirror",false)
		meshes.append(RenderGroup.without_lods(finished_mesh(node.mesh,Transform3D.IDENTITY,mirror)))
		transforms.append(node.transform)
		if mirror:drop.append(_mesh_key(node.mesh,Transform3D.IDENTITY,true))
	var work := {"meshes":meshes,"transforms":transforms,"drop":drop}
	_merging[key] = {"task":WorkerThreadPool.add_task(RenderGroup._compile.bind(work),false,"Visual model merge"),"work":work}

## Main thread: finish a completed merge into the cache. `wait` blocks.
static func _collect(key: String, wait := false) -> bool:
	if _merged.has(key):return true
	if not _merging.has(key):return false
	var job: Dictionary = _merging[key]
	if not wait and not WorkerThreadPool.is_task_completed(job.task):return false
	WorkerThreadPool.wait_for_task_completion(job.task)
	_merging.erase(key)
	for stale in job.work.drop:_meshes.erase(stale)
	var mesh: ArrayMesh = RenderGroup.finished(job.work.mesh,job.work.shadow)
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
