extends RefCounted

static func overlap(job: Node) -> String:
	var stock := []
	for r in job.rows:
		if r.has("fixture"):continue
		if r.order<job.step or not r.mesh.is_visible_in_tree() or (r.order==job.step and job.held):continue
		var box: AABB = r.mesh.global_transform*r.mesh.get_aabb()
		for other in stock:
			if box.intersects(other.box):return r.uid+" overlaps "+other.uid
		stock.append({"uid":r.uid,"box":box})
	return ""

static func transfer(job: Node, feet: Vector3) -> String:
	var r: Dictionary = job.current()
	var a: Vector3 = job.stock(r)*r.at
	var b: Vector3 = job.seated(r)*r.at
	if job.ops[job.step].verb=="Clamp":b = job.seated(r)*(r.at+r.offset)
	var corridor := AABB(a,Vector3.ZERO).expand(b).expand(job.seated(r)*r.at).grow(.002)
	if job.step==37:corridor = corridor.expand(job.end_jack(.5).origin)
	for i in 41:
		var t: Transform3D = job.motion(r,i/40.0)
		var centre: Vector3 = t*r.at
		var box: AABB = t*r.mesh.get_aabb()
		if centre.x<corridor.position.x or centre.x>corridor.end.x or centre.z<corridor.position.z or centre.z>corridor.end.z:
			return "load outside crossing "+str(centre)
		if box.grow(.26).has_point(Vector3(feet.x,minf(1.7,centre.y),feet.z)) and box.position.y<1.70:
			return "load over player "+str(centre)
		if job.step==37 and i>=20:continue
		var rope: Node3D = job.mast.build.rope
		var tip: Vector3 = rope.global_transform*Vector3.DOWN
		if tip.distance_to(centre)>.001:return "detached fall"
		var near := Geometry3D.get_closest_points_between_segments(feet,feet+Vector3.UP*1.7,tip,rope.global_position)
		if near[0].distance_to(near[1])<.28:return "rope at player"
	return ""
