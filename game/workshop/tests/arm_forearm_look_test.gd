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
	bar_ray(mast.cart.bar,mast.cart.entry_for("bar").point,Vector3(17.74,1.63,.22),mast.cart.bed)
	bar_ray(bench.model.parts.Bail,bench.entry_for("bar").point,Vector3(23.29,1.63,3.45),bench.model)
	var found := 0
	for place in JSON.parse_string(FileAccess.get_file_as_string(Shots.PLACES)).places:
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
