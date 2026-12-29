extends "res://scripts/rig_builder.gd"
## The look of the leg rig's holding equipment (design/game/rig-redesign/leg.md;
## language Part B): both strongbacks (beam, trunnion, struts on clevis lugs,
## fold cylinders, heads with telescoping noses), both bay towers, the hip
## clamp on its cross-track, and the joint braces. Drawn with rig_builder.gd,
## one mesh per group that moves as one; both hands draw the same meshes, the
## right one mirrored. Nothing here collides or moves anything: leg_cradle.gd's
## records and passive_joint_restraints.gd's strokes stay the mechanism, and
## `pose` and `pose_brace` only follow them. Every piece names what carries it
## (rig_support_chain_test) and leg_holder_look_test reads every piece against
## the others, the leg and the rig in every state.
##
## Strongback coordinates are the left hand's leg axes: x = -u (u outward from
## the leg's centre line), y along the leg from the sole, z toward the rear.

const RigPanel = preload("res://scripts/leg_rig_panel.gd")
const HOSE := .011

# The strongback, where its drawing needs more than the layout's boxes.
## The strut and its head lie inside the beam's inner face once folded.
const STRUT := Vector2(1.70,1.88)
const SLEEVE := Vector2(1.69,1.885)
## The head sleeve's z, off the fork cradle's inner wall when folded.
const BORE_Z := Vector2(-.085,.13)
## Telescoping nose stages, and how far the closed pad stands out of the sleeve.
const STAGES := 5
const STAGE_LENGTH := .183
const LIP := .008
const PAD := .05
## The fold cylinder's pins from the strut's root pin (y, z), and its scale.
const CRANK := Vector2(.135,-.12)
const ANCHOR := Vector2(-.82,-.17)
const CYLINDER_U := 2.02
const CYLINDER := 1.055
## The trunnion's square end and the tower's locking sleeve round it: drawn
## back into the slew drive's bore until the tilt starts, home at SLEEVE_DEG.
const SLEEVE_OUT := .155
## A tower's lead screw: its axis in from the column's face, metres per turn.
const SCREW_IN := .05
const SCREW_LEAD := .14
const SLEEVE_DEG := 5.5
## The hip clamp's idler: ball radius .45 centred 9.2 m along the leg.
const BALL := Vector2(9.2,.45)
const RAM := 1.38
const RAM_R := .10
## The hip clamp's rails: tread height, as the leg cart's lane rails, and the
## half gap left where one crosses. The plinth covers the floor's 12 mm bay marks.
const TREAD := .016
const PLINTH := .0135
const CROSSING := .085

var root: Node3D
var spec: Dictionary
var cradle: Node3D
var _nodes: Dictionary = {}
var _last: Dictionary = {}
## Where each MultiMesh instance stands (headless runs keep no buffer to read).
var _spots: Dictionary = {}

func setup(host: Node3D) -> void:
	cradle = host;spec = host.spec
	root = Node3D.new();root.name = "HolderLook";host.add_child(root)
	_statics();_screws()
	for lane in ["left","right"]:
		_tower_carriage(lane);_tower_slew(lane)
	_hip_clamp()
	var beam := _beam();var strut := _strut()
	for hand in ["L","R"]:
		_nodes["beam_"+hand] = _place(beam,"Beam_"+hand)
		for station in ["shin","fork"]:_nodes["strut_%s_%s"%[hand,station]] = _place(strut,"Strut_%s_%s"%[hand,station])
	_noses()

## Whether this look draws the cradle member `id` in place of its box.
static func owns(id: String) -> bool:
	for prefix in ["CradleBeam","CradleTrunnion","CradleStrut","CradleHead","CradleNose","HeadstockCarriage","HeadstockColumn","HeadstockArm","HeadstockCup","HeadstockDrive","BayTower"]:
		if id.begins_with(prefix):return true
	return false

## What the ghost of a solid's next stop copies: the drawn part.
func drawn(member: String) -> Node3D:
	match member:
		"CradleBeam_L":return _nodes.beam_L
		"CradleBeam_R":return _nodes.beam_R
		"CradleStrut_L_shin":return _nodes.strut_L_shin
		"CradleStrut_R_shin":return _nodes.strut_R_shin
		"HeadstockCup":return _nodes.cup
	return null

# Groups --------------------------------------------------------------------
## The group just drawn, as {"mesh","pieces"} for several instances.
func _shared(build: Callable) -> Dictionary:
	var holder := Node3D.new()
	begin(holder,"shared");build.call();finish()
	var out: Dictionary = {"mesh":(holder.get_child(0) as MeshInstance3D).mesh,"pieces":holder.get_meta("platform_kit_pieces")}
	holder.free()
	return out

func _place(shared: Dictionary, title: String, parent: Node3D = null) -> MeshInstance3D:
	var node := MeshInstance3D.new();node.name = "Rig_"+title;node.mesh = shared.mesh
	node.set_meta("platform_kit_mesh",true);node.set_meta("platform_kit_pieces",shared.pieces)
	(root if parent == null else parent).add_child(node)
	return node

static func _lathe(profile: Array, sides: int) -> ArrayMesh:
	var surface := SurfaceTool.new();surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in profile.size()-1:
		var p: Vector2 = profile[k];var q: Vector2 = profile[k+1]
		var edge := (q-p).normalized();var half := Vector2(maxf(p.x,q.x)*PI/sides,p.distance_to(q)/2)
		for i in sides:
			var a0 := TAU*i/sides;var a1 := TAU*(i+1)/sides
			# Round across the turning, each profile edge crisp. The solid is on the
			# profile's left, so out is to its right.
			for tri: Array in [[[p,a0],[p,a1],[q,a1]],[[p,a0],[q,a1],[q,a0]]]:
				if tri[0][0].x < .0001 and tri[1][0].x < .0001 or tri[1][0].x < .0001 and tri[2][0].x < .0001:continue
				var points: Array = tri.map(func(c):return Vector3(cos(c[1])*c[0].x,c[0].y,sin(c[1])*c[0].x))
				var normals: Array = tri.map(func(c):return Vector3(cos(c[1])*edge.y,-edge.x,sin(c[1])*edge.y))
				var order: Array = [0,2,1] if (points[1]-points[0]).cross(points[2]-points[0]).dot(normals[0]+normals[1]+normals[2]) > 0 else [0,1,2]
				for n: int in order:
					surface.set_normal(normals[n]);surface.set_color(Color(1,1,1,0))
					surface.set_uv(Vector2(tri[n][1]*maxf(tri[n][0].x,.05),tri[n][0].y));surface.set_uv2(half)
					surface.add_vertex(points[n])
	surface.index();surface.generate_tangents()
	return surface.commit()

## A body of revolution about local y: `profile` in (radius, y), the solid on
## its left hand. `hollow` marks a shell round the ball for the clearance test.
func turned(id: String, xf: Transform3D, profile: Array, role: String, carried_by: String, sides: int = 20, hollow: bool = false) -> void:
	_add(role,_lathe(profile,sides),xf)
	var lo := INF;var hi := -INF;var r := 0.0
	for p: Vector2 in profile:lo = minf(lo,p.y);hi = maxf(hi,p.y);r = maxf(r,p.x)
	_piece(id,xf*Transform3D(Basis.IDENTITY,Vector3(0,(lo+hi)/2,0)),Vector3(r*2,hi-lo,r*2),carried_by,role)
	if hollow:_pieces[-1].hollow = true

## A chamfered box with shallow panels pressed into its faces: a fabricated
## member. `shade` is the recesses' share of the paint's light.
func panelled(id: String, lo: Vector3, hi: Vector3, panels: Dictionary, role: String, carried_by: String, bevel: float = .012, shade: float = .5) -> void:
	var xf := Transform3D(Basis.IDENTITY,(lo+hi)/2)
	var mesh := Geometry.box(hi-lo,bevel,panels)
	if shade != .5:
		var arrays: Array = mesh.surface_get_arrays(0);var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
		for i in colors.size():
			if colors[i].r < 1:colors[i] = Color(shade,shade,shade,colors[i].a)
		arrays[Mesh.ARRAY_COLOR] = colors
		mesh = ArrayMesh.new();mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	_add(role,mesh,xf)
	_piece(id,xf,hi-lo,carried_by,role)

## `count` panels along one face. `along` is their pitch direction in the
## face's own (u, v) order (gantry_mesh.gd: u = axis+1, v = axis+2).
static func _panels(count: int, length: float, across: float, along_u: bool, rail: float, depth: float) -> Array:
	var out: Array = [];var pitch := (length-rail)/count
	for k in count:
		var a := Vector2(-length/2+rail+pitch*k,-across/2+rail);var size := Vector2(pitch-rail,across-2*rail)
		out.append({"rect":Rect2(a,size) if along_u else Rect2(Vector2(a.y,a.x),Vector2(size.y,size.x)),"depth":depth})
	return out

## A span in strongback coordinates: outward u, along the leg y, z.
func _s(id: String, u: Vector2, y: Vector2, z: Vector2, role: String, carried_by: String) -> void:
	span(id,Vector3(-u.y,y.x,z.x),Vector3(-u.x,y.y,z.y),role,carried_by)

func _b(id: String, u: Vector2, y: Vector2, z: Vector2, role: String, carried_by: String) -> void:
	block_span(id,Vector3(-u.y,y.x,z.x),Vector3(-u.x,y.y,z.y),role,carried_by)

## A plate cut in the y-z plane, `u` thick.
func _plate(id: String, u: Vector2, outline: Array, role: String, carried_by: String) -> void:
	prism(id,PackedVector2Array(outline),Transform3D(Basis(Vector3.UP,Vector3.BACK,Vector3.RIGHT),Vector3(-(u.x+u.y)/2,0,0)),u.y-u.x,role,carried_by)

# Strongback -----------------------------------------------------------------
## The beam and all that is bolted to it: end plates, doublers where it lies in
## the cart, the trunnion in its housing, the struts' clevis lugs and pins, the
## fold cylinders' brackets, the valve block and its hoses.
func _beam() -> Dictionary:
	return _shared(func() -> void:
		var h: Dictionary = spec.holder
		var u := Vector2(h.beam[0][0],h.beam[0][1]);var y := Vector2(h.beam[1][0],h.beam[1][1]);var z := Vector2(h.beam[2][0],h.beam[2][1])
		var skin := .01
		var lo := Vector3(-u.y+skin,y.x+.02,z.x+skin);var hi := Vector3(-u.x-skin,y.y-.02,z.y-skin)
		var side := _panels(6,hi.y-lo.y,hi.z-lo.z,true,.055,.008)
		panelled("beam",lo,hi,{"0-":side,"0+":side},"moving","host")
		_s("beam_end_foot",u,Vector2(y.x,y.x+.02),z,"moving","beam");_s("beam_end_hip",u,Vector2(y.y-.02,y.y),z,"moving","beam")
		for end: float in [y.x,y.y]:
			for du: float in [.06,.2,.34]:
				for dz: float in [.05,.35]:
					# The clamp handle's bracket is bolted there.
					if end==y.x and dz==.05 and du==.2:continue
					bolt(Vector3(-(u.x+du),end,z.x+dz),Vector3(0,-1 if end==y.x else 1,0),1.6)
		for k in h.bogie.cradles.size():
			var c: Array = h.bogie.cradles[k]
			_s("beam_doubler_%d"%k,u,Vector2(float(c[0])+.005,float(c[1])+(.05 if k==0 else .04)),z,"moving","beam")
		_trunnion(u,h.trunnion)
		for station: float in h.stations:_lug(station,u.x,z.x)
		_valves(y.x,z.x,h.stations))

## The trunnion shaft in its flanged housing, square at the end the tower holds.
func _trunnion(u: Vector2, t: Dictionary) -> void:
	var y: float = t.y;var z: float = t.z;var tip: float = t.box[0][1]
	_s("trunnion_flange",Vector2(u.y-.012,u.y+.04),Vector2(y-.30,y+.30),Vector2(z-.19,z+.19),"moving","beam")
	for dy: float in [-.265,-.175,.175,.265]:
		for dz: float in [-.155,.155]:bolt(Vector3(-u.y-.04,y+dy,z+dz),Vector3.LEFT,1.7)
	# Two gussets above and two below carry the leg's weight into the flange.
	for side: float in [-1.0,1.0]:
		for dz: float in [-.075,.075]:gusset("trunnion_gusset",Vector3(-u.y-.038,y+side*.12,z+dz),Vector3(0,side,0),Vector3.LEFT,.165,.075,.024,"moving","trunnion_flange")
	var out := Transform3D(Basis(Vector3.UP,Vector3.LEFT,Vector3.BACK),Vector3(-u.y,y,z))
	turned("trunnion_housing",out,[Vector2(0,.03),Vector2(.168,.03),Vector2(.168,.06),Vector2(.142,.085),Vector2(.142,.10),Vector2(.130,.11),Vector2(0,.11)],"moving","trunnion_flange",20)
	turned("trunnion_shaft",out,[Vector2(0,.10),Vector2(.10,.10),Vector2(.10,.145),Vector2(0,.145)],"metal","trunnion_housing",16)
	box("trunnion_end",Vector3(-(u.y+.142+tip)/2,y,z),Vector3(tip-u.y-.142-.002,.196,.196),"metal","trunnion_shaft",Basis.IDENTITY,.012)

## A strut's clevis lug on the beam's inner face, its root pin, and the fold
## cylinder's bracket on the beam's leg-side face.
func _lug(station: float, face: float, front: float) -> void:
	var p := _pivot(station)
	var cheek: Array = [Vector2(p.x-.115,front+.02),Vector2(p.x-.085,p.y-.088),Vector2(p.x+.105,p.y-.088),Vector2(p.x+.105,p.y+.108),Vector2(p.x-.03,p.y+.108),Vector2(p.x-.115,p.y+.05)]
	_plate("lug_outer",Vector2(1.855,face+.012),cheek,"moving","beam")
	_plate("lug_inner",Vector2(1.695,1.72),cheek,"moving","lug_bridge")
	_s("lug_bridge",Vector2(1.718,1.857),Vector2(p.x+.088,p.x+.105),Vector2(p.y-.07,p.y+.108),"moving","lug_outer")
	_s("lug_heel",Vector2(1.718,1.857),Vector2(p.x+.03,p.x+.09),Vector2(p.y+.092,p.y+.108),"moving","lug_bridge")
	tube("root_pin",Vector3(-1.685,p.x,p.y),Vector3(-1.86,p.x,p.y),.045,"metal","lug_outer",12)
	_b("root_pin_keeper",Vector2(1.687,1.696),Vector2(p.x-.02,p.x+.02),Vector2(p.y-.075,p.y-.035),"metal","lug_inner")
	var a := p+ANCHOR
	fitting("cylinder_base","cylinder",Transform3D(_frame(Vector3.DOWN)*Basis.from_scale(Vector3.ONE*CYLINDER),Vector3(-CYLINDER_U,a.x,a.y)),"beam",["BaseClevis"])

## A strut's root pin (y, z) at `station`.
func _pivot(station: float) -> Vector2:
	return Vector2(station+float(spec.holder.strut.pivot[0]),float(spec.holder.strut.pivot[1]))

## Kit cylinder axes: it reaches along -Z, its ports (+Y) off the beam.
static func _frame(back: Vector3) -> Basis:
	var x := Vector3.FORWARD.cross(back).normalized()
	return Basis(x,back.cross(x).normalized(),back)

## The valve block near the foot end, its hose pair along the beam to each fold
## cylinder, and the couplings of the clamp handle hung below them.
func _valves(foot: float, front: float, stations: Array) -> void:
	var u := 2.13;var y := foot+.17
	var up := Basis(Vector3.RIGHT,Vector3.FORWARD,Vector3.UP)
	fitting("valve_block","valve_block",Transform3D(up,Vector3(-u,y,front+.012)),"beam",[],["lamp"])
	_s("coupling_plate",Vector2(u-.10,u+.10),Vector2(foot+.02,foot+.035),Vector2(front-.075,front+.02),"foundation","beam")
	for k in 2:
		var x := -(u-.045+.09*k)
		tube("coupling",Vector3(x,foot-.02,front-.04),Vector3(x,foot+.021,front-.04),.018,"bronze","coupling_plate")
		tube("coupling_hose",Vector3(x,foot+.034,front-.04),Vector3(x,y-.06,front-.04),HOSE,"pad","coupling_plate")
	var z := front+.01-HOSE
	for k in 2:
		var lane := -(2.215+.03*k)
		var last: float = _pivot(stations[1]).x+ANCHOR.x+.03*k
		tube("beam_hose_%d"%k,Vector3(lane,y+.03,z),Vector3(lane,last,z),HOSE,"pad","beam")
		tube("beam_hose_feed_%d"%k,Vector3(-u-.05,y+.03+.03*k,z),Vector3(lane,y+.03+.03*k,z),HOSE,"pad","beam_hose_%d"%k)
		for station: float in stations:
			var at: float = _pivot(station).x+ANCHOR.x+.03*k
			tube("cylinder_hose_%d"%k,Vector3(lane,at,z),Vector3(-CYLINDER_U-.075,at,z),HOSE,"pad","beam_hose_%d"%k)
	var from: float = y+.45
	while from < _pivot(stations[1]).x+ANCHOR.x-.15:
		_b("hose_clip",Vector2(2.195,2.265),Vector2(from-.015,from+.015),Vector2(front-.018,front+.01),"grip","beam")
		from += .8

## A strut and its head, unfolded at y 0: the box strut on its tongue, the
## crank the fold cylinder pushes, the head sleeve and the shot pin's housing.
func _strut() -> Dictionary:
	return _shared(func() -> void:
		var p := _pivot(0);var y := .10;var root_z: float = float(spec.holder.strut.root_z)-.04
		var t := Vector2(1.735,1.84);var crank := p+CRANK
		tube("strut_tongue",Vector3(-t.x,p.x,p.y),Vector3(-t.y,p.x,p.y),.077,"moving","root_pin",16)
		_plate("strut_blade",t,[Vector2(-.09,root_z-.005),Vector2(p.x-.075,p.y+.018),Vector2(p.x-.047,p.y+.018),Vector2(p.x-.047,root_z-.005)],"moving","strut_tongue")
		_plate("strut_crank",t,[Vector2(p.x-.048,root_z-.005),Vector2(p.x-.048,p.y-.078),Vector2(p.x-.02,p.y-.074),Vector2(p.x+.02,p.y-.074),Vector2(crank.x+.035,p.y-.078),Vector2(crank.x+.035,crank.y-.035),Vector2(crank.x-.02,crank.y-.05),Vector2(.09,root_z-.005)],"moving","strut_blade")
		tube("crank_pin",Vector3(-1.75,p.x+CRANK.x,p.y+CRANK.y),Vector3(-CYLINDER_U-.05,p.x+CRANK.x,p.y+CRANK.y),.02,"metal","strut_crank",10)
		_s("strut_root_plate",STRUT,Vector2(-y,y),Vector2(root_z-.02,root_z),"moving","strut_blade")
		var lo := Vector3(-STRUT.y+.006,-y+.006,.145);var hi := Vector3(-STRUT.x-.006,y-.006,root_z-.02)
		var web := _panels(3,hi.z-lo.z,hi.y-lo.y,false,.035,.006);var flange := _panels(3,hi.z-lo.z,hi.x-lo.x,true,.035,.006)
		panelled("strut",lo,hi,{"0-":web,"0+":web,"1-":flange},"moving","strut_root_plate",.01)
		_s("strut_head_plate",STRUT,Vector2(-y-.012,y+.012),Vector2(.128,.147),"moving","strut")
		for dy: float in [-.075,.075]:
			for du: float in [.035,.145]:bolt(Vector3(-(STRUT.x+du),dy,.147),Vector3.BACK)
		# The head sleeve: four walls round the noses' bore, closed at the back.
		var w := .012;var v := .115
		_s("head_floor",SLEEVE,Vector2(-v,-v+w),BORE_Z,"moving","strut_head_plate");_s("head_roof",SLEEVE,Vector2(v-w,v),BORE_Z,"moving","strut_head_plate")
		_s("head_web",SLEEVE,Vector2(-v+w,v-w),Vector2(BORE_Z.y-w,BORE_Z.y),"moving","strut_head_plate")
		_s("head_cheek",SLEEVE,Vector2(-v+w,v-w),Vector2(BORE_Z.x,BORE_Z.x+w),"moving","head_roof")
		_b("head_back",Vector2(SLEEVE.y-.008,SLEEVE.y-.001),Vector2(-v+w,v-w),Vector2(BORE_Z.x+w,BORE_Z.y-w),"foundation","head_web")
		# A collar round the mouth.
		var m := Vector2(SLEEVE.x-.004,SLEEVE.x+.022);var c := .125
		_b("head_collar_a",m,Vector2(v-.002,c),Vector2(BORE_Z.x-.008,BORE_Z.y+.004),"grip","head_roof");_b("head_collar_b",m,Vector2(-c,-v+.002),Vector2(BORE_Z.x-.008,BORE_Z.y+.004),"grip","head_floor")
		_b("head_collar_c",m,Vector2(-v,v),Vector2(BORE_Z.x-.008,BORE_Z.x+.002),"grip","head_cheek")
		var at := Vector3(-(SLEEVE.x+.085),v,(BORE_Z.x+BORE_Z.y)/2)
		tube("pin_housing",at-Vector3(0,.002,0),at+Vector3(0,.035,0),.034,"foundation","head_roof",12)
		for k in 2:
			var x := -1.765-.028*k
			tube("strut_hose_%d"%k,Vector3(x,y-.006+HOSE,.155),Vector3(x,y-.006+HOSE,root_z-.03),HOSE,"pad","strut")
			for cz: float in [.3,.75,1.2]:
				if k==0:_b("strut_clip",Vector2(1.747,1.811),Vector2(y-.008,y+.018),Vector2(cz-.012,cz+.012),"grip","strut"))

## The four noses' stages, pads and shot pins, and the fold cylinders' barrels
## and rods: one MultiMesh each, posed from the strut and nose records.
func _noses() -> void:
	var stage := _shared(func() -> void:
		box("stage",Vector3(0,0,0),Vector3(STAGE_LENGTH,.14,.125),"metal","",Basis.IDENTITY,.006)
		block("lip",Vector3(STAGE_LENGTH/2-.0025,0,0),Vector3(.007,.148,.133),"grip","stage"))
	var pad := _shared(func() -> void:
		box("plate",Vector3(-.018,0,0),Vector3(.014,.21,.27),"metal","",Basis.IDENTITY,.003)
		box("pad",Vector3(.007,0,0),Vector3(.036,.22,.28),"pad","plate",Basis.IDENTITY,.008))
	var pin := _shared(func() -> void:
		tube("pin",Vector3(0,-.10,0),Vector3(0,.022,0),.016,"metal","",10)
		tube("knob",Vector3(0,.02,0),Vector3(0,.034,0),.026,"grip","pin",10))
	for entry: Array in [["stage",stage.mesh,4*STAGES],["pad",pad.mesh,4],["pin",pin.mesh,4],["barrel",RigKit.mesh("cylinder",["Barrel"]),4],["rod",RigKit.mesh("cylinder",["Rod"]),4]]:
		var node := MultiMeshInstance3D.new();node.name = "Rig_Nose_"+str(entry[0]);root.add_child(node)
		var many := MultiMesh.new();many.transform_format = MultiMesh.TRANSFORM_3D;many.mesh = entry[1];many.instance_count = entry[2]
		node.multimesh = many;node.set_meta("platform_kit_mesh",true)
		if entry[0] == "pin":node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_nodes[entry[0]] = node
		node.set_meta("platform_kit_pieces",[]);node.set_meta("platform_kit_refresh",_nose_pieces.bind(entry[0]))

# Bay towers and the hip clamp's track ----------------------------------------
## What never moves: a mesh per tower (the web renderer limits the lights on
## one object, and the bays stand apart), the right one mirrored, and one for
## the hip clamp's floor track.
func _statics() -> void:
	var tower := _shared(_tower)
	for lane in ["left","right"]:
		var node := _place(tower,"Tower_"+lane)
		node.transform = Transform3D(Basis.from_scale(Vector3(1.0 if lane=="left" else -1.0,1,1)),Vector3(float(spec.lanes[lane]),0,0))
	begin(root,"HipClampTrack")
	var hs: Dictionary = spec.headstock
	var x := Vector2(float(spec.station_x)-.62,float(hs.parked_x)+.72)
	# Open where the leg cart's lane rails cross (leg_station_look.gd), both
	# tracks' treads level: the wheels of either roll across.
	var runs: Array = [x.x]
	for lane: float in spec.lanes.values():
		for side: float in [-1.0,1.0]:
			var cross := lane+side*float(spec.holder.bogie.wheel.x)
			if cross > x.x and cross < x.y:runs.append_array([cross-CROSSING,cross+CROSSING])
	runs.append(x.y);runs.sort()
	for i in range(0,runs.size(),2):
		block_span("track_plinth",Vector3(runs[i],-.03,float(hs.track_z[0])-.02),Vector3(runs[i+1],PLINTH,float(hs.track_z[1])+.02),"foundation","floor")
	# The hand wheel's drive housing beside the track, and the wheel's upright.
	var drive: Array = hs.wheel.drive;var post := RigPanel.drive_post(hs.wheel);var top: float = float(hs.wheel.at[1])+.1
	block_span("wheel_drive",Vector3(drive[0][0],0,drive[2][0]),Vector3(drive[0][1],drive[1][1],drive[2][1]),"foundation","floor")
	box("wheel_upright",post*Vector3(0,(drive[1][1]+top)/2,0),Vector3(.12,top-drive[1][1],.12),"moving","wheel_drive",post.basis,.006)
	for k in 2:
		var z: float = float(hs.track_z[0])+.17 if k==0 else float(hs.track_z[1])-.17
		for i in range(0,runs.size(),2):
			block_span("track_rail_%d"%k,Vector3(runs[i]+(.05 if i==0 else 0.0),-.02,z-.03),Vector3(runs[i+1]-(.05 if i==runs.size()-2 else 0.0),TREAD,z+.03),"metal","track_plinth")
		span("track_buffer_%d"%k,Vector3(float(hs.parked_x)+.57,PLINTH,z-.09),Vector3(float(hs.parked_x)+.67,.17,z+.09),"frame","track_plinth")
		span("track_buffer_pad_%d"%k,Vector3(float(hs.parked_x)+.505,.07,z-.05),Vector3(float(hs.parked_x)+.575,.15,z+.05),"pad","track_buffer_%d"%k)
	finish()

## The left tower about its lane's centre line: base plate, column, guide
## rails, screw bearings and gearmotor. The lead screws turn: _screws.
func _tower() -> void:
	var tw: Dictionary = spec.towers;var s := -1.0
	var z: float = (float(tw.z[0])+float(tw.z[1]))/2
	var at := func(u: float, y: float, dz: float) -> Vector3:return Vector3(s*u,y,z+dz)
	var face: float = tw.x[0];var back: float = tw.x[1];var top: float = tw.top
	var half: float = (float(tw.z[1])-float(tw.z[0]))/2
	span("tower_grout",at.call(tw.base[0],0,-1.5),at.call(tw.base[1],.012,1.5),"foundation","floor")
	span("tower_base",at.call(float(tw.base[0])+.02,.012,-1.48),at.call(float(tw.base[1])-.02,.05,1.48),"foundation","tower_grout")
	for ix in 4:
		for dz: float in [-1.35,-.45,.45,1.35]:
			if absf(dz) > 1 or ix in [0,3]:
				# The inboard middle pair stands beside the guide rails' feet.
				if ix==0 and absf(dz) < 1:continue
				bolt(at.call(float(tw.base[0])+.15+.9*ix,.05,dz),Vector3.UP,2.4)
	var panel := _panels(4,top-.09,half*2,true,.12,.014);var cross := _panels(4,top-.09,back-face,false,.12,.014)
	var lo: Vector3 = at.call(face if s>0 else back,.05,-half);var hi: Vector3 = at.call(back if s>0 else face,top-.04,half)
	panelled("tower_column",lo,hi,{"0"+("+" if s>0 else "-"):panel,"2-":cross,"2+":cross},"frame","tower_base",.02,.78)
	span("tower_cap",at.call(face+.01,top-.04,-half+.01),at.call(back-.01,top,half-.01),"foundation","tower_column")
	for dz: float in [-half,half]:
		for u: float in [face+.12,back-.12]:
			gusset("tower_gusset",at.call(u,.05,dz),Vector3(0,0,signf(dz)),Vector3.UP,.30,.55,.03,"frame","tower_base")
	for dz: float in [-.32,.32]:gusset("tower_gusset",at.call(back,.05,dz),Vector3(s,0,0),Vector3.UP,.45,.75,.03,"frame","tower_base")
	# Guide rails and the lead screw on the inboard face.
	var foot := .10;var rail_top := top-.10
	for k in 2:
		var dz := -.36 if k==0 else .36
		span("guide_seat_%d"%k,at.call(face-.014,foot,dz-.045),at.call(face,rail_top,dz+.045),"metal","tower_column")
		span("guide_rail_%d"%k,at.call(face-.052,foot,dz-.017),at.call(face-.012,rail_top,dz+.017),"metal","guide_seat_%d"%k)
		var y := foot+.15
		while y < rail_top:
			for e: float in [-.032,.032]:bolt(at.call(face-.014,y,dz+e),Vector3(-s,0,0),.7)
			y += .6
	var screw_u := face-SCREW_IN
	for end: Array in [["foot",.05,.13],["head",top-.16,top-.08]]:
		span("screw_bearing_"+str(end[0]),at.call(face-.10,end[1],-.10),at.call(face,end[2],.10),"frame","tower_column")
		for dz: float in [-.075,.075]:bolt(at.call(face-.10,(float(end[1])+float(end[2]))/2,dz),Vector3(-s,0,0),1.2)
	# The gearmotor over the column's cap turns the screw.
	tube("screw_drive",at.call(screw_u,top-.09,0),at.call(screw_u,top+.03,0),.024,"metal","screw_bearing_head")
	box("lift_gearbox",at.call(face+.10,top+.15,0),Vector3(.40,.30,.34),"frame","tower_cap",Basis.IDENTITY,.02)
	for dz: float in [-.13,.13]:bolt(at.call(face+.26,top+.30,dz),Vector3.UP,1.4)
	tube("lift_motor",at.call(face+.30,top+.17,0),at.call(face+.70,top+.17,0),.115,"foundation","lift_gearbox",14)
	for k in 5:turned("lift_motor_fin",Transform3D(Basis(Vector3.UP,Vector3(s,0,0),Vector3(0,0,-s)),at.call(face+.37+.065*k,top+.17,0)),[Vector2(.10,-.007),Vector2(.128,-.007),Vector2(.128,.007),Vector2(.10,.007)],"foundation","lift_motor",14)
	span("lift_motor_foot",at.call(face+.38,top,-.10),at.call(face+.62,top+.07,.10),"frame","tower_cap")
	span("lift_motor_box",at.call(face+.42,top+.27,-.05),at.call(face+.58,top+.35,.05),"grip","lift_motor")
	# The dock button's conduit: down the back of its post, over the base plate
	# and up the column's front face to the gearmotor.
	var r := .016;var post: float = float(tw.base_z[0])+RigPanel.TOWER_POST-z+.05+r
	var cu: float = RigPanel.TOWER_X;var cz := -half-r
	polyline("tower_conduit",[at.call(cu,RigPanel.TOWER_SEAT,post),at.call(cu,.05+r,post),at.call(cu,.05+r,cz),at.call(cu,top+r,cz),at.call(cu,top+r,-.10)],r,"metal","tower_base",1)
	span("tower_conduit_band",at.call(cu-.055,.29,post-.03),at.call(cu+.055,.315,post+.022),"frame","tower_conduit_0")
	for y: float in [.5,1.3,2.1,2.9,3.7,4.5,5.3,6.1,6.9]:_clip_at("tower_conduit_clip",at.call(cu,y,-half-.018),Vector3(.09,.035,.04))

## Both towers' lead screws, turning in their carriages' nuts.
func _screws() -> void:
	var tw: Dictionary = spec.towers;var foot := .13;var length: float = float(tw.top)-.16-foot
	var node := MultiMeshInstance3D.new();node.name = "Rig_TowerScrews";root.add_child(node);_nodes.screws = node
	var many := MultiMesh.new();many.transform_format = MultiMesh.TRANSFORM_3D;many.mesh = painted(screw_mesh(length,.024,SCREW_LEAD),"screw");many.instance_count = 2
	node.multimesh = many;node.set_meta("platform_kit_mesh",true);node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var held: Array = []
	for lane in ["left","right"]:
		var x: float = float(spec.lanes[lane])+(-1.0 if lane=="left" else 1.0)*(float(tw.x[0])-SCREW_IN)
		held.append({"id":"lift_screw","xf":Transform3D(Basis.IDENTITY,Vector3(x,foot+length/2,(float(tw.z[0])+float(tw.z[1]))/2)),"size":Vector3(.06,length,.06),"carried_by":"screw_bearing_foot","role":"screw"})
	node.set_meta("platform_kit_pieces",held)

func _clip_at(id: String, at: Vector3, size: Vector3) -> void:block(id,at,size,"frame","tower_column")

## The carriage on its guide blocks, origin at the trunnion's axis: the back
## plate with the screw's nut, a framed front with the slew drive's bore, the
## kit slewing ring, and a striped underside.
func _tower_carriage(lane: String) -> void:
	var s := -1.0 if lane=="left" else 1.0;var face: float = spec.towers.x[0]
	var node := Node3D.new();node.name = "TowerCarriage_"+lane;root.add_child(node);_nodes["carriage_"+lane] = node
	begin(node,"TowerCarriage")
	var at := func(u: float, y: float, dz: float) -> Vector3:return Vector3(s*u,y,dz)
	var up := Basis(Vector3.UP,Vector3(-s,0,0),Vector3(0,0,s))
	for dz: float in [-.36,.36]:
		for dy: float in [-.33,.33]:fitting("guide_block","rail_carriage",Transform3D(up,at.call(face,dy,dz)),"guide_rail_0" if dz<0 else "guide_rail_1",["Carriage"])
	var b := face-.088;var m := face-.25
	span("carriage_plate",at.call(b-.06,-.5,-.47),at.call(b,.5,.47),"moving","guide_block")
	for dy: float in [-.41,-.25,.25,.41]:
		for dz: float in [-.415,-.305,.305,.415]:bolt(at.call(b-.06,dy,dz),Vector3(-s,0,0),1.1)
	var hole := .19
	span("carriage_top",at.call(m,hole,-.45),at.call(b-.058,.49,.45),"moving","carriage_plate");span("carriage_foot",at.call(m,-.49,-.45),at.call(b-.058,-hole,.45),"moving","carriage_plate")
	span("carriage_side_a",at.call(m,-hole-.01,-.45),at.call(b-.058,hole+.01,-hole),"moving","carriage_plate");span("carriage_side_b",at.call(m,-hole-.01,hole),at.call(b-.058,hole+.01,.45),"moving","carriage_plate")
	fitting("slew_ring","slewing_ring",Transform3D(Basis(Vector3(0,0,s),Vector3.UP,Vector3(-s,0,0)),at.call(m,0,0)),"carriage_top",["SlewingRing","Pinion"])
	# Its motor stands over the trunnion's way in: two boxes, not one.
	var ring: Dictionary = _pieces.pop_back()
	for part: Array in [["slew_ring",Vector3(-.47,-.47,0),Vector3(.47,.52,.133),"carriage_top"],["slew_motor",Vector3(-.075,.39,.133),Vector3(.075,.54,.414),"slew_ring"]]:
		_piece(part[0],Transform3D(ring.xf.basis,at.call(m,0,0))*Transform3D(Basis.IDENTITY,(part[1]+part[2])/2),part[2]-part[1],part[3],"frame")
	box("lift_nut",at.call(face-.05,0,0),Vector3(.082,.16,.12),"bronze","carriage_plate",Basis.IDENTITY,.008)
	stripes("carriage_band",at.call((m+b)/2,-.501,0),Vector3(0,0,.46),Vector3((b-m)/2-.01,0,0),.1414,"carriage_plate")
	finish()

## The slew drive's rotor, turning with the strongback, and the square locking
## sleeve that slides out of its bore round the trunnion's end.
func _tower_slew(lane: String) -> void:
	var s := -1.0 if lane=="left" else 1.0;var mount: float = float(spec.towers.x[0])-.25
	var node := Node3D.new();node.name = "TowerSlew_"+lane;root.add_child(node);_nodes["slew_"+lane] = node
	var inward := Basis(Vector3(0,0,s),Vector3.UP,Vector3(-s,0,0))
	begin(node,"TowerRotor")
	fitting("slew_rotor","slewing_ring",Transform3D(inward,Vector3(s*mount,0,0)),"slew_ring",["Rotor"])
	finish()
	var sleeve := Node3D.new();sleeve.name = "TowerSleeve_"+lane;node.add_child(sleeve);_nodes["sleeve_"+lane] = sleeve
	begin(sleeve,"TowerSleeve")
	# Drawn in the seated place, 5 mm round the .196 m square end.
	var u := Vector2(2.462,2.655);var i := .103;var o := .132
	for k in 2:
		var side := -1.0 if k==0 else 1.0
		span("lock_sleeve_y%d"%k,Vector3(s*u.x,side*(i+.006),-o),Vector3(s*u.y,side*o,o),"moving","slew_rotor")
		span("lock_sleeve_z%d"%k,Vector3(s*u.x,-i-.006,side*(i+.006)),Vector3(s*u.y,i+.006,side*o),"moving","lock_sleeve_y0")
		block_span("lock_liner_y%d"%k,Vector3(s*(u.x+.004),side*i,-i-.006),Vector3(s*u.y,side*(i+.007),i+.006),"pad","lock_sleeve_y%d"%k)
		block_span("lock_liner_z%d"%k,Vector3(s*(u.x+.004),-i,side*i),Vector3(s*u.y,i,side*(i+.007)),"pad","lock_sleeve_z%d"%k)
	finish()

# Hip clamp ------------------------------------------------------------------
## The hip clamp: a wheeled carriage with its outer mast, the inner mast with
## the ram's guide block, the rack ram, and the lined cup on its idler bearing.
func _hip_clamp() -> void:
	var hs: Dictionary = spec.headstock;var depth: float = (float(hs.track_z[1])-float(hs.track_z[0]))/2
	var carriage := Node3D.new();carriage.name = "HipClampCarriage";root.add_child(carriage);_nodes.head = carriage
	begin(carriage,"HipClampCarriage")
	for side: float in [-1.0,1.0]:
		for dx: float in [-.34,.34]:
			var z := side*(depth-.17)
			tube("clamp_wheel",Vector3(dx,TREAD+.10,z-.04),Vector3(dx,TREAD+.10,z+.04),.10,"metal","track_rail_0" if side<0 else "track_rail_1",14)
			tube("clamp_axle",Vector3(dx,TREAD+.10,z-.075),Vector3(dx,TREAD+.10,z+.075),.03,"grip","clamp_wheel")
			for e: float in [-.065,.065]:span("clamp_axle_box",Vector3(dx-.07,.05,z+e-.01),Vector3(dx+.07,.225,z+e+.01),"moving","clamp_axle")
	span("clamp_chassis",Vector3(-.5,.215,-depth),Vector3(.5,.34,depth),"moving","clamp_axle_box")
	for side: float in [-1.0,1.0]:
		stripes("clamp_band",Vector3(side*.501,.2775,0),Vector3(0,0,-side*(depth-.02)),Vector3(0,.05,0),.1414,"clamp_chassis")
		stripes("clamp_band",Vector3(0,.2775,side*(depth+.001)),Vector3(side*.48,0,0),Vector3(0,.05,0),.1414,"clamp_chassis")
	span("clamp_deck",Vector3(-.46,.34,-depth+.04),Vector3(.46,.36,depth-.04),"foundation","clamp_chassis")
	var mast := Vector2(.02,.36)
	span("clamp_mast",Vector3(-.21,.36,mast.x),Vector3(.21,1.5,mast.y),"moving","clamp_deck")
	span("clamp_mast_collar",Vector3(-.225,1.44,mast.x-.012),Vector3(.225,1.515,mast.y+.012),"grip","clamp_mast")
	for dx: float in [-.15,.15]:gusset("clamp_mast_gusset",Vector3(dx,.36,mast.x),Vector3.FORWARD,Vector3.UP,.26,.42,.02,"moving","clamp_deck")
	for side: float in [-1.0,1.0]:gusset("clamp_mast_gusset",Vector3(side*.21,.36,.19),Vector3(side,0,0),Vector3.UP,.22,.42,.02,"moving","clamp_deck")
	# The travel gearmotor on the deck, and the hand crank in its clip.
	box("clamp_gearbox",Vector3(-.32,.44,-.30),Vector3(.18,.16,.20),"frame","clamp_deck",Basis.IDENTITY,.01)
	tube("clamp_motor",Vector3(-.23,.45,-.30),Vector3(.08,.45,-.30),.07,"foundation","clamp_gearbox",12)
	for dy: float in [.62,.95]:span("clamp_crank_clip",Vector3(.21,dy-.02,.27),Vector3(.245,dy+.02,.33),"grip","clamp_mast")
	tube("clamp_crank",Vector3(.257,.5,.30),Vector3(.257,1.05,.30),.013,"metal","clamp_crank_clip")
	tube("clamp_crank_grip",Vector3(.257,1.05,.30),Vector3(.257,1.17,.30),.018,"graphite","clamp_crank")
	# The roll ring's bearing on the mast's back, and the fixed spindle through
	# it, whose arm holds the ring's detent (leg_rig_panel.gd).
	var hub: Vector3 = RigPanel.ROLL_HUB;var pawl: Vector3 = RigPanel.ROLL_DETENT
	tube("ring_bearing",Vector3(0,hub.y,mast.y-.002),Vector3(0,hub.y,hub.z-.047),.16,"frame","clamp_mast",20)
	tube("ring_spindle",Vector3(0,hub.y,hub.z-.05),hub+Vector3(0,0,pawl.z+.028),.045,"metal","ring_bearing",14)
	var reach := Vector2(pawl.x,pawl.y).length()
	box("ring_arm",hub+Vector3(pawl.x/2,pawl.y/2,pawl.z+.015),Vector3(reach+.10,.09,.024),"frame","ring_spindle",Basis(Vector3.BACK,atan2(pawl.y,pawl.x)),.006)
	finish()
	var lift := Node3D.new();lift.name = "HipClampMast";root.add_child(lift);_nodes.mast = lift
	begin(lift,"HipClampMast")
	# Origin on the cup's axis. The inner mast reaches down inside the outer one.
	span("clamp_inner_mast",Vector3(-.17,-2.3,.06),Vector3(.17,-.2,.32),"metal","clamp_mast")
	var g := Vector2(-.085,.20)
	for side: float in [-1.0,1.0]:
		span("ram_guide_x",Vector3(side*(RAM_R+.004),-.24,g.x),Vector3(side*.23,.24,g.y+.14),"moving","ram_guide_foot")
		span("ram_guide_"+("foot" if side<0 else "cap"),Vector3(-RAM_R-.02,side*(RAM_R+.045 if side<0 else RAM_R+.004),g.x),Vector3(RAM_R+.02,side*.24,g.y+.14),"moving","clamp_inner_mast" if side<0 else "ram_guide_x")
		for dz: float in [0.0,.24]:
			for dx: float in [-.17,.17]:
				if side>0:bolt(Vector3(dx,.24,dz),Vector3.UP,1.5)
	for dz: float in [g.x+.03,g.y+.11]:
		span("ram_guide_flange",Vector3(-.245,-.255,dz-.012),Vector3(-RAM_R-.004,.255,dz+.012),"moving","ram_guide_x");span("ram_guide_flange",Vector3(RAM_R+.004,-.255,dz-.012),Vector3(.245,.255,dz+.012),"moving","ram_guide_x")
	tube("ram_pinion_motor",Vector3(.23,-.14,.12),Vector3(.40,-.14,.12),.06,"foundation","ram_guide_x",12)
	finish()
	var ram := Node3D.new();ram.name = "HipClampRam";root.add_child(ram);_nodes.ram = ram
	begin(ram,"HipClampRam")
	# Origin where the ram meets the cup's bearing; it reaches back (+z).
	tube("clamp_ram",Vector3(0,0,.02),Vector3(0,0,RAM),RAM_R,"chrome","ram_guide_x",18)
	block_span("clamp_rack",Vector3(-.02,-RAM_R-.028,.16),Vector3(.02,-RAM_R+.01,RAM-.02),"metal","clamp_ram")
	tube("clamp_ram_stop",Vector3(0,0,RAM),Vector3(0,0,RAM+.02),RAM_R+.03,"grip","clamp_ram",18)
	tube("cup_bearing",Vector3.ZERO,Vector3(0,0,.028),.13,"foundation","clamp_ram",18)
	finish()
	var cup := _shared(func() -> void:
		# The leg's axes at the cup: y along the leg, the ball let in from below.
		var y0: float = hs.cup.y[0];var r := BALL.y;var gap := .014;var skin := .035
		var inner: Array = []
		for k in 6:inner.append(Vector2(absf(cos(PI/2*k/5))*(r+gap),BALL.x+sin(PI/2*k/5)*(r+gap)))
		# Liner first (rubber), then the shell behind it.
		var liner: Array = [Vector2(r+gap+skin,y0+.006),Vector2(r+gap+skin,BALL.x)]
		for k in range(1,6):liner.append(Vector2(absf(cos(PI/2*k/5))*(r+gap+.02),BALL.x+sin(PI/2*k/5)*(r+gap+.02)))
		var back: Array = inner.duplicate();back.reverse()
		liner.append_array(back);liner.append(Vector2(r+gap,y0+.006));liner.append(liner[0])
		turned("cup_liner",Transform3D.IDENTITY,liner,"pad","cup_shell",28,true)
		var shell: Array = [Vector2(r+gap+skin-.002,y0),Vector2(.545,y0),Vector2(.545,y0+.05),Vector2(.522,y0+.062),Vector2(.522,BALL.x+.10),Vector2(.44,BALL.x+.32),Vector2(.24,BALL.x+.47),Vector2(.16,BALL.x+.485),Vector2(0,BALL.x+.485)]
		turned("cup_shell",Transform3D.IDENTITY,shell,"moving","cup_bearing",28,true)
		for k in 12:bolt(Vector3(cos(TAU*k/12)*.532,y0+.05,sin(TAU*k/12)*.532),Vector3.UP,.9)
		for k in 4:
			var out := Vector3(cos(TAU*k/4),0,sin(TAU*k/4))
			block("cup_rib",out*.533+Vector3(0,BALL.x-.02,0),Vector3(.022,.24,.05),"moving","cup_shell",Basis(out,Vector3.UP,out.cross(Vector3.UP))))
	_nodes.cup = _place(cup,"HipClampCup")

# Posing ---------------------------------------------------------------------
## Follow the cradle's records (leg_cradle.gd apply_geometry). Each part moves
## only when its own record did.
func pose(records: Array[Dictionary]) -> void:
	if root == null:return
	var by_id: Dictionary = {}
	for record in records:
		if owns(record.id):by_id[record.id] = record
	if by_id.has("CradleBeam_L"):
		for hand in ["L","R"]:
			var key: Array = [by_id["CradleBeam_"+hand].pose,by_id["CradleStrut_%s_shin"%hand].pose,by_id["CradleNose_%s_shin"%hand].pose,by_id["CradleHead_%s_shin"%hand].travel]
			if _last.get(hand) == key:continue
			_last[hand] = key
			_pose_strongback(hand,by_id)
	for lane in ["left","right"]:
		if not by_id.has("BayTowerCarriage_"+lane):continue
		var carriage: Dictionary = by_id["BayTowerCarriage_"+lane];var slew: Dictionary = by_id["BayTowerSlew_"+lane]
		var at := Vector3(float(spec.lanes[lane]),carriage.pose.origin.y,carriage.pose.origin.z)
		if _last.get("screw_"+lane) != at.y:
			_last["screw_"+lane] = at.y
			var k := 0 if lane=="left" else 1
			_nodes.screws.multimesh.set_instance_transform(k,Transform3D(screw_turn(at.y,SCREW_LEAD),_nodes.screws.get_meta("platform_kit_pieces")[k].xf.origin))
		_nodes["carriage_"+lane].position = at
		_nodes["slew_"+lane].transform = Transform3D(slew.pose.basis,at)
		var tilt := 90.0-rad_to_deg(atan2(slew.pose.basis.y.z,slew.pose.basis.y.y))
		var out := clampf(tilt/SLEEVE_DEG,0,1)
		_nodes["sleeve_"+lane].position.x = (-1.0 if lane=="left" else 1.0)*SLEEVE_OUT*(1-out)
	if by_id.has("HeadstockCup"):
		var hs: Dictionary = spec.headstock;var z: float = (float(hs.track_z[0])+float(hs.track_z[1]))/2
		var cup: Dictionary = by_id.HeadstockCup
		var frame: Transform3D = cup.pose*Transform3D(Basis.IDENTITY,-Vector3(0,(float(hs.cup.y[0])+float(hs.cup.y[1]))/2,0))
		_nodes.head.position = Vector3(frame.origin.x,0,z);_nodes.mast.position = Vector3(frame.origin.x,frame.origin.y,z)
		_nodes.ram.position = frame*Vector3(0,BALL.x+.485,0)
		_nodes.cup.transform = frame

func _pose_strongback(hand: String, by_id: Dictionary) -> void:
	var h: Dictionary = spec.holder;var s := 1.0 if hand=="L" else -1.0
	var mirror := Basis.from_scale(Vector3(s,1,1))
	var beam: Dictionary = by_id["CradleBeam_"+hand]
	var middle := Vector3(-s*(float(h.beam[0][0])+float(h.beam[0][1]))/2,(float(h.beam[1][0])+float(h.beam[1][1]))/2,(float(h.beam[2][0])+float(h.beam[2][1]))/2)
	var frame: Transform3D = beam.pose*Transform3D(Basis.IDENTITY,-middle)
	_nodes["beam_"+hand].transform = frame*Transform3D(mirror,Vector3.ZERO)
	for i in 2:
		var station: String = ["shin","fork"][i];var y: float = h.stations[i]
		var strut: Dictionary = by_id["CradleStrut_%s_%s"%[hand,station]]
		var folded: Transform3D = strut.pose*Transform3D(Basis.IDENTITY,-Vector3(-s*float(h.strut.x),y,(float(h.head.half)+float(h.strut.root_z))/2))
		_nodes["strut_%s_%s"%[hand,station]].transform = folded*Transform3D(mirror,Vector3(0,y,0))
		var slot := (0 if hand=="L" else 2)+i
		# The nose: its stages share the pad's travel out of the sleeve equally.
		var nose: Dictionary = by_id["CradleNose_%s_%s"%[hand,station]];var place: Transform3D = folded.affine_inverse()*nose.pose
		var shut := inverse_lerp((float(h.nose_x[0])+float(h.nose_x[1]))/2,(float(h.retracted_x[0])+float(h.retracted_x[1]))/2,absf(place.origin.x))
		var step := lerpf((SLEEVE.x-float(h.nose_x[0])-PAD)/STAGES,LIP,clampf(shut,0,1))
		var bore := (BORE_Z.x+BORE_Z.y)/2;var inward := Basis(Vector3(s,0,0),Vector3.UP,Vector3(0,0,s))
		for k in STAGES:
			var section := Vector3(1,(.197-.02*k)/.14,(.185-.02*k)/.125)
			_put("stage",slot*STAGES+k,folded*Transform3D(inward*Basis.from_scale(section),Vector3(-s*(SLEEVE.x-step*(k+1)+STAGE_LENGTH/2),y,bore)))
		var window: Dictionary = h.noses[i]
		var size := Vector2(float(window.y[1])-float(window.y[0]),float(window.z[1])-float(window.z[0]))
		_put("pad",slot,folded*Transform3D(inward*Basis.from_scale(Vector3(1,size.x/.22,size.y/.28)),Vector3(-s*(SLEEVE.x-step*STAGES-.025),(float(window.y[0])+float(window.y[1]))/2,(float(window.z[0])+float(window.z[1]))/2)))
		var drawn: float = by_id["CradleHead_%s_%s"%[hand,station]].travel
		_put("pin",slot,folded*Transform3D(Basis.IDENTITY,Vector3(-s*(SLEEVE.x+.085),y+.15+.05*drawn,bore)))
		# The fold cylinder, between its bracket on the beam and the strut's crank.
		var p := _pivot(y);var turn := (frame.affine_inverse()*folded).basis
		var crank := turn*Vector3(0,CRANK.x,CRANK.y)+Vector3(0,p.x,p.y);var anchor := Vector3(0,p.x+ANCHOR.x,p.y+ANCHOR.y)
		var basis := _frame(-(crank-anchor).normalized())*Basis.from_scale(Vector3.ONE*CYLINDER);var out := Vector3(-s*CYLINDER_U,0,0)
		_put("barrel",slot,frame*Transform3D(basis,anchor+out))
		_put("rod",slot,frame*Transform3D(basis,crank+out))

func _put(kind: String, index: int, xf: Transform3D) -> void:
	_spots["%s/%d"%[kind,index]] = xf
	(_nodes[kind] as MultiMeshInstance3D).multimesh.set_instance_transform(index,xf)

## A MultiMesh's pieces, where its instances stand now: built only when a test
## reads them (platform_kit.gd pieces_of).
func _nose_pieces(kind: String) -> Array:
	var parts: Dictionary = {"stage":[Vector3.ZERO,Vector3(STAGE_LENGTH,.14,.125),"metal"],"pad":[Vector3.ZERO,Vector3(PAD,.22,.28),"pad"],"pin":[Vector3(0,-.033,0),Vector3(.052,.134,.052),"metal"]}
	for entry: Array in [["barrel","Barrel"],["rod","Rod"]]:
		var bounds: AABB = RigKit.mesh("cylinder",[entry[1]]).get_aabb()
		parts[entry[0]] = [bounds.get_center(),bounds.size,"metal"]
	var pieces: Array = [];var part: Array = parts[kind]
	for i in _nodes[kind].multimesh.instance_count:
		var id := "nose_"+kind;var carrier := "head_roof"
		match kind:
			"stage":
				id = "nose_stage_%d"%(i%STAGES);carrier = "head_roof" if i%STAGES==0 else "nose_stage_%d"%(i%STAGES-1)
			"pad":carrier = "nose_stage_%d"%(STAGES-1)
			"pin":carrier = "pin_housing"
			"barrel":
				id = "fold_barrel";carrier = "cylinder_base"
			"rod":
				id = "fold_rod";carrier = "crank_pin"
		pieces.append({"id":id,"xf":(_spots["%s/%d"%[kind,i]] as Transform3D)*Transform3D(Basis.IDENTITY,part[0]),"size":part[1],"carried_by":carrier,"role":part[2]})
	return pieces

# Joint braces ---------------------------------------------------------------
## The braces' drawing inside their solids (passive_joint_restraints.gd): each
## one a slate half clamped to its member and a yellow shoe on a steel rod that
## slides through it. The rod sticks out past the slate half while parked.
## What the leg's parts leave open differs per joint:
## - ankle: the shoe's arm runs outside the foot's side armour;
## - knee and beam: the shoe crosses the knee axle or the hip flange on its way,
##   so its pad rides back on a plunger and comes in over its last few cm;
## - the knee's pad rides just in front of the fork's lands and the knee stop
##   LG-155, and presses on the front of the stop's cheek in the last 12 mm;
## - knee and beam share the knee's top end: each draws its own half of it, and
##   the beam's fixed guides run inside
##   the front plate. Its fixed bar and arm pass over the knee stops LG-155,
##   up to a pad on the flat of its cheek above them.
## Per joint: the slate half's and the shoe's y spans from their stops (cross
## bar, sleeve or block, pad), the rods' z, radius and far end, the plunger's
## contact z, pad x and depth, its stroke, and the shoe's travel it takes.
const BRACES := {
	"ankle":{"fixed":[-.055,.055],"sleeve":[-.06,.12],"fixed_pad":[-.12,.12],"shoe":[-.055,.055],"block":[-.06,.06],"grip":.062,"rods":[0.0],"rod":.018,"reach":1.55},
	"knee":{"fixed":[-.06,.045],"sleeve":[-.14,.045],"fixed_pad":[-.12,.12],"shoe":[-.06,-.005],"block":[-.11,-.005],"grip":.032,"rods":[0.0],"rod":.018,"reach":-1.22,
		"contact":-.413,"pad":[.405,.475],"span":[-.07,-.01],"deep":.025,"plunge":.033,"arrive":.012},
	"beam":{"fixed":[.038,.078],"sleeve":[.030,.080],"fixed_pad":[.09,.21],"stand":.024,"shoe":[-.02,.02],"block":[-.03,.03],"grip":.038,"rods":[-.020,.020],"rod":.011,
		"contact":-.300,"pad":[.195,.285],"span":[-.015,.015],"deep":.04,"plunge":.024,"arrive":.05}}

static func brace_z(spec: Dictionary) -> float:
	for piece in spec.pieces:
		if piece.id=="RigidLockLink":return piece.position[2]
	return -.5

static var _brace_cache: Dictionary = {}

## Draw `fixture`'s brace on its node. Both sides' slate halves are one mesh,
## on the outboard side's node: the two never part.
func dress_brace(fixture: Dictionary) -> void:
	var key: String = fixture.spec.key
	var x := (-1.0 if fixture.side=="outboard" else 1.0)*(-1.0 if fixture.owner=="right_leg" else 1.0)
	if fixture.side=="outboard":
		var half := _place(_brace(key+"/fixed",_brace_fixed.bind(fixture.spec)),"BraceHalf",fixture.node)
		half.position.y = fixture.spec.fixed_y
	var shoe := _place(_brace("%s/shoe/%d"%[key,x],_brace_shoe.bind(fixture.spec,x,false)),"BraceShoe",fixture.node)
	fixture["shoe"] = shoe
	# Locked, the seated pad is part of the shoe's mesh: one draw, not two.
	fixture["shoe_looks"] = [_brace("%s/shoe/%d"%[key,x],Callable()),_brace("%s/pinned/%d"%[key,x],func() -> void:
		_brace_shoe(fixture.spec,x,true)
		if BRACES[key].has("contact"):_brace_plunger(fixture.spec,x))]
	if BRACES[key].has("contact"):fixture["plunger"] = _place(_brace("%s/pad/%d"%[key,x],_brace_plunger.bind(fixture.spec,x)),"BracePlunger",shoe)

func _brace(key: String, build: Callable) -> Dictionary:
	if not _brace_cache.has(key):_brace_cache[key] = _shared(build)
	return _brace_cache[key]

## Follow the shoe's stroke; the lock pin shows seated once `locked`.
static func pose_brace(fixture: Dictionary) -> void:
	if fixture.get("drawn") == [fixture.progress,fixture.locked]:return
	fixture.drawn = [fixture.progress,fixture.locked]
	var spec: Dictionary = fixture.spec
	var y: float = lerpf(spec.parked_y,spec.moving_y,fixture.progress)
	fixture.shoe.position = Vector3(0,y,0)
	var look: Dictionary = fixture.shoe_looks[1 if fixture.locked else 0]
	if fixture.shoe.mesh != look.mesh:
		fixture.shoe.mesh = look.mesh;fixture.shoe.set_meta("platform_kit_pieces",look.pieces)
	if fixture.has("plunger"):
		fixture.plunger.visible = not fixture.locked
		fixture.plunger.position.z = -plunge(spec,y)

## How far a shoe at height `y` holds its sprung pad back.
static func plunge(spec: Dictionary, y: float) -> float:
	var b: Dictionary = BRACES[spec.key]
	return b.get("plunge",0.0)*(1-smoothstep(0,1,1-clampf(absf(float(spec.moving_y)-y)/b.get("arrive",.05),0,1)))

## Whether `piece` is on the sliding half: it stands nearer that end's stop.
static func rides_shoe(spec: Dictionary, piece: Dictionary) -> bool:
	if piece.id=="RigidLockLink" and spec.key=="beam":return false
	var y: float=piece.position[1]
	return absf(y-float(spec.moving_y))<absf(y-float(spec.fixed_y))

## The joint's link and contact numbers from the layout's pieces.
static func _brace_place(spec: Dictionary, at_y: float) -> Dictionary:
	var out: Dictionary = {}
	for piece in spec.pieces:
		if piece.position[0] < 0:continue
		if piece.id=="RigidLockLink":out.link = float(piece.position[0])
		elif piece.id=="LocatedContactPad" and rides_shoe(spec,piece)==is_equal_approx(at_y,float(spec.moving_y)):
			out.x = float(piece.position[0]);out.half = float(piece.size[2])/2;out.z = float(piece.position[2])
	return out

func _brace_fixed(spec: Dictionary) -> void:
	var rail_z := brace_z(spec)
	var b: Dictionary = BRACES[spec.key];var p := _brace_place(spec,spec.fixed_y)
	for s: float in [-1.0,1.0]:
		var at := func(x: float, y: float, z: float) -> Vector3:return Vector3(s*x,y,z)
		var inner: float = p.x-.025;var stand: float = inner+b.get("stand",.015)
		var inward: bool = p.link<stand
		span("brace_bar",at.call(stand,b.fixed[0],rail_z-.028),at.call(p.link+(.028 if inward else -.028),b.fixed[1],rail_z+.028),"frame","host")
		span("brace_sleeve",at.call(p.link-.030,b.sleeve[0],rail_z-b.grip),at.call(p.link+.029,b.sleeve[1],rail_z+b.grip),"frame","brace_bar")
		span("brace_arm",at.call(stand,b.fixed[0],rail_z+.02),at.call(stand+.03,b.fixed[1],p.z+p.half-.01),"frame","brace_bar")
		span("brace_pad_plate",at.call(inner+.012,minf(b.fixed_pad[0]+(.003 if b.fixed_pad[0]>0 else .006),b.fixed[0]+.003),p.z-p.half+.004),at.call(stand+.017,b.fixed_pad[1]-.004,p.z+p.half-.004),"metal","brace_arm")
		span("brace_pad",at.call(inner,b.fixed_pad[0],p.z-p.half),at.call(inner+.014,b.fixed_pad[1],p.z+p.half),"pad","brace_pad_plate")
		var direction: float = -1 if inward else 1
		gusset("brace_gusset",at.call(stand+(.002 if inward else .028),(b.fixed[0]+b.fixed[1])/2,rail_z+.026),Vector3(s*direction,0,0),Vector3.BACK,.09,.11,.02,"frame","brace_bar")
		if spec.key=="beam":
			# Fixed guides keep the parked shoe clear of the knee stops.
			for dz: float in b.rods:
				tube("beam_guide",at.call(p.link,b.sleeve[0],rail_z+dz),at.call(p.link,spec.moving_y-spec.fixed_y+b.block[1]+.01,rail_z+dz),b.rod,"chrome","brace_sleeve",10)
			continue
		for dy: float in ([-.03,.03] if b.fixed[1]-b.fixed[0] > .08 else [0.0]):
			for x: float in [inner+.09,p.link-.07]:
				if x > inner+.06:bolt(at.call(x,(b.fixed[0]+b.fixed[1])/2+dy,rail_z-.028),Vector3.FORWARD,.9)

func _brace_shoe(spec: Dictionary, s: float, pinned: bool) -> void:
	var rail_z := brace_z(spec)
	var b: Dictionary = BRACES[spec.key];var link: float = _brace_place(spec,spec.fixed_y).link
	var at := func(x: float, y: float, z: float) -> Vector3:return Vector3(s*x,y,z)
	span("shoe_block",at.call(link-.03,b.block[0],rail_z-b.grip),at.call(link+.03,b.block[1],rail_z+b.grip),"moving","beam_guide" if spec.key=="beam" else "shoe_rod")
	var mid: float = (float(b.block[0])+float(b.block[1]))/2
	for z: float in ([] if spec.key=="beam" else b.rods):
		# Its rubber stop closes the rod's end, 5 mm past it.
		var short: float = .005*signf(b.reach) if b.rods.size()==1 else 0.0
		tube("shoe_rod",at.call(link,mid,rail_z+z),at.call(link,mid+b.reach-short,rail_z+z),b.rod,"chrome","brace_sleeve",10)
		if b.rods.size()==1:tube("shoe_rod_stop",at.call(link,mid+b.reach-.02*signf(b.reach),rail_z+z),at.call(link,mid+b.reach,rail_z+z),.027,"grip","shoe_rod",10)
	var pin := Vector2(link,0)
	if spec.key=="ankle":
		# The arm runs back outside the foot's side armour to a pad on it.
		span("shoe_arm",at.call(link-.022,-.048,rail_z+.03),at.call(link+.022,.048,.48),"moving","shoe_block")
		var p := _brace_place(spec,spec.moving_y)
		span("shoe_pad_plate",at.call(.744,-.055,p.z-p.half),at.call(link-.018,.055,.485),"metal","shoe_arm")
		span("shoe_pad",at.call(.733,-.06,p.z-p.half),at.call(.746,.06,.49),"pad","shoe_pad_plate")
		gusset("shoe_gusset",at.call(link,.046,rail_z+.05),Vector3.BACK,Vector3.UP,.02,.012,.03,"moving","shoe_arm")
	else:
		var y: float = (float(b.shoe[0])+float(b.shoe[1]))/2;var x: float = (float(b.pad[0])+float(b.pad[1]))/2
		span("shoe_bar",at.call(b.pad[0],b.shoe[0],rail_z-.028),at.call(link-.028,b.shoe[1],rail_z+.028),"moving","shoe_block")
		tube("plunger_bush",at.call(x,y,rail_z-.045),at.call(x,y,minf(rail_z+.038,b.contact-b.deep-b.plunge)),.0265,"grip","shoe_bar",12)
		pin = Vector2(link-.085,y)
	# The spring lock pin on the outward face: seated, or stood out.
	var out := 0.0 if pinned else .03
	var face: float = rail_z-(b.grip if spec.key=="ankle" else .028)
	tube("lock_pin_boss",at.call(pin.x,pin.y,face+.004),at.call(pin.x,pin.y,face-.02),.02,"grip","shoe_block" if spec.key=="ankle" else "shoe_bar",10)
	tube("lock_pin",at.call(pin.x,pin.y,face+.01),at.call(pin.x,pin.y,face-.03-out),.009,"metal","lock_pin_boss",8)
	tube("lock_pin_knob",at.call(pin.x,pin.y,face-.03-out),at.call(pin.x,pin.y,face-.048-out),.018,"metal","lock_pin",10)

## The sprung pad of a knee or beam shoe, drawn in its seated place.
func _brace_plunger(spec: Dictionary, s: float) -> void:
	var rail_z := brace_z(spec)
	var b: Dictionary = BRACES[spec.key];var z: float = b.contact
	var at := func(x: float, y: float, dz: float) -> Vector3:return Vector3(s*x,y,dz)
	var x: float = (float(b.pad[0])+float(b.pad[1]))/2;var y: float = (float(b.shoe[0])+float(b.shoe[1]))/2
	tube("plunger",at.call(x,y,z-b.deep+.005),at.call(x,y,rail_z-.06),.014,"chrome","plunger_bush",10)
	tube("plunger_knob",at.call(x,y,rail_z-.06),at.call(x,y,rail_z-.075),.022,"grip","plunger",10)
	span("plunger_plate",at.call(b.pad[0],b.span[0],z-b.deep),at.call(float(b.pad[1])+.016,b.span[1],z-b.deep+.017),"metal","plunger")
	span("plunger_pad",at.call(b.pad[0],b.span[0],z-b.deep+.015),at.call(b.pad[1],b.span[1],z),"pad","plunger_plate")
