extends Node3D
var paused = false
var equipment = EquipmentRegistry.new()
var model = AssemblyModel.new()
func _init() -> void:model.definitions["parts"]={} # names are looked up there
var source: Dictionary = {}
var primitives = preload("res://scripts/primitives.gd").new()
func material(color: Color, metal: float = 0.0, emissive: bool = false) -> Material:return primitives.material(color,metal,emissive)
func box(parent: Node3D, at: Vector3, size: Vector3, mat: Material, solid: bool = false) -> MeshInstance3D:return primitives.box(parent,at,size,mat,solid)
func source_uid(uid: String) -> String:return model.source_uid(uid)
func _mesh(uid: String) -> MeshInstance3D:
	var result = MeshInstance3D.new();result.mesh = source[source_uid(uid)].mesh;return result
