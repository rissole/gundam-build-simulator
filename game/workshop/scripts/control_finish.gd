extends "res://scripts/rig_builder.gd"
## Visual parts only. Centres, parents and motion belong to the original
## switches. Keep each part inside the old key, pod or rotating disc.
static var shared := {}

static func mesh(kind: String, size := Vector3.ZERO) -> ArrayMesh:
	var key := [kind,size]
	if not shared.has(key):
		var tool = new()
		match kind:
			"tilt","turn":tool._wheel(kind=="tilt")
			"davit","reverse":tool._davit(size,kind=="reverse")
			"pod","car","call":tool._housing(kind,size)
			"table":tool._table()
			"clip","recall","end","line","gate":tool._rope(kind)
			_:tool._key(kind)
		var full: Mesh = tool.baked_mesh()
		if kind not in ["line","pod"]:
			var far = new()
			far._profile(kind,full.get_aabb())
			full.set_meta("far_profile",far.baked_mesh())
		shared[key] = full
	return shared[key]

## Keep the silhouettes, arrows and material breaks once fasteners
## and knurling are too small to resolve. No change to the control node.
func _profile(kind: String, bounds: AABB) -> void:
	var size := bounds.size
	match kind:
		"up","down","landing":
			block("seat",Vector3.FORWARD*.009,Vector3(.24,.18,.037),"frame","post")
			tube("key",Vector3.BACK*.0095,Vector3.BACK*.026,.064,"graphite","seat",8)
			if kind!="landing":
				for side in [-1,1]:
					var d := 1 if kind=="up" else -1
					block("arrow",Vector3(side*.017,0,.02675),Vector3(.055,.015,.0015),"metal","key",Basis(Vector3.BACK,-side*d*.78))
		"turn":tube("dial",Vector3.DOWN*.012,Vector3.UP*.012,.046,"metal","pod",10)
		"tilt":
			tube("rim",Vector3.DOWN*.006,Vector3.UP*.006,.046,"grip","pod",10)
			tube("axle",Vector3.DOWN*.0185,Vector3.UP*.0185,.007,"chrome","fork",6)
		"clip","recall":tube("reel",Vector3.DOWN*.5*size.y,Vector3.UP*.5*size.y,.5*size.x,"rail" if kind=="clip" else "metal","bar",6)
		"davit","reverse","gate":block("arm",bounds.get_center(),size,"rail","anchor")
		"table":block("top",bounds.get_center(),size,"screw","pad")
		"end":tube("hook",Vector3.UP*.078,Vector3.DOWN*.067,.036,"grip","rope",6)
		_:block("post",bounds.get_center(),size,"frame","base")

func _key(kind: String) -> void:
	# The original buttons are 55 mm deep. Set the kit stem into
	# the box, with the raised arrow facing the rider.
	var call := kind=="landing"
	var cap := RigKit.mesh("palm_button","Cap") if call else RigKit.mesh("lift_buttons","Cap"+kind.capitalize())
	var bounds := cap.get_aabb()
	var scale := Vector3.ONE*(.125/maxf(bounds.size.x,bounds.size.z))
	scale.y = .050/bounds.size.y
	box("case",Vector3(0,0,-.014),Vector3(.24,.18,.027),"foundation","post",Basis.IDENTITY,.007)
	block("face",Vector3(0,0,.001),Vector3(.225,.165,.004),"frame","case")
	tube("rim",Vector3.BACK*.003,Vector3.BACK*.010,.078,"metal","face",20)
	tube("seat",Vector3.BACK*.010,Vector3.BACK*.012,.071,"pad","rim",20)
	_fold(cap,Transform3D(Basis(Vector3.RIGHT,PI/2)*Basis.from_scale(scale),Vector3.BACK*(.0275-bounds.end.y*scale.y)))
	for x in [-.098,.098]:
		for y in [-.068,.068]:bolt(Vector3(x,y,.003),Vector3.BACK,.48)

func _housing(kind: String, size: Vector3) -> void:
	var h := size/2
	if kind=="pod":
		# A slot under the wheel for the full rotation, with cheeks
		# 21 mm either side of the axle. The dial seats on the left.
		var slot := .024
		block("foot",Vector3.DOWN*slot/2,size-Vector3.UP*slot,"foundation","bench")
		for side in [-1,1]:
			var edge: float = .090+side*.021
			var width: float = h.x-side*edge
			var x: float = edge+side*width/2
			# Each fork cheek ends under the spindle and outside the
			# spinning rim. Its top lies inside the former disc.
			block("fork",Vector3(.090+side*.013,h.y-.0035,0),Vector3(.006,.041,.016),"screw","foot")
			block("bearing",Vector3(x,h.y-slot/2,0),Vector3(width,slot,size.z),"frame","foot")
			block("rim",Vector3(x,h.y-.003,.046),Vector3(width-.004,.006,.008),"metal","bearing")
			tube("stud",Vector3(.151*side,0,h.z-.004),Vector3(.151*side,0,h.z),.006,"metal","case",6)
		return
	box("case",Vector3.DOWN*.004,size-Vector3(0,.008,.003),"foundation","post",Basis.IDENTITY,.008)
	block("lid",Vector3.UP*(h.y-.004),Vector3(size.x*.97,.008,size.z*.97),"metal","case")
	for side in [-1,1]:
		var y: float = side*(h.y-.022)
		block("seam",Vector3.UP*y,Vector3(size.x*.98,.006,size.z),"pad","case")

func _table() -> void:
	# In the two millimetres formerly occupied by the blue perimeter.
	for side in [-1,1]:
		block("shoe",Vector3(side*.207,0,0),Vector3(.064,.002,.294),"metal","pad")
		for i in 5:
			block("pole",Vector3(side*(.022+i*.034),0,0),Vector3(.028,.002,.274),"screw","pad")

func _wheel(tilt: bool) -> void:
	# Both axes spin about local Y. The tilt wheel has open spokes
	# and an index on both cheeks. Its rim sweeps the old 46 mm radius.
	if tilt:
		for i in 16:
			var angle := TAU*i/16
			var a := Vector3.BACK.rotated(Vector3.UP,angle)*.040
			var b := Vector3.BACK.rotated(Vector3.UP,angle+TAU/16)*.040
			tube("rim",a,b,.0059,"chrome" if i in [3,4,11,12] else "graphite","spoke",6)
		for i in 3:
			var arm := Basis(Vector3.UP,TAU*i/3)
			block("spoke",arm*Vector3.RIGHT*.023,Vector3(.034,.007,.008),"metal","hub",arm)
		tube("hub",Vector3.DOWN*.009,Vector3.UP*.009,.012,"grip","axle",12)
		for side in [-1,1]:
			tube("nut",Vector3.UP*side*.009,Vector3.UP*side*.0185,.007,"chrome","hub",6)
	else:
		tube("skirt",Vector3.DOWN*.012,Vector3.UP*.007,.046,"grip","axle",24)
		tube("top",Vector3.UP*.007,Vector3.UP*.012,.040,"metal","skirt",24)
		tube("rubber",Vector3.UP*.012,Vector3.UP*.013,.034,"pad","top",20)
		for i in 16:
			var axis := Basis(Vector3.UP,TAU*i/16)
			block("knurl",axis*Vector3(0,.001,.044),Vector3(.009,.014,.003),"screw","skirt",axis)
		block("index",Vector3(0,.01375,.025),Vector3(.007,.0015,.034),"chrome","top")

func _rope(kind: String) -> void:
	match kind:
		"clip":
			# Bronze reel between two cheeks with a steel pivot.
			tube("reel",Vector3.LEFT*.042,Vector3.RIGHT*.042,.044,"bronze","axle",12)
			for x in [-1,1]:
				tube("cheek",Vector3.RIGHT*x*.042,Vector3.RIGHT*x*.052,.060,"rail","axle",12)
				tube("boss",Vector3.RIGHT*x*.052,Vector3.RIGHT*x*.060,.024,"chrome","cheek")
			block("yoke",Vector3(0,-.070,0),Vector3(.102,.04,.054),"frame","reel")
		"recall":
			box("socket",Vector3.DOWN*.012,Vector3(.10,.076,.10),"frame","clip",Basis.IDENTITY,.009)
			tube("button",Vector3.UP*.026,Vector3.UP*.05,.039,"metal","socket",12)
		"end":
			tube("ferrule",Vector3.UP*.038,Vector3.UP*.080,.025,"metal","line")
			tube("swivel",Vector3.UP*.013,Vector3.UP*.038,.041,"rail","ferrule")
			var points := [Vector3(0,.013,0),Vector3(-.031,-.024,0),Vector3(-.021,-.059,0),Vector3(.016,-.068,0),Vector3(.038,-.045,0),Vector3(.028,-.018,0)]
			for i in points.size():
				tube("hook",points[i],points[(i+1)%points.size()],.010,"chrome" if i==5 else "grip","swivel",6)
		"line":tube("rope",Vector3.DOWN*.5,Vector3.UP*.5,.009,"bronze","reel",6)
		"gate":
			tube("bar",Vector3.LEFT*.5,Vector3.RIGHT*.5,.026,"rail","jamb")
			for side in [-1,1]:
				block("clamp",Vector3.RIGHT*side*.47,Vector3(.06,.09,.06),"frame","bar")

func _davit(size: Vector3, reverse: bool) -> void:
	if size.y>size.x and size.y>size.z:
		var post := size*Vector3(.76,1,.76)
		# Its ends stop inside the sockets, not flush with them.
		box("mast",Vector3.ZERO,post-Vector3.UP*.012,"frame","deck",Basis.IDENTITY,.005)
		for side in [-1,1]:
			block("socket",Vector3.UP*side*(size.y/2-.06),Vector3(size.x,.12,size.z),"rail","mast")
	elif size.x>size.z:
		block("tie",Vector3.ZERO,size*Vector3(1,.72,.34),"frame","mast")
		for side in [-1,1]:
			block("flange",Vector3.UP*size.y*.43*side,size*Vector3(1,.14,1),"rail","tie")
	else:
		# Twin plates carry the pulley. Both front davits point
		# along the local Z axis, with the rear ones reaching back.
		var reach := size.z/2
		var z := (reach-size.y/2)*(-1 if reverse else 1)
		for side in [-1,1]:
			block("cheek",Vector3.RIGHT*size.x*.34*side,size*Vector3(.16,1,1),"rail","tie")
		block("web",Vector3.FORWARD*size.y/2*signf(z),Vector3(.52*size.x,.048,size.z-size.y),"frame","tie")
		tube("sheave",Vector3(-.26*size.x,0,z),Vector3(.26*size.x,0,z),.47*size.y,"grip","cheek",12)
		tube("pin",Vector3(-.5*size.x,0,z),Vector3(.5*size.x,0,z),.022,"metal","sheave")
