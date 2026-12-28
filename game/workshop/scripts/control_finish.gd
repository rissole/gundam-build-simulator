extends "res://scripts/rig_builder.gd"
## Visual parts only. Centres, parents and motion belong to the original
## switches. Keep each part inside the old key, pod or rotating disc.
static var shared := {}
## The winding crank's wheel on its stand, leaning to the player.
const CRANK = Transform3D(Basis(Vector3(1,0,0),Vector3(0,.766,.643),Vector3(0,-.643,.766)),Vector3(0,.068,0))

static func mesh(kind: String, size := Vector3.ZERO) -> ArrayMesh:
	if kind in ["clip","recall"]:return preload("res://scripts/hoist_finish.gd").fixture(kind)
	var key := [kind,size]
	if not shared.has(key):
		var tool = new()
		match kind:
			"crank":tool._crank()
			"crank_base":tool._crank_base()
			"car","call":tool._housing(kind,size)
			"table":tool._table()
			"end","line","gate":tool._rope(kind)
			_:tool._key(kind)
		var full: Mesh = tool.baked_mesh()
		if kind != "line":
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
		"crank":
			tube("dial",Vector3.DOWN*.010,Vector3.UP*.008,.046,"metal","axle",10)
			tube("grip",Vector3(0,.008,.034),Vector3(0,.042,.034),.009,"grip","dial",6)
		"gate":block("arm",bounds.get_center(),size,"rail","anchor")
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

## Turns about local Y, by the grip off its middle.
func _crank() -> void:
	tube("skirt",Vector3.DOWN*.010,Vector3.UP*.004,.046,"graphite","axle",24)
	tube("top",Vector3.UP*.004,Vector3.UP*.008,.041,"metal","skirt",24)
	tube("hub",Vector3.UP*.008,Vector3.UP*.014,.011,"chrome","top",6)
	for i in 16:
		var axis := Basis(Vector3.UP,TAU*i/16)
		block("knurl",axis*Vector3(0,-.003,.0442),Vector3(.009,.012,.003),"screw","skirt",axis)
	tube("pin",Vector3(0,.008,.034),Vector3(0,.016,.034),.005,"chrome","top",8)
	tube("grip",Vector3(0,.013,.034),Vector3(0,.042,.034),.009,"grip","pin",12)

func _crank_base() -> void:
	block("foot",Vector3.UP*.006,Vector3(.10,.012,.09),"foundation","bench")
	for x in [-.038,.038]:
		for z in [-.032,.032]:bolt(Vector3(x,.012,z),Vector3.UP,.4)
	var axis: Vector3 = CRANK.basis.y
	tube("post",Vector3(0,.010,-.030),CRANK.origin-axis*.022,.015,"frame","foot",12)
	tube("bearing",CRANK.origin-axis*.026,CRANK.origin-axis*.010,.022,"metal","post",16)

func _rope(kind: String) -> void:
	match kind:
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
