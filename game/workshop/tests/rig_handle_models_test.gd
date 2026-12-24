extends "res://tests/kit/harness.gd"
## Every rig hand control is a rig kit model, drawn where the machine's own
## spec puts the hand (rig_kit.gd, rig_controls.gd). In the foot stage, for
## each handle of each machine:
## 1. the part you hold is drawn under its grip, so the cue glow and the held
##    outline show it; on a jog lever or selector that is the knob alone;
## 2. the aim point is the spec's own: a lever's hand `length` from its pivot
##    `at` on the spec's arc, a wheel's rim at 0.7 of its radius, a pin on its
##    path, the roll ring's pins on its circle, a hand chain's strand; and the kit model's `Hand` is within 5 mm of it (a pin's ring
##    stands PIN_OUT along the pin, clear of its bore);
## 3. the manual's cue cone stands over the aim point, within the aim radius;
## 4. the handle with its post, seat and lamp is at most 1,500 triangles
##    (1,900 on a floor post with its hose pair and duct; 2,000 for a hand
##    chain's wheel, post, lamp and reach) and 4 draw calls (a toggle clamp's
##    linkage takes 5, a chain's turning wheel too); a chain's far links are one
##    MultiMesh of at most 3,200 triangles; a console's cabinet is shared by its
##    levers and counted once, on its own;
## 5. nothing in it is a placeholder primitive: every mesh is a kit model's or
##    a kit shape's;
## 6. something solid is under every post's foot and every seat's or gate
##    box's underside, in each state its mount can be in (the leg rig's
##    walkways at STOW, LOW and HIGH);
## 7. a console's lever seats are where its levers pivot.
const Guidance = preload("res://scripts/manual_control_guidance.gd")
const Chain = preload("res://tests/rig_support_chain_test.gd")
const RigKit = preload("res://scripts/rig_kit.gd")
const TRIANGLES := 1500
const HOSED := 1900
const DRAWS := 4
const TOGGLE_DRAWS := 5
const CHAINED := 2000
const CHAIN_LINKS := 3200
const HAND := .005
const KNOB := .08
var game: Node
## The furthest a lever's hand is from the spec's own point, and a model's hand from the aim point.
var worst := {"own":0.0,"hand":0.0}

func _initialize() -> void:call_deferred("run")

func run() -> void:
	game=await boot_workshop("foot")
	# Selectors swing to their notch and seat in it.
	await frames(40)
	var consoles: Dictionary={}
	var seen:=0
	for machine in game.equipment.all():
		var kit=machine.get("kit")
		if kit==null:continue
		for id in kit.specs:
			seen+=1
			var spec: Dictionary=kit.specs[id];var record: Dictionary=kit.parts[id]
			var label:="%s %s"%[machine.equipment_id,id]
			var kind:=str(spec.type)
			var moving: Array=[]
			_meshes(record.grip,moving)
			expect(not moving.is_empty(),label+": the part you hold is drawn under its grip")
			var aim: Vector3=kit.grip_point(id)
			_aim(kit,id,label,aim,moving)
			var cone: AABB=Guidance.marker_bounds(record.grip,aim)
			var off:=Vector2(cone.get_center().x-aim.x,cone.get_center().z-aim.z).length()
			expect(off<=float(spec.radius) and cone.end.y>=aim.y,label+": the cue cone stands over the aim point (%.3f m off in plan, aim radius %.2f)"%[off,float(spec.radius)])
			var pieces: Array=[]
			_meshes(record.root,pieces)
			var lamp=record.lamp as MeshInstance3D
			if lamp!=null and not record.root.is_ancestor_of(lamp):
				var holder: Node=lamp.get_parent()
				if str(holder.name)=="Console":
					pieces.append(lamp)
					_console(machine,kit,id,holder,lamp,label)
					if not consoles.has(holder):
						consoles[holder]=true
						var cabinet: Array=[]
						for child in holder.get_children():
							if not str(child.name).begins_with("Lamp_"):_meshes(child,cabinet)
						var body:=_count(cabinet)
						expect(body.triangles<=TRIANGLES and body.draws<=1,"%s console cabinet: %d triangles, %d draw calls"%[machine.equipment_id,body.triangles,body.draws])
				else:_meshes(holder,pieces)
			var total:=_count(pieces)
			var draws: int=TOGGLE_DRAWS if kind in ["toggle","chain"] else DRAWS
			var limit: int=CHAINED if kind=="chain" else (HOSED if spec.get("hoses",false) else TRIANGLES)
			if kind=="chain":
				var links: MultiMesh=kit.own[id].chain.multimesh
				var far: int=links.instance_count*links.mesh.get_faces().size()/3
				expect(far<=CHAIN_LINKS,label+": %d links out of reach, %d triangles, at most %d"%[links.instance_count,far,CHAIN_LINKS])
				total.draws+=1
			expect(total.triangles<=limit,label+": %d triangles, at most %d"%[total.triangles,limit])
			print("RIG_HANDLE_MODELS %s: %d triangles, %d draw calls"%[label,total.triangles,total.draws])
			expect(total.draws<=draws,label+": %d draw calls, at most %d"%[total.draws,draws])
			var primitives: Array=pieces.filter(func(mesh):return not mesh.mesh is ArrayMesh).map(func(mesh):return str(mesh.name))
			expect(primitives.is_empty(),label+": no placeholder primitives ("+", ".join(primitives)+")")
	expect(seen>=30,"the rigs' handles were found (%d)"%seen)
	await _carried()
	var passed=checks.all(func(check):return check.passed)
	print("RIG_HANDLE_MODELS hands: levers at most %.4f m from the spec's own point, models' hands at most %.4f m from the aim point"%[worst.own,worst.hand])
	print("RIG_HANDLE_MODELS ","PASS " if passed else "FAIL ",checks.size()," checks, ",seen," handles")
	game.free();quit(0 if passed else 1)

## The aim point is the spec's own, and the model's hand is on it.
func _aim(kit, id: String, label: String, aim: Vector3, moving: Array) -> void:
	var spec: Dictionary=kit.specs[id];var record: Dictionary=kit.parts[id]
	var kind:=str(spec.type)
	var pivot: Transform3D=(spec.get("mount",kit.machine) as Node3D).global_transform*Transform3D(spec.basis,spec.at)
	if kind=="wheel":
		var rim: Vector3=pivot*Vector3(0,float(spec.radius if spec.has("radius") else .2)*.7,0)
		expect(aim.distance_to(rim)<=.001,label+": aimed at its rim, 0.7 of its radius above the hub (%.3f m off)"%aim.distance_to(rim))
		return
	if kind=="ring":
		var at: Vector3=pivot.affine_inverse()*aim
		expect(absf(Vector2(at.x,at.y).length()-.86)<=.001 and at.y>.7,label+": aimed at a pin on its circle, 0.86 m from the roll axis (%s)"%at)
	if kind=="chain":
		var at: Vector3=pivot.affine_inverse()*aim
		expect(absf(at.x-float(spec.side)*kit.OWN.chain.RADIUS)<=.001 and absf(at.z)<=.001 and -at.y>=float(spec.hands[0]) and -at.y<=float(spec.hands[1]),label+": aimed at the hauling strand, in reach (%s)"%at)
	if kind in ["jog","selector","toggle"]:
		var angle:=0.0
		match kind:
			"selector":angle=float(spec.notches[clampi(int(kit.machine.kit_value(id)),0,spec.notches.size()-1)].angle)
			"toggle":angle=float(spec.get("closed",90.0)) if float(kit.machine.kit_value(id))>=.5 else float(spec.get("open",0.0))
		var own: Vector3=pivot*(Basis(Vector3.BACK,-deg_to_rad(angle))*Vector3(0,float(spec.length),0))
		worst.own=maxf(worst.own,aim.distance_to(own))
		expect(aim.distance_to(own)<=HAND,label+": the hand is the spec's own, %.2f m from its pivot (%.4f m off)"%[float(spec.length),aim.distance_to(own)])
	var hand=record.get("hand") as Node3D
	var where: Vector3=aim
	if str(spec.get("form",""))=="pin":
		# The ring stands clear of the bore's mouth; the aim point stays on the pin's path.
		where+=(record.root as Node3D).global_basis*((spec.path[1] as Vector3)-(spec.path[0] as Vector3)).normalized()*kit.PIN_OUT
	if hand!=null:worst.hand=maxf(worst.hand,hand.global_position.distance_to(where))
	expect(hand!=null and hand.global_position.distance_to(where)<=HAND,label+": the model's hand is on the aim point (%.4f m off)"%(hand.global_position.distance_to(where) if hand!=null else -1.0))
	if kind in ["jog","selector"]:
		var reach:=0.0
		for mesh in moving:
			var box: AABB=mesh.global_transform*mesh.mesh.get_aabb()
			for corner in 8:reach=maxf(reach,box.get_endpoint(corner).distance_to(aim))
		expect(reach<=KNOB,label+": only its knob glows (the lit part reaches %.3f m from the aim point)"%reach)

## A console lever's seat on the kit console is where the lever pivots.
func _console(machine, kit, id: String, console: Node3D, lamp: MeshInstance3D, label: String) -> void:
	var model:=""
	for child in console.get_children():
		if child is MeshInstance3D and not str(child.name).begins_with("Lamp_"):model=str(child.name).to_snake_case()
	var mount: Transform3D=console.global_transform*RigKit.at(model,"Mount_"+str(lamp.name).get_slice("_",1))
	var root: Node3D=kit.parts[id].root
	var seat: Vector3=mount*RigKit.at("jog_lever_console","Lever").origin
	var square: float=mount.basis.y.normalized().dot(root.global_basis.y.normalized())
	expect(seat.distance_to(root.global_position)<=.002 and square>.9995,label+": the console's seat is at the lever's pivot (%.4f m off, shafts %.4f)"%[seat.distance_to(root.global_position),square])
	# The console's conduit ends inside a piece the machine draws (the floor
	# duct's gland box): something of the machine's is over its end.
	if str(lamp.name)!="Lamp_1" or not RigKit.has(model,"Conduit"):return
	var end: Vector3=console.global_transform*RigKit.at(model,"Conduit").origin
	var over:=INF
	for mesh in _all_meshes(machine):
		if console.is_ancestor_of(mesh) or not mesh.is_visible_in_tree():continue
		var to_mesh: Transform3D=mesh.global_transform.affine_inverse()
		var from: Vector3=to_mesh*(end+Vector3(0,.06,0));var dir: Vector3=(to_mesh.basis*Vector3.DOWN).normalized()
		if not mesh.mesh.get_aabb().grow(.01).has_point(to_mesh*end):continue
		var faces: PackedVector3Array=mesh.mesh.get_faces()
		for k in range(0,faces.size(),3):
			var hit=Geometry3D.ray_intersects_triangle(from,dir,faces[k],faces[k+1],faces[k+2])
			if hit!=null:over=minf(over,(hit as Vector3).distance_to(from))
	expect(over<=.06,"foot rig console: the conduit ends inside the floor duct's gland (the gland's top %.3f m over its end)"%(over-.06))

## Something solid under every base, in each state of its mount.
func _carried() -> void:
	var rail=game.equipment.get_equipment("leg_rail")
	var home: Array=[rail.gallery_l,rail.gallery_r]
	for state in [["STOW",0.0],["LOW",1.0],["HIGH",2.0]]:
		rail.gallery_l=state[1];rail.gallery_r=state[1];rail._pose()
		await frames(2)
		for machine in game.equipment.all():
			var kit=machine.get("kit")
			if kit==null or (machine!=rail and str(state[0])!="STOW"):continue
			var solids: Array=[]
			_meshes(machine,solids)
			var drawn: Array=_station_pieces(rail) if machine==rail else []
			for id in kit.specs:
				var record: Dictionary=kit.parts[id]
				var base=record.get("base") as Node3D
				if base==null:continue
				var tag: String="%s %s"%[machine.equipment_id,id]+((", walkways "+str(state[0])) if machine==rail else "")
				expect(_under(base,record,solids,drawn),tag+": something solid is under its base at %s"%str(base.global_position.snappedf(.001)))
	# The check can fail: the same base lifted clear of its block is carried by nothing.
	var probe: Dictionary=rail.kit.parts.walkway_l
	var base: Node3D=probe.base
	base.position.y+=1.0
	expect(not _under(base,probe,_all_meshes(rail),_station_pieces(rail)),"a base with nothing under it is found")
	base.position.y-=1.0
	rail.gallery_l=home[0];rail.gallery_r=home[1];rail._pose()
	await frames(2)

## The floor, a solid body, another piece's mesh or a drawn piece under the middle of `base`.
func _under(base: Node3D, record: Dictionary, solids: Array, drawn: Array) -> bool:
	var at: Vector3=base.global_position
	if at.y<=.03:return true
	var footprint: Vector2=base.get_meta("footprint")
	var size:=Vector3(footprint.x*.6,.04,footprint.y*.6)
	var xf:=Transform3D(base.global_basis.orthonormalized(),at-Vector3(0,.02,0))
	var shape:=BoxShape3D.new();shape.size=size
	var q:=PhysicsShapeQueryParameters3D.new();q.shape=shape;q.transform=xf;q.collision_mask=PhysicsLayers.WORLD
	if record.has("post"):q.exclude=[record.post.get_rid()]
	if not game.get_world_3d().direct_space_state.intersect_shape(q,1).is_empty():return true
	var slab: Dictionary=Chain.obb(xf,size)
	for mesh in solids:
		if record.root.is_ancestor_of(mesh) or not mesh.is_visible_in_tree():continue
		var box: AABB=mesh.mesh.get_aabb()
		if Chain.touching(slab,Chain.obb(mesh.global_transform*Transform3D(Basis.IDENTITY,box.get_center()),box.size),0.0):return true
	return drawn.any(func(piece):return Chain.touching(slab,piece,0.0))

## The leg rig's drawn station (leg_station_look.gd), piece by piece.
func _station_pieces(rail: Node) -> Array:
	var out: Array=[];var root: Node3D=rail.layout.cradle.station.root
	for node in [root]+root.find_children("*","Node3D",true,false):
		if node.is_visible_in_tree():
			for piece in node.get_meta("platform_kit_pieces",[]):out.append(Chain.obb(node.global_transform*piece.xf,piece.size))
	return out

func _all_meshes(node: Node) -> Array:
	var out: Array=[]
	_meshes(node,out)
	return out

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
