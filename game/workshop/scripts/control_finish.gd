extends "res://scripts/rig_builder.gd"
## Visual parts only. Centres, parents and motion belong to the original
## switches. Keep each part inside the old key, pod or rotating disc.
static var shared := {}
## The winding crank's wheel (the rig kit's hand wheel, half size) on its stand: it leans to the
## player over the bench's front edge, clear of any way the work turns.
const CRANK = Transform3D(Basis(Vector3(1,0,0),Vector3(0,.766,.643),Vector3(0,-.643,.766)),Vector3(0,.135,.045))
const CRANK_RIM = .102
const CRANK_SCALE = .5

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
			for i in 10:
				var a := Vector3(cos(TAU*i/10),0,sin(TAU*i/10))*.094
				tube("rim",a,a.rotated(Vector3.UP,TAU/10),.007,"grip","spoke",4)
			for i in 3:tube("spoke",Vector3.ZERO,Vector3(.09,0,0).rotated(Vector3.UP,TAU*i/3),.005,"metal","axle",4)
			tube("spinner",Vector3(.0925,.012,0),Vector3(.0925,.058,0),.0085,"grip","rim",6)
		"crank_base":
			block("foot",Vector3(0,.006,-.012),Vector3(.13,.012,.096),"foundation","bench")
			block("post",Vector3(0,.040,-.012),Vector3(.046,.060,.050),"frame","foot")
			block("gearbox",CRANK.origin-CRANK.basis.y*.055,Vector3(.076,.070,.068),"frame","post",CRANK.basis)
			tube("drive",Vector3(.050,.083,-.024),Vector3(.086,.028,-.084),.0085,"pad","gearbox",4)
			tube("drive",Vector3(.086,.028,-.084),Vector3(.090,.022,-.182),.0085,"pad","gearbox",4)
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
## The kit's wheel turns about its +z; here that is up, as on every other round control.
func _crank() -> void:
	_fold(RigKit.mesh("hand_wheel",["Wheel","Shaft"]),Transform3D(Basis(Vector3.RIGHT,-PI/2).scaled(Vector3.ONE*CRANK_SCALE),Vector3.ZERO))

## A gearbox on a gusseted post, and its flexible drive to the hold's pad behind.
func _crank_base() -> void:
	box("foot",Vector3(0,.006,-.012),Vector3(.13,.012,.096),"foundation","bench",Basis.IDENTITY,.003)
	for x in [-.052,.052]:
		for z in [-.046,.022]:bolt(Vector3(x,.012,z),Vector3.UP,.6)
	var axis: Vector3 = CRANK.basis.y
	box("post",Vector3(0,.040,-.012),Vector3(.046,.060,.050),"frame","foot",Basis.IDENTITY,.004)
	for side in [-1.0,1.0]:gusset("web",Vector3(side*.022,.012,-.012),Vector3.RIGHT*side,Vector3.UP,.026,.038,.008,"frame","post")
	box("gearbox",CRANK.origin-axis*.066,Vector3(.078,.048,.068),"frame","post",CRANK.basis,.006)
	box("flange",CRANK.origin-axis*.039,Vector3(.062,.008,.062),"foundation","gearbox",CRANK.basis,.002)
	for x in [-.024,.024]:
		for z in [-.024,.024]:bolt(CRANK*Vector3(x,-.035,z),axis,.45)
	tube("bearing",CRANK.origin-axis*.036,CRANK.origin-axis*.018,.021,"foundation","flange",16)
	tube("collar",CRANK.origin-axis*.019,CRANK.origin-axis*.014,.013,"metal","bearing",12)
	var run := [Vector3(.036,.082,-.020),Vector3(.054,.083,-.024),Vector3(.072,.074,-.038),Vector3(.082,.054,-.058),
		Vector3(.086,.034,-.084),Vector3(.088,.022,-.116),Vector3(.090,.021,-.150),Vector3(.090,.022,-.182)]
	for i in run.size()-1:tube("drive",run[i],run[i+1],.0085,"pad","gearbox",8)
	tube("union",run[0],run[1],.013,"metal","gearbox",6)
	tube("union",Vector3(.090,.022,-.166),Vector3(.090,.022,-.183),.013,"metal","pad",6)
	block("clip",Vector3(.088,.012,-.122),Vector3(.044,.024,.012),"metal","bench")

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
