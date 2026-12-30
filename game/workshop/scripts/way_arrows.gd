extends Node3D
## Arrowheads on the way a piece is about to turn, drawn over it, each flat to the player's eye.
const RigTarget = preload("res://scripts/rig_target.gd")
const Jacket = preload("res://scripts/chamber_build.gd")
## Closer than this two heads run into one.
const APART := .045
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

## A head at each of `points` but the first, which only says where the way comes from, in the order of
## the way. Near its end, where they come together, the last one stands alone.
func along(points: Array, eye: Vector3, size: float) -> void:
	var parts := []
	var next := Vector3.INF
	for i in range(points.size()-1,0,-1):
		if points[i].is_equal_approx(points[i-1]) or points[i].distance_to(next) < APART*size:continue
		next = points[i]
		var way: Vector3 = (points[i]-points[i-1]).normalized()
		var out: Vector3 = (eye-points[i]).slide(way).normalized()
		parts.append({"node":head,"pose":Transform3D(Basis(way,out,way.cross(out)).scaled_local(Vector3.ONE*size),points[i])})
	parts.reverse()
	ghost.show_parts(parts,"way/%d"%parts.size())
