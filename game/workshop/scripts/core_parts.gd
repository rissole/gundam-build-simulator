extends RefCounted
## The power core's pieces: res://assets/power-core/core-parts.json
## (tools/author_core_parts.py) over its model GLBs, and in the same form the chest's
## (CHEST, tools/author_chest_parts.py), whose frame is the robot's own, and the calf engine's
## (ENGINE, tools/author_leg_engine.py), whose bell opens to +Y. A piece's mesh is its model
## with the kit's finishes, one Mesh resource for every copy, so the piece in the
## hand, on the bench and in the finished core is the same model.
## Frame: metres, origin on the core's axis, X the player's side on the rig, Y up,
## -Z the core's nose. Where that frame stands in the hangar is `place`.
const PARTS = "res://assets/power-core/core-parts.json"
const CHEST = "res://assets/chest/chest-parts.json"
const ENGINE = "res://assets/leg-engine/engine-parts.json"
const BAND = "res://assets/boosters/band.json"
const PUMP = "res://assets/boosters/pump.json"
const CHAMBER = "res://assets/boosters/chamber.json"
const EYE = "res://assets/head/head-parts.json"
const FINGER = "res://assets/arms/finger-parts.json"
const THRUST = "res://assets/boosters/thrust.json"
const BELL = "res://assets/boosters/bell.json"
const FILES = [PARTS,CHEST,ENGINE,BAND,PUMP,CHAMBER,THRUST,BELL,EYE,FINGER]
## The chest's pieces the game doesn't have yet. Nothing loads it at the start, and it isn't in the
## web build: a stage's pieces belong in CHEST (author_chest_parts.py, STOCK).
const REST = "res://assets/chest/rest/chest-rest.json"
## Head A uses the stand seat as origin. Only explicit requests for modelled
## head pieces can open this file. Missing design slots have no mesh.
const HEAD_REST = "res://assets/head/rest/head-rest.json"
const VisualModels = preload("res://scripts/visual_models.gd")
const RenderGroup = preload("res://scripts/assembly_render_group.gd")
const Finish = preload("res://scripts/robot_kit_finish.gd")
const Kit = preload("res://scripts/rig_kit.gd")
## A build's own source ids for a core-parts.json piece (core-build.json
## "sources"): the wound inner layer, whose own id there is a reel's stock item.
const ALIASES = {"PC-307__wound":"PC-307__001","PC-307__wound2":"PC-307__002",
	"PC-307__wound3":"PC-307__003","PC-307__wound4":"PC-307__004"}

static var _data: Dictionary = {}
static var _models: Dictionary = {}
static var _wholes: Dictionary = {}

## A parts file, parsed once.
static func data(path := PARTS) -> Dictionary:
	if not _data.has(path):_data[path] = JSON.parse_string(FileAccess.get_file_as_string(path))
	return _data[path]

## The parts file a source is in.
static func file(uid: String) -> String:
	for path in FILES:
		if data(path).sources.has(ALIASES.get(uid,uid)):return path
	if FileAccess.file_exists(REST) and data(REST).sources.has(uid):return REST
	return HEAD_REST if FileAccess.file_exists(HEAD_REST) and data(HEAD_REST).sources.has(uid) else ""

## A source's record in its parts file.
static func source_record(uid: String) -> Dictionary:return data(file(uid)).sources[ALIASES.get(uid,uid)]

## A piece's finished pose in the core's frame.
static func seat(uid: String) -> Transform3D:
	var record: Dictionary = source_record(uid)
	var q: Array = record.quaternion
	var p: Array = record.position
	return Transform3D(Basis(Quaternion(q[0],q[1],q[2],q[3])),Vector3(p[0],p[1],p[2]))

## {node: [{name, mesh, offset}]} of one model GLB: a piece's own mesh, and for a
## winding its twelve turns, each in the piece's frame.
static func model(id: String, path := PARTS) -> Dictionary:
	var glb: String = data(path).models[id]
	if _models.has(glb):return _models[glb]
	var scene: Node = load(glb).instantiate()
	var found := {}
	for node in scene.get_children():
		if not node.get_meta("extras",{}).has("instance_id"):continue
		var meshes: Array = []
		_collect(node,Transform3D.IDENTITY,meshes)
		found[String(node.get_meta("extras").instance_id)] = {"pose":(node as Node3D).transform,"pieces":meshes}
	scene.free()
	_models[glb] = found
	return found

static func _collect(node: Node, pose: Transform3D, into: Array) -> void:
	if node is MeshInstance3D and node.mesh != null:into.append({"name":String(node.name),"mesh":node.mesh,"offset":pose})
	for child in node.get_children():
		if child is Node3D:_collect(child,pose*child.transform,into)

## The finished meshes of a piece, in its own frame: one, or a winding's turns.
static func pieces(uid: String) -> Array:
	var record: Dictionary = source_record(uid)
	return model(record.model,file(uid))[record.node].pieces.map(func(piece):
		return {"name":piece.name,"mesh":VisualModels.finished_mesh(piece.mesh,piece.offset)})

## The whole piece as one mesh: what the hand, the bench and the core draw.
static func mesh(uid: String) -> Mesh:
	var record: Dictionary = source_record(uid)
	var key: String = file(uid)+"/"+record.model+"/"+record.node
	if not _wholes.has(key):
		var parts := pieces(uid)
		if parts.size() == 1:_wholes[key] = parts[0].mesh
		else:
			var meshes: Array[ImporterMesh] = []
			var poses: Array[Transform3D] = []
			for part in parts:
				meshes.append(RenderGroup.without_lods(part.mesh))
				poses.append(Transform3D.IDENTITY)
			var whole := RenderGroup.merge_by_material(meshes,poses)
			_wholes[key] = RenderGroup.finished(whole,RenderGroup.detail(whole))
	return _wholes[key]

## Records as workshop_world.gd keeps them (foot_sources.gd): {uid: {mesh, transform, family}}.
static func load_sources(defer_drawers := false) -> Dictionary:
	var out := {}
	for path in FILES:
		for uid in data(path).sources:
			out[uid] = {"transform":seat(uid),"family":data(path).sources[uid].family}
			if defer_drawers and data(path).get("drawer_cards",false):out[uid].deferred = true
			else:out[uid].mesh = mesh(uid)
	return out

## A full reel of copper strip, along Z: plain cylinders {material, radius, z0, z1}
## (core-build.json), one surface for each.
static func reel_mesh(discs: Array) -> ArrayMesh:
	var out := ArrayMesh.new()
	for disc in discs:
		var cylinder := CylinderMesh.new()
		cylinder.top_radius = disc.radius
		cylinder.bottom_radius = disc.radius
		cylinder.height = disc.z1-disc.z0
		cylinder.radial_segments = 48
		cylinder.rings = 0
		var tool := SurfaceTool.new()
		tool.append_from(cylinder,0,Transform3D(Basis(Vector3.RIGHT,PI/2),Vector3(0,0,(disc.z0+disc.z1)/2)))
		tool.set_material(Finish.material(disc.material))
		tool.commit(out)
	return out

## One of the rig kit's models as a piece the workshop lends a build, in the model's own frame.
static func kit_mesh(model: String) -> ArrayMesh:
	var names: Array = Kit.parts(model)
	var out := SurfaceTool.new();out.begin(Mesh.PRIMITIVE_TRIANGLES)
	out.append_from(Kit.mesh(model,names),0,Kit.at(model,names[0]))
	out.set_material(Kit.material())
	return out.commit()

## The playable pieces' sources (core-build.json "sources", `records`) into the
## workshop's own, as LegSourceGeometry.add_sources does the leg's.
static func add_sources(destination: Dictionary, records: Dictionary) -> void:
	for uid in records:
		var record: Dictionary = records[uid]
		var made: Mesh = reel_mesh(record.reel) if record.has("reel") else kit_mesh(record.kit) if record.has("kit") else mesh(uid)
		var size: Vector3 = made.get_aabb().size
		var q: Array = record.quaternion
		var p: Array = record.position
		destination[uid] = {"mesh":made,"family":record.family,
			"transform":Transform3D(Basis(Quaternion(q[0],q[1],q[2],q[3])),Vector3(p[0],p[1],p[2])),
			"small":maxf(size.x,maxf(size.y,size.z)) < LegSourceGeometry.SMALL_SIZE}

## The core's and the chest's pieces as the workshop's sources, and what each kind's shelf shows.
## A record or shelf something else already fills stays.
static func add_stock(sources: Dictionary, shown: Dictionary) -> void:
	sources.merge(load_sources(true))
	for path in FILES:
		for item in data(path).items:
			if not shown.has(item.kind):shown[item.kind] = item.source_id
