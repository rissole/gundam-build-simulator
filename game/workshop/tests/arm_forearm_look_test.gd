extends "res://tests/arm_forearm_input_test.gd"
## Check the camera recipes and actual triangles on the two parked bars.
## No renderer or visual acceptance implied.
const Shots = preload("res://tools/look_shots.gd")

func run() -> void:
	game = await boot_workshop()
	expect(await game.run_stage("arm_mast")=="","standalone")
	mast = game.equipment.get_equipment("arm_mast")
	var bench = mast.get_node("HandBench")
	await frames(4)
	check_finishes()
	bar_ray(mast.cart.bar,mast.cart.entry_for("bar").point,Vector3(17.74,1.63,.22),mast.cart.bed)
	bar_ray(bench.model.parts.Bail,bench.entry_for("bar").point,Vector3(23.29,1.63,3.45),bench.model)
	var found := 0
	for place in JSON.parse_string(FileAccess.get_file_as_string(Shots.PLACES)).places:
		if place.get("mast_pose","") in ["chain","press"]:
			Shots.set_mast(game,place)
			await frames(2)
			expect(mast.guide.arrows.visible and mast.guide.arrows.get_child_count()==3,"direction at "+place.id)
		if place.id=="arm-mast":
			Shots.set_mast(game,place)
			await frames(3)
			check_view(place)
		if place.id=="arm-cart-overhead":
			expect(place.eye[0]==place.look[0] and place.look[2]<place.eye[2],"crossing runs horizontally")
		if place.get("mast_pose","") not in ["held","hanging","crossing"]:continue
		found += 1
		Shots.set_mast(game,place)
		await frames(3)
		expect(bench.is_visible_in_tree() and mast.trip.frame.is_visible_in_tree(),"both machines "+place.id)
		var eye := Vector3(place.eye[0],place.eye[1],place.eye[2])
		var aim := Vector3(place.look[0],place.look[1],place.look[2])
		var query := PhysicsRayQueryParameters3D.create(eye,eye+(aim-eye)*1.5,0xffffffff,[game.player.get_rid()])
		var hit: Dictionary = game.get_world_3d().direct_space_state.intersect_ray(query)
		var body = hit.get("collider")
		expect(body in [mast.trip.guard,mast.cart.load_body,mast.cart.body],"first hit "+place.id+" "+str(body))
		if place.mast_pose=="held":
			for side in ["L","R"]:
				var h = mast.trip.holds[side]
				expect(is_zero_approx(h.Shoe.position.x) and h.Pin.position.y<0,"shoe pinned "+side)
		if place.mast_pose=="hanging":
			expect(mast.trip.frame.transform.basis.is_equal_approx(Basis.IDENTITY),"forearm hangs straight")
			expect(absf(mast.trip.holds.R.Carrier.position.y-.0764)<.0001,"carrier sprung up")
	expect(found==3,"three places")
	await fist(bench)
	finish("ARM_FOREARM_LOOK")

func bar_ray(grip: Node3D, at: Vector3, eye: Vector3, root: Node3D) -> void:
	var nearest := 10.0
	var name_hit := ""
	for part in root.find_children("*","MeshInstance3D",true,false):
		if not part.is_visible_in_tree() or not part.mesh:continue
		var a: Vector3 = part.to_local(eye)
		var b: Vector3 = part.to_local(at.lerp(eye,-.05))
		if part.mesh.get_aabb().intersects_segment(a,b)==null:continue
		var points: PackedVector3Array = part.mesh.get_faces()
		for i in range(0,points.size(),3):
			var p = Geometry3D.segment_intersects_triangle(a,b,points[i],points[i+1],points[i+2])
			if p is Vector3 and p.distance_to(a)<nearest:
				nearest = p.distance_to(a)
				name_hit = part.name
	expect(name_hit==str(grip.name),"first mesh on "+grip.name+" is "+name_hit)

var surface := {}
var meshes := []
func ray(eye: Vector3, dest: Vector3) -> String:
	var answer := "-"
	var best := eye.distance_to(dest)+.003
	for node in meshes:
		if not node.mesh or not node.is_visible_in_tree() or not node.layers:continue
		var a: Vector3 = node.to_local(eye)
		var b: Vector3 = node.to_local(dest.lerp(eye,-.03))
		if node.mesh.get_aabb().intersects_segment(a,b)==null:continue
		if not surface.has(node.mesh):surface[node.mesh] = node.mesh.generate_triangle_mesh()
		if not surface[node.mesh]:continue
		var hit = surface[node.mesh].intersect_segment(a,b)
		if hit:
			var distance := eye.distance_to(node.to_global(hit.position))
			if distance<best:
				best = distance
				answer = str(node.name)
	return answer

func check_view(place: Dictionary) -> void:
	meshes = game.find_children("*","MeshInstance3D",true,false)
	var eye := Vector3(place.eye[0],place.eye[1],place.eye[2])
	var aim := Vector3(place.look[0],place.look[1],place.look[2])
	var view := Transform3D(Basis.looking_at(aim-eye),eye).affine_inverse()
	var top := Vector3(23.29,8.65,-6.35)
	var base := Vector3(23.30,.005,-6.10)
	var scale := 2*tan(deg_to_rad(place.fov)*.5)
	var ends := []
	for point in [top,base]:
		var p: Vector3 = view*point
		ends.append(-p.y/p.z/scale)
	expect(absf(ends[0]-ends[1]-2.0/3)<.035 and ends[0]<.48 and ends[1]>-.48,"mast vertical framing "+str(ends))
	var targets := {"Sheave_R":top,"Head":Vector3(23.29,1.29,-4.35),"Tower":base,
		"Handle":mast.kit.grip_point("jaws"),"Strand":mast.kit.grip_point("chain"),
		"CapUp":mast.kit.grip_point("up"),"CapDown":mast.kit.grip_point("down")}
	# Both the dome and a chain link are hollow. Aim on the metal.
	for label in ["Head","Strand"]:
		var node = mast.find_child(label,true,false)
		var faces: PackedVector3Array = node.mesh.get_faces()
		var nearest := INF
		var aim_point: Vector3 = targets[label]
		for i in range(0,faces.size(),3):
			var centre: Vector3 = node.to_global((faces[i]+faces[i+1]+faces[i+2])/3)
			if centre.distance_to(aim_point)<nearest:
				nearest = centre.distance_to(aim_point)
				targets[label] = centre
	for label in targets:
		var hit := ray(eye,targets[label])
		expect(hit==label,label+" first hit "+hit)

func fist(bench: Node) -> void:
	Shots.set_mast(game,{})
	var data: Dictionary = bench.HOME.duplicate()
	data.merge({"away":0.0,"post":.62,"front":.68,"lift":.93},true)
	bench.apply(data)
	await frames(3)
	meshes = game.find_children("*","MeshInstance3D",true,false)
	# Palm 16 from hand_cart.md. Only the spaces for the fingers exist.
	for f in [4.90,2.55]:
		var eye: Vector3 = mast.to_global(Vector3(2.18,1.63,-f))
		var hits := []
		for h in [.77645,1.05645,1.33645,1.61645]:
			hits.append(ray(eye,mast.to_global(Vector3(0,h,-3.95))))
		expect(hits.count("-")==4 if f==2.55 else hits.count("Front_Post")==4,"finger rows from "+str(eye)+" "+str(hits))
		if f==2.55:
			var glove: Vector3 = mast.to_global(Vector3(1.7075,1.02,-1.96))
			expect(eye.distance_to(glove)<game.REACH and ray(eye,glove)=="Glove","west glove visible and in reach")

func check_finishes() -> void:
	var finish = preload("res://scripts/robot_kit_finish.gd")
	var counts := {}
	var wrong := []
	for group in [mast.trip.fixed,mast.trip.links,mast.trip.frame,mast.cart.bone]:
		for mesh in group.find_children("*","MeshInstance3D",true,false):
			for i in mesh.mesh.get_surface_count():
				var source = mesh.mesh.surface_get_material(i)
				if not source or not finish.FINISHES.has(source.resource_name):continue
				var key: String = source.resource_name
				counts[key] = counts.get(key,0)+1
				if mesh.get_active_material(i)!=finish.material(key):wrong.append(mesh.name)
	expect(wrong.is_empty() and counts.has_all(["K.Chrome","K.Steel","K.Bronze"]),"kit surfaces "+str(counts)+" wrong "+str(wrong))
	var head = mast.rig.head.find_child("Head",true,false)
	var a: Array = head.mesh.surface_get_arrays(0)
	var seat := 0
	var tails := 0
	for i in a[Mesh.ARRAY_INDEX]:
		if absf(a[Mesh.ARRAY_COLOR][i].a-.2)>.01:continue
		if a[Mesh.ARRAY_VERTEX][i].length()>.36:tails += 1
		else:seat += 1
	expect(seat>0 and tails==0,"rubber seat retained without old pilot tails")
	expect(mast.rig.head.get_node("PilotUnions").transform==Transform3D.IDENTITY,"pilot lines and sockets share the tipping head")
