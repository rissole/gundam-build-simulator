extends RefCounted
## The leg rig's station: its structure and look (design/game/rig-redesign/
## leg.md, "Structure and look"; palette B13). Visual only: leg_cradle.gd keeps
## the solids and their sweeps, indexed_leg_rail.gd the mechanism, and pose()
## follows the solids' records. Every piece names what carries it down to the
## floor (language B3), in every pose (rig_support_chain_test), and no moving
## group cuts another (leg_station_look_test).
##
## Groups, one draw call each (rig_builder.gd) unless noted:
## - Portal: two channel legs on anchored base plates, crosshead, gearmotor with
##   line shafts to both screws, conduits, the lift lever's shelf, the table's
##   two floor slots, the lane rails to the bay and the table lever's duct.
## - LeadScrews (one MultiMesh): they turn as the carriage runs.
## - Carriage: beam, nuts and shoes in the legs' channels, the roll drive.
##   Face (rolls): faceplate and the two arm sleeves. Slides: both arms with
##   their slotted steel tips. LatchBolts and CarriageChain: a MultiMesh each.
## - Table: the flush deck, both walkways' ram sleeves and stairs.
## - Cart: side members on four wheels, drives, cradles, the clamp levers' arms.
## - Per walkway: deck, leaf, HIGH work edge, two ram stages, two drop bars.
##
## Places come from the layout (workshop.rail) and the controls' own constants
## (leg_rig_panel.gd); the numbers below are this drawing's own sections.
const Kit = preload("res://scripts/rig_builder.gd")
const PlatformKit = preload("res://scripts/platform_kit.gd")
const RigPanel = preload("res://scripts/leg_rig_panel.gd")

## Lead screws, as heavy as the legs' channels take: distance from the lane's
## centre, core radius (the thread stands out to 1.25 of it), metres per turn.
const SCREW := {"x":1.665,"r":.065,"lead":.11}
## What lies in the floor shows over the 3 mm bay floor (hangar_dressing.gd) and
## stays under the table's drawn underside: sheet tops, stripes, steel lips.
const BED := .0045
const PAINT := .0050
const LIP := .0054
const UNDERSIDE := .0058
## The carriage's drag chain on the right leg's south face: its fixed and
## moving runs (|x|), depth, fixed height, link size, pitch and count.
const CHAIN := {"fixed":1.78,"moving":1.62,"z":-.045,"top":4.10,"link":Vector3(.03,.078,.05),"pitch":.09,"count":28}
## Slot from the arm's tip back over the pallet's lug pin, and the latch bolt
## behind the pin's far side (metres back from the tip).
const SLOT := .195
const LATCH := .035
## Rail tops for the cart's wheels, on the table and down both lanes.
const TREAD := .016
const WHEEL := .10
## The table's drawn hip-end edge runs on under the leg cart lever's base.
const TABLE_PAST := .09
## Floor slots the table indexes in, and the reach past its two end stops.
const SLOTS_Z := [11.0,17.9]
const SLOT_PAST := .18
## The hip-end cradles' inner walls stop this short of their solids.
const HEAD_GAP := .09

var spec: Dictionary
var root: Node3D
var kit: Kit
var x0 := 0.0
var table: Node3D
var cart: Node3D
var carriage: Node3D
var face: Node3D
var slides: Node3D
var screws: MultiMeshInstance3D
var latches: MultiMeshInstance3D
var chain: MultiMeshInstance3D
## side (-1, 1) -> {deck, leaf, work_edge, stages, end_bar, head_bar, low, high, side}.
var walkways: Dictionary = {}
var _tip := 0.0
var _latched := -1.0
var _axis := INF

func build(owner: Node3D, definition: Dictionary, segments: Array) -> void:
	spec = definition;x0 = float(spec.station_x)
	root = Node3D.new();root.name = "LegStation";owner.add_child(root)
	kit = Kit.new()
	_portal()
	_carriage()
	_table()
	for side in [-1,1]:_table_walkway(side)
	for side in [-1,1]:_walkway(side,segments)
	_cart()
	kit.finish()

func _node(title: String, parent: Node3D = root) -> Node3D:
	var node := Node3D.new();node.name = title;parent.add_child(node)
	return node

static func _tag(side: int) -> String:return "w" if side < 0 else "e"

## A box between |x| `x` on `side`, heights `y` and depths `z`, from `ox`.
func _s(id: String, ox: float, side: int, x: Vector2, y: Vector2, z: Vector2, role: String, by: String, plain := false) -> void:
	var lo := Vector3(minf(ox+side*x.x,ox+side*x.y),y.x,z.x);var hi := Vector3(maxf(ox+side*x.x,ox+side*x.y),y.y,z.y)
	if plain:kit.block_span(id,lo,hi,role,by)
	else:kit.span(id,lo,hi,role,by)

# Portal ---------------------------------------------------------------------
func _portal() -> void:
	var t: Dictionary = spec.tailstock
	var a: float = t.legs[0];var b: float = t.legs[1];var z0: float = t.z[0];var z1: float = t.z[1];var zc := (z0+z1)/2
	var top: float = t.top;var under: float = top-float(t.crosshead)
	var portal := _node("Portal")
	kit.begin(portal,"portal")
	for side in [-1,1]:
		var s := _tag(side);var web := "leg_web_"+s
		# A grout pad and a 40 mm plate with six anchors.
		_s("leg_pad_"+s,x0,side,Vector2(a-.14,b+.22),Vector2(0,.012),Vector2(z0-.18,z1+.18),"foundation","floor")
		_s("leg_base_"+s,x0,side,Vector2(a-.13,b+.21),Vector2(.012,.05),Vector2(z0-.17,z1+.17),"foundation","leg_pad_"+s)
		for x: float in [a-.07,b+.15]:
			for z: float in [z0-.11,zc,z1+.11]:
				if x < a and z == zc:continue
				kit.bolt(Vector3(x0+side*x,.05,z),Vector3.UP,2.6)
				kit.tube("leg_anchor",Vector3(x0+side*x,.05,z),Vector3(x0+side*x,.115,z),.013,"metal","leg_base_"+s,6)
		# The leg: a channel open toward the lane, stiffened outside.
		_s(web,x0,side,Vector2(b-.065,b-.025),Vector2(.05,under-.02),Vector2(z0+.06,z1-.06),"frame","leg_base_"+s)
		_s("leg_flange_s_"+s,x0,side,Vector2(a,b),Vector2(.05,under-.02),Vector2(z0,z0+.07),"frame","leg_base_"+s)
		_s("leg_flange_n_"+s,x0,side,Vector2(a,b),Vector2(.05,under-.02),Vector2(z1-.07,z1),"frame","leg_base_"+s)
		for y: float in [1.42,2.5,3.6,4.7]:
			_s("leg_rib_"+s,x0,side,Vector2(b-.025,b-.003),Vector2(y,y+.03),Vector2(z0+.07,z1-.07),"frame",web,true)
		for z: float in [z0+.035,z1-.035]:
			kit.gusset("leg_gusset_"+s,Vector3(x0+side*b,.05,z),Vector3(side,0,0),Vector3.UP,.18,.48,.022,"frame","leg_base_"+s)
		for x: float in [a+.05,b-.05]:
			kit.gusset("leg_gusset_"+s,Vector3(x0+side*x,.05,z0),Vector3.FORWARD,Vector3.UP,.15,.40,.022,"frame","leg_base_"+s)
			kit.gusset("leg_gusset_"+s,Vector3(x0+side*x,.05,z1),Vector3.BACK,Vector3.UP,.15,.40,.022,"frame","leg_base_"+s)
		# Guides on the flanges' inner faces, a rubber-topped stop under each shoe.
		var low: float = float(spec.lying_y)-float(t.carriage_half)
		for k in 2:
			var n: float = 1.0 if k == 0 else -1.0
			var inner: float = z0+.07 if k == 0 else z1-.07
			var flange := ("leg_flange_s_" if k == 0 else "leg_flange_n_")+s
			var za := Vector2(minf(inner,inner+n*.03),maxf(inner,inner+n*.03))
			_s("leg_rail_"+s,x0,side,Vector2(a+.03,a+.09),Vector2(1.9,under-.1),za,"metal",flange,true)
			var zb := Vector2(minf(inner+n*.032,inner+n*.20),maxf(inner+n*.032,inner+n*.20))
			_s("leg_stop_"+s,x0,side,Vector2(a+.02,b-.065),Vector2(low-.10,low),zb,"frame",web)
			_s("leg_stop_pad_"+s,x0,side,Vector2(a+.03,b-.075),Vector2(low,low+.03),zb,"pad","leg_stop_"+s,true)
			# Pinch faces where the carriage comes down between the legs.
			kit.stripes("leg_pinch_"+s,Vector3(x0+side*(a-.0015),low-.02,z0+.035 if k == 0 else z1-.035),Vector3(0,.32,0),Vector3(0,0,-side*.033),.09,flange)
		var sx: float = x0+side*float(SCREW.x)
		_s("screw_foot_"+s,x0,side,Vector2(SCREW.x-.10,SCREW.x+.10),Vector2(.05,.17),Vector2(zc-.10,zc+.10),"foundation","leg_base_"+s)
		kit.tube("screw_foot_seal_"+s,Vector3(sx,.17,zc),Vector3(sx,.20,zc),.092,"bronze","screw_foot_"+s,12)
		_s("screw_head_"+s,x0,side,Vector2(SCREW.x-.10,SCREW.x+.10),Vector2(under-.14,under-.02),Vector2(zc-.10,zc+.10),"foundation","head_cap_"+s)
		# The crosshead's corner casting: bolted flanges down the leg.
		_s("head_cap_"+s,x0,side,Vector2(a-.05,b+.02),Vector2(under-.02,top+.02),Vector2(z0-.02,z1+.02),"frame","leg_flange_s_"+s)
		for z: float in [z0-.02,z1+.02]:
			var out := Vector3(0,0,signf(z-zc))
			_s("head_flange_"+s,x0,side,Vector2(a+.005,b-.005),Vector2(under-.30,under+.02),Vector2(minf(z,z-out.z*.02),maxf(z,z-out.z*.02)),"frame","head_cap_"+s)
			for y: float in [under-.24,under-.08,under+.10,under+.30]:
				for x: float in [a+.05,b-.05]:kit.bolt(Vector3(x0+side*x,y,z),out,1.7)
		for z: float in [z0+.055,z1-.055]:
			kit.gusset("head_haunch_"+s,Vector3(x0+side*a,under+.05,z),Vector3(-side,0,0),Vector3.DOWN,.34,.34,.03,"frame","head_beam")
		# Line shaft from the gearbox to the bevel box over each screw.
		_s("bevel_box_"+s,x0,side,Vector2(SCREW.x-.12,SCREW.x+.12),Vector2(top+.02,top+.25),Vector2(zc-.12,zc+.12),"frame","head_cap_"+s)
		for dz: float in [-.09,.09]:
			for dx: float in [-.09,.09]:kit.bolt(Vector3(sx+dx,top+.25,zc+dz),Vector3.UP,1.2)
		var sy := top+.14
		kit.tube("line_shaft_"+s,Vector3(x0+side*.18,sy,zc),Vector3(x0+side*(SCREW.x-.12),sy,zc),.026,"metal","gearbox",10)
		for x: float in [.25,SCREW.x-.19]:kit.tube("shaft_coupling_"+s,Vector3(x0+side*(x-.045),sy,zc),Vector3(x0+side*(x+.045),sy,zc),.05,"grip","line_shaft_"+s,10)
		_s("shaft_block_"+s,x0,side,Vector2(.86,.94),Vector2(top,top+.20),Vector2(zc-.07,zc+.07),"foundation","head_plate")
	# Crosshead: a box girder between the castings, stiffened both faces.
	kit.span("head_beam",Vector3(x0-a+.05,under+.05,z0+.05),Vector3(x0+a-.05,top-.03,z1-.05),"frame","head_cap_w")
	for y: Vector2 in [Vector2(under+.02,under+.05),Vector2(top-.03,top)]:
		kit.span("head_plate",Vector3(x0-a+.05,y.x,z0),Vector3(x0+a-.05,y.y,z1),"frame","head_beam")
	for x: float in [-1.05,-.35,.35,1.05]:
		for z: float in [z0+.025,z1-.025]:kit.block("head_rib",Vector3(x0+x,(under+.05+top-.03)/2,z),Vector3(.025,.32,.05),"frame","head_beam")
	# Gearmotor over the middle: gearbox, finned motor beside its shaft.
	kit.box("gearbox",Vector3(x0,top+.15,zc-.04),Vector3(.36,.30,.42),"frame","head_plate",Basis.IDENTITY,.02)
	kit.tube("gearbox_cover",Vector3(x0,top+.15,zc-.25),Vector3(x0,top+.15,zc-.275),.10,"foundation","gearbox",14)
	for k in 6:
		var turn := TAU*k/6
		kit.bolt(Vector3(x0+cos(turn)*.08,top+.15+sin(turn)*.08,zc-.275),Vector3.FORWARD)
	var my := top+.17;var mz := zc-.21
	kit.tube("lift_motor",Vector3(x0-.18,my,mz),Vector3(x0-.66,my,mz),.105,"foundation","gearbox",14)
	for k in 7:kit.tube("lift_motor_fin",Vector3(x0-.24-k*.05,my,mz),Vector3(x0-.258-k*.05,my,mz),.125,"foundation","lift_motor",14)
	kit.tube("lift_motor_cowl",Vector3(x0-.60,my,mz),Vector3(x0-.69,my,mz),.13,"frame","lift_motor",14)
	kit.block_span("lift_motor_foot",Vector3(x0-.50,top,mz-.07),Vector3(x0-.26,my-.09,mz+.07),"foundation","head_plate")
	kit.span("motor_box",Vector3(x0-.08,top+.06,zc+.17),Vector3(x0+.08,top+.22,zc+.27),"foundation","gearbox")
	_lift_lever(a,b,zc,under,top)
	# Right leg, south face: the carriage chain's tray, fixed end and duct up.
	var cz := z0+float(CHAIN.z)
	kit.block_span("chain_tray",Vector3(x0+a+.002,1.98,z0-.012),Vector3(x0+b-.005,CHAIN.top+.10,z0),"foundation","leg_flange_s_e")
	kit.span("chain_anchor",Vector3(x0+CHAIN.fixed-.04,CHAIN.top-.02,cz-.03),Vector3(x0+CHAIN.fixed+.04,CHAIN.top+.10,z0-.012),"grip","chain_tray")
	for dx: float in [-.018,.018]:kit.tube("chain_feed",Vector3(x0+CHAIN.fixed+dx,CHAIN.top+.10,cz+.02),Vector3(x0+CHAIN.fixed+dx,under-.31,cz+.02),.013,"pad","chain_anchor")
	_floor()
	kit.finish()
	var length := under-.14-.20
	screws = _multi(portal,"LeadScrews",Kit.painted(Kit.screw_mesh(length,SCREW.r,SCREW.lead,12),"screw"),2)
	var held: Array = []
	for side in [-1,1]:held.append({"id":"lead_screw_"+_tag(side),"xf":Transform3D(Basis.IDENTITY,Vector3(x0+side*SCREW.x,.20+length/2,zc)),"size":Vector3(SCREW.r*2.5,length,SCREW.r*2.5),"carried_by":"screw_foot_seal_"+_tag(side),"role":"screw"})
	screws.set_meta("platform_kit_pieces",held)

## Lever ② on the left leg: a bolted pad, the shelf under its valve block, its
## hoses into a gland box and the conduits on up to the motor.
func _lift_lever(a: float, b: float, zc: float, under: float, top: float) -> void:
	var seat: float = RigPanel.LIFT_SEAT
	_s("lift_pad",x0,-1,Vector2(b-.025,b-.004),Vector2(.44,1.22),Vector2(zc-.15,zc+.15),"foundation","leg_web_w")
	_s("lift_shelf",x0,-1,Vector2(b-.004,b+.175),Vector2(seat-.025,seat),Vector2(zc-.10,zc+.10),"foundation","lift_pad")
	for z: float in [zc-.075,zc+.075]:
		kit.gusset("lift_gusset",Vector3(x0-b+.004,seat-.025,z),Vector3.LEFT,Vector3.DOWN,.16,.17,.018,"foundation","lift_pad")
	for y: float in [.49,1.17]:
		for z: float in [zc-.11,zc+.11]:kit.bolt(Vector3(x0-b+.004,y,z),Vector3.LEFT,1.4)
	_s("lift_gland",x0,-1,Vector2(b-.025,b+.06),Vector2(1.26,1.40),Vector2(zc+.13,zc+.25),"foundation","leg_web_w")
	for k in 2:
		var z := zc+.17+k*.042;var x := x0-b-.032
		kit.polyline("lift_hose%d"%k,[Vector3(x,1.26,z),Vector3(x,seat+.05+k*.035,z),Vector3(x-.03,seat+.05+k*.035,zc+.077)],.011,"pad","lift_gland")
		var cx := x0-b-.037;var cy := top+.058
		kit.polyline("conduit%d"%k,[Vector3(cx,1.40,z),Vector3(cx,cy-.05,z),Vector3(cx+.05,cy,z),Vector3(x0-.12,cy,z),Vector3(x0-.08,top+.10,z)],.014,"pad","lift_gland")
	for y: float in [1.9,3.0,4.1,5.2]:
		_s("conduit_clip",x0,-1,Vector2(b-.025,b+.055),Vector2(y,y+.035),Vector2(zc+.15,zc+.232),"grip","leg_web_w",true)
	for x: float in [1.2,.55]:
		kit.block("conduit_clip",Vector3(x0-x,top+.036,zc+.191),Vector3(.035,.072,.082),"grip","head_plate")

## What lies in the floor: the table's two slots, the lane rails to the bay
## with their end stops, and the table lever's duct to the nearer slot.
func _floor() -> void:
	var w: float = spec.table.half_width
	var xs: Array = spec.lanes.values()+[x0]
	var lo: float = xs.min()-w-SLOT_PAST;var hi: float = xs.max()+w+SLOT_PAST
	for k in SLOTS_Z.size():
		var z: float = SLOTS_Z[k];var id := "slot%d"%k
		kit.block_span(id,Vector3(lo,0,z-.12),Vector3(hi,BED,z+.12),"foundation","floor")
		for d: float in [-.035,.035]:kit.block_span(id+"_lip",Vector3(lo,BED,z+d-.012),Vector3(hi,LIP,z+d+.012),"metal",id)
		for d: float in [-.088,.088]:kit.stripes(id+"_edge",Vector3((lo+hi)/2,PAINT,z+d),Vector3((hi-lo)/2,0,0),Vector3(0,0,-.03),.24,id)
		for end in [-1,1]:
			var x := lo if end < 0 else hi
			kit.span(id+"_stop",Vector3(minf(x,x-end*.10),BED,z-.10),Vector3(maxf(x,x-end*.10),.075,z+.10),"frame",id)
			kit.block_span(id+"_buffer",Vector3(minf(x-end*.10,x-end*.16),.02,z-.05),Vector3(maxf(x-end*.10,x-end*.16),.06,z+.05),"pad",id+"_stop")
	var rail: float = spec.holder.bogie.wheel.x
	var from: float = float(spec.table.z[1])+TABLE_PAST+.008
	var stop: float = float(spec.bay_z)+float(spec.holder.bogie.z[1])
	for lane: String in ["left","right"]:
		for side in [-1,1]:
			var x: float = float(spec.lanes[lane])+side*rail;var id := "lane_%s_%s"%[lane,_tag(side)]
			kit.block_span(id+"_sole",Vector3(x-.075,0,from),Vector3(x+.075,.006,stop+.30),"foundation","floor")
			kit.span(id,Vector3(x-.035,.006,from),Vector3(x+.035,TREAD,stop-.06),"metal",id+"_sole")
			# The rail's end: a braced stop with a rubber face for the cart.
			kit.span(id+"_stop",Vector3(x-.085,.006,stop+.055),Vector3(x+.085,.27,stop+.12),"frame",id+"_sole")
			kit.block_span(id+"_buffer",Vector3(x-.05,.12,stop+.008),Vector3(x+.05,.22,stop+.055),"pad",id+"_stop")
			kit.stripes(id+"_end",Vector3(x,.062,stop+.0535),Vector3(.08,0,0),Vector3(0,-.045,0),.06,id+"_stop")
			kit.gusset(id+"_brace",Vector3(x,.006,stop+.12),Vector3.BACK,Vector3.UP,.16,.20,.03,"frame",id+"_sole")
	# Table lever ③: from its post's own duct to a junction box, then flush under
	# the table to the slot's drive.
	var post: Vector3 = RigPanel.TABLE_POST;var edge: float = float(spec.table.z[0])
	kit.span("table_duct",Vector3(post.x-.07,.003,post.z+.66),Vector3(post.x+.07,.016,edge-.30),"deck","floor")
	for z: float in [post.z+.80,edge-.95,edge-.42]:
		for d: float in [-.05,.05]:kit.block("table_duct_screw",Vector3(post.x+d,.0175,z),Vector3(.014,.003,.014),"metal","table_duct")
	kit.span("table_junction",Vector3(post.x-.13,.003,edge-.30),Vector3(post.x+.13,.075,edge-.08),"foundation","floor")
	kit.block_span("table_cover",Vector3(post.x-.07,0,edge-.08),Vector3(post.x+.07,BED,SLOTS_Z[0]-.12),"foundation","floor")

func _multi(parent: Node3D, title: String, mesh: Mesh, count: int) -> MultiMeshInstance3D:
	var out := MultiMeshInstance3D.new();out.name = title;parent.add_child(out)
	var links := MultiMesh.new();links.transform_format = MultiMesh.TRANSFORM_3D
	links.mesh = mesh;links.instance_count = count;out.multimesh = links
	return out

# Carriage and fork ----------------------------------------------------------
## Local: x from the lane's centre, y from the spindle axis, z the world's.
func _carriage() -> void:
	var t: Dictionary = spec.tailstock
	var a: float = t.legs[0];var z0: float = t.z[0];var z1: float = t.z[1];var zc := (z0+z1)/2
	carriage = _node("Carriage");carriage.position.x = x0
	kit.begin(carriage,"carriage")
	kit.span("carriage_beam",Vector3(-a+.06,-.16,zc-.13),Vector3(a-.06,.16,zc+.05),"moving","carriage_end_w")
	for y: float in [-.175,.175]:
		kit.span("carriage_plate",Vector3(-a+.06,y-.015,zc-.20),Vector3(a-.06,y+.015,zc+.09),"moving","carriage_beam")
	for x: float in [-1.0,-.6,.6,1.0]:kit.block("carriage_rib",Vector3(x,0,zc-.16),Vector3(.022,.32,.06),"moving","carriage_beam")
	for side in [-1,1]:
		var s := _tag(side)
		# The end plate carries a shoe on each guide and the nut round the screw,
		# cut away over and under the nut so its bronze shows.
		_s("carriage_end_"+s,0,side,Vector2(a-.07,a-.02),Vector2(-.13,.13),Vector2(z0+.105,z1-.105),"moving","carriage_nut_"+s)
		for z: Vector2 in [Vector2(z0+.105,zc-.125),Vector2(zc+.125,z1-.105)]:
			_s("carriage_stile_"+s,0,side,Vector2(a-.07,a-.02),Vector2(-.28,.28),z,"moving","carriage_end_"+s)
		_s("carriage_block_"+s,0,side,Vector2(a-.22,a-.07),Vector2(-.16,.16),Vector2(zc-.24,zc+.07),"moving","carriage_end_"+s)
		for z: float in [zc-.24]:
			for y: float in [-.11,0,.11]:
				for x: float in [a-.18,a-.11]:kit.bolt(Vector3(side*x,y,z),Vector3.FORWARD,1.3)
		for k in 2:
			var z := Vector2(z0+.105,z0+.165) if k == 0 else Vector2(z1-.165,z1-.105)
			for y: float in [-.19,.19]:_s("carriage_shoe_"+s,0,side,Vector2(a-.02,a+.13),Vector2(y-.07,y+.07),z,"grip","carriage_stile_"+s)
		_s("carriage_nut_"+s,0,side,Vector2(a-.02,a+.165),Vector2(-.11,.11),Vector2(zc-.10,zc+.10),"moving","lead_screw_"+s)
		var sx: float = side*float(SCREW.x)
		# The bronze nut's flange on each face of its block, and its long barrel
		# below, where it is seen from the floor.
		for y: Vector2 in [Vector2(.11,.15),Vector2(-.15,-.11)]:kit.tube("carriage_bronze_"+s,Vector3(sx,y.x,zc),Vector3(sx,y.y,zc),.10,"bronze","carriage_nut_"+s,16)
		for y: Vector2 in [Vector2(.15,.24),Vector2(-.36,-.15)]:kit.tube("carriage_barrel_"+s,Vector3(sx,y.x,zc),Vector3(sx,y.y,zc),.09,"bronze","carriage_bronze_"+s,16)
	# The spindle housing, its slewing ring and the roll drive on top.
	kit.box("spindle_housing",Vector3(0,0,zc-.04),Vector3(.74,.56,.30),"moving","carriage_beam",Basis.IDENTITY,.02)
	kit.span("spindle_back",Vector3(-.26,-.20,zc-.215),Vector3(.26,.20,zc-.19),"frame","spindle_housing")
	for x: float in [-.21,.21]:
		for y: float in [-.15,.15]:kit.bolt(Vector3(x,y,zc-.215),Vector3.FORWARD,1.6)
	kit.tube("spindle_ring",Vector3(0,0,zc+.11),Vector3(0,0,zc+.165),.27,"grip","spindle_housing",24)
	kit.box("roll_gearbox",Vector3(.46,.265,zc-.04),Vector3(.20,.15,.22),"frame","carriage_plate",Basis.IDENTITY,.01)
	kit.tube("roll_motor",Vector3(.56,.275,zc-.04),Vector3(.88,.275,zc-.04),.07,"foundation","roll_gearbox",12)
	kit.tube("roll_motor_cowl",Vector3(.82,.275,zc-.04),Vector3(.89,.275,zc-.04),.082,"frame","roll_motor",12)
	# The chain's moving end: an arm round the right leg's flange.
	_s("chain_arm",0,1,Vector2(a-.065,a-.022),Vector2(-.04,.04),Vector2(z0-.075,z0+.105),"moving","carriage_end_e")
	_s("chain_tow",0,1,Vector2(a-.065,CHAIN.moving+.02),Vector2(-.04,.04),Vector2(z0-.075,z0-.018),"moving","chain_arm")
	kit.polyline("chain_hose",[Vector3(a-.075,.03,z0-.05),Vector3(1.10,.06,zc-.23),Vector3(.40,.06,zc-.23)],.012,"pad","chain_arm")
	kit.finish()
	chain = _multi(root,"CarriageChain",Kit.painted(Kit.plain_box(CHAIN.link),"grip"),int(CHAIN.count))
	chain.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_face()

## The faceplate and both sleeves roll with the spindle. Its frame at roll 0 is
## the carriage's.
func _face() -> void:
	var t: Dictionary = spec.tailstock;var f: Dictionary = t.face
	var sole: float = float(spec.home_z)-float(spec.holder.trunnion.y)
	var front: float = sole-float(t.arm_length)+.05;var end: float = front+float(t.sleeve)
	var hx: float = f.half_x;var hy: float = f.half_y;var zb: float = front-float(f.depth)
	var ax: float = t.arm[0];var bx: float = t.arm[1];var h: float = t.arm_half
	face = _node("Face",carriage)
	kit.begin(face,"face")
	kit.tube("face_rotor",Vector3(0,0,zb-.035),Vector3(0,0,zb+.10),.235,"metal","spindle_ring",24)
	var cut := .09
	kit.prism("face_plate",PackedVector2Array([Vector2(-hx+cut,-hy),Vector2(hx-cut,-hy),Vector2(hx,-hy+cut),Vector2(hx,hy-cut),Vector2(hx-cut,hy),Vector2(-hx+cut,hy),Vector2(-hx,hy-cut),Vector2(-hx,-hy+cut)]),
		Transform3D(Basis.IDENTITY,Vector3(0,0,front-.05)),.10,"moving","face_rotor")
	for y: float in [-.15,.15]:kit.block("face_rib",Vector3(0,y,zb+.05),Vector3(hx*2-.24,.03,.10),"moving","face_plate")
	for x: float in [-.95,-.55,.55,.95]:kit.block("face_rib",Vector3(x,0,zb+.05),Vector3(.03,.27,.10),"moving","face_plate")
	for k in 8:
		var turn := TAU*(k+.5)/8
		kit.bolt(Vector3(cos(turn)*.19,sin(turn)*.19,front),Vector3.BACK,1.5)
	kit.fitting("face_valve","valve_block",Transform3D(Basis(Vector3.RIGHT,Vector3.BACK,Vector3.DOWN),Vector3(.008,.01,front)),"face_plate")
	for side in [-1,1]:
		var s := _tag(side)
		# The sleeve: a channel open outward, where the clamp's handle runs on
		# the slide's follower plate between two lips.
		_s("sleeve_web_"+s,0,side,Vector2(ax,ax+.02),Vector2(-h,h),Vector2(front,end),"moving","face_plate")
		for y: float in [-1.0,1.0]:
			_s("sleeve_flange_"+s,0,side,Vector2(ax,bx),Vector2(minf(y*h,y*(h-.018)),maxf(y*h,y*(h-.018))),Vector2(front,end),"moving","face_plate")
			_s("sleeve_collar_"+s,0,side,Vector2(ax-.022,bx),Vector2(minf(y*h,y*(h+.028)),maxf(y*h,y*(h+.028))),Vector2(end-.10,end),"moving","sleeve_flange_"+s)
			_s("sleeve_wiper_"+s,0,side,Vector2(ax+.022,bx-.022),Vector2(minf(y*(h-.018),y*(h-.019)),maxf(y*(h-.018),y*(h-.019))),Vector2(end-.05,end),"bronze","sleeve_flange_"+s,true)
			kit.gusset("sleeve_gusset_"+s,Vector3(side*(ax+.05),y*h,front),Vector3.BACK,Vector3(0,y,0),.26,.10,.022,"moving","face_plate")
		_s("sleeve_collar_"+s,0,side,Vector2(ax-.022,ax),Vector2(-h,h),Vector2(end-.10,end),"moving","sleeve_web_"+s)
		for z: float in [end-.075,end-.025]:kit.bolt(Vector3(side*(bx-.05),h+.028,z),Vector3.UP,.9)
		kit.gusset("sleeve_gusset_"+s,Vector3(side*ax,0,front),Vector3.BACK,Vector3(-side,0,0),.42,.17,.03,"moving","face_plate")
		_s("sleeve_feed_"+s,0,side,Vector2(ax-.075,ax-.022),Vector2(.045,.105),Vector2(front+.46,front+.56),"foundation","sleeve_feed_seat_"+s)
		_s("sleeve_feed_seat_"+s,0,side,Vector2(ax-.023,ax),Vector2(.055,.095),Vector2(front+.48,front+.54),"foundation","sleeve_web_"+s,true)
		for k in 2:
			var y := .062+k*.03
			kit.polyline("sleeve_hose%d_%s"%[k,s],[Vector3(side*.10,y,front+.05),Vector3(side*.20,y,front+.05),Vector3(side*(ax-.05),y,front+.20),Vector3(side*(ax-.05),y,front+.46)],.010,"pad","face_valve")
	slides = _node("Slides",face)
	kit.begin(slides,"slides")
	_tip = end
	for side in [-1,1]:
		var s := _tag(side);var body := "slide_"+s;var sh: float = t.slide_half
		_s(body,0,side,Vector2(ax+.024,bx-.024),Vector2(-sh+.003,sh-.003),Vector2(end-float(t.sleeve)+.006,end-SLOT-.05),"moving","sleeve_flange_"+s)
		# The handle's follower fills the sleeve's open side at the slide's tail.
		_s("slide_follower_"+s,0,side,Vector2(bx-.024,bx),Vector2(-sh+.002,sh-.002),Vector2(end-float(t.sleeve)+.006,end-float(t.sleeve)+.115),"moving",body)
		# The tip: machined steel, slotted from the end over the lug pin.
		var root_id := "slide_tip_"+s
		_s(root_id,0,side,Vector2(ax+.022,bx-.022),Vector2(-sh,sh),Vector2(end-SLOT-.05,end-SLOT),"metal",body)
		_s("slide_cheek_"+s,0,side,Vector2(ax+.115,bx-.022),Vector2(-sh,sh),Vector2(end-SLOT,end),"metal",root_id)
		for y: float in [-1.0,1.0]:_s("slide_prong_"+s,0,side,Vector2(ax+.022,ax+.115),Vector2(minf(y*.066,y*sh),maxf(y*.066,y*sh)),Vector2(end-SLOT,end),"metal",root_id)
		for y: float in [-.05,.05]:kit.bolt(Vector3(side*(bx-.022),y,end-.10),Vector3(side,0,0),1.1)
	kit.finish()
	latches = _multi(slides,"LatchBolts",Kit.painted(Kit.plain_box(Vector3(.075,.05,.034)),"chrome"),2)
	latches.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

# Table ----------------------------------------------------------------------
## Local: x from the table's centre, y and z the world's.
func _table() -> void:
	var t: Dictionary = spec.table;var w: float = t.half_width;var z0: float = t.z[0];var z1: float = float(t.z[1])+TABLE_PAST
	var top: float = t.thickness
	table = _node("Table")
	kit.begin(table,"table")
	# Its yellow edge; the foot rig's guide ends lie in the two gaps in front.
	var gap: Vector2 = Vector2(.53,.71)
	for x: Vector2 in [Vector2(-w,-gap.y),Vector2(-gap.x,gap.x),Vector2(gap.y,w)]:
		kit.block_span("table_edge_s",Vector3(x.x,UNDERSIDE,z0),Vector3(x.y,.0135,z0+.06),"moving","floor")
		kit.block_span("table_front",Vector3(maxf(x.x,-w+.06),UNDERSIDE,z0+.06),Vector3(minf(x.y,w-.06),top,z0+.52),"deck","floor")
	kit.block_span("table_edge_n",Vector3(-w,UNDERSIDE,z1-.06),Vector3(w,.0135,z1),"moving","floor")
	for side in [-1,1]:_s("table_edge_"+_tag(side),0,side,Vector2(w-.06,w),Vector2(UNDERSIDE,.0135),Vector2(z0+.06,z1-.06),"moving","floor",true)
	kit.block_span("table_base",Vector3(-w+.06,UNDERSIDE,z0+.52),Vector3(w-.06,.008,z1-.06),"foundation","floor")
	var cols := [-w+.06,-1.0,1.0,w-.06];var rows := [z0+.525,z0+2.5,z0+4.5,z0+6.5,z1-.06]
	for i in 3:
		for k in 4:
			kit.block_span("table_deck%d%d"%[i,k],Vector3(cols[i]+.004,.008,rows[k]+.004),Vector3(cols[i+1]-.004,top,rows[k+1]-.004),"deck","table_base")
			for x: float in [cols[i]+.05,cols[i+1]-.05]:kit.block("table_screw",Vector3(x,top+.001,rows[k]+.05),Vector3(.022,.002,.022),"metal","table_deck%d%d"%[i,k])
	# The cart's rails, from its stop at the foot end to the lanes'.
	var b: Dictionary = spec.holder.bogie
	var from: float = float(spec.home_z)+float(b.wheel.z[0])-.30
	for side in [-1,1]:
		var x: float = side*float(b.wheel.x)
		kit.span("table_rail_"+_tag(side),Vector3(x-.035,top,from),Vector3(x+.035,TREAD,z1),"metal","table_deck%d1"%(0 if side < 0 else 2))
		kit.span("table_rail_stop_"+_tag(side),Vector3(x-.06,top,from-.07),Vector3(x+.06,.075,from),"frame","table_deck%d0"%(0 if side < 0 else 2))
	# Leg cart lever ⑤: its conduit along the edge to a junction box.
	var post: Vector3 = RigPanel.CART_POST
	kit.span("cart_junction",Vector3(post.x-.54,top,z1-.17),Vector3(post.x-.36,.09,z1-.03),"foundation","table_deck23")
	for d: float in [-.018,.018]:kit.tube("cart_conduit",Vector3(post.x-.36,.034,z1-.10+d),Vector3(post.x-.12,.034,z1-.10+d),.013,"pad","cart_junction")

# Walkways -------------------------------------------------------------------
## One walkway on the table: a deck on two telescoping rams with its sliding
## leaf, its steep stair and the two drop bars (the deck's end bar and the
## stair-head bar), both closed whenever the deck is off LOW, so the stair
## never leads into air. `segments`: the leaf's z runs.
func _walkway(side: int, segments: Array) -> void:
	var g: Dictionary = spec.galleries
	var title := _title(side)
	var d0: float = g.deck[0];var d1: float = g.deck[1];var z0: float = g.z[0];var z1: float = g.z[1]
	var off := Kit.TUBE+.012
	var deck := _node(title+"Deck",table);var leaf := _node("Leaf",deck);var edge := _node("WorkEdge",leaf)
	walkways[side].merge({"deck":deck,"leaf":leaf,"work_edge":edge,"stages":[],"low":float(g.heights[1]),"high":float(g.heights[2]),"side":side})
	# The deck (y 0 at the walking surface): plates over the leaf's pocket, a
	# 300 mm girder outside for the 5.3 m between the rams.
	kit.begin(deck,title+"_deck")
	var gird := title+"_girder";var pocket := -Kit.PLATE
	kit.span(gird,Vector3(minf(side*(d1-.1),side*d1),pocket-.30,z0),Vector3(maxf(side*(d1-.1),side*d1),pocket,z1),"moving",title+"_ram_head0")
	_s(title+"_runner",0,side,Vector2(d1-.027,d1),Vector2(pocket,-.012),Vector2(z0,z1),"moving",gird,true)
	_s(title+"_inner",0,side,Vector2(d0,d0+.075),Vector2(pocket-Kit.BEAM,pocket),Vector2(z0,z1),"moving",title+"_cross0")
	var plates := 4
	for k in plates:_s(title+"_plate",0,side,Vector2(d0,d1),Vector2(-.012,0),Vector2(lerpf(z0,z1,float(k)/plates)+(.003 if k > 0 else 0.0),lerpf(z0,z1,float(k+1)/plates)),"deck",title+"_runner")
	# Solid packers where the leaf is cut back over the struts' fold.
	var at := z0
	for seg: Vector2 in segments+[Vector2(z1,z1)]:
		if seg.x-at > .03:_s(title+"_packer",0,side,Vector2(d0,d1-.027),Vector2(pocket,-.012),Vector2(at,seg.x-.006),"moving",title+"_inner",true)
		at = seg.y+.006
	var bays := 5
	for k in bays+1:
		var z := lerpf(z0+.035,z1-.035,float(k)/bays);var wide: bool = k == 0 or k == bays
		_s("%s_cross%d"%[title,k],0,side,Vector2(d0 if wide else d0+.075,d1 if wide else d1-.1),Vector2(pocket-.12,pocket),Vector2(z-.035,z+.035),"moving",gird)
	var rx := Vector2(g.tower_x[0],d1-.1)
	for k in g.towers.size():
		var tz: Array = g.towers[k]
		_s("%s_bolster%d"%[title,k],0,side,rx,Vector2(pocket-.30,pocket),Vector2(tz[0],tz[1]),"moving",gird)
		_s("%s_ram_head%d"%[title,k],0,side,Vector2(g.tower_x[0],d1),Vector2(-.37,pocket-.30),Vector2(tz[0],tz[1]),"moving","%s_ram%d_stage2"%[title,k])
		for x: float in [rx.x+.05,d1-.05]:
			for z: float in [float(tz[0])+.05,float(tz[1])-.05]:kit.bolt(Vector3(side*x,-.37,z),Vector3.DOWN,1.3)
	# Rails to B6: outer edge, head end, a knee rail at the inner foot corner
	# (the rolled calf passes over it), its end post the end bar's rest.
	kit.rail_run(title+"_outer",Vector3(side*(d1+off),0,z0+.04),Vector3(side*(d1+off),0,z1+off),0.0,Vector3(-side,0,0),"moving",gird,"moving")
	kit.rail_run(title+"_head",Vector3(side*d0,0,z1+off),Vector3(side*(d1+off),0,z1+off),0.0,Vector3(0,0,-1),"moving","%s_cross%d"%[title,bays],"moving")
	var stair_x: float = g.stair.x[0]
	var rest: float = Kit.STAIR_RAIL_TOP-.06-Kit.TUBE*1.2
	for p: Array in [[d0+.03,.50],[stair_x,rest-.012]]:
		kit.tube(title+"_knee_post",Vector3(side*p[0],0,z0+.04),Vector3(side*p[0],p[1],z0+.04),Kit.TUBE,"moving",title+"_plate")
		kit.block(title+"_knee_foot",Vector3(side*p[0],.006,z0+.04),Vector3(.10,.012,.07),"moving",title+"_plate")
	kit.block(title+"_bar_rest",Vector3(side*stair_x,rest-.006,z0+.04),Vector3(.07,.012,.07),"pad",title+"_knee_post")
	kit.tube(title+"_knee",Vector3(side*(d0+.03),.476,z0+.04),Vector3(side*stair_x,.476,z0+.04),Kit.TUBE,"moving",title+"_knee_post")
	kit.block(title+"_nosing_stair",Vector3(side*(stair_x+d1)/2,-.0194,z0+.024),Vector3(d1-stair_x,.042,.052),"moving",title+"_plate")
	# The walkway lever's block, bolted down under its gate box, and its hoses
	# out through the girder and along to both rams.
	var seat: Array = RigPanel.WALKWAY_SEAT[side]
	var lx: float = side*RigPanel.WALKWAY_LEVER.x+float(seat[0]);var lz: float = RigPanel.WALKWAY_LEVER.z+float(seat[1])
	kit.span(title+"_lever_foot",Vector3(lx-.11,0,lz-.10),Vector3(lx+.11,.016,lz+.10),"foundation",title+"_plate")
	kit.span(title+"_lever_block",Vector3(lx-.079,.016,lz-.07),Vector3(lx+.079,float(seat[2]),lz+.07),"foundation",title+"_lever_foot")
	for dx: float in [-.092,.092]:
		for dz: float in [-.075,.075]:kit.bolt(Vector3(lx+dx,.016,lz+dz),Vector3.UP,.9)
	for z: float in [float(g.towers[0][1])+.10,float(g.towers[1][0])-.10]:
		_s(title+"_gland",0,side,Vector2(d1,d1+.045),Vector2(pocket-.27,pocket-.17),Vector2(z-.05,z+.05),"foundation",gird)
	for k in 2:
		var y := pocket-.20-k*.036
		kit.tube(title+"_hose%d"%k,Vector3(side*(d1+.022),y,float(g.towers[0][1])+.15),Vector3(side*(d1+.022),y,float(g.towers[1][0])-.15),.012,"pad",title+"_gland")
	for z: float in [13.6,14.8,16.0,17.0]:_s(title+"_hose_clip",0,side,Vector2(d1,d1+.038),Vector2(pocket-.258,pocket-.178),Vector2(z-.012,z+.012),"grip",gird,true)
	kit.finish()
	var end_pivot := Node3D.new();end_pivot.name = "EndBar"
	var axis := Vector3(side,0,0)
	end_pivot.transform = Transform3D(Basis(Vector3.UP.cross(axis),Vector3.UP,axis),Vector3(side*(d1+off),Kit.STAIR_RAIL_TOP-.06,z0+.04))
	end_pivot.set_meta("rest",end_pivot.transform)
	deck.add_child(end_pivot)
	kit.drop_bar(title+"_endbar",end_pivot,d1+off-stair_x,title+"_outer_post0")
	walkways[side].end_bar = end_pivot
	# The leaf slides in the pocket under the plates: a black bumper toward the
	# leg, a yellow lip on it, and at HIGH a toe board and a knee rail.
	kit.begin(leaf,title+"_leaf")
	for k in segments.size():
		var seg: Vector2 = segments[k];var id := "%s_leaf%d"%[title,k]
		_s(id,0,side,Vector2(.05,.795),Vector2(-.038,-.0145),seg,"deck",title+"_plate")
		_s(id+"_lip",0,side,Vector2(.012,.05),Vector2(-.0385,-.014),seg,"moving",id,true)
		_s(id+"_bumper",0,side,Vector2(0,.012),Vector2(-.0385,-.014),seg,"pad",id+"_lip",true)
	kit.begin(edge,title+"_edge")
	for k in segments.size():
		var seg: Vector2 = segments[k];var id := "%s_edge%d"%[title,k]
		_s(id+"_toe",0,side,Vector2(.012,.022),Vector2(-.014,.10),Vector2(seg.x+.02,seg.y-.02),"moving","%s_leaf%d_lip"%[title,k],true)
		var posts := maxi(1,ceili((seg.y-seg.x-.1)/Kit.POST_GAP-.001))
		for j in posts+1:
			var pz := lerpf(seg.x+.06,seg.y-.06,float(j)/posts)
			kit.tube(id+"_post",Vector3(side*.047,-.014,pz),Vector3(side*.047,.48,pz),Kit.TUBE,"moving","%s_leaf%d"%[title,k])
		kit.tube(id+"_rail",Vector3(side*.047,.476,seg.x+.036),Vector3(side*.047,.476,seg.y-.036),Kit.TUBE,"moving",id+"_post")
	kit.finish()
	# Both rams' stages move together: one node per stage.
	for j in [1,2]:
		var stage := _node("%sStage%d"%[title,j],table)
		kit.begin(stage,"%s_stage%d"%[title,j])
		var r: float = .122 if j == 1 else .092
		for k in g.towers.size():
			var c := _ram(side,k);var id := "%s_ram%d_stage%d"%[title,k,j]
			# The outer stage ends just under its collar's top face.
			kit.tube(id,c+Vector3(0,-1.02,0),c-Vector3(0,.002 if j == 1 else 0.0,0),r,"moving" if j == 1 else "chrome",("%s_ram%d_collar" if j == 1 else "%s_ram%d_stage1")%[title,k],16)
			if j == 1:kit.tube(id+"_collar",c+Vector3(0,-.035,0),c,r+.014,"grip",id,16)
		kit.finish()
		walkways[side].stages.append(stage)

static func _title(side: int) -> String:return "Gallery"+("L" if side < 0 else "R")

func _ram(side: int, k: int) -> Vector3:
	var g: Dictionary = spec.galleries;var tz: Array = g.towers[k]
	return Vector3(side*(float(g.tower_x[0])+float(g.tower_x[1]))/2,0,(float(tz[0])+float(tz[1]))/2)

## A walkway's parts that stay on the table, drawn with it: its ram sleeves on
## gusseted plates, the hoses between them and the stair.
func _table_walkway(side: int) -> void:
	var title := _title(side);var g: Dictionary = spec.galleries;var top: float = spec.table.thickness;var low: float = g.heights[1]
	for k in g.towers.size():
		var c := _ram(side,k);var id := "%s_ram%d"%[title,k]
		kit.span(id+"_base",c+Vector3(-.20,top,-.17 if k == 0 else -.20),c+Vector3(.20,top+.03,.20),"foundation","table_deck%d%d"%[0 if side < 0 else 2,0 if k == 0 else 3])
		for dx: float in [-.165,.165]:
			for dz: float in [-.135,.165]:kit.bolt(c+Vector3(dx,top+.03,dz),Vector3.UP,1.6)
		kit.tube(id+"_sleeve",c+Vector3(0,top+.03,0),c+Vector3(0,.98,0),.145,"frame",id+"_base",16)
		kit.tube(id+"_collar",c+Vector3(0,.98,0),c+Vector3(0,1.045,0),.165,"foundation",id+"_sleeve",16)
		for dir: Vector3 in [Vector3.RIGHT,Vector3.LEFT,Vector3.FORWARD,Vector3.BACK]:
			kit.gusset(id+"_gusset",c+dir*.138+Vector3(0,top+.03,0),dir,Vector3.UP,.055 if dir != Vector3.FORWARD else .03,.26,.018,"frame",id+"_base")
	for k in 2:
		var x := side*(float(g.tower_x[1])-.05-k*.04)
		kit.tube(title+"_ram_hose%d"%k,Vector3(x,top+.014,float(g.towers[0][1])-.01),Vector3(x,top+.014,float(g.towers[1][0])+.01),.012,"pad",title+"_ram0_base")
	for z: float in [13.5,15.0,16.5]:
		_s(title+"_ram_clip",0,side,Vector2(float(g.tower_x[1])-.115,float(g.tower_x[1])-.065+.04),Vector2(top,top+.03),Vector2(z-.012,z+.012),"grip","table_deck%d%d"%[0 if side < 0 else 2,1 if z < 14.0 else 2 if z < 16.6 else 3],true)
	# The stair (41 degrees, decision B14) over the owner's hidden ramp: slate
	# stringers, open treads with yellow nosings, ochre rails, its own top posts.
	var frame := Transform3D(Basis(Vector3.BACK,Vector3.UP,Vector3.LEFT),Vector3(side*(float(g.stair.x[0])+float(g.stair.x[1]))/2,0,g.stair.z[0]))
	var flight := kit.stair(title+"_stair",frame,{"run":float(g.stair.z[1])-float(g.stair.z[0]),"rise":low-top,"width":float(g.stair.x[1])-float(g.stair.x[0]),
		"risers":int(g.stair.get("risers",9)),"floor_y":top,"base":"host","rails":"rail","stringers":"frame","inside":true,"top":"posts","ramp":false,
		"head_bar":true,"bar_side":-side,"overrun":0.0})
	kit.drop_bar(title+"_headbar",flight.head_bar,float(flight.head_bar_length)-.058,flight.head_bar_carrier)
	walkways[side] = {"head_bar":flight.head_bar}

# Leg cart -------------------------------------------------------------------
## Local: x from its lane's centre, y the world's, z from its travel position.
func _cart() -> void:
	var b: Dictionary = spec.holder.bogie
	var m0: float = b.member[0];var m1: float = b.member[1];var foot: float = b.z[0];var hip: float = b.z[1];var top: float = b.y[1]
	var wx: float = b.wheel.x;var wheels: Array = b.wheel.z;var axle := TREAD+WHEEL
	cart = _node("LegCart")
	kit.begin(cart,"cart")
	for side in [-1,1]:
		var s := _tag(side);var member := "cart_member_"+s
		# A deep box between the wheels, its arms running on over them.
		_s(member,0,side,Vector2(m0,m1),Vector2(.08,top),Vector2(float(wheels[0])+.16,float(wheels[1])-.16),"moving","cart_arm_s_"+s)
		_s("cart_arm_s_"+s,0,side,Vector2(m0,m1),Vector2(.235,top),Vector2(foot,float(wheels[0])+.165),"moving","cart_cheek_s_"+s)
		_s("cart_arm_n_"+s,0,side,Vector2(m0,m1),Vector2(.235,top),Vector2(float(wheels[1])-.165,hip),"moving",member)
		for k in wheels.size():
			var wz: float = wheels[k];var w := "s_" if k == 0 else "n_"
			kit.tube("cart_wheel_"+w+s,Vector3(side*(wx-.035),axle,wz),Vector3(side*(wx+.035),axle,wz),WHEEL,"metal","host",20)
			kit.tube("cart_axle_"+w+s,Vector3(side*(wx-.095),axle,wz),Vector3(side*(wx+.095),axle,wz),.032,"metal","cart_wheel_"+w+s,10)
			for x: Vector2 in [Vector2(wx-.08,wx-.05),Vector2(wx+.05,wx+.08)]:
				_s("cart_cheek_"+w+s,0,side,x,Vector2(.06,.235),Vector2(wz-.11,wz+.11),"frame","cart_axle_"+w+s)
			_s("cart_sweep_"+w+s,0,side,Vector2(wx-.05,wx+.05),Vector2(.03,.10),Vector2(wz-.142,wz-.112) if k == 0 else Vector2(wz+.112,wz+.142),"pad","cart_cheek_"+w+s,true)
		# A gearmotor on each hip-end wheel, inboard of the side member.
		var dz: float = wheels[1]
		_s("cart_gearbox_"+s,0,side,Vector2(m0-.10,wx-.08),Vector2(.05,.30),Vector2(dz-.12,dz+.12),"frame","cart_cheek_n_"+s)
		kit.tube("cart_motor_"+s,Vector3(side*(m0-.10),.19,dz),Vector3(side*(m0-.42),.19,dz),.085,"foundation","cart_gearbox_"+s,14)
		for k in 4:kit.tube("cart_motor_fin_"+s,Vector3(side*(m0-.15-k*.05),.19,dz),Vector3(side*(m0-.165-k*.05),.19,dz),.10,"foundation","cart_motor_"+s,14)
		kit.tube("cart_motor_cowl_"+s,Vector3(side*(m0-.36),.19,dz),Vector3(side*(m0-.44),.19,dz),.104,"frame","cart_motor_"+s,14)
		for z: float in [dz-.08,dz+.08]:kit.bolt(Vector3(side*(m0-.03),.30,z),Vector3.UP,1.1)
		_cradles(side,member)
		_clamp_arm(side,foot,top)
	# The cross member at the hip end ties the sides; the foot end stays open
	# for the foot rig.
	var c: Array = b.cross
	kit.span("cart_cross",Vector3(-m0,b.cross_y[0]+.02,c[0]),Vector3(m0,b.cross_y[1],c[1]),"moving","cart_cross_end_w")
	for side in [-1,1]:
		var s := _tag(side)
		_s("cart_cross_end_"+s,0,side,Vector2(m0,m1),Vector2(b.cross_y[0]+.02,.235),Vector2(c[0],c[1]),"moving","cart_arm_n_"+s)
		_s("cart_cross_flange_"+s,0,side,Vector2(m0-.03,m0),Vector2(b.cross_y[0]+.02,top),Vector2(c[0]-.05,c[1]),"moving","cart_cross_end_"+s)
		kit.gusset("cart_gusset_"+s,Vector3(side*(m0-.03),float(b.cross_y[1]),(c[0]+c[1])/2),Vector3(-side,0,0),Vector3.UP,.24,.10,.03,"moving","cart_cross_flange_"+s)
		kit.gusset("cart_gusset_"+s,Vector3(side*(m0-.03),.20,c[0]),Vector3(-side,0,0),Vector3.FORWARD,.22,.05,.03,"moving","cart_cross_flange_"+s)
	kit.finish()

## Open-top cradles for each strongback's beam, lined in black.
func _cradles(side: int, member: String) -> void:
	var b: Dictionary = spec.holder.bogie;var beam: Array = spec.holder.beam[0]
	var s := _tag(side);var sole: float = -float(spec.holder.trunnion.y)
	var x0b: float = float(beam[0]);var x1b: float = float(beam[1]);var wall: float = b.wall
	for k in b.cradles.size():
		var z := Vector2(sole+float(b.cradles[k][0]),sole+float(b.cradles[k][1]));var seat := "cart_seat%d_%s"%[k,s]
		_s(seat,0,side,Vector2(x0b-wall,x1b+wall),Vector2(b.y[1],b.cradle_y[1]-.03),z,"moving",member)
		_s(seat+"_liner",0,side,Vector2(x0b+.004,x1b-.004),Vector2(b.cradle_y[1]-.03,b.cradle_y[1]-.001),Vector2(z.x+.01,z.y-.01),"pad",seat,true)
		for x: Array in [[Vector2(x0b-wall,x0b-.018),Vector2(x0b-.018,x0b-.002)],[Vector2(x1b+.018,x1b+wall),Vector2(x1b+.002,x1b+.018)]]:
			# The folded fork strut's head lies past the hip-end seat's inner wall.
			var end: float = z.y-(HEAD_GAP if k == b.cradles.size()-1 and x[0].x < x0b else 0.0)
			_s(seat+"_wall",0,side,x[0],Vector2(b.cradle_y[1]-.03,b.wall_top),Vector2(z.x,end),"moving",seat)
			_s(seat+"_wall_liner",0,side,x[1],Vector2(b.cradle_y[1]-.03,b.wall_top-.01),Vector2(z.x+.01,end-.01),"pad",seat+"_wall",true)
		for gz: float in [z.x+.04,z.y-.04]:
			kit.gusset(seat+"_gusset",Vector3(side*float(b.member[1]),float(b.y[1]),gz),Vector3(side,0,0),Vector3.DOWN,x1b+wall-float(b.member[1])-.01,.15,.022,"moving",seat)
			kit.gusset(seat+"_gusset",Vector3(side*float(b.member[0]),float(b.y[1]),gz),Vector3(-side,0,0),Vector3.DOWN,float(b.member[0])-x0b+wall-.01,.13,.022,"moving",seat)

## The clamp levers' cantilever off the cart's foot end: an end plate, an arm
## with a knee under it and the seat its valve block bolts to.
func _clamp_arm(side: int, foot: float, top: float) -> void:
	var s := _tag(side);var x: float = side*RigPanel.CLAMP_POST.x;var pz: float = RigPanel.CLAMP_POST.z
	var plate := "clamp_plate_"+s;var arm := "clamp_arm_"+s
	kit.span(plate,Vector3(x-.13,.10,foot-.022),Vector3(x+.13,top,foot),"frame","cart_arm_s_"+s)
	for dx: float in [-.10,.10]:
		for y: float in [.14,.26,.36]:kit.bolt(Vector3(x+dx,y,foot-.022),Vector3.FORWARD,1.2)
	kit.span(arm,Vector3(x-.06,top-.10,pz-.03),Vector3(x+.06,top,foot-.022),"frame",plate)
	kit.gusset("clamp_knee_"+s,Vector3(x,top-.10,foot-.022),Vector3.FORWARD,Vector3.DOWN,.42,.19,.03,"frame",arm)
	kit.span("clamp_seat_"+s,Vector3(x-.085,top,pz-.02),Vector3(x+.085,RigPanel.CLAMP_SEAT,pz+.165),"foundation",arm)
	kit.span("clamp_gland_"+s,Vector3(x-side*.06-.03,top-.09,foot-.30),Vector3(x-side*.06+.03,top-.01,foot-.20),"foundation",arm)
	for k in 2:
		var hx := x-side*.074;var y := top-.035-k*.032
		kit.polyline("clamp_hose%d_%s"%[k,s],[Vector3(hx,y,foot-.30),Vector3(hx,y,pz+.24),Vector3(x-side*.045,top+.075+k*.026,pz+.156)],.010,"pad","clamp_gland_"+s)

# Pose -----------------------------------------------------------------------
## Follow the solids: `records` as leg_cradle.gd geometry() makes them.
func pose(records: Array[Dictionary]) -> void:
	var at: Dictionary = {}
	for record in records:at[record.id] = record
	if not at.has("TransferTable"):return
	var g: Dictionary = spec.galleries
	var table_x: float = at.TransferTable.pose.origin.x
	_shift(table,Vector3(table_x,0,0))
	for side in walkways:
		var name := _title(side)
		var deck: Dictionary = at[name+"_Deck"]
		var inner: float = (at[name+"_Leaf_0"].pose.origin.x-table_x)*side-(float(g.deck[0])-float(g.leaf))/2
		_pose_walkway(walkways[side],deck.pose.origin.y+deck.size.y/2,inner)
	var member: Dictionary = at.CradleBogie_1;var b: Dictionary = spec.holder.bogie
	_shift(cart,Vector3(member.pose.origin.x-(float(b.member[0])+float(b.member[1]))/2,0,member.pose.origin.z-(float(b.z[0])+float(b.z[1]))/2))
	var axis: float = at.TailstockCarriage.pose.origin.y
	_shift(carriage,Vector3(x0,axis,0))
	# The spindle's frame lies along the lane; the drawing stands upright.
	var roll: Basis = (at.TailstockFace.pose.basis as Basis)*Basis(Vector3.RIGHT,-PI/2)
	if not face.basis.is_equal_approx(roll):face.basis = roll
	var arm: Dictionary = at.TailstockArm_1
	_shift(slides,Vector3(0,0,arm.pose.origin.z+arm.size.y/2-_tip))
	_pose_latches(at)
	if absf(axis-_axis) > .0002:
		_axis = axis
		_pose_screws(axis);_pose_chain(axis)

static func _shift(node: Node3D, to: Vector3) -> void:
	if not node.position.is_equal_approx(to):node.position = to

## Shut across the slots while a pallet's lug pins stand in them.
func _pose_latches(at: Dictionary) -> void:
	var pin: Dictionary = at.get("PalletPin_1",{});var tip: Dictionary = at.TailstockArm_1
	var shut := 0.0
	if not pin.is_empty() and not pin.hidden:
		var back: float = float(spec.tailstock.arm_length)-float(spec.tailstock.sleeve)-.05-float(spec.tailstock.quill.engaged)
		var seat: Vector3 = tip.pose*Vector3(0,tip.size.y/2+back,0)
		var along: Vector3 = (tip.pose.basis as Basis).y.normalized()
		var across: Vector3 = (tip.pose.basis as Basis).x.normalized()
		var gap: Vector3 = pin.pose.origin-seat
		var middle: float = float(spec.pallet.thickness)/2+.002
		shut = 1.0 if (gap-across*gap.dot(across)).distance_to(-along*middle) < .004 else 0.0
	if shut == _latched:return
	_latched = shut
	var t: Dictionary = spec.tailstock;var held: Array = []
	for k in 2:
		var side := -1 if k == 0 else 1
		var xf := Transform3D(Basis.IDENTITY,Vector3(side*lerpf(float(t.arm[0])+.1435,float(t.arm[0])+.08,shut),0,_tip-LATCH))
		latches.multimesh.set_instance_transform(k,xf)
		held.append({"id":"latch_bolt_"+_tag(side),"xf":xf,"size":Vector3(.075,.05,.034),"carried_by":"slide_cheek_"+_tag(side),"role":"chrome"})
	latches.set_meta("platform_kit_pieces",held)

func _pose_screws(axis: float) -> void:
	var held: Array = screws.get_meta("platform_kit_pieces")
	for k in 2:
		screws.multimesh.set_instance_transform(k,Transform3D(screw_turn(axis),held[k].xf.origin))

## A lead screw's turn with the carriage at `axis`: both have the same
## right-hand thread, which stays in the nut as it climbs. The mesh's axis is z.
static func screw_turn(axis: float) -> Basis:
	return Basis(Vector3.UP,-TAU*axis/float(SCREW.lead))*Basis(Vector3.RIGHT,-PI/2)

## The chain hangs in one loop between its anchor on the leg and the carriage.
func _pose_chain(axis: float) -> void:
	var tow := axis-.04
	var a: float = x0+float(CHAIN.fixed);var b: float = x0+float(CHAIN.moving);var r := (a-b)/2
	var z: float = float(spec.tailstock.z[0])+float(CHAIN.z)
	var top: float = CHAIN.top;var length: float = int(CHAIN.count)*float(CHAIN.pitch)
	var bottom := (top+tow+PI*r-length)/2
	for i in int(CHAIN.count):
		var s: float = (i+.5)*float(CHAIN.pitch);var at: Vector3;var turn := 0.0
		if s <= top-bottom:at = Vector3(a,top-s,z)
		elif s <= top-bottom+PI*r:
			turn = (s-(top-bottom))/r
			at = Vector3((a+b)/2+r*cos(turn),bottom-r*sin(turn),z)
		else:at = Vector3(b,bottom+(s-(top-bottom)-PI*r),z)
		chain.multimesh.set_instance_transform(i,Transform3D(Basis(Vector3.BACK,-turn),at))
	var w: Vector3 = CHAIN.link
	var held: Array = []
	for run: Array in [["chain_fixed",a,top,"chain_anchor"],["chain_moving",b,tow,"chain_loop"]]:
		held.append({"id":run[0],"xf":Transform3D(Basis.IDENTITY,Vector3(run[1],(float(run[2])+bottom)/2,z)),"size":Vector3(w.x,float(run[2])-bottom,w.z),"carried_by":run[3],"role":"grip"})
	held.append({"id":"chain_loop","xf":Transform3D(Basis.IDENTITY,Vector3((a+b)/2,bottom-r/2,z)),"size":Vector3(2*r+w.x,r+w.x,w.z),"carried_by":"chain_fixed","role":"grip"})
	chain.set_meta("platform_kit_pieces",held)

## A walkway from its deck's walking height and its leaf's inner edge.
static func _pose_walkway(nodes: Dictionary, deck: float, inner: float) -> void:
	_shift(nodes.deck,Vector3(0,deck,0))
	_shift(nodes.leaf,Vector3(float(nodes.side)*inner,0,0))
	var low: float = nodes.low;var high: float = nodes.high
	if nodes.work_edge.visible != (deck > low+.001):nodes.work_edge.visible = deck > low+.001
	# The stages share the stroke: the inner stage's head stays under the deck.
	var f := clampf((deck-low)/maxf(high-low,.001),0,1)
	_shift(nodes.stages[0],Vector3(0,lerpf(low-.41,high-1.26,f),0))
	_shift(nodes.stages[1],Vector3(0,deck-.37,0))
	# Both bars close as soon as the deck leaves its lowest working height.
	var raised := 1.0-clampf((deck-low-.02)/.08,0,1)
	PlatformKit.pose_bar(nodes.end_bar,raised);PlatformKit.pose_bar(nodes.head_bar,raised)

## What the ghost of a solid's next stop copies: the drawn part.
func drawn(member: String) -> Node3D:
	match member:
		"TailstockCarriage":return carriage
		"TailstockArm_-1":return slides
		"GalleryL_Deck":return walkways[-1].deck
		"GalleryR_Deck":return walkways[1].deck
	return null
