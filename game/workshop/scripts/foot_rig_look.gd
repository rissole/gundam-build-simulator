extends RefCounted
## The foot rig's structure and look (design/game/rig-redesign/foot.md, "Foot
## rig"; palette B13). Visual only: foot_carrier.gd keeps the mechanism, the
## collision boxes and the saved state, and calls pose() with where they stand.
## Every piece names what carries it, down to the floor (language B3), in every
## pose: rig_support_chain_test walks the chains parked, at handover,
## travelling and turned at the leg rig.
##
## Moving groups, one draw call each (tinted_kit.gd):
## - PitLiftDeck: the deck with rail stubs on four screws; it carries the
##   bogie, mast and cradle down into the pit (park).
## - Bogie: chassis on four flanged wheels in truck frames, drive at the rear.
##   Its middle is an open well: the mast's stages and the tilt cylinder pass
##   down through it, and the foot cradle's core prop rises through its front.
## - MastStage1-3: three sliding square stages sharing the lift's stroke; the
##   lift cylinder's barrel rides stage 1 and its rod hangs from stage 2.
## - GuidedSoleCradle (the carrier's own node): torque tube in the mast head's
##   bearings, side members, black sole pads and end stops, back-bolt housings.
## - TiltCylinder (kit GLB): from the mast head's hanger to the cradle's crank.
## - DragChain: one MultiMesh, from its tray beside the west guide to the bogie.
const Kit = preload("res://scripts/tinted_kit.gd")
const Layout = preload("res://scripts/hangar_layout.gd")
const CYLINDER = preload("res://assets/rig-kit/cylinder.glb")
const VALVE_BLOCK = preload("res://assets/rig-kit/valve_block.glb")

## Guides: centres from the route's centre line, section, where they end at the
## leg rig, and the sole plates' pitch.
const GAUGE := .62
const RAIL := Vector2(.08,.024)
const GUIDE_END := 10.7
const SOLE_PITCH := .6
## Bogie envelope (the carrier's collision box): width, height, length.
const BOGIE := Vector3(1.30,.28,1.4)
## The lowest any part between the wheels hangs over the floor.
const BELLY := .06
## Wheels: tread radius on the rail top, so the flange ends at the box's base.
const WHEEL := {"radius":.07,"flange":.082,"z":.48}
## Mast stages, outermost first: width, length, top over the rails' floor at
## HANDOVER, and the share of the lift's rise each stage takes.
const STAGES := [{"w":.20,"len":.70,"top":.09,"share":1.0/3},{"w":.16,"len":.74,"top":.125,"share":2.0/3},{"w":.12,"len":.74,"top":.16,"share":1.0}]
## The mast head: stage 3's top to the trunnion axis.
const HEAD := .10
## Tilt cylinder (kit cylinder, scaled): east of the mast, its base pin below
## the axis, the cradle's crank pin leading the axis by `lead` degrees.
const TILT := {"x":.21,"drop":.50,"crank":.10,"lead":35.0,"scale":.63}
## Pit lift: the deck's ends from dispatch and the pit edge, its top, the post
## rows and where the posts and screws stand from the centre line.
const DECK := {"rear":.78,"edge":.05,"top":.014,"half":.56,"rows":[6.45,7.12],"post":1.015,"screw":.925}
## Drag chain: tray centre from the centre line, tow point behind the bogie's
## centre, fixed end, links.
const CHAIN := {"x":-.88,"tow":.60,"fixed":7.75,"tray":[5.40,10.15],"bed":.018,"radius":.055,"link":Vector3(.07,.034,.078),"pitch":.09,"count":36}

var rig: Node3D
var x0 := 0.0
var bearing := Vector3.ZERO
## The trunnion axis over the rails' floor at HANDOVER, and the lift's stroke.
var axis_low := 0.0
var stroke := 0.0
var dispatch_z := 0.0
var pit_floor := 0.0
var statics: Node3D
var deck: Node3D
var bogie: Node3D
var stages: Array[Node3D] = []
var tilt_root: Node3D
var tilt_barrel: MeshInstance3D
var tilt_rod: MeshInstance3D
var crank := Vector3.ZERO
var chain: MultiMeshInstance3D
var _chain_key: Array = []

func build(carrier: Node3D) -> void:
	rig = carrier
	var spec: Dictionary = carrier.spec
	x0 = float(spec.source_pose.position[0])
	bearing = AssemblyRuntime.vec(spec.bearing)
	var low: Vector3 = carrier.support_frame(0.0,0.0,0.0)*bearing
	var high: Vector3 = carrier.support_frame(1.0,0.0,0.0)*bearing
	axis_low = low.y;stroke = high.y-low.y;dispatch_z = low.z
	var pit: Dictionary = Layout.layout().foot_jig.pit
	pit_floor = -float(pit.depth)+.025
	var kit := Kit.new()
	_statics(kit,pit,carrier.CONSOLE)
	_deck(kit,pit)
	_bogie(kit)
	_mast(kit)
	_cradle(kit,carrier.cradle,spec)
	kit.finish()
	_tilt()
	_chain()

func _node(title: String) -> Node3D:
	var node := Node3D.new();node.name = title;rig.add_child(node)
	return node

static func _side(side: int) -> String:return "w" if side < 0 else "e"

# Fixed structure ------------------------------------------------------------
## Floor guides on anchored sole plates, the floor band at the leg rig, the
## pit lift's posts and screws, the console's duct and the chain's tray.
func _statics(kit: Kit, pit: Dictionary, console: Dictionary) -> void:
	statics = _node("FootRigStructure")
	kit.begin(statics,"structure")
	var z0: float = pit.z[1];var z1 := GUIDE_END
	for side in [-1,1]:
		var x: float = x0+side*GAUGE;var id := "guide_"+_side(side)
		var z := z0+.20;var k := 0
		while z < z1-.05:
			var plate := "%s_sole%d"%[id,k]
			kit.block_span(plate,Vector3(x-.085,0,z-.06),Vector3(x+.085,.008,z+.06),"foundation","floor")
			for dx in [-.062,.062]:kit.block(id+"_anchor",Vector3(x+dx,.0115,z),Vector3(.02,.007,.02),"metal",plate)
			z += SOLE_PITCH;k += 1
		kit.box(id,Vector3(x,.004+(RAIL.y-.004)/2,(z0+z1)/2),Vector3(RAIL.x,RAIL.y-.004,z1-z0),"metal",id+"_sole0",Basis.IDENTITY,.003)
	# The bogie's stop at the leg rig: a striped band across the guides.
	kit.stripes("band_rig",Vector3(x0,.0046,10.05),Vector3(.80,0,0),Vector3(0,0,-.10),.10,"floor")
	# Pit lift: four posts beyond the clamp beams' ends, a screw beside each.
	for row in DECK.rows.size():
		var z: float = DECK.rows[row]
		for side in [-1,1]:
			var tag := "%d%s"%[row,_side(side)]
			var base: String = kit.base_plate("lift_base_"+tag,Vector3(x0+side*.95,pit_floor,z),.20)
			kit.span("lift_post_"+tag,Vector3(x0+side*(DECK.post-.06),pit_floor+.04,z-.06),Vector3(x0+side*(DECK.post+.06),-.03,z+.06),"foundation",base)
			kit.span("lift_gear_"+tag,Vector3(x0+side*(DECK.screw-.05),pit_floor+.04,z-.06),Vector3(x0+side*(DECK.screw+.05),pit_floor+.10,z+.06),"frame",base)
			kit.tube("lift_screw_"+tag,Vector3(x0+side*DECK.screw,pit_floor+.10,z),Vector3(x0+side*DECK.screw,-.04,z),.02,"metal","lift_gear_"+tag)
			kit.block_span("lift_head_"+tag,Vector3(x0+side*(DECK.screw-.03),-.065,z-.05),Vector3(x0+side*(DECK.post-.06),-.035,z+.05),"foundation","lift_post_"+tag)
	# Console services: a floor duct from the console's base to the chain's tray.
	var lo: Vector3 = console.min;var hi: Vector3 = console.max
	var cz: float = (lo.z+hi.z)/2;var turn := 12.75;var tray_x: float = x0+CHAIN.x
	var end_z: float = CHAIN.fixed+.09
	kit.span("duct_gland",Vector3(hi.x,.003,cz-.04),Vector3(hi.x+.06,.16,cz+.04),"foundation","floor")
	kit.span("duct_a",Vector3(hi.x+.06,.003,cz-.07),Vector3(turn-.10,.013,cz+.07),"deck","floor")
	kit.span("duct_corner_a",Vector3(turn-.10,.003,cz-.10),Vector3(turn+.10,.016,cz+.10),"foundation","floor")
	kit.span("duct_b",Vector3(turn-.07,.003,cz+.10),Vector3(turn+.07,.013,end_z-.10),"deck","floor")
	kit.span("duct_corner_b",Vector3(turn-.10,.003,end_z-.10),Vector3(turn+.10,.016,end_z+.10),"foundation","floor")
	kit.span("duct_c",Vector3(turn+.10,.003,end_z-.07),Vector3(tray_x-.065,.013,end_z+.07),"deck","floor")
	for at in [Vector3(hi.x+.30,0,cz),Vector3(turn-.35,0,cz),Vector3(turn,0,cz+.60),Vector3(turn,0,cz+1.30),Vector3(turn,0,end_z-.45)]:
		for d in [-.05,.05]:
			var off := Vector3(0,0,d) if at.z == cz else Vector3(d,0,0)
			kit.block("duct_screw",Vector3(at.x,.0145,at.z)+off,Vector3(.014,.003,.014),"metal","duct_a" if at.z == cz else "duct_b")
	# The chain's tray beside the west guide, and its fixed end's terminal box.
	var t0: float = CHAIN.tray[0];var t1: float = CHAIN.tray[1]
	var bed: float = CHAIN.bed
	kit.block_span("chain_tray",Vector3(tray_x-.065,0,t0),Vector3(tray_x+.065,bed,t1),"foundation","floor")
	for side in [-1,1]:kit.block_span("chain_lip",Vector3(tray_x+side*.053,bed,t0),Vector3(tray_x+side*.065,.062,t1),"frame","chain_tray")
	# Parked, the chain's end follows the bogie down through a slot in the tray.
	kit.block_span("chain_slot",Vector3(tray_x-.05,bed,dispatch_z+float(CHAIN.tow)-.33),Vector3(tray_x+.05,bed+.0015,dispatch_z+float(CHAIN.tow)+.09),"stripe","chain_tray")
	kit.span("chain_terminal",Vector3(tray_x-.05,bed,CHAIN.fixed+.01),Vector3(tray_x+.05,.10,CHAIN.fixed+.17),"frame","chain_tray")

# Pit lift deck --------------------------------------------------------------
## Local = world with the deck up. Side beams under the rail stubs, tied
## behind the bogie, behind the mast well and at the exit sill; arms reach
## the screws beyond the clamp beams' ends. The middle stays open for the
## mast, the tilt cylinder and the core prop.
func _deck(kit: Kit, pit: Dictionary) -> void:
	deck = _node("PitLiftDeck")
	kit.begin(deck,"deck")
	var z0: float = dispatch_z-DECK.rear;var z1: float = float(pit.z[1])-DECK.edge
	var well: float = dispatch_z+.22
	var top: float = DECK.top
	for side in [-1,1]:
		var s := _side(side);var beam := "deck_beam_"+s
		kit.span(beam,Vector3(x0+side*.50,-.25,z0),Vector3(x0+side*.68,0,z1),"moving","deck_arm_0"+s)
		kit.box("guide_"+s,Vector3(x0+side*GAUGE,RAIL.y/2,(z0+.05+z1)/2),Vector3(RAIL.x,RAIL.y,z1-z0-.05),"metal",beam,Basis.IDENTITY,.003)
		# End of the track: a stop block with a rubber face behind the bogie.
		kit.span("deck_stop_"+s,Vector3(x0+side*GAUGE-.04,RAIL.y,z0+.005),Vector3(x0+side*GAUGE+.04,.11,z0+.06),"moving","guide_"+s)
		kit.block_span("deck_stop_pad",Vector3(x0+side*GAUGE-.035,.04,z0+.06),Vector3(x0+side*GAUGE+.035,.10,z0+.07),"pad","deck_stop_"+s)
		kit.span("deck_strip_"+s,Vector3(x0+side*.40,.002,z0+.08),Vector3(x0+side*DECK.half,top,well),"deck",beam)
		# A yellow edge marks the deck out from the pit's own plate.
		kit.block_span("deck_edge",Vector3(x0+side*(DECK.half-.03),top,z0+.08),Vector3(x0+side*DECK.half,top+.001,z1),"moving","deck_strip_"+s)
		for row in DECK.rows.size():
			var z: float = DECK.rows[row];var tag := "%d%s"%[row,s]
			kit.span("deck_arm_"+tag,Vector3(x0+side*.68,-.22,z-.05),Vector3(x0+side*.90,-.08,z+.05),"moving","deck_shoe_"+tag)
			kit.span("deck_shoe_"+tag,Vector3(x0+side*.90,-.26,z-.08),Vector3(x0+side*.955,-.08,z+.08),"frame","lift_screw_"+tag)
	for tie in [[z0,z0+.08],[well,well+.08],[well+.55,well+.63],[z1-.08,z1]]:
		kit.span("deck_tie",Vector3(x0-.50,-.25,tie[0]),Vector3(x0+.50,-.05,tie[1]),"moving","deck_beam_w")
	# The pit's own striped band lies on the floor just beyond the sill.
	kit.span("deck_plate",Vector3(x0-DECK.half,.002,well),Vector3(x0+DECK.half,top,z1),"deck","deck_beam_w")
	kit.block_span("deck_edge",Vector3(x0-DECK.half+.03,top,z1-.03),Vector3(x0+DECK.half-.03,top+.001,z1),"moving","deck_plate")

# Bogie ----------------------------------------------------------------------
## Local: x from the centre line, y from the rails' floor, z from the mast.
func _bogie(kit: Kit) -> void:
	bogie = _node("FootRigBogie")
	kit.begin(bogie,"bogie")
	var hw: float = BOGIE.x/2;var hl: float = BOGIE.z/2
	var axle: float = RAIL.y+WHEEL.radius
	for side in [-1,1]:
		var s := _side(side)
		for end in [-1,1]:
			var tag := "%s%d"%[s,0 if end < 0 else 1]
			var z: float = end*WHEEL.z
			kit.tube("wheel_"+tag,Vector3(side*.58,axle,z),Vector3(side*.63,axle,z),WHEEL.radius,"metal","guide_"+s,12)
			kit.tube("flange_"+tag,Vector3(side*.565,axle,z),Vector3(side*.58,axle,z),WHEEL.flange,"metal","wheel_"+tag,12)
			kit.tube("axle_"+tag,Vector3(side*.545,axle,z),Vector3(side*hw,axle,z),.02,"metal","wheel_"+tag,6)
			# The inner cheek is the truck's plate; outside, a pedestal and a bearing
			# cap leave the wheel in view.
			kit.block("truck_"+tag,Vector3(side*.5525,.115,z),Vector3(.015,.11,.17),"moving","axle_"+tag)
			kit.block("truck_"+tag,Vector3(side*.6425,.13,z),Vector3(.015,.08,.06),"moving","axle_"+tag)
			kit.tube("axle_cap_"+tag,Vector3(side*.635,axle,z),Vector3(side*.655,axle,z),.034,"frame","axle_"+tag,8)
		kit.span("sill_"+s,Vector3(side*.545,.17,-hl+.08),Vector3(side*hw,.27,hl-.08),"moving","truck_%s0"%s)
	# Nothing under the frame hangs below the belly line: the bogie drives out
	# over the core prop's coaming.
	var belly: float = BELLY
	# End beams with striped faces (pinch faces) and rubber buffers.
	for end in [-1,1]:
		var beam := "end_beam_%d"%(0 if end < 0 else 1)
		kit.span(beam,Vector3(-hw,belly,end*(hl-.08)),Vector3(hw,.27,end*(hl-.02)),"moving","sill_w")
		kit.stripes("buffer_band",Vector3(0,.165,end*(hl-.019)),Vector3(end*hw*.97,0,0),Vector3(0,.095,0),.08,beam)
		for x in [-.42,.42]:kit.block("buffer",Vector3(x,.165,end*(hl-.01)),Vector3(.12,.10,.02),"pad",beam)
	# The bolster's two beams guide the mast's lowest stage between them.
	for side in [-1,1]:kit.span("bolster_hanger",Vector3(side*.525,belly,-.19),Vector3(side*.545,.27,.19),"moving","sill_"+_side(side))
	for end in [-1,1]:kit.span("bogie_bolster",Vector3(-.525,belly,end*.10),Vector3(.525,.17,end*.17),"moving","bolster_hanger")
	# Rear bay: floor pan, gearbox on the driven axle, motor, hydraulic tank,
	# valve block. The front bay stays open: the core prop comes up through it.
	var pan: float = belly+.015
	kit.span("bogie_pan",Vector3(-.545,belly,.17),Vector3(.545,pan,hl-.08),"frame","bogie_bolster")
	kit.span("drive_gearbox",Vector3(-.28,pan,WHEEL.z-.09),Vector3(-.12,.195,WHEEL.z+.09),"frame","bogie_pan")
	kit.tube("drive_motor",Vector3(-.12,.135,WHEEL.z),Vector3(.14,.135,WHEEL.z),.058,"foundation","drive_gearbox",10)
	kit.tube("drive_cowl",Vector3(.14,.135,WHEEL.z),Vector3(.175,.135,WHEEL.z),.06,"grip","drive_motor",10)
	kit.tube("drive_shaft",Vector3(-.58,axle,WHEEL.z),Vector3(.58,axle,WHEEL.z),.016,"metal","drive_gearbox",6)
	kit.fitting("valve_block",VALVE_BLOCK,Transform3D(Basis(Vector3.UP,-PI/2),Vector3(.44,pan,.31)),"bogie_pan")
	kit.box("tank",Vector3(-.42,belly+.0775,.40),Vector3(.20,.125,.36),"frame","bogie_pan",Basis.IDENTITY,.012)
	kit.tube("tank_cap",Vector3(-.42,belly+.14,.30),Vector3(-.42,belly+.165,.30),.03,"metal","tank",8)
	kit.block("tank_gauge",Vector3(-.318,belly+.08,.40),Vector3(.006,.09,.03),"chrome","tank")
	kit.tube("hose",Vector3(-.40,.15,hl-.091),Vector3(.44,.15,hl-.091),.011,"pad","end_beam_1",6)
	# The chain's tow arm reaches over the west guide to the tray.
	kit.span("tow_arm",Vector3(CHAIN.x-.045,.162,CHAIN.tow-.03),Vector3(-hw,.192,CHAIN.tow+.03),"moving","sill_w")

# Mast -----------------------------------------------------------------------
## Each stage's node is its collar's top. The lift cylinder's barrel is
## strapped to stage 1 and its rod hangs from a lug on stage 2. Stage 3
## carries the head: the trunnion bearings and the tilt cylinder's hanger.
func _mast(kit: Kit) -> void:
	var lift_x: float = -(float(STAGES[0].w)/2+.042)
	for k in STAGES.size():
		var stage: Dictionary = STAGES[k];var w: float = stage.w
		var node := _node("MastStage%d"%(k+1));stages.append(node)
		kit.begin(node,"mast%d"%(k+1))
		var id := "mast_stage%d"%(k+1)
		kit.box(id,Vector3(0,-float(stage.len)/2,0),Vector3(w,stage.len,w),"moving","bogie_bolster" if k==0 else "mast_stage%d"%k,Basis.IDENTITY,.006)
		kit.box(id+"_collar",Vector3(0,-.0175,0),Vector3(w+.03,.035,w+.03),"grip",id,Basis.IDENTITY,.004)
		match k:
			0:
				kit.tube("lift_barrel",Vector3(lift_x,-.69,0),Vector3(lift_x,-.04,0),.032,"frame","lift_strap")
				for y in [-.10,-.60]:kit.block("lift_strap",Vector3(lift_x+.012,y,0),Vector3(.085,.03,.08),"grip",id)
			1:
				kit.block("lift_lug",Vector3(lift_x+.012,-.0175,0),Vector3(.085,.035,.05),"moving",id+"_collar")
				kit.tube("lift_rod",Vector3(lift_x,-.715,0),Vector3(lift_x,-.035,0),.016,"chrome","lift_lug")
			2:
				kit.span("mast_head",Vector3(-.125,0,-.09),Vector3(.125,.03,.09),"moving",id)
				for side in [-1,1]:kit.span("mast_cheek",Vector3(side*.085,.015,-.085),Vector3(side*.125,HEAD+.085,.085),"moving","mast_head")
				# The tilt cylinder's hanger: a bar down the mast's east side to a shelf.
				var s: float = TILT.scale;var base_y: float = HEAD-float(TILT.drop)
				kit.span("tilt_hanger",Vector3(.125,base_y-.083,-.03),Vector3(.155,HEAD,.03),"moving","mast_cheek")
				kit.span("tilt_shelf",Vector3(.125,base_y-.1*s-.02,-.05),Vector3(float(TILT.x)+.065,base_y-.1*s,.05),"moving","tilt_hanger")
				kit.fitting("tilt_base",CYLINDER,Transform3D(Basis.from_scale(Vector3.ONE*s),Vector3(TILT.x,base_y,0)),"tilt_shelf",["BaseClevis"])

# Cradle ---------------------------------------------------------------------
## In the support's frame (the carrier's GuidedSoleCradle node): a torque tube
## on the trunnion axis, a side member under each sole pad, the heel stops on
## risers, a rear tie with the two back-bolt housings, and the tilt crank.
func _cradle(kit: Kit, node: Node3D, spec: Dictionary) -> void:
	kit.begin(node,"cradle")
	var pad: Vector3 = AssemblyRuntime.vec(spec.sole_pad_size)
	kit.tube("cradle_tube",bearing+Vector3(-BOGIE.x/2,0,0),bearing+Vector3(BOGIE.x/2,0,0),.07,"moving","mast_cheek",12)
	for contact in spec.contacts:
		var at: Vector3 = AssemblyRuntime.vec(contact)
		var s := _side(int(signf(at.x)));var member := "cradle_side_"+s
		var seat: float = at.y-pad.y
		kit.span(member,Vector3(at.x-pad.x/2,seat-.03,at.z-pad.z/2-.02),Vector3(at.x+pad.x/2,seat,at.z+pad.z/2+.16),"moving","cradle_tube")
		kit.span("cradle_web_"+s,Vector3(at.x-.02,seat-.12,at.z-pad.z/2+.05),Vector3(at.x+.02,seat-.03,at.z+pad.z/2+.09),"moving",member)
		kit.box("sole_pad",at-Vector3(0,pad.y/2,0),pad,"pad",member,Basis.IDENTITY,.006)
	var stop: Vector3 = AssemblyRuntime.vec(spec.end_stop.size)
	for center in spec.end_stop.centers:
		var at: Vector3 = AssemblyRuntime.vec(center)
		var s := _side(int(signf(at.x)))
		var base: float = at.y-stop.y/2
		kit.span("stop_riser_"+s,Vector3(at.x-stop.x/2,base-pad.y,at.z-.07),Vector3(at.x+stop.x/2,base,at.z+.05),"moving","cradle_side_"+s)
		kit.block("end_stop",at,stop,"pad","stop_riser_"+s)
		kit.block_span("stop_back",Vector3(at.x-stop.x/2,base,at.z+stop.z/2),Vector3(at.x+stop.x/2,base+stop.y-.02,at.z+.05),"moving","stop_riser_"+s)
	var seat_y: float = float(spec.contacts[0][1])-pad.y
	var tie_z: float = bearing.z+.31
	kit.span("cradle_tie",Vector3(-.34,seat_y-.06,tie_z-.04),Vector3(.34,seat_y,tie_z+.04),"moving","cradle_side_w")
	for side in [-1,1]:
		kit.span("bolt_housing",Vector3(side*.22-.05,seat_y-.15,tie_z-.06),Vector3(side*.22+.05,seat_y-.06,tie_z+.06),"frame","cradle_tie")
		kit.tube("back_bolt",Vector3(side*.22,seat_y-.18,tie_z),Vector3(side*.22,seat_y+pad.y,tie_z),.018,"metal","bolt_housing")
	# The crank the tilt cylinder's rod pins to, beside the mast.
	var lead := deg_to_rad(float(TILT.lead))
	var arm := Vector3(0,-cos(lead),-sin(lead))
	crank = bearing+Vector3(TILT.x,0,0)+arm*float(TILT.crank)
	for dx in [-.024,.024]:
		kit.block("tilt_crank",bearing+Vector3(TILT.x+dx,0,0)+arm*.055,Vector3(.008,.16,.05),"moving","cradle_tube",Basis(Vector3.RIGHT,-PI+lead))

# Tilt cylinder --------------------------------------------------------------
## The kit cylinder's barrel pivots on its base pin (on stage 3's hanger) and
## its rod's eye follows the cradle's crank: two draw calls.
func _tilt() -> void:
	tilt_root = Node3D.new();tilt_root.name = "TiltCylinder";stages[2].add_child(tilt_root)
	tilt_root.transform = Transform3D(Basis.from_scale(Vector3.ONE*float(TILT.scale)),Vector3(TILT.x,HEAD-float(TILT.drop),0))
	tilt_barrel = Kit.fused(CYLINDER,"Barrel");tilt_root.add_child(tilt_barrel)
	tilt_rod = Kit.fused(CYLINDER,"Rod");tilt_barrel.add_child(tilt_rod)
	_declare(tilt_barrel,"tilt_barrel","tilt_base")
	_declare(tilt_rod,"tilt_rod","tilt_barrel")

## One piece for a fused kit node: its mesh bounds, in its own frame.
static func _declare(node: MeshInstance3D, id: String, carried_by: String) -> void:
	var bounds: AABB = node.mesh.get_aabb()
	node.set_meta("platform_kit_pieces",[{"id":id,"xf":Transform3D(Basis.IDENTITY,bounds.get_center()),"size":bounds.size,"carried_by":carried_by,"role":"frame"}])

# Drag chain -----------------------------------------------------------------
func _chain() -> void:
	chain = MultiMeshInstance3D.new();chain.name = "DragChain";rig.add_child(chain)
	var links := MultiMesh.new();links.transform_format = MultiMesh.TRANSFORM_3D
	links.mesh = Kit.tinted(Kit.plain_box(CHAIN.link),0,"grip");links.instance_count = int(CHAIN.count)
	chain.multimesh = links;chain.material_override = Kit.rig_material()
	chain.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

## The chain's path for the tow point at `tow_z`, `drop` below the floor: the
## lower run lies in the tray from the fixed end, loops over, and the upper
## run comes back to the tow arm. Parked, the upper run hangs down the pit.
func _pose_chain(tow_z: float, drop: float) -> void:
	var key := [snappedf(tow_z,.0005),snappedf(drop,.0005)]
	if key == _chain_key:return
	_chain_key = key
	var r: float = CHAIN.radius;var pitch: float = CHAIN.pitch;var count: int = CHAIN.count
	var x: float = x0+CHAIN.x;var fixed: float = CHAIN.fixed
	var y0: float = float(CHAIN.bed)+float(CHAIN.link.y)/2;var y1: float = y0+2*r
	var straight: float = count*pitch-PI*r
	# Flat, the two runs share what the loop leaves; hanging, the upper run is
	# the hypotenuse down to the tow arm.
	var upper: float = (straight-(fixed-tow_z))/2
	var reach: float = upper
	if drop > .0005:reach = clampf(upper-drop*drop/(4*upper),.02,upper)
	var turn: float = tow_z-reach
	var lower: float = fixed-turn
	var top := Vector3(x,y1,turn);var tow := Vector3(x,y1-drop,tow_z)
	var hang: float = top.distance_to(tow)
	var along: Vector3 = (tow-top)/hang
	var links: MultiMesh = chain.multimesh
	for i in count:
		var s: float = (i+.5)*pitch
		var at: Vector3;var tangent: Vector3
		if s <= lower:
			at = Vector3(x,y0,fixed-s);tangent = Vector3.FORWARD
		elif s <= lower+PI*r:
			var a: float = (s-lower)/r
			at = Vector3(x,y0+r-r*cos(a),turn-r*sin(a));tangent = Vector3(0,sin(a),-cos(a))
		else:
			at = top+along*minf(s-lower-PI*r,hang);tangent = along
		var up := Vector3.RIGHT.cross(tangent)
		links.set_instance_transform(i,Transform3D(Basis(Vector3.RIGHT,-up,tangent),at))
	var mid := (top+tow)/2
	chain.set_meta("platform_kit_pieces",[
		{"id":"chain_lower","xf":Transform3D(Basis.IDENTITY,Vector3(x,y0,(fixed+turn)/2)),"size":Vector3(CHAIN.link.x,CHAIN.link.y,lower),"carried_by":"chain_tray","role":"grip"},
		{"id":"chain_loop","xf":Transform3D(Basis.IDENTITY,Vector3(x,y0+r,turn-r/2)),"size":Vector3(CHAIN.link.x,2*r+float(CHAIN.link.y),r+float(CHAIN.link.y)),"carried_by":"chain_lower","role":"grip"},
		{"id":"chain_upper","xf":Transform3D(Basis(Vector3.RIGHT,Vector3.RIGHT.cross(along)*-1.0,along),mid),"size":Vector3(CHAIN.link.x,CHAIN.link.y,hang),"carried_by":"chain_loop","role":"grip"}])

# Pose -----------------------------------------------------------------------
## Follow the mechanism: `frame` is the support's frame (the cradle's
## transform), `sink` how far the pit lift is down.
func pose(frame: Transform3D, sink: float) -> void:
	var axis: Vector3 = frame*bearing
	deck.position = Vector3(0,-sink,0)
	bogie.position = Vector3(axis.x,-sink,axis.z)
	var rise: float = maxf(0.0,axis.y+sink-axis_low)
	for k in stages.size():
		stages[k].position = Vector3(axis.x,-sink+float(STAGES[k].top)+rise*float(STAGES[k].share),axis.z)
	# The tilt cylinder aims its rod at the crank pin and takes up the length.
	var reach: Vector3 = frame*crank-tilt_root.global_position
	var scale: float = TILT.scale
	tilt_barrel.rotation.x = atan2(reach.y,-reach.z)
	tilt_rod.position.z = -clampf(Vector2(reach.y,reach.z).length()/scale,.66,.91)
	_pose_chain(axis.z+float(CHAIN.tow),sink)
