extends "res://scripts/rig_builder.gd"
## The look of the hip rig (design/game/rig-redesign/hip.md §3; language Part
## B): the heavy module rig as it holds the hip (sills, jacks, crossbeam, saddle
## columns, top jaws), the keel drawer, both socket stands and the heavy-part
## rack. Drawn with rig_builder.gd, one mesh per group that moves as one; both
## socket stands draw the same two meshes. Nothing here collides or moves
## anything: hip_rig.gd and module_supports.gd own the solids, strokes and
## handles, and this only draws them. Every piece names what carries it
## (rig_support_chain_test), and hip_rig_look_test reads every piece against the
## others, the hip and the handles in every state.
##
## Heavy rig and drawer coordinates are the rig's own: x across, y up, z toward
## the back, from the middle of the hip's crossbeam line (3.25, 0, 13).
const HolderLook = preload("res://scripts/leg_holder_look.gd")
const ORIGIN := Vector3(3.25,0,13)
const HOSE := .011
const SIDES := [[-1.0,"_l"],[1.0,"_r"]]

# The heavy rig ---------------------------------------------------------------
## Its solids that the look draws in their place (workshop_blockout.gd pieces).
const UNDRAWN := ["bulky_foot_","bulky_screw_","bulky_inner_","bulky_crossbeam","bulky_insert_","bulky_pelvis_","bulky_jaw_pelvis_"]
## The crossbeam's top: the hip's lower lugs hang to 0.545 over it.
const BEAM_TOP := .54
## A jaw cylinder's base pin (y, z); the kit cylinder's rod eye stands 0.66
## beyond it, and its 0.25 m stroke is the jaws' travel.
const JAW_PIN := Vector2(.64,1.32)
const JAW_EYE := .66
const JAW_X := .75
# The socket stand, from its pivot ----------------------------------------------
const PIVOT_Y := 1.1
## Cradle pads, degrees about the socket's axis: between its lugs on either hand.
const PADS := [30.0,90.0,150.0,270.0]
const RING := Vector2(.685,.765)
const RING_Y := Vector2(-.755,-.70)
## The housing's bolt flange: its underside and rim.
const FLANGE_Y := -.35
const FLANGE_R := .685

var jaws: Node3D

# Heavy module rig ------------------------------------------------------------
## Draws the rig in place of its boxes; `blockout` keeps the solids.
func heavy_rig(blockout: Node3D) -> void:
	for id: String in blockout.pieces:
		if UNDRAWN.any(func(prefix):return id.begins_with(prefix)) and (not id.begins_with("bulky_insert_") or blockout.pieces[id].spec.parent=="bulky_insert_pelvis"):blockout.pieces[id].visual.visible = false
	begin(_node(blockout.groups.bulky_fixture,"HeavyBase"))
	for side in SIDES:_foot(side[0],side[1])
	_jaw_hoses()
	finish()
	begin(_node(blockout.groups.bulky_frame,"HeavyBeam"));_crossbeam();finish()
	var insert: Node3D = blockout.groups.bulky_insert_pelvis
	begin(_node(insert,"HipColumns"))
	for side in SIDES:_column(side[0],side[1])
	finish()
	jaws = _node(insert,"HipJaws")
	begin(jaws)
	for side in SIDES:_jaw(side[0],side[1])
	finish()

## The jaws stand `rise` metres above closed.
func pose_jaws(rise: float) -> void:
	if jaws!=null:jaws.position.y = rise

static func _node(parent: Node3D, title: String, at: Vector3 = Vector3.ZERO) -> Node3D:
	var node := Node3D.new();node.name = title;node.position = at;parent.add_child(node)
	return node

## A span on one side: x outward from the rig's centre line.
func _s(id: String, side: float, x: Vector2, y: Vector2, z: Vector2, role: String, carried_by: String) -> void:
	span(id,Vector3(side*x.x,y.x,z.x),Vector3(side*x.y,y.y,z.y),role,carried_by)

func _b(id: String, side: float, x: Vector2, y: Vector2, z: Vector2, role: String, carried_by: String) -> void:
	block_span(id,Vector3(side*x.x,y.x,z.x),Vector3(side*x.y,y.y,z.y),role,carried_by)

func _turned(id: String, xf: Transform3D, profile: Array, role: String, carried_by: String, sides: int = 20) -> void:
	_add(role,HolderLook._lathe(profile,sides),xf)
	var lo := INF;var hi := -INF;var r := 0.0
	for p: Vector2 in profile:lo = minf(lo,p.y);hi = maxf(hi,p.y);r = maxf(r,p.x)
	_piece(id,xf*Transform3D(Basis.IDENTITY,Vector3(0,(lo+hi)/2,0)),Vector3(r*2,hi-lo,r*2),carried_by,role)

## An I-section along z between `z` ends: flanges `x` wide, `t` thick, on a web.
func _beam_z(id: String, side: float, x: Vector2, y: Vector2, z: Vector2, t: float, role: String, carried_by: String) -> void:
	var mid := (x.x+x.y)/2
	_s(id,side,x,Vector2(y.x,y.x+t),z,role,carried_by)
	_b(id+"_web",side,Vector2(mid-t*.6,mid+t*.6),Vector2(y.x+t,y.y-t),z,role,id)
	_s(id+"_top",side,x,Vector2(y.y-t,y.y),z,role,id+"_web")

## One foot: two W200 sills on base plates, end channels, cross ties and a
## chequer deck, with the jack that carries the crossbeam standing on it.
func _foot(side: float, tag: String) -> void:
	for plate in [["_f",-.27,-.01],["_m",.52,.78],["_b",1.33,1.57]]:
		var id: String = "sill_plate"+plate[0]+tag
		_s(id,side,Vector2(.262,1.10),Vector2(0,.02),Vector2(plate[1],plate[2]),"foundation","floor")
		for z: float in [plate[1]+.05,plate[2]-.05]:tube(id+"_anchor",Vector3(side*1.065,.02,z),Vector3(side*1.065,.05,z),.014,"metal",id,6)
	var under := "sill_plate_m"+tag
	for sill in [["sill_in",Vector2(.275,.395)],["sill_out",Vector2(.905,1.025)]]:
		var id: String = sill[0]+tag;var x: Vector2 = sill[1]
		_beam_z(id,side,x,Vector2(.02,.222),Vector2(-.25,1.55),.018,"frame",under)
		var out: float = x.y if sill[0]=="sill_out" else x.x
		for z: float in [-.10,.30,.65,1.0,1.40]:_b(id+"_stiffener",side,Vector2(minf(out,(x.x+x.y)/2),maxf(out,(x.x+x.y)/2)) if out==x.x else Vector2((x.x+x.y)/2,out-.004),Vector2(.038,.204),Vector2(z-.007,z+.007),"frame",id+"_web")
	for z in [Vector2(-.25,-.232),Vector2(.40,.42),Vector2(.88,.90),Vector2(1.532,1.55)]:_b("sill_tie"+tag,side,Vector2(.395,.905),Vector2(.04,.222),z,"frame","sill_in"+tag)
	_s("sill_deck"+tag,side,Vector2(.285,1.015),Vector2(.222,.24),Vector2(-.24,1.54),"deck","sill_in%s_top"%tag)
	# The screw jack: a round body bolted down, its screw in black bellows.
	var at := Vector3(side*.65,.24,.65)
	_s("jack_foot"+tag,side,Vector2(.56,.74),Vector2(.24,.258),Vector2(.56,.74),"foundation","sill_deck"+tag)
	for x: float in [-.07,.07]:
		for z: float in [-.07,.07]:bolt(at+Vector3(x,.018,z),Vector3.UP,1.1)
	_turned("jack_body"+tag,Transform3D(Basis.IDENTITY,at),[Vector2(0,.018),Vector2(.066,.018),Vector2(.066,.07),Vector2(.05,.085),Vector2(0,.085)],"foundation","jack_foot"+tag)
	_turned("jack_bellows"+tag,Transform3D(Basis.IDENTITY,at),[Vector2(0,.085),Vector2(.06,.085),Vector2(.045,.093),Vector2(.06,.101),Vector2(.045,.109),Vector2(.06,.117),Vector2(.05,.124),Vector2(0,.124)],"pad","jack_body"+tag,16)
	tube("jack_screw"+tag,at+Vector3(0,.08,0),at+Vector3(0,.126,0),.035,"screw","jack_body"+tag)

## The crossbeam on the jacks' screws: a flanged box beam with end plates,
## stiffened over the jacks. Under the hip's lower lugs, which hang to 0.545.
func _crossbeam() -> void:
	var z := Vector2(.54,.76)
	for side in SIDES:
		_s("beam_shoe"+side[1],side[0],Vector2(.565,.735),Vector2(.366,.38),Vector2(.565,.735),"foundation","jack_screw"+side[1])
	block_span("crossbeam",Vector3(-.81,.38,z.x),Vector3(.81,.398,z.y),"frame","beam_shoe_l")
	for k in 2:
		var at: float = [.575,.71][k]
		block_span("crossbeam_web%d"%k,Vector3(-.81,.398,at),Vector3(.81,BEAM_TOP-.018,at+.015),"frame","crossbeam")
	block_span("crossbeam_top",Vector3(-.81,BEAM_TOP-.018,z.x),Vector3(.81,BEAM_TOP,z.y),"frame","crossbeam_web0")
	for side in SIDES:
		_s("crossbeam_end"+side[1],side[0],Vector2(.81,.83),Vector2(.37,BEAM_TOP),Vector2(.53,.77),"frame","crossbeam")
		for y: float in [.41,.50]:
			for dz: float in [.57,.73]:bolt(Vector3(side[0]*.83,y,dz),Vector3(side[0],0,0),1.3)
		# Where the other modules' inserts sit, inboard of the hip's lugs.
		_s("crossbeam_seat"+side[1],side[0],Vector2(.44,.62),Vector2(BEAM_TOP,.58),Vector2(.56,.74),"foundation","crossbeam_top")
		for x: float in [.06,.35,.56,.74]:
			for edge: Vector2 in [Vector2(.544,.575),Vector2(.725,.756)]:_b("crossbeam_stiffener",side[0],Vector2(x-.007,x+.007),Vector2(.398,BEAM_TOP-.018),edge,"frame","crossbeam")

## One saddle column behind the hip: a box post bolted and gusseted to the foot,
## a deep bracket reaching in between the hip's links to the saddle under the
## crossbeam, and the top jaw's rails and cylinder on its back.
func _column(side: float, tag: String) -> void:
	var post := "column"+tag
	_s("column_foot"+tag,side,Vector2(.63,.985),Vector2(.24,.262),Vector2(1.02,1.50),"foundation","sill_deck"+tag)
	for spot: Vector2 in [Vector2(.945,1.06),Vector2(.945,1.44),Vector2(.655,1.44),Vector2(.75,1.46)]:bolt(Vector3(side*spot.x,.262,spot.y),Vector3.UP,1.6)
	var lo := Vector3(.67,.262,1.06);var hi := Vector3(.83,1.72,1.22)
	box(post,Vector3(side*(lo.x+hi.x)/2,(lo.y+hi.y)/2,(lo.z+hi.z)/2),hi-lo,"frame","column_foot"+tag,Basis.IDENTITY,.014)
	_s("column_cap"+tag,side,Vector2(.664,.836),Vector2(1.72,1.735),Vector2(1.054,1.236),"frame",post)
	for x: float in [.68,.82]:gusset("column_gusset"+tag,Vector3(side*x,.262,1.22),Vector3.BACK,Vector3.UP,.25,.30,.016,"frame",post)
	gusset("column_gusset_out"+tag,Vector3(side*.83,.262,1.14),Vector3(side,0,0),Vector3.UP,.14,.34,.018,"frame",post)
	# The bracket and its end plate.
	var plate := "bracket_plate"+tag
	_s(plate,side,Vector2(.612,.836),Vector2(1.03,1.54),Vector2(1.036,1.06),"frame",post)
	for y: float in [1.08,1.20,1.40,1.50]:
		for x: float in [.735,.80]:bolt(Vector3(side*x,y,1.036),Vector3.FORWARD,1.5)
	_beam_z("bracket"+tag,side,Vector2(.612,.70),Vector2(1.30,1.50),Vector2(.545,1.036),.02,"frame",plate)
	_s("bracket_nose"+tag,side,Vector2(.612,.70),Vector2(1.30,1.50),Vector2(.53,.545),"frame","bracket"+tag)
	gusset("bracket_knee"+tag,Vector3(side*.656,1.30,1.036),Vector3.FORWARD,Vector3.DOWN,.12,.26,.024,"frame",plate)
	# The saddle under the crossbeam's pad: a ribbed head plate and black rubber.
	var head := "saddle_head"+tag
	_s(head,side,Vector2(.53,.77),Vector2(1.50,1.53),Vector2(.52,.78),"frame","bracket%s_top"%tag)
	for z: float in [.60,.70]:
		gusset("saddle_rib_out"+tag,Vector3(side*.70,1.50,z),Vector3(side,0,0),Vector3.DOWN,.065,.13,.014,"frame",head)
		gusset("saddle_rib_in"+tag,Vector3(side*.612,1.50,z),Vector3(-side,0,0),Vector3.DOWN,.075,.13,.014,"frame",head)
	_s("saddle_pad"+tag,side,Vector2(.537,.763),Vector2(1.53,1.57),Vector2(.527,.773),"pad",head)
	# The jaw's two rails and its cylinder.
	for x: float in [.70,.80]:_b("jaw_rail"+tag,side,Vector2(x-.011,x+.011),Vector2(1.13,1.715),Vector2(1.22,1.237),"metal",post)
	fitting("jaw_clevis"+tag,"cylinder",_jaw_cylinder(side),post,["BaseClevis"])
	fitting("jaw_barrel"+tag,"cylinder",_jaw_cylinder(side),"jaw_clevis"+tag,["Barrel"])

## A jaw cylinder's frame: it reaches up, ports to the back, its clevis on the column.
static func _jaw_cylinder(side: float) -> Transform3D:
	return Transform3D(Basis(Vector3.RIGHT,Vector3.BACK,Vector3.DOWN),Vector3(side*JAW_X,JAW_PIN.x,JAW_PIN.y))

## One side's pair of top jaws, closed: a yellow carriage on the column's rails,
## an arm plate reaching over the bracket between the hip's links, and two
## black pads on the crossbeam's top. The pair always moves together.
func _jaw(side: float, tag: String) -> void:
	var plate := "jaw_carriage"+tag
	for x: float in [.70,.80]:
		for y: float in [1.27,1.42]:_s("jaw_block"+tag,side,Vector2(x-.024,x+.024),Vector2(y-.045,y+.045),Vector2(1.2375,1.256),"grip","jaw_rail"+tag)
	_s(plate,side,Vector2(.609,.832),Vector2(1.215,1.90),Vector2(1.256,1.28),"moving","jaw_block"+tag)
	for x: float in [.70,.80]:
		for y: float in [1.245,1.295,1.395,1.445]:bolt(Vector3(side*(x+(.03 if x>.75 else -.03)),y,1.28),Vector3.BACK,1.1)
	for x: float in [.622,.819]:_b("jaw_rib"+tag,side,Vector2(x-.008,x+.008),Vector2(1.40,1.89),Vector2(1.28,1.325),"moving",plate)
	var y := JAW_PIN.x+JAW_EYE;var z := JAW_PIN.y
	for x: float in [.705,.795]:_b("jaw_lug"+tag,side,Vector2(x-.011,x+.011),Vector2(y-.04,y+.045),Vector2(1.28,z+.032),"moving",plate)
	tube("jaw_pin"+tag,Vector3(side*.69,y,z),Vector3(side*.81,y,z),.014,"metal","jaw_lug"+tag,10)
	fitting("jaw_rod"+tag,"cylinder",_jaw_cylinder(side),"jaw_pin"+tag,["Rod"])
	# Cut in the side view (toward the back, up); the front bar runs on from it.
	var arm := "jaw_arm"+tag
	prism(arm,PackedVector2Array([Vector2(.848,1.70),Vector2(1.256,1.56),Vector2(1.256,1.93),Vector2(.848,1.93)]),Transform3D(Basis(Vector3.BACK,Vector3.UP,Vector3.LEFT),Vector3(side*.630,0,0)),.042,"moving",plate)
	_s("jaw_bar"+tag,side,Vector2(.609,.651),Vector2(1.885,1.93),Vector2(.47,.848),"moving",arm)
	_s("jaw_head"+tag,side,Vector2(.609,.812),Vector2(1.86,1.885),Vector2(.468,.832),"moving","jaw_bar"+tag)
	for at: float in [.55,.75]:
		gusset("jaw_head_rib"+tag,Vector3(side*.651,1.885,at),Vector3(side,0,0),Vector3.UP,.15,.043,.018,"moving","jaw_head"+tag)
		_s("jaw_pad"+tag,side,Vector2(.632,.808),Vector2(1.83,1.86),Vector2(at-.077,at+.077),"pad","jaw_head"+tag)

## The jaw cylinders' valve block on the left foot, a hose pair to each: the
## right pair crosses the gap between the feet in a low duct on the floor.
func _jaw_hoses() -> void:
	fitting("jaw_valves","valve_block",Transform3D(Basis.IDENTITY,Vector3(-.46,.24,1.36)),"sill_deck_l",[],["lamp"])
	block_span("hose_duct",Vector3(-.262,0,1.45),Vector3(.262,.045,1.55),"foundation","floor")
	var back := JAW_PIN.y+.076
	for k in 2:
		var port: float = JAW_PIN.x+[.11,.43][k];var lane: float = 1.47+.026*k;var floor_y: float = .24+HOSE
		# Left: from the block's outer ports along the deck and up to the barrel.
		var x := -.51-.03*k;var up := -JAW_X-.02+.04*k
		polyline("jaw_hose_l%d"%k,[Vector3(x,.31,1.43),Vector3(x,.31,1.50+.026*k),Vector3(x,floor_y+.03,1.50+.026*k),Vector3(up,floor_y+.03,1.50+.026*k),Vector3(up,port,1.50+.026*k-.02),Vector3(-JAW_X,port,back)],HOSE,"pad","jaw_valves")
		# Right: over the inner edge, through the duct and across the right deck.
		x = -.41+.03*k;up = JAW_X-.02+.04*k
		polyline("jaw_hose_r%d"%k,[Vector3(x,.31,1.43),Vector3(x,.31,lane+.03),Vector3(-.262+.013,.31,lane+.03),Vector3(-.262+.013,.03,lane+.03),Vector3(.262-.013,.03,lane+.03),Vector3(.262-.013,floor_y+.03,lane+.03),Vector3(up,floor_y+.03,lane+.03),Vector3(up,port,lane+.01),Vector3(JAW_X,port,back)],HOSE,"pad","jaw_valves")

# Keel drawer -----------------------------------------------------------------
## The slide bed between the rig's feet (fixed), the middle rails, and the
## carriage with its pull arm to `handle` (rig coordinates).
func drawer(bed: Node3D, middle: Node3D, carriage: Node3D, handle: Vector3) -> void:
	var z := Vector2(-.45,.50)
	begin(_node(bed,"SlideBedLook",ORIGIN));_bed(z,handle);finish()
	begin(_node(middle,"SlideMiddleLook",ORIGIN))
	for side in SIDES:_s("slide_middle"+side[1],side[0],Vector2(.172,.228),Vector2(.75,.80),z,"metal","slide_rail"+side[1])
	block_span("slide_middle_tie",Vector3(-.172,.757,-.44),Vector3(.172,.793,-.40),"foundation","slide_middle_l")
	finish()
	begin(_node(carriage,"CarriageLook",ORIGIN));_carriage(z,handle);finish()

func _bed(z: Vector2, handle: Vector3) -> void:
	for side in SIDES:
		var s: float = side[0];var tag: String = side[1]
		_s("bed_plate"+tag,s,Vector2(.13,.258),Vector2(0,.02),z,"foundation","floor")
		for at: float in [z.x+.06,z.y-.06,.02]:tube("bed_anchor",Vector3(s*.148,.02,at),Vector3(s*.148,.045,at),.012,"metal","bed_plate"+tag,6)
		for at in [["f",z.x+.045],["b",z.y-.045]]:
			_s("bed_leg_%s%s"%[at[0],tag],s,Vector2(.172,.248),Vector2(.02,.55),Vector2(at[1]-.038,at[1]+.038),"frame","bed_plate"+tag)
		tube("bed_brace"+tag,Vector3(s*.21,.06,z.x+.09),Vector3(s*.21,.53,z.y-.09),.02,"frame","bed_leg_f"+tag)
		tube("bed_brace_x"+tag,Vector3(s*.21,.53,z.x+.09),Vector3(s*.21,.06,z.y-.09),.02,"frame","bed_leg_f"+tag)
		# A C150 channel, open outward, under each rail.
		var beam := "bed_channel"+tag
		_s(beam,s,Vector2(.168,.25),Vector2(.55,.565),z,"frame","bed_leg_f"+tag)
		_b(beam+"_web",s,Vector2(.168,.186),Vector2(.565,.685),z,"frame",beam)
		_s(beam+"_top",s,Vector2(.168,.25),Vector2(.685,.70),z,"frame",beam+"_web")
		for at: float in [z.x+.01,-.13,.18,z.y-.01]:_b("bed_stiffener",s,Vector2(.186,.244),Vector2(.565,.685),Vector2(at-.007,at+.007),"frame",beam+"_web")
		_s("slide_rail"+tag,s,Vector2(.165,.235),Vector2(.70,.75),z,"metal",beam+"_top")
		# Bolted to the rig's sill.
		_s("bed_bracket"+tag,s,Vector2(.248,.2745),Vector2(.07,.20),Vector2(z.y-.12,z.y-.02),"foundation","bed_leg_b"+tag)
	for tie in [["f",z.x+.02],["m",.23],["b",z.y-.02]]:block_span("bed_tie_"+tie[0],Vector3(-.168,.60,tie[1]-.02),Vector3(.168,.68,tie[1]+.02),"frame","bed_channel_l_web")
	block_span("bed_tie_low",Vector3(-.172,.10,z.x+.02),Vector3(.172,.17,z.x+.05),"frame","bed_leg_f_l")
	# The stop the carriage runs in against, seen with the drawer out.
	block_span("drawer_stop",Vector3(-.10,.66,.216),Vector3(.10,.93,.236),"frame","bed_tie_m")
	gusset("drawer_stop_rib",Vector3(0,.66,.236),Vector3.BACK,Vector3.UP,.10,.24,.02,"frame","drawer_stop")
	block_span("drawer_buffer",Vector3(-.045,.865,.2005),Vector3(.045,.915,.216),"pad","drawer_stop")
	for s: float in [-1.0,1.0]:stripes("drawer_stop_stripes",Vector3(s*.073,.80,.2145),Vector3.LEFT*.025,Vector3.UP*.12,.04,"drawer_stop")
	# Floor bands where the drawer comes out: the hip's front to its full reach.
	var out := Vector2(-2.40,-1.10)
	for side in SIDES:
		var strip: String = "drawer_strip"+side[1]
		_b(strip,side[0],Vector2(.40,.48),Vector2(0,.0135),out,"foundation","floor")
		stripes("drawer_band"+side[1],Vector3(side[0]*.44,.0148,(out.x+out.y)/2),Vector3(0,0,(out.y-out.x)/2),Vector3(.04,0,0),.09,strip)

func _carriage(z: Vector2, handle: Vector3) -> void:
	for side in SIDES:
		var s: float = side[0];var tag: String = side[1]
		_s("carriage_rail"+tag,s,Vector2(.179,.221),Vector2(.80,.85),z,"metal","slide_middle"+tag)
		_s("carriage_beam"+tag,s,Vector2(.16,.24),Vector2(.85,.91),Vector2(-.385,.185),"moving","carriage_rail"+tag)
		_s("carriage_edge"+tag,s,Vector2(.275,.30),Vector2(.865,.91),Vector2(-.40,.20),"moving","carriage_plate")
		for at: float in [-.30,-.10,.10]:_b("carriage_rib",s,Vector2(.24,.275),Vector2(.87,.91),Vector2(at-.008,at+.008),"moving","carriage_plate")
		# The keel stands on its two skirts.
		_s("keel_saddle"+tag,s,Vector2(.185,.298),Vector2(.93,.95),Vector2(-.38,.18),"pad","carriage_plate")
	for at: float in [-.40,.18]:_b("carriage_end_"+("f" if at<0 else "b"),1.0,Vector2(-.275,.275),Vector2(.865,.91),Vector2(at,at+.02),"moving","carriage_plate")
	span("carriage_plate",Vector3(-.30,.91,-.40),Vector3(.30,.93,.20),"moving","carriage_beam_l")
	# The pull arm to the T-bar, haunched where it leaves the carriage.
	span("pull_arm",Vector3(handle.x-.025,handle.y-.025,handle.z),Vector3(handle.x+.025,handle.y+.025,-.40),"moving","carriage_end_f")
	for s: float in [-1.0,1.0]:gusset("pull_arm_haunch",Vector3(handle.x+s*.025,handle.y-.005,-.40),Vector3(s,0,0),Vector3.FORWARD,.15,.26,.03,"moving","carriage_end_f")

# Socket stands -----------------------------------------------------------------
## Draws one stand per centre in `centers`, its cradle under that stand's pivot
## node. Returns the cradles, for turn().
func socket_stands(parent: Node3D, centers: Dictionary, pivots: Dictionary) -> Dictionary:
	var stand := _shared(_stand);var cradle := _shared(_cradle);var cradles: Dictionary = {}
	for id in centers:
		var at: Vector3 = centers[id]
		_place(stand,"Stand_"+id,parent).position = Vector3(at.x,0,at.z)
		cradles[id] = _place(cradle,"Cradle_"+id,pivots[id])
	return cradles

## A cradle turned with its socket: 0 bowl-up .. 1 upright.
static func turn(cradle: Node3D, turned: float) -> void:
	cradle.basis = Basis(Vector3.RIGHT,PI*(1.0-turned))

func _shared(build: Callable) -> Dictionary:
	var holder := Node3D.new()
	begin(holder,"shared");build.call();finish()
	var out: Dictionary = {"mesh":(holder.get_child(0) as MeshInstance3D).mesh,"pieces":holder.get_meta("platform_kit_pieces")}
	holder.free()
	return out

static func _place(shared: Dictionary, title: String, parent: Node3D) -> MeshInstance3D:
	var node := MeshInstance3D.new();node.name = "Rig_"+title;node.mesh = shared.mesh
	node.set_meta("platform_kit_mesh",true);node.set_meta("platform_kit_pieces",shared.pieces)
	parent.add_child(node)
	return node

## Two A-frame pedestals on their own footings, with the bearings the cradle
## turns in; the +x one carries the gearbox the hand wheel is bolted to. Between
## them the floor is left clear: the socket's lugs swing down to it, over a mat.
func _stand() -> void:
	block_span("stand_mat",Vector3(-.72,0,-.84),Vector3(.72,.0135,.84),"pad","floor")
	for x: float in [-.74,.74]:block_span("stand_mat_edge",Vector3(x-.02,0,-.86),Vector3(x+.02,.017,.86),"foundation","floor")
	for z: float in [-.85,.85]:block_span("stand_mat_edge",Vector3(-.72,0,z-.01),Vector3(.72,.017,z+.01),"foundation","floor")
	for side in SIDES:
		var s: float = side[0];var tag: String = side[1]
		_s("stand_plate"+tag,s,Vector2(.93,1.17),Vector2(0,.02),Vector2(-.33,.33),"foundation","floor")
		for z: float in [-.29,.29]:
			for x: float in [.955,1.145]:tube("stand_anchor",Vector3(s*x,.02,z),Vector3(s*x,.05,z),.013,"metal","stand_plate"+tag,6)
		_s("stand_sill"+tag,s,Vector2(.985,1.115),Vector2(.02,.08),Vector2(-.29,.29),"frame","stand_plate"+tag)
		var foot := Vector2(.215,.07);var top := Vector2(.085,.935)
		var lean := atan2(foot.x-top.x,top.y-foot.y);var length := foot.distance_to(top)
		for way: float in [-1.0,1.0]:
			box("stand_leg"+tag,Vector3(s*1.05,(foot.y+top.y)/2,way*(foot.x+top.x)/2),Vector3(.10,length,.10),"frame","stand_sill"+tag,Basis(Vector3.RIGHT,-way*lean),.012)
			gusset("stand_gusset"+tag,Vector3(s*1.05,.08,way*.262),Vector3(0,0,-way),Vector3.UP,.18,.20,.112,"frame","stand_sill"+tag)
		_s("stand_tie"+tag,s,Vector2(1.012,1.088),Vector2(.40,.47),Vector2(-.12,.12),"frame","stand_leg"+tag)
		prism("stand_web"+tag,PackedVector2Array([Vector2(-.12,.66),Vector2(.12,.66),Vector2(.09,.93),Vector2(-.09,.93)]),Transform3D(Basis(Vector3.BACK,Vector3.UP,Vector3.LEFT),Vector3(s*1.05,0,0)),.03,"frame","stand_leg"+tag)
		_s("stand_cap"+tag,s,Vector2(.968,1.128),Vector2(.93,.955),Vector2(-.15,.15),"frame","stand_leg"+tag)
		_s("bearing_foot"+tag,s,Vector2(.985,1.112),Vector2(.955,.985),Vector2(-.145,.145),"grip","stand_cap"+tag)
		for z: float in [-.12,.12]:bolt(Vector3(s*1.05,.985,z),Vector3.UP,1.8)
		_s("bearing_block"+tag,s,Vector2(.988,1.108),Vector2(.985,1.10),Vector2(-.095,.095),"grip","bearing_foot"+tag)
		var axis := Transform3D(Basis(Vector3(0,s,0),Vector3(s,0,0),Vector3(0,0,-1)),Vector3(0,PIVOT_Y,0))
		_turned("bearing"+tag,axis,[Vector2(0,.978),Vector2(.095,.978),Vector2(.105,.988),Vector2(.105,1.108),Vector2(.095,1.118),Vector2(0,1.118)],"grip","bearing_block"+tag,24)
	# The wheel's gearbox: a round housing with the plate its bracket bolts to.
	var out := Transform3D(Basis(Vector3.UP,Vector3.RIGHT,Vector3.FORWARD),Vector3(0,PIVOT_Y,0))
	_turned("gearbox",out,[Vector2(0,1.108),Vector2(.125,1.108),Vector2(.125,1.114),Vector2(0,1.114)],"foundation","bearing_r",24)
	block_span("wheel_plate",Vector3(1.114,.97,-.09),Vector3(1.13,1.37,.09),"frame","gearbox")
	_s("wheel_plate_stay",1.0,Vector2(1.02,1.114),Vector2(1.205,1.35),Vector2(-.012,.012),"frame","bearing_r")
	# The stops on the other pedestal's outer face, one for each end of the turn:
	# the dog swings between them through the back.
	block_span("stop_plate",Vector3(-1.142,.88,-.13),Vector3(-1.128,1.32,.02),"frame","stand_cap_l")
	for y: Vector2 in [Vector2(1.235,1.305),Vector2(.895,.965)]:
		block_span("stop_block",Vector3(-1.185,y.x,-.085),Vector3(-1.142,y.y,-.037),"frame","stop_plate")
		block_span("stop_buffer",Vector3(-1.181,y.x+.005,-.037),Vector3(-1.146,y.y-.005,-.0255),"pad","stop_block")

## The yellow cradle, from the pivot, as it stands with its socket upright: an
## arm down from each trunnion to a ring below the socket, and four posts up
## between its lugs to black pads under the bolt flange. Bowl-up it stands over
## the bowl, open for the liner.
func _cradle() -> void:
	for side in SIDES:
		var s: float = side[0];var tag: String = side[1]
		var axis := Transform3D(Basis(Vector3(0,s,0),Vector3(s,0,0),Vector3(0,0,-1)),Vector3.ZERO)
		tube("trunnion"+tag,Vector3(s*.93,0,0),Vector3(s*(1.18 if s<0 else 1.06),0,0),.045,"metal","bearing"+tag,16)
		_turned("trunnion_hub"+tag,axis,[Vector2(0,.90),Vector2(.095,.90),Vector2(.095,.952),Vector2(.075,.962),Vector2(0,.962)],"moving","trunnion"+tag,20)
		prism("cradle_arm"+tag,PackedVector2Array([Vector2(-.085,.06),Vector2(.085,.06),Vector2(.15,RING_Y.y),Vector2(.15,RING_Y.x),Vector2(-.15,RING_Y.x),Vector2(-.15,RING_Y.y)]),Transform3D(Basis(Vector3.BACK,Vector3.UP,Vector3.LEFT),Vector3(s*.925,0,0)),.036,"moving","trunnion_hub"+tag)
		_s("cradle_foot"+tag,s,Vector2(.75,.907),Vector2(RING_Y.x-.003,RING_Y.y+.003),Vector2(-.145,.145),"moving","cradle_arm"+tag)
		for z: float in [-.10,.10]:gusset("cradle_gusset"+tag,Vector3(s*.907,RING_Y.x-.003,z),Vector3(-s,0,0),Vector3.DOWN,.19,.07,.018,"moving","cradle_foot"+tag)
	_ring()
	for angle: float in PADS:
		var a := deg_to_rad(angle);var out := Vector3(cos(a),0,sin(a));var along := Vector3(-sin(a),0,cos(a))
		var turn_ := Basis(out,Vector3.UP,out.cross(Vector3.UP));var tag := "_%d"%int(angle)
		var at := func(r: float, y: float) -> Vector3:return out*r+Vector3(0,y,0)
		box("cradle_post"+tag,at.call(.725,(RING_Y.y+FLANGE_Y-.055)/2),Vector3(.05,FLANGE_Y-.055-RING_Y.y,.07),"moving","cradle_ring_%d"%roundi(angle/30.0),turn_)
		for way: float in [-1.0,1.0]:gusset("post_gusset"+tag,at.call(.725,RING_Y.y)+along*way*.035,along*way,Vector3.UP,.06,.13,.016,"moving","cradle_post"+tag)
		box("pad_seat"+tag,at.call(.711,FLANGE_Y-.0425),Vector3(.112,.025,.10),"moving","cradle_post"+tag,turn_)
		box("cradle_pad"+tag,at.call(.670,FLANGE_Y-.0155),Vector3(.026,.029,.09),"pad","pad_seat"+tag,turn_)
		# The horn that locates the flange's rim.
		box("cradle_horn"+tag,at.call(.7125,FLANGE_Y-.0025),Vector3(.045,.055,.05),"metal","pad_seat"+tag,turn_)
	# The stop dog, on the trunnion's end outside the far pedestal.
	var axis := Transform3D(Basis(Vector3(0,-1,0),Vector3(-1,0,0),Vector3(0,0,-1)),Vector3.ZERO)
	_turned("dog_hub",axis,[Vector2(0,1.146),Vector2(.07,1.146),Vector2(.07,1.182),Vector2(0,1.182)],"moving","trunnion_l",16)
	block_span("stop_dog",Vector3(-1.180,.05,-.025),Vector3(-1.148,.205,.025),"moving","dog_hub")

## The ring, one square section all round, recorded as twelve chords.
func _ring() -> void:
	var y := RING_Y
	_add("moving",HolderLook._lathe([Vector2(RING.y,y.x),Vector2(RING.y,y.y),Vector2(RING.x,y.y),Vector2(RING.x,y.x),Vector2(RING.y,y.x)],36),Transform3D.IDENTITY)
	for k in 12:
		var a := TAU*k/12;var out := Vector3(cos(a),0,sin(a));var inner := RING.x*cos(PI/12)
		var by: String = "cradle_foot_r" if k==0 else "cradle_foot_l" if k==6 else "cradle_ring_%d"%(k-1 if k<6 else (k+1)%12)
		_piece("cradle_ring_%d"%k,Transform3D(Basis(out,Vector3.UP,out.cross(Vector3.UP)),out*(inner+RING.y)/2+Vector3(0,(y.x+y.y)/2,0)),Vector3(RING.y-inner,y.y-y.x,2*RING.y*tan(PI/12)),by,"moving")

# Heavy-part rack ---------------------------------------------------------------
## Three welded stands, each with the pads its part rests on. `stands`: id ->
## {"at": floor centre, "size": plan, "top": height}.
func rack(parent: Node3D, stands: Dictionary) -> void:
	begin(_node(parent,"HeavyRackLook"))
	for id: String in stands:
		var tag := "_"+id.trim_prefix("heavy_rack_")
		_rack_stand(tag,stands[id].at,stands[id].size,stands[id].top)
	finish()

func _rack_stand(tag: String, at: Vector3, plan: Vector2, top: float) -> void:
	var h := plan/2;var pad := .025;var frame := top-pad;var deep := .10
	for x: float in [-1.0,1.0]:
		for z: float in [-1.0,1.0]:
			var leg := at+Vector3(x*(h.x-.07),0,z*(h.y-.07))
			block_span("rack_plate"+tag,leg+Vector3(-.10,0,-.10),leg+Vector3(.10,.018,.10),"foundation","floor")
			bolt(leg+Vector3(x*.075,.018,z*.075),Vector3.UP,1.5);bolt(leg+Vector3(-x*.075,.018,z*.075),Vector3.UP,1.5);bolt(leg+Vector3(x*.075,.018,-z*.075),Vector3.UP,1.5)
			box("rack_leg"+tag,leg+Vector3(0,(.018+frame-deep)/2,0),Vector3(.10,frame-deep-.018,.10),"frame","rack_plate"+tag,Basis.IDENTITY,.008)
	for z: float in [-1.0,1.0]:
		span("rack_rail"+tag,at+Vector3(-h.x+.01,frame-deep,z*(h.y-.07)-.055),at+Vector3(h.x-.01,frame,z*(h.y-.07)+.055),"frame","rack_leg"+tag)
	for x: float in [-(h.x-.07),0.0,h.x-.07]:
		span("rack_cross"+tag,at+Vector3(x-.05,frame-deep+.006,-h.y+.125),at+Vector3(x+.05,frame-.006,h.y-.125),"frame","rack_rail"+tag)
	if tag=="_cradle":
		# The lean cradle's frame stands on four padded posts, its trunnion lugs clear.
		for x: float in [-1.0,1.0]:
			for z: float in [-1.0,1.0]:
				var foot := at+Vector3(x*.34,frame,z*(h.y-.07))
				span("rack_post"+tag,foot+Vector3(-.045,0,-.04),foot+Vector3(.045,.745-frame,.04),"frame","rack_rail"+tag)
				gusset("rack_gusset"+tag,foot+Vector3(-x*.045,0,0),Vector3(-x,0,0),Vector3.UP,.16,.24,.016,"frame","rack_post"+tag)
				span("rack_pad"+tag,foot+Vector3(-.07,.745-frame,-.055),foot+Vector3(.07,.77-frame,.055),"pad","rack_post"+tag)
		return
	for x: float in [-1.0,1.0]:
		for z: float in [-1.0,1.0]:
			var spot := at+Vector3(x*.36,frame,z*(h.y-.07))
			span("rack_pad"+tag,spot+Vector3(-.10,0,-.05),spot+Vector3(.10,pad,.05),"pad","rack_rail"+tag)
