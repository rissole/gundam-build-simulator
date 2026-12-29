extends Node3D
## Arrowheads on the way something is about to turn, lift or slide, drawn over it and flat to the
## player's eye, before the hand starts. For any machine whose movement its ghost doesn't show:
##
##   const WayArrows = preload("res://scripts/way_arrows.gd")
##   arrows = WayArrows.new(); add_child(arrows); arrows.setup(game.runtime)      # once
##   arrows.along(points, game.camera.global_position, size)                      # every frame it waits
##   arrows.show_ready(at_the_end)                                                # amber, or green
##   arrows.clear()                                                               # once the hand has it, and when done
##
## `points` are world places of one spot on the moving piece, from where it is now to where it goes:
## let the machine's own pose function give them, so that the arrows can't lie. There is no head on
## the first. Pick a spot the player sees move far, on the near side. A head is 9 cm across at size 1:
## .3 for something in the fingers, 1 on a workbench, 2 on what hangs from the crane.
const RigTarget = preload("res://scripts/rig_target.gd")
const Masks = preload("res://scripts/render_masks.gd")
## Closer than this two heads run into one.
const APART := .045
var ghost: RigTarget
var head: MeshInstance3D

func setup(runtime: AssemblyRuntime) -> void:
	name = "WayArrows"
	ghost = RigTarget.new(runtime)
	ghost.material.set_shader_parameter("dim_alpha",.95)
	ghost.material.render_priority = 11
	add_child(ghost)
	show_ready(false)
	head = arrowhead()
	add_child(head)

func clear() -> void:ghost.clear()

func show_ready(on: bool) -> void:
	RigTarget.show_ready(ghost.material,on)
	ghost.material.set_shader_parameter("bright_alpha",1.0)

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

## A flat arrowhead pointing along +X, seen from both sides. On no layer: only its copies in a ghost are drawn.
static func arrowhead() -> MeshInstance3D:
	var made := MeshInstance3D.new()
	var sheet := SurfaceTool.new()
	sheet.begin(Mesh.PRIMITIVE_TRIANGLES)
	for up in [1.0,-1.0]:
		sheet.set_normal(Vector3.UP*up)
		for half in [1.0,-1.0]:
			var back := Vector3(-.04,0,.045*half)
			var quad := [back,Vector3.ZERO,Vector3(.03,0,0),back+Vector3(.03,0,0)]
			for i in ([0,1,2,0,2,3] if up*half > 0.0 else [0,2,1,0,3,2]):sheet.add_vertex(quad[i])
	made.name = "WayArrowhead"
	made.mesh = sheet.commit()
	Masks.set_layers(made,0)
	return made
