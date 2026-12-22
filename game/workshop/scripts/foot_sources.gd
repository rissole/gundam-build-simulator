extends RefCounted
## The foot's sources: the FA-02 part frames in res://assets/foot-fa02/sources.json
## (tools/author_foot_sources.py; design/game/fa02-identity-switch-plan.md §3.1)
## over the meshes of the foot GLBs (`foot_glbs` in foot-build-content.json).
## Each source's transform is its part frame, in the foot's source space (metres,
## X robot right, Y up, -Z forward); its mesh is the GLB node's mesh re-based into
## that frame (frame⁻¹·node) with the kit materials bound
## (VisualModels.finished_mesh). A node whose frame is its own pose keeps sharing
## its imported mesh; the 65 that fall back to another frame origin get a copy.
const SOURCES = "res://assets/foot-fa02/sources.json"
const VisualModels = preload("res://scripts/visual_models.gd")

static var _data = null

## sources.json, parsed once.
static func data() -> Dictionary:
	if _data == null:_data = JSON.parse_string(FileAccess.get_file_as_string(SOURCES))
	return _data

static func _transform(pose: Dictionary) -> Transform3D:
	var q: Array = pose.quaternion
	var p: Array = pose.position
	return Transform3D(Basis(Quaternion(q[0],q[1],q[2],q[3])),Vector3(p[0],p[1],p[2]))

## The part frame of one foot source.
static func frame(uid: String) -> Transform3D:
	return _transform(data().sources[uid].frame)

## {uid: {mesh, transform, family}} for every id in sources.json, from `glbs`
## (res:// paths). Nodes are indexed by their extras instance_id, else their bare
## id (`family__NNN`).
static func load_sources(glbs: Array) -> Dictionary:
	var records: Dictionary = data().sources
	var out := {}
	for path in glbs:
		var scene: Node = load(path).instantiate()
		for node in scene.find_children("*","MeshInstance3D",true,false):
			if node.mesh == null:continue
			var info: Dictionary = node.get_meta("extras",{})
			var uid := str(info.get("instance_id",""))
			if uid.is_empty():
				var sections := String(node.name).split("__")
				if sections.size() < 2:continue
				uid = sections[0]+"__"+sections[1]
			assert(records.has(uid),"Foot GLB node not in sources.json: "+uid)
			assert(not out.has(uid),"Foot source in two GLBs: "+uid)
			var record: Dictionary = records[uid]
			var part_frame := _transform(record.frame)
			var offset := _transform(record.node_offset)
			# The GLB pose and sources.json must agree (a stale sources.json fails here).
			var pose: Transform3D = node.transform
			var parent: Node = node.get_parent()
			while parent is Node3D and parent != scene:
				pose = parent.transform*pose
				parent = parent.get_parent()
			assert((part_frame*offset).origin.distance_to(pose.origin) < .0005,"Foot source frame disagrees with its GLB node: "+uid)
			out[uid] = {"mesh":VisualModels.finished_mesh(node.mesh,offset),"transform":part_frame,"family":uid.get_slice("__",0)}
		scene.free()
	assert(out.size() == records.size(),"Foot GLBs supply %d of %d foot sources"%[out.size(),records.size()])
	return out
