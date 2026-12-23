extends "res://tests/kit/harness.gd"
## Every rig hand control is a rig kit model within its budget (rig_kit.gd,
## rig_controls.gd). In the foot stage, for each handle of each machine:
## 1. its moving part is drawn under its grip, so the cue glow and the held
##    outline show the part you move, and its grip point (where the hand
##    goes) is on that part, within 2 cm of its meshes' box;
## 2. the handle with its post, seat and lamp is at most 1,500 triangles and
##    4 draw calls (a toggle clamp's linkage takes 5); a console's cabinet is
##    shared by its levers and counted once, on its own;
## 3. nothing in it is a placeholder primitive: every mesh is a kit model's or
##    a kit shape's.
const TRIANGLES := 1500
const DRAWS := 4
const TOGGLE_DRAWS := 5
const HAND := .02
var game: Node

func _initialize() -> void:call_deferred("run")

func run() -> void:
	game=await boot_workshop("foot")
	await frames(3)
	var consoles: Dictionary={}
	var seen:=0
	for machine in game.equipment.all():
		var kit=machine.get("kit")
		if kit==null:continue
		for id in kit.specs:
			seen+=1
			var spec: Dictionary=kit.specs[id];var record: Dictionary=kit.parts[id]
			var label:="%s %s"%[machine.equipment_id,id]
			var moving: Array=[]
			_meshes(record.grip,moving)
			expect(not moving.is_empty(),label+": its moving part is drawn under its grip")
			var box: Variant=null
			for mesh in moving:
				var part: AABB=mesh.global_transform*mesh.mesh.get_aabb()
				box=part if box==null else (box as AABB).merge(part)
			var hand: Vector3=kit.grip_point(id)
			expect(box!=null and (box as AABB).grow(HAND).has_point(hand),label+": its grip point is on the part you move (%s outside %s)"%[str(hand),str(box)])
			var pieces: Array=[]
			_meshes(record.root,pieces)
			var lamp=record.lamp as MeshInstance3D
			if lamp!=null and not record.root.is_ancestor_of(lamp):
				var holder: Node=lamp.get_parent()
				if str(holder.name)=="Console":
					pieces.append(lamp)
					if not consoles.has(holder):
						consoles[holder]=true
						var cabinet: Array=[]
						for child in holder.get_children():
							if not str(child.name).begins_with("Lamp_"):_meshes(child,cabinet)
						var body:=_count(cabinet)
						expect(body.triangles<=TRIANGLES and body.draws<=1,"%s console cabinet: %d triangles, %d draw calls"%[machine.equipment_id,body.triangles,body.draws])
				else:_meshes(holder,pieces)
			var total:=_count(pieces)
			var draws: int=TOGGLE_DRAWS if str(spec.type)=="toggle" else DRAWS
			expect(total.triangles<=TRIANGLES,label+": %d triangles, at most %d"%[total.triangles,TRIANGLES])
			expect(total.draws<=draws,label+": %d draw calls, at most %d"%[total.draws,draws])
			var primitives: Array=pieces.filter(func(mesh):return not mesh.mesh is ArrayMesh).map(func(mesh):return str(mesh.name))
			expect(primitives.is_empty(),label+": no placeholder primitives ("+", ".join(primitives)+")")
	expect(seen>=30,"the rigs' handles were found (%d)"%seen)
	var passed=checks.all(func(check):return check.passed)
	print("RIG_HANDLE_MODELS ","PASS " if passed else "FAIL ",checks.size()," checks, ",seen," handles")
	game.free();quit(0 if passed else 1)

## Mesh instances under `node`, cue contours aside.
func _meshes(node: Node, out: Array) -> void:
	if node.has_meta("pickup_outline"):return
	if node is MeshInstance3D and node.mesh!=null:out.append(node)
	for child in node.get_children():_meshes(child,out)

func _count(meshes: Array) -> Dictionary:
	var triangles:=0;var draws:=0
	for mesh in meshes:
		for surface in mesh.mesh.get_surface_count():
			draws+=1
			var arrays: Array=mesh.mesh.surface_get_arrays(surface)
			var indices=arrays[Mesh.ARRAY_INDEX]
			triangles+=(indices.size() if indices!=null else (arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array).size())/3
	return {"triangles":triangles,"draws":draws}
