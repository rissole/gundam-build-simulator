extends "res://scripts/rig_builder.gd"
## Service crane. Each travelling piece keeps its original parent, pivot
## and clearance box. The fixed runway and columns are in hangar_shell.
static var shared := {}

static func mesh(kind: String) -> ArrayMesh:
	if not shared.has(kind):
		var b = new()
		match kind:
			"crane_bridge":b._bridge()
			"crane_trolley":b._trolley()
			"base":b._base()
			"magnet":b._magnet(Vector3(.12,.09,.12))
			"shoulder":b._magnet(Vector3(.08,.10,.10))
			"mast","cable":b.tube("wire",Vector3.DOWN*.5,Vector3.UP*.5,.0175 if kind=="mast" else .0125,"screw","drum")
			"long","across":b._channel(kind=="across")
		var full: Mesh = b.baked_mesh()
		if kind in ["crane_bridge","crane_trolley","base"]:
			var far = new()
			match kind:
				"crane_bridge":
					far._tracks()
				"crane_trolley":
					for side in [-1,1]:
						far.block("motor",Vector3(side*.2275,-.063,0),Vector3(.095,.124,.49),"moving","truck")
					far.tube("drum",Vector3(-.18,-.066,0),Vector3(.18,-.066,0),.058,"screw","motor",8)
					far.block("saddle",Vector3.UP*.052,Vector3(.5,.114,.135),"foundation","bridge")
				"base":
					far.block("plate",Vector3.DOWN*.086,Vector3(.8,.068,.8),"foundation","floor")
					far.block("shoe",Vector3.UP*.03,Vector3(.445,.164,.445),"frame","plate")
			full.set_meta("far_profile",far.baked_mesh())
		shared[kind] = full
	return shared[kind]

func _base() -> void:
	# The H post runs to the ground through the socket.
	box("plate",Vector3.DOWN*.086,Vector3(.8,.068,.8),"foundation","floor")
	block("seat",Vector3.UP*.030,Vector3(.445,.164,.445),"frame","plate")
	for side in [-1,1]:
		for z in [-1,1]:
			var p := Vector3(side*.315,-.052,z*.315)
			tube("washer",p,p+Vector3.UP*.012,.054,"screw","plate")
			bolt(p+Vector3.UP*.012,Vector3.UP,2.8)
			gusset("web",Vector3(.222*side,-.052,.132*z),Vector3.RIGHT*side,Vector3.UP,.144,.16,.026,"frame","plate")

## The two tracks stay open along the entire travel, through the trucks
## too. Keep the same section at either detail level, even in a mixed pair.
func _tracks() -> void:
	block("crown",Vector3.UP*.122,Vector3(37.38,.056,.398),"frame","trucks")
	for side in [-1,1]:
		block("web",Vector3(0,-.011,.118*side),Vector3(37.38,.21,.025),"moving","crown")
		block("track",Vector3(0,-.133,.137*side),Vector3(37.38,.034,.126),"grip","web")

func _bridge() -> void:
	_tracks()
	for side in [-1,1]:
		block("rail",Vector3(0,-.112,.161*side),Vector3(37.38,.008,.058),"chrome","track")
		for i in range(-9,10):
			var x := i*1.95
			block("rib",Vector3(x,-.010,.155*side),Vector3(.032,.196,.049),"rail","web")
		# Bearings just inside the runway's inner face.
		for end in [-1,1]:
			var p := Vector3(end*18.606,.0,side*.165)
			block("truck",Vector3(18.45*end,-.007,.161*side),Vector3(.312,.202,.06),"foundation","web")
			block("cover",Vector3(18.45*end,-.007,.195*side),Vector3(.274,.174,.008),"moving","truck")
			tube("roller",p,p+Vector3.RIGHT*end*.084,.034,"metal","truck",12)

func _trolley() -> void:
	# Top at +125 mm in the travelling slot. Keep the web and
	# rollers inside the throat, the hoist and drum under the track.
	block("saddle",Vector3(0,.060,0),Vector3(.51,.128,.135),"foundation","bridge")
	for side in [-1,1]:
		box("motor",Vector3(.233*side,-.064,0),Vector3(.084,.12,.49),"moving","saddle",Basis.IDENTITY,.012)
		for z in [-1,1]:
			var p := Vector3(.162*side,.079,0)
			tube("wheel",p+Vector3.BACK*.068*z,p+Vector3.BACK*.104*z,.045,"metal","saddle",12)
			bolt(Vector3(.233*side,-.065,z*.245),Vector3.BACK*z,.4)
		tube("flange",Vector3(.174*side,-.065,0),Vector3(.191*side,-.065,0),.060,"grip","motor",16)
	tube("drum",Vector3(-.174,-.065,0),Vector3(.174,-.065,0),.044,"screw","flange",16)
	for i in range(-5,6):
		var p := Vector3(i*.029,-.065,0)
		tube("wrap",p-Vector3.RIGHT*.006,p+Vector3.RIGHT*.006,.048,"grip","drum",12)

func _magnet(size: Vector3) -> void:
	var h := size.y/2
	var r := minf(size.x,size.z)/2
	tube("shoe",Vector3.DOWN*h,Vector3.UP*(.016-h),r,"metal","coil",12)
	box("coil",Vector3(0,-.002,0),size-Vector3(.006,.036,.006),"moving","stud",Basis.IDENTITY,.009)
	tube("stud",Vector3.UP*(h-.020),Vector3.UP*h,r*.53,"grip","wire",10)

## A unit section, stretched with the guide. The end position and width
## are the same even during continuous changes of spreader aspect ratio.
func _channel(across: bool) -> void:
	var turn := Basis(Vector3.UP,PI/2 if across else 0)
	block("web",Vector3.ZERO,Vector3(.33,.68,1),"moving","mast",turn)
	for side in [-1,1]:
		block("flange",Vector3.UP*side*.42,Vector3(1,.16,1),"frame","web",turn)

## Preserve the imported hinges, switch pictures and paint colours.
## Fold each multi-material part into a single rig surface.
func _skin(source: Mesh) -> void:
	for i in source.get_surface_count():
		var mat: StandardMaterial3D = source.surface_get_material(i)
		var shade := Color(mat.albedo_color,.0)
		match mat.resource_name:
			"Machined steel":shade = RigKit.color("metal")
			"Slate enamel":shade = RigKit.color("frame")
			"Graphite":shade = RigKit.color("graphite")
			"Grip plate":shade = RigKit.color("deck")
			"Safety yellow":shade = RigKit.color("moving")
		var a := source.surface_get_arrays(i)
		var colors := PackedColorArray()
		colors.resize(a[Mesh.ARRAY_VERTEX].size())
		colors.fill(shade)
		a[Mesh.ARRAY_COLOR] = colors
		var panel := ArrayMesh.new()
		panel.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
		_fold(panel,Transform3D.IDENTITY)

static func platform_parts(root: Node3D) -> void:
	for path in ["HookBlock","Platform/ControlPanel","Platform/ControlPanel/Operate",
			"Platform/ControlPanel/Magnets","Platform/ControlPanel/UpperGantry","Platform/ControlPanel/MagnetBox",
			"Platform/ControlStruts","Platform/Rails","Platform/Floor","Hanger/Header"]:
		var node: MeshInstance3D = root.get_node(path)
		if not shared.has(path):
			var b = new()
			b._skin(node.mesh)
			match node.name:
				&"ControlPanel":b._panel()
				&"MagnetBox":b._switch_frame(.076,.097)
				&"HookBlock":b._sheave()
				&"Operate":b._button()
			shared[path] = b.baked_mesh()
		node.mesh = shared[path]

func _panel() -> void:
	# A rolled lip and a row of recessed fasteners on the tilted face.
	for side in [-1,1]:
		block("bead",Vector3(0,.112*side,-.007),Vector3(.425,.009,.016),"metal","case")
		for x in [-.227,.227,.018]:
			bolt(Vector3(x,.081*side,0),Vector3.BACK,.54)
		block("guard",Vector3(.16+side*.076,0,.006),Vector3(.012,.178,.012),"screw","case")
	# A captive cable gland either side of the original switch conduit.
	for x in [-.262,-.322]:
		tube("gland",Vector3(x-.008,-.05,-.035),Vector3(x+.008,-.05,-.035),.025,"metal","case",8)

func _switch_frame(x: float,y: float) -> void:
	for side in [-1,1]:
		for top in [-1,1]:
			bolt(Vector3(x*side,y*top,0),Vector3.BACK,.48)

func _button() -> void:
	# Black boot under the red palm, steel retaining collar with
	# wrench flats. The top and aim point remain at local zero.
	tube("boot",Vector3.FORWARD*.051,Vector3.FORWARD*.043,.094,"pad","bezel",24)
	tube("collar",Vector3.FORWARD*.043,Vector3.FORWARD*.036,.090,"chrome","boot",12)

func _sheave() -> void:
	for side in [-1,1]:
		for x in [-.180,.180]:
			for dy in [-.115,.115]:
				bolt(Vector3(x,-.25+dy,.259*side),Vector3.BACK*side,1.35)
		for i in 6:
			var p := Vector3(.087*cos(TAU*i/6),-.25+.087*sin(TAU*i/6),side*.284)
			bolt(p,Vector3.BACK*side,.85)
