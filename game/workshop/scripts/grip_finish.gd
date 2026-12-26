extends "res://scripts/rig_builder.gd"
## hip_grip.py exports one member in the local frame of each solid.
## The two mirror hands use the same forging turned about its vertical axis.
static func model_for(id: String, size: Vector3) -> String:
	if id=="gantry_crosshead":return "grip_crosshead"
	if id.begins_with("gantry_arm_"):return "grip_arm"
	if id.begins_with("gantry_bearing_"):return "grip_"+id.get_slice("_",3)
	if not id.begins_with("gantry_jaw_"):return ""
	var part := id.split("_",true,4)[4]
	if part=="finger":part+="_"+str(roundi(size.x*1000))
	return "grip_"+part

static func reversed_hand(id: String, model: String) -> bool:
	return "_r_" in id and (model in ["grip_boss","grip_keeper"] or model.begins_with("grip_finger_"))

static func member(model: String, reverse: bool, size: Vector3) -> ArrayMesh:
	var source := RigKit.mesh(model,model)
	var basis := Basis(Vector3.UP,PI) if reverse else Basis.IDENTITY
	var b = new()
	if model=="grip_keeper":
		# Back flange takes up the machining allowance without moving the
		# 32 mm bore off the captive pin axis. Local -X is the post face.
		b.block("ear",basis*Vector3(-.025,0,0),Vector3(.015,.096,.05),"frame","post",basis)
		b.block("rim",basis*Vector3(.029,0,0),Vector3(.007,.096,.05),"metal","keeper",basis)
	elif model in ["grip_handle","grip_pin_rod"]:
		# Keep the lever pivot and stroke ends fixed. Take up only the
		# radial clearance of the turned grips and the faceted pin head.
		basis=Basis.from_scale(size/source.get_aabb().size)
		if model=="grip_handle":
			# The manual lever pivots on the underside of the arm. Its two
			# cheeks leave the round axle ends proud of the bracket.
			for side in [-1,1]:
				b.block("cheek",Vector3(0,.100,side*.04),Vector3(.096,.050,.012),"frame","axle")
	elif not reverse:
		return source
	b._fold(source,Transform3D(basis,Vector3.ZERO))
	return b.baked_mesh()
