extends "res://scripts/rig_builder.gd"
## One drawing per blockout member, carried by its original leaf. The
## longer arms share the first 650 mm of their beam with the adjacent arm.
static func member(id: String, size: Vector3, drawing: Vector3) -> ArrayMesh:
	var kind := "tip"
	if "pier" in id:kind="pier"
	elif "_arm_" in id:kind="arm"
	elif "waist_l" in id or "front_r" in id or "rear" in id:kind="reverse"
	var model := "hoist_%s_%d_%d"%[kind,roundi(size[size.max_axis_index()]*1000),roundi(size[size.min_axis_index()]*1000)]
	# The source is named by the solid, while the drawing ends at
	# the neighbouring pier and fork faces (including the shared arm).
	var source := RigKit.mesh(model,model)
	var box := source.get_aabb()
	var scale := drawing/box.size
	var b = new()
	b._fold(source,Transform3D(Basis.from_scale(scale),-box.get_center()*scale))
	return b.baked_mesh()

static func fixture(kind: String) -> ArrayMesh:
	var model := "hoist_"+kind
	var full := RigKit.mesh(model,model)
	if not full.has_meta("far_profile"):
		var b = new()
		if kind=="clip":
			# Plain barrel at distance. Keep the flanges, brake and asymmetric
			# reduction housing, which give the two ends different silhouettes.
			b._fold(RigKit.mesh(model,model,["bronze","steel","graphite"]),Transform3D.IDENTITY)
			b.tube("drum",Vector3.LEFT*.036,Vector3.RIGHT*.036,.037,"bronze","axle",12)
			for side in [-1,1]:
				b.tube("rim",Vector3.RIGHT*side*.029,Vector3.RIGHT*side*.036,.051,"bronze","axle",12)
				b.tube("bolt",Vector3.RIGHT*side*.053,Vector3.RIGHT*side*.059,.01,"metal","boss",6)
				b.block("guide",Vector3(side*.024,-.029,-.054),Vector3(.010,.038,.010),"metal","motor")
			b.tube("bolt",Vector3(.05,-.067,0),Vector3(.056,-.067,0),.008,"metal","case",6)
			b.tube("drive",Vector3(-.041,-.067,0),Vector3(.041,-.067,0),.022,"graphite","shaft")
			b.block("guide",Vector3(0,-.047,-.054),Vector3(.078,.01,.01),"metal","motor")
		else:
			b.block("socket",Vector3.DOWN*.018,Vector3(.10,.064,.10),"foundation","arm")
			b.tube("rim",Vector3.UP*.014,Vector3.UP*.026,.045,"metal","socket")
			b.tube("button",Vector3.UP*.026,Vector3.UP*.050,.035,"graphite","socket")
		full.set_meta("far_profile",b.baked_mesh())
		full.set_meta("detail_range",12.0)
	return full

static var mounts := {}
static func hanger(id: String) -> ArrayMesh:
	var rear := id.begins_with("rear")
	if not rear and not id.begins_with("front_r"):return RigKit.mesh("hoist_hanger","hoist_hanger")
	if not mounts.has(rear):
		# On the opposite hand the station lies beyond the tip, and at
		# the rear the fixed boom is also set back by a further 100 mm.
		var b = new()
		b._fold(RigKit.mesh("hoist_hanger","hoist_hanger"),Transform3D.IDENTITY)
		var reach := .18 if rear else .07
		var y := .118 if rear else .126
		b.block("return",Vector3(.17,y,.051),Vector3(.37,.032,.032),"foundation","hanger")
		b.block("heel",Vector3(.34,y,(reach+.051)/2),Vector3(.032,.032,reach-.051),"foundation","return")
		b.block("lug",Vector3(.34,y+.023,reach),Vector3(.04,.046,.028),"rail","heel")
		mounts[rear]=b.baked_mesh()
	return mounts[rear]
