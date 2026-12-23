extends RefCounted
## The rig kit's models (models/rig-kit, the GLBs the game uses copied to
## assets/rig-kit). Each mesh node of a kit GLB is folded into one surface
## whose vertex colour carries the kit palette, so every part of every handle
## draws with one shared material (rig_kit_finish.gdshader): a body, its
## moving part and its post are three draw calls. Lamp lenses stay their own
## meshes: the owner swaps their material. Models keep the kit's conventions:
## metres, +Y up, the control's face on +Z, the origin at its mount point.
const DIR := "res://assets/rig-kit/"
const Surfaces = preload("res://scripts/hangar_surfaces.gd")
const FINISH = preload("res://scripts/rig_kit_finish.gdshader")
## Kit palette (models/rig-kit/NOTES.md): colour and finish (0 coated paint,
## 0.5 rubber and grips, 1 bare steel).
const PALETTE := {"slate":["58666b",0.0],"deep_slate":["39464b",0.0],"deck":["465359",0.0],"yellow":["f6ad22",0.0],
	"ochre":["bb893b",0.0],"steel":["b3b9bf",1.0],"steel_thread":["b3b9bf",1.0],"bronze":["a9793a",1.0],
	"graphite":["31363e",.5],"rubber":["1c2025",.5]}
static var _models: Dictionary = {}
static var _meshes: Dictionary = {}
static var _material: ShaderMaterial

## The one material of every kit part.
static func material() -> ShaderMaterial:
	if _material == null:
		var maps: Dictionary = Surfaces.maps()
		_material = ShaderMaterial.new();_material.shader = FINISH
		_material.set_shader_parameter("grain_map",maps.paint)
		_material.set_shader_parameter("rough_map",maps.roughness)
	return _material

## A finish as a vertex colour.
static func color(finish: String) -> Color:
	var spec: Array = PALETTE.get(finish,PALETTE.slate)
	var result := Color(str(spec[0]));result.a = float(spec[1])
	return result

static func _model(model: String) -> Dictionary:
	if _models.has(model):return _models[model]
	var nodes: Dictionary = {}
	var scene: Node = (load(DIR+model+".glb") as PackedScene).instantiate()
	_walk(scene,Transform3D.IDENTITY,nodes)
	scene.free()
	_models[model] = nodes
	return nodes

static func _walk(node: Node, xform: Transform3D, nodes: Dictionary) -> void:
	for child in node.get_children():
		if not child is Node3D:continue
		var at: Transform3D = xform*(child as Node3D).transform
		nodes[str(child.name)] = {"at":at,"mesh":(child as MeshInstance3D).mesh if child is MeshInstance3D else null}
		_walk(child,at,nodes)

## Whether `model` has a node called `node`.
static func has(model: String, node: String) -> bool:
	return _model(model).has(node)

## Where `node` sits in its model at rest (the model's own frame).
static func at(model: String, node: String) -> Transform3D:
	return _model(model)[node].at

## The mesh of `nodes` (one name, or several folded together in the frame of
## the first), one surface in kit finish. `skip` leaves palette materials out.
static func mesh(model: String, nodes, skip: Array = []) -> ArrayMesh:
	var names: Array = nodes if nodes is Array else [nodes]
	var key := model+"/"+"+".join(names)+"/"+",".join(skip)
	if _meshes.has(key):return _meshes[key]
	var record: Dictionary = _model(model)
	var home: Transform3D = (record[names[0]].at as Transform3D).affine_inverse()
	var vertices := PackedVector3Array();var normals := PackedVector3Array();var colors := PackedColorArray();var indices := PackedInt32Array()
	for name in names:
		var source: Mesh = record[name].mesh
		var xform: Transform3D = home*(record[name].at as Transform3D)
		for surface in source.get_surface_count():
			var finish_material: Material = source.surface_get_material(surface)
			var finish: String = finish_material.resource_name if finish_material != null else "slate"
			if finish in skip:continue
			var arrays: Array = source.surface_get_arrays(surface)
			var base := vertices.size()
			var tint := color(finish)
			for vertex in arrays[Mesh.ARRAY_VERTEX]:
				vertices.append(xform*vertex);colors.append(tint)
			for normal in arrays[Mesh.ARRAY_NORMAL]:normals.append(xform.basis*normal)
			for index in arrays[Mesh.ARRAY_INDEX]:indices.append(base+index)
	var arrays: Array = [];arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = vertices;arrays[Mesh.ARRAY_NORMAL] = normals;arrays[Mesh.ARRAY_COLOR] = colors;arrays[Mesh.ARRAY_INDEX] = indices
	var result := ArrayMesh.new()
	result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	result.surface_set_material(0,material())
	_meshes[key] = result
	return result

## Adds `nodes` of a kit model under `parent` at `xform` (their own frame).
## Small hardware casts no shadow.
static func add(parent: Node3D, model: String, nodes, xform: Transform3D = Transform3D.IDENTITY, skip: Array = []) -> MeshInstance3D:
	var instance := MeshInstance3D.new();instance.name = str(nodes[0] if nodes is Array else nodes)
	instance.mesh = mesh(model,nodes,skip);instance.transform = xform
	instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(instance)
	return instance

## Adds a lamp lens node of a kit model as its own mesh, for a swapped material.
static func lens(parent: Node3D, model: String, node: String, xform: Transform3D = Transform3D.IDENTITY) -> MeshInstance3D:
	var instance := MeshInstance3D.new();instance.name = node
	instance.mesh = _model(model)[node].mesh;instance.transform = xform
	instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(instance)
	return instance

## Triangles of a kit model's nodes (for the budget report).
static func triangles(model: String, nodes: Array) -> int:
	var total := 0
	for name in nodes:
		var source: Mesh = _model(model)[name].mesh
		for surface in source.get_surface_count():total += (source.surface_get_arrays(surface)[Mesh.ARRAY_INDEX] as PackedInt32Array).size()/3
	return total
