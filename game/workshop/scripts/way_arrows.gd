extends Node3D
## Arrowheads on the way a piece is about to turn, drawn over it, each flat to the player's eye.
const RigTarget = preload("res://scripts/rig_target.gd")
const Jacket = preload("res://scripts/chamber_build.gd")
var ghost: RigTarget
var head: MeshInstance3D

func setup(runtime: AssemblyRuntime) -> void:
	name = "WayArrows"
	ghost = RigTarget.new(runtime)
	ghost.material.set_shader_parameter("dim_alpha",.95)
	ghost.material.set_shader_parameter("bright_alpha",1.0)
	ghost.material.render_priority = 11
	add_child(ghost)
	head = Jacket.arrowhead()
	add_child(head)

func clear() -> void:ghost.clear()

## A head at each of `points` but the first, which only says where the way comes from.
func along(points: Array, eye: Vector3, size: float) -> void:
	var parts := []
	for i in range(1,points.size()):
		var way: Vector3 = (points[i]-points[i-1]).normalized()
		var out: Vector3 = (eye-points[i]).slide(way).normalized()
		parts.append({"node":head,"pose":Transform3D(Basis(way,out,way.cross(out)).scaled_local(Vector3.ONE*size),points[i])})
	ghost.show_parts(parts,"way/%d"%parts.size())
