extends RefCounted
## The foot rig's structure and look (design/game/rig-redesign/foot.md, "Foot
## rig"; palette B13). Visual only: foot_carrier.gd keeps the mechanism, the
## collision boxes and the saved state, and calls pose() with where they stand.
## Every piece names what carries it, down to the floor (language B3), in every
## pose: rig_support_chain_test walks the chains parked, at handover,
## travelling and turned at the leg rig.
##
## Moving groups, one draw call each (rig_builder.gd):
## - PitLiftDeck: the deck with rail stubs on four screws; it carries the
##   bogie, mast and cradle down into the pit (park).
## - FootRigBogie: side sills on four flanged wheels, plated over from the
##   mast back, with the drive, tank and valve block on the rear plate. The
##   front bay stays open: the foot cradle's core prop rises through it.
## - MastStage1-3: three sliding square stages that come out in turn, the
##   heaviest first, a third of the lift's stroke each; the lift cylinder's
##   barrel rides stage 1 and its rod hangs from stage 2.
## - GuidedSoleCradle (the carrier's own node): torque tube in the mast head's
##   bearings, side members, black sole pads and end stops, back-bolt housings,
##   and the shaft its hand ring turns it by, out over the bogie's east side.
## - TiltCylinder (kit GLB): from the mast head's hanger to the cradle's crank.
## - DragChain: one MultiMesh, from its tray beside the west guide to the bogie.
##
## Sizes come from the layout (the bogie's envelope, the pit, the route, the
## foot cradle's clamp beams, the control post); the constants below are this
## drawing's own sections and offsets, none of them a place in the hangar.
const Kit = preload("res://scripts/rig_builder.gd")
const Layout = preload("res://scripts/hangar_layout.gd")
const Station = preload("res://scripts/leg_station_look.gd")
const RigKit = preload("res://scripts/rig_kit.gd")

## Guides: centres from the route's centre line, section, the sole plates'
## pitch, and how far they run past the bogie's front at the leg rig.
const GAUGE := .62
const RAIL := Vector2(.08,.024)
const SOLE_PITCH := .6
const GUIDE_PAST := .17
## The floor band at the leg rig: its centre past the bogie's front buffer at
## the seat, its half width along the route and its reach either side.
const BAND := {"past":.24,"half":.10,"reach":.80}
## The lowest any part between the wheels hangs over the floor.
const BELLY := .06
## The bogie's side plates stand this far in from its sides. Its top plating:
## top and thickness. The plating stays under the turned cradle's heel stops
## at LOW (0.13 over the rails' floor).
const SIDE := .12
const PLATE := {"top":.125,"thick":.015}
## Wheels: tread radius on the rail top, so the flange ends at the box's base.
const WHEEL := {"radius":.07,"flange":.082,"z":.48}
## Mast stages, outermost first: width, length, top over the rails' floor at
## HANDOVER, the share of the lift's stroke it has risen by when it reaches its
## own stop, and how far its top band stands proud (stage 1 slides in the
## bogie's guide).
const STAGES := [{"w":.30,"len":.66,"top":.09,"share":1.0/3,"lip":.003},{"w":.24,"len":.69,"top":.125,"share":2.0/3,"lip":.015},{"w":.18,"len":.72,"top":.16,"share":1.0,"lip":.015}]
## The mast head: stage 3's top to the trunnion axis.
const HEAD := .10
## Lift cylinder, west of the mast: its axis out from stage 1's face, barrel
## and rod radius, barrel length.
const LIFT := {"gap":.095,"barrel":.05,"rod":.028,"len":.61}
## Tilt cylinder (kit cylinder, scaled): east of the mast, its base pin below
## the axis, the cradle's crank pin leading the axis by `lead` degrees. Crank,
## lead and scale together keep the rod a centimetre off the torque tube at
## 90 degrees and its travel inside the kit cylinder's stroke.
const TILT := {"x":.28,"drop":.50,"crank":.11,"lead":20.0,"scale":.6025}
## The cradle's tie and back-bolt housings, toward the toe from the axis:
## behind the core prop's pad, and over the mast head once turned.
const TIE := .23
## Pit lift: the deck's ends from dispatch and the pit edge, its top, the post
## rows (past the clamp beams' ends, short of the pit's edge) and where the
## posts and screws stand from the centre line.
const DECK := {"rear":.78,"edge":.05,"top":.014,"half":.56,"rows":[.25,-.13],"post":1.015,"screw":.925}
## Drag chain: tray centre from the centre line (clear of the west guide's
## sole plates), tow point behind the bogie's centre, fixed end past the pit's
## edge, links.
const CHAIN := {"x":-.78,"tow":.60,"past":.50,"bed":.018,"radius":.055,"link":Vector3(.07,.034,.078),"pitch":.09,"count":36}
## The cradle's ring shaft: radius, and the bogie's sill cut down to clear it
## when the mast is home (half the notch's length, its floor).
const SHAFT := {"radius":.032,"notch":.07,"floor":.21}
## The control post, from its own middle: column (half section, top), foot
## plate, and the board the drive lever's valve block bolts to.
const POST := {"half":.04,"top":1.0,"foot":Vector2(.11,.075),"board":.02}
## Hose pairs on the bogie's plating: radius and spacing.
const HOSE := {"radius":.009,"pitch":.024}

var rig: Node3D
var x0 := 0.0
var bearing := Vector3.ZERO
## The bogie's envelope (the layout's `foot_carrier.bogie`, also the
## carrier's collision box): width, height, length.
var body := Vector3.ZERO
## The trunnion axis over the rails' floor at HANDOVER, and the lift's stroke.
var axis_low := 0.0
var stroke := 0.0
var dispatch_z := 0.0
var pit_floor := 0.0
## The pit lift's post rows and the chain's fixed end, along the route.
var rows: Array = []
var chain_fixed := 0.0
var statics: Node3D
## The guides' last half metre: cut at the leg rig's table's foot edge, it lies
## on the table and indexes with it. `_ends`: from, to, the first sole's datum.
var guide_ends: Node3D
var _ends := Vector3.ZERO
var deck: Node3D
var bogie: Node3D
var stages: Array[Node3D] = []
var tilt_root: Node3D
var tilt_barrel: MeshInstance3D
var tilt_rod: MeshInstance3D
## The drawn cradle, a child of the carrier's cradle node (its swept solids),
## and its pieces' corners from the trunnion axis, in the support's frame.
var cradle_look: Node3D
var cradle_reach := PackedVector3Array()
## How many of the mast's lower stages have come up against their stops.
var out := 0
var _turned := Basis()
var _deepest := -1.0
var crank := Vector3.ZERO
var chain: MultiMeshInstance3D
var _chain_key: Array = []

func build(carrier: Node3D) -> void:
	rig = carrier
	var spec: Dictionary = carrier.spec
	x0 = float(spec.source_pose.position[0])
	bearing = AssemblyRuntime.vec(spec.bearing)
	body = AssemblyRuntime.vec(spec.bogie)
	var low: Vector3 = carrier.support_frame(0.0,0.0,0.0)*bearing
	var high: Vector3 = carrier.support_frame(1.0,0.0,0.0)*bearing
	axis_low = low.y;stroke = high.y-low.y;dispatch_z = low.z
	var jig: Dictionary = Layout.layout().foot_jig
	var pit: Dictionary = jig.pit
	pit_floor = -float(pit.depth)+.025
	rows = [float(jig.beams.z[1])+float(DECK.rows[0]),float(pit.z[1])+float(DECK.rows[1])]
	chain_fixed = float(pit.z[1])+float(CHAIN.past)
	var kit := Kit.new()
	_statics(kit,carrier,pit)
	guide_ends = _node("GuideEnds")
	kit.begin(guide_ends,"guide_ends")
	_guides(kit,_ends.x,_ends.y,_ends.z,Station.UNDERSIDE)
	_deck(kit,pit)
	_bogie(kit)
	_mast(kit)
	_post(kit,carrier)
	_cradle(kit,carrier.cradle,spec)
	kit.finish()
	for piece in cradle_look.get_meta("platform_kit_pieces"):
		# The crank works in the plating's opening for the tilt cylinder.
		if piece.id == "tilt_crank":continue
		for k in 8:
			var corner := Vector3(piece.size.x if k&1 else -piece.size.x,piece.size.y if k&2 else -piece.size.y,piece.size.z if k&4 else -piece.size.z)/2
			cradle_reach.append(piece.xf*corner-bearing)
	_tilt()
	_chain()

func _node(title: String) -> Node3D:
	var node := Node3D.new();node.name = title;rig.add_child(node)
	return node

static func _side(side: int) -> String:return "w" if side < 0 else "e"

# Fixed structure ------------------------------------------------------------
## Floor guides on anchored sole plates, the floor band at the leg rig, the
## pit lift's posts and screws, and the chain's tray.
func _statics(kit: Kit, carrier: Node3D, pit: Dictionary) -> void:
	statics = _node("FootRigStructure")
	kit.begin(statics,"structure")
	# Where the bogie stands at the leg rig, and at the seat once turned.
	var last: float = carrier.spec.route.size()-1
	var rig_z: float = (carrier.support_frame(last-1,0.0,0.0)*bearing).z
	var seat_z: float = (carrier.support_frame(last,0.0,0.0)*bearing).z
	var z0: float = pit.z[1];var z1: float = rig_z+body.z/2+GUIDE_PAST
	_guides(kit,z0,Layout.layout().workshop.rail.table.z[0],z0)
	_ends = Vector3(Layout.layout().workshop.rail.table.z[0],z1,z0)
	# The bogie's stop at the leg rig: a striped band across the guides.
	var band_z: float = seat_z+body.z/2+float(BAND.past)
	kit.stripes("band_rig",Vector3(x0,.0046,band_z),Vector3(BAND.reach,0,0),Vector3(0,0,-float(BAND.half)),.10,"floor","marking")
	# Pit lift: four posts beyond the clamp beams' ends, a screw beside each.
	for row in rows.size():
		var z: float = rows[row]
		for side in [-1,1]:
			var tag := "%d%s"%[row,_side(side)]
			var base: String = kit.base_plate("lift_base_"+tag,Vector3(x0+side*.95,pit_floor,z),.20)
			kit.span("lift_post_"+tag,Vector3(x0+side*(DECK.post-.06),pit_floor+.04,z-.06),Vector3(x0+side*(DECK.post+.06),-.03,z+.06),"foundation",base)
			kit.span("lift_gear_"+tag,Vector3(x0+side*(DECK.screw-.05),pit_floor+.04,z-.06),Vector3(x0+side*(DECK.screw+.05),pit_floor+.10,z+.06),"frame",base)
			kit.tube("lift_screw_"+tag,Vector3(x0+side*DECK.screw,pit_floor+.10,z),Vector3(x0+side*DECK.screw,-.04,z),.02,"metal","lift_gear_"+tag)
			kit.block_span("lift_head_"+tag,Vector3(x0+side*(DECK.screw-.03),-.065,z-.05),Vector3(x0+side*(DECK.post-.06),-.035,z+.05),"foundation","lift_post_"+tag)
	var tray_x: float = x0+CHAIN.x
	# The chain's tray beside the west guide, from where its loop lies with the
	# bogie at dispatch to the band's far edge, and its fixed end's terminal box.
	var tow0: float = dispatch_z+float(CHAIN.tow)
	var t0: float = tow0-_chain_upper(tow0)-float(CHAIN.radius)-.05;var t1: float = band_z+float(BAND.half)
	var bed: float = CHAIN.bed
	kit.block_span("chain_tray",Vector3(tray_x-.065,0,t0),Vector3(tray_x+.065,bed,t1),"foundation","floor")
	for side in [-1,1]:kit.block_span("chain_lip",Vector3(tray_x+side*.053,bed,t0),Vector3(tray_x+side*.065,.062,t1),"frame","chain_tray")
	# Parked, the chain's end follows the bogie down through a slot in the tray.
	kit.block_span("chain_slot",Vector3(tray_x-.05,bed,tow0-.33),Vector3(tray_x+.05,bed+.0015,tow0+.09),"stripe","chain_tray")
	kit.span("chain_terminal",Vector3(tray_x-.05,bed,chain_fixed+.01),Vector3(tray_x+.05,.10,chain_fixed+.17),"frame","chain_tray")

## Both guides from `from` to `to` on their sole plates, set out from `z0`. The
## ends on the table lie `lift` up, as it does, to pass over the table lever's duct.
func _guides(kit: Kit, from: float, to: float, z0: float, lift := 0.0) -> void:
	for side in [-1,1]:
		var x: float = x0+side*GAUGE;var id := "guide_"+_side(side);var held := ""
		var z := z0+.20;var k := 0
		while z < to-.05:
			if z-.06 > from:
				var plate := "%s_sole%d"%[id,k]
				if held.is_empty():held = plate
				kit.block_span(plate,Vector3(x-.085,lift,z-.06),Vector3(x+.085,.008,z+.06),"foundation","floor")
				for dx in [-.062,.062]:kit.block(id+"_anchor",Vector3(x+dx,.0115,z),Vector3(.02,.007,.02),"metal",plate)
			z += SOLE_PITCH;k += 1
		var low := maxf(.004,lift)
		kit.box(id,Vector3(x,(low+RAIL.y)/2,(from+to)/2),Vector3(RAIL.x,RAIL.y-low,to-from-.004),"metal",held,Basis.IDENTITY,.003)

# Control post ---------------------------------------------------------------
## The lift's buttons and the drive's lever on one column, bolted down against
## the leg rig's portal leg: a neck and a saddle plate carry the buttons' box,
## a board beside the column takes the lever's valve block, and one conduit
## runs from it down into the floor.
func _post(kit: Kit, carrier: Node3D) -> void:
	var node := _node("ControlPostLook")
	kit.begin(node,"post")
	var at: Vector3 = carrier.post_at();var half: float = POST.half;var foot: Vector2 = POST.foot
	kit.span("post_foot",at+Vector3(-foot.x,0,-foot.y),at+Vector3(foot.x,.018,foot.y),"foundation","floor")
	for x in [-1,1]:
		for z in [-1,1]:kit.bolt(at+Vector3(x*(foot.x-.028),.018,z*(foot.y-.025)),Vector3.UP)
	kit.span("post_column",at+Vector3(-half,.018,-half),at+Vector3(half,POST.top,half),"frame","post_foot")
	var box: Transform3D = carrier.buttons_frame()
	kit.box("post_neck",box*Vector3(at.x-box.origin.x,-.065,.0),Vector3(2*half,.09,.09),"frame","post_column",box.basis,.004)
	kit.box("post_saddle",box*Vector3(0,-.012,0),Vector3(.20,.024,.38),"foundation","post_neck",box.basis,.004)
	var lever: Vector3 = at+carrier.LEVER.at;var back: float = lever.z-RigKit.at("jog_lever_top","Lever").origin.z
	kit.span("post_board",Vector3(lever.x-.085,lever.y-.235,back-float(POST.board)),Vector3(at.x,lever.y-.025,back),"foundation","post_column")
	var rear: float = back-.01;var side: float = at.x-half-.014
	kit.polyline("post_conduit",[Vector3(lever.x+.05,lever.y-.225,rear),Vector3(lever.x+.05,lever.y-.32,rear),Vector3(side,lever.y-.42,rear),Vector3(side,.02,rear)],.012,"pad","post_board")

## The post's collision: column, valve block and buttons' box, closed back to
## the portal leg (the layout's `controls.body`). [{size, xf}], world.
func post_solids(carrier: Node3D) -> Array:
	var at: Vector3 = carrier.post_at();var body: Array = carrier.spec.controls.body
	var lo := Vector2(body[0][0],body[0][1]);var hi := Vector2(body[1][0],body[1][1])
	var span := func(a: Vector3, b: Vector3) -> Dictionary:return {"size":b-a,"xf":Transform3D(Basis.IDENTITY,(a+b)/2)}
	var lever: Vector3 = at+carrier.LEVER.at
	return [span.call(Vector3(at.x-.05,0,lo.y),Vector3(at.x+.05,POST.top,at.z+.05)),
		span.call(Vector3(lo.x,lever.y-.235,lo.y),Vector3(at.x,lever.y-.02,hi.y)),
		{"size":Vector3(.23,.07,.46),"xf":carrier.buttons_frame()*Transform3D(Basis.IDENTITY,Vector3(0,.035,0))}]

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
		for row in rows.size():
			var z: float = rows[row];var tag := "%d%s"%[row,s]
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
	var hw: float = body.x/2;var hl: float = body.z/2
	var inner: float = hw-SIDE
	var axle: float = RAIL.y+WHEEL.radius
	for side in [-1,1]:
		var s := _side(side)
		for end in [-1,1]:
			var tag := "%s%d"%[s,0 if end < 0 else 1]
			var z: float = end*WHEEL.z
			kit.tube("wheel_"+tag,Vector3(side*.58,axle,z),Vector3(side*.63,axle,z),WHEEL.radius,"metal","guide_"+s,12)
			kit.tube("flange_"+tag,Vector3(side*.565,axle,z),Vector3(side*.58,axle,z),WHEEL.flange,"metal","wheel_"+tag,12)
			kit.tube("axle_"+tag,Vector3(side*(inner+.03),axle,z),Vector3(side*hw,axle,z),.02,"metal","wheel_"+tag,6)
			# Outside, a pedestal and a bearing cap leave the wheel in view.
			kit.block("truck_"+tag,Vector3(side*.6425,.13,z),Vector3(.015,.08,.06),"moving","axle_"+tag)
			kit.tube("axle_cap_"+tag,Vector3(side*.635,axle,z),Vector3(side*.655,axle,z),.034,"frame","axle_"+tag,8)
		# The east sill is cut down for the cradle's ring shaft.
		var sill_top: float = .27 if side < 0 else SHAFT.floor
		kit.span("sill_"+s,Vector3(side*.545,.17,-hl+.08),Vector3(side*hw,sill_top,hl-.08),"moving","truck_%s0"%s)
		if side > 0:
			for end in [-1,1]:kit.span("sill_cap",Vector3(.545,sill_top,end*float(SHAFT.notch)),Vector3(hw,.27,end*(hl-.08)),"moving","sill_e")
		# Under the sill: a side plate inside the wheels, a skirt between them.
		kit.span("side_plate_"+s,Vector3(side*inner,BELLY,-hl+.08),Vector3(side*(inner+.03),.17,hl-.08),"moving","sill_"+s)
		kit.block_span("skirt_"+s,Vector3(side*(hw-.015),.035,-WHEEL.z+.11),Vector3(side*hw,.17,WHEEL.z-.11),"moving","sill_"+s)
	# Nothing under the frame hangs below the belly line: the bogie drives out
	# over the core prop's coaming.
	# End beams with striped faces (pinch faces) and rubber buffers.
	for end in [-1,1]:
		var beam := "end_beam_%d"%(0 if end < 0 else 1)
		kit.span(beam,Vector3(-hw,BELLY,end*(hl-.08)),Vector3(hw,.27,end*(hl-.02)),"moving","sill_w")
		kit.stripes("buffer_band",Vector3(0,.165,end*(hl-.019)),Vector3(end*hw*.97,0,0),Vector3(0,.095,0),.08,beam)
		for x in [-.42,.42]:kit.block("buffer",Vector3(x,.165,end*(hl-.01)),Vector3(.12,.10,.02),"pad",beam)
	# The bolster's two beams guide the mast's lowest stage between them.
	var top: float = PLATE.top;var under: float = top-float(PLATE.thick)
	var slot: float = float(STAGES[0].w)/2+.005;var rear: float = slot+.085
	for end in [-1,1]:kit.span("bogie_bolster",Vector3(-inner,BELLY,end*slot),Vector3(inner,top,end*rear),"moving","side_plate_w")
	# The mast's slot is plated over round the stage, the lift cylinder and the
	# tilt cylinder's hanger, with a pan under it: nothing shows the stages
	# going on down.
	var lift_x: float = -(float(STAGES[0].w)/2+float(LIFT.gap))
	var lift_w: float = lift_x-float(LIFT.barrel)-.015;var lift_h: float = float(LIFT.barrel)+.02
	var tilt_e: float = float(TILT.x)+.08
	kit.block_span("bogie_pan",Vector3(-inner,BELLY,-slot),Vector3(inner,BELLY+.01,slot),"frame","bogie_bolster")
	for cover in [[-inner,lift_w,-slot,slot],[lift_w,-slot,-slot,-lift_h],[lift_w,-slot,lift_h,slot],[slot,tilt_e,-slot,-.10],[slot,tilt_e,.07,slot],[tilt_e,inner,-slot,slot]]:
		kit.block_span("slot_cover",Vector3(cover[0],under,cover[2]),Vector3(cover[1],top,cover[3]),"moving","bogie_bolster")
	# The stage's guide collar on the plating, open to the lift cylinder's lug.
	var ring: float = slot+.035;var ring_top: float = top+.033
	for end in [-1,1]:
		kit.span("mast_guide",Vector3(-ring,top,end*slot),Vector3(ring,ring_top,end*ring),"grip","bogie_bolster")
		for x in [-.13,.13]:kit.gusset("mast_guide_gusset",Vector3(x,top,end*ring),Vector3(0,0,end),Vector3.UP,.04,.03,.012,"moving","mast_guide")
		kit.span("mast_guide_w",Vector3(-ring,top,end*lift_h),Vector3(-slot,ring_top,end*slot),"grip","mast_guide")
	kit.span("mast_guide_e",Vector3(slot,top,-slot),Vector3(ring,ring_top,slot),"grip","mast_guide")
	# Rear bay, plated: the drive on the driven axle with the valve block on
	# top and the hydraulic tank beside it, all between the cradle's side
	# members, whose heel ends swing down either side at the leg rig. The front
	# bay stays open: the core prop comes up through it.
	kit.span("rear_cover",Vector3(-inner,under,rear),Vector3(inner,top,hl-.08),"moving","bogie_bolster")
	var mz: float = WHEEL.z;var motor_y: float = top+.06;var box_top: float = top+.125
	kit.span("drive_gearbox",Vector3(-.28,under,mz-.09),Vector3(-.12,box_top,mz+.09),"frame","rear_cover")
	kit.tube("drive_motor",Vector3(-.12,motor_y,mz),Vector3(.14,motor_y,mz),.058,"foundation","drive_gearbox",10)
	kit.tube("drive_cowl",Vector3(.14,motor_y,mz),Vector3(.175,motor_y,mz),.06,"grip","drive_motor",10)
	for x in [-.05,.07]:kit.block_span("drive_foot",Vector3(x-.02,top,mz-.07),Vector3(x+.02,motor_y-.04,mz+.07),"frame","rear_cover")
	kit.box("tank",Vector3(.255,top+.05,mz+.005),Vector3(.13,.10,.23),"frame","rear_cover",Basis.IDENTITY,.012)
	kit.tube("tank_cap",Vector3(.255,top+.10,mz+.07),Vector3(.255,top+.125,mz+.07),.03,"metal","tank",8)
	kit.block("tank_gauge",Vector3(.255,top+.055,mz-.113),Vector3(.03,.05,.006),"chrome","tank")
	# The valve block's ports face the mast, flush over the gearbox's front.
	var valve := Vector3(-.17,box_top,mz-.02)
	kit.fitting("valve_block","valve_block",Transform3D(Basis(Vector3.UP,PI),valve),"drive_gearbox")
	# Hose pairs from its ports down the gearbox's front and along the plating,
	# clipped, to a bulkhead beside each cylinder (language B3 rule 6). The
	# lift pair runs straight on; the tilt pair crosses to the east, the hose
	# that turns first taking the outside of each bend.
	var r: float = HOSE.radius;var pitch: float = HOSE.pitch;var y: float = top+r
	var port_y: float = box_top+.07;var face_z: float = valve.z-.086-r
	var to_z: float = lift_h+.07
	var tilt_x: float = float(TILT.x)+.015
	for k in 2:
		var lift: float = lift_x+(k-.5)*pitch
		kit.polyline("hose_lift%d"%k,[Vector3(lift,port_y,face_z),Vector3(lift,y,face_z),Vector3(lift,y,to_z)],r,"pad","valve_block")
		var drop: float = valve.x+k*pitch;var cross: float = face_z-.049+k*pitch;var east: float = tilt_x+k*pitch
		kit.polyline("hose_tilt%d"%k,[Vector3(drop,port_y,face_z),Vector3(drop,y,face_z),Vector3(drop,y,cross),Vector3(east,y,cross),Vector3(east,y,to_z)],r,"pad","valve_block")
	var clamp := Vector3(pitch+4*r,2*r+.004,.02)
	kit.block_span("hose_clip",Vector3(lift_x-pitch,top+.085,face_z-r),Vector3(valve.x+2*pitch,top+.105,mz-.09),"metal","drive_gearbox")
	for clip in [[lift_x,rear-.02,true],[lift_x,rear+.07,true],[.0,face_z-.037,false],[.17,face_z-.037,false],[tilt_x+pitch/2,rear-.02,true]]:
		var across := clamp if clip[2] else Vector3(clamp.z,clamp.y,clamp.x)
		kit.block("hose_clip",Vector3(clip[0],top+across.y/2,clip[1]),across,"metal","rear_cover" if clip[1] > rear else "bogie_bolster")
	kit.block_span("hose_bulkhead",Vector3(tilt_x-.015,top,to_z-.05),Vector3(tilt_x+pitch+.015,top+.03,to_z),"grip","slot_cover")
	kit.block_span("hose_bulkhead",Vector3(lift_x-.03,top,to_z-.05),Vector3(lift_x+.03,top+.03,to_z),"grip","slot_cover")
	# The chain's tow bracket, out over the west guide to the tray.
	var tow: float = CHAIN.tow
	kit.span("tow_bracket",Vector3(CHAIN.x-.045,.162,tow-.03),Vector3(-hw,.192,tow+.03),"moving","sill_w")
	kit.gusset("tow_gusset",Vector3(-hw,.192,tow),Vector3.LEFT,Vector3.UP,.10,.07,.012,"moving","tow_bracket")

# Mast -----------------------------------------------------------------------
## Each stage's node is its top. The lift cylinder's barrel is strapped to
## stage 1 and its rod hangs from a lug on stage 2. Stage 3 carries the head:
## the trunnion bearings and the tilt cylinder's hanger.
func _mast(kit: Kit) -> void:
	var lift_x: float = -(float(STAGES[0].w)/2+float(LIFT.gap))
	var bore: float = LIFT.barrel
	for k in STAGES.size():
		var stage: Dictionary = STAGES[k];var w: float = stage.w
		var node := _node("MastStage%d"%(k+1));stages.append(node)
		kit.begin(node,"mast%d"%(k+1))
		var id := "mast_stage%d"%(k+1)
		kit.box(id,Vector3(0,-float(stage.len)/2,0),Vector3(w,stage.len,w),"moving","bogie_bolster" if k==0 else "mast_stage%d"%k,Basis.IDENTITY,.008)
		kit.box(id+"_collar",Vector3(0,-.0175,0),Vector3(w+2*float(stage.lip),.035,w+2*float(stage.lip)),"grip",id,Basis.IDENTITY,.004)
		match k:
			0:
				kit.tube("lift_barrel",Vector3(lift_x,-float(LIFT.len),0),Vector3(lift_x,0,0),bore,"frame","lift_strap",10)
				kit.tube("lift_gland",Vector3(lift_x,-.035,0),Vector3(lift_x,.0,0),bore+.008,"grip","lift_barrel",10)
				for y in [-.12,-.52]:kit.block_span("lift_strap",Vector3(lift_x-bore-.008,y-.02,-bore-.008),Vector3(-w/2,y+.02,bore+.008),"grip",id)
			1:
				kit.block_span("lift_lug",Vector3(lift_x-.035,-.035,-.03),Vector3(-w/2,0,.03),"moving",id+"_collar")
				kit.tube("lift_rod",Vector3(lift_x,-float(LIFT.len)-.035,0),Vector3(lift_x,-.035,0),LIFT.rod,"chrome","lift_lug")
			2:
				# The head plate reaches east as the ear the tilt hanger bolts under.
				var ear: float = float(TILT.x)-.055
				kit.span("mast_head",Vector3(-.15,0,-.11),Vector3(ear,.03,.11),"moving",id)
				for side in [-1,1]:
					kit.span("mast_cheek",Vector3(side*.10,.015,-.085),Vector3(side*.14,HEAD+.085,.085),"moving","mast_head")
					kit.tube("mast_bearing",Vector3(side*.14,HEAD,0),Vector3(side*.152,HEAD,0),.084,"grip","mast_cheek",12)
				var s: float = TILT.scale;var base_y: float = HEAD-float(TILT.drop)
				kit.span("tilt_hanger",Vector3(ear-.03,base_y-.083,-.03),Vector3(ear,0,.03),"moving","mast_head")
				kit.span("tilt_shelf",Vector3(ear-.03,base_y-.1*s-.02,-.05),Vector3(float(TILT.x)+.065,base_y-.1*s,.05),"moving","tilt_hanger")
				kit.fitting("tilt_base","cylinder",Transform3D(Basis.from_scale(Vector3.ONE*s),Vector3(TILT.x,base_y,0)),"tilt_shelf",["BaseClevis"])

# Cradle ---------------------------------------------------------------------
## In the support's frame (the carrier's GuidedSoleCradle node): a torque tube
## on the trunnion axis between the bogie's side plates, a side member under
## each sole pad clamped to it, the heel stops on risers, a tie toward the toe
## with the two back-bolt housings, and the tilt crank. Turned, everything
## behind the axis hangs clear of the mast, either side of it.
func _cradle(kit: Kit, node: Node3D, spec: Dictionary) -> void:
	cradle_look = Node3D.new();cradle_look.name = "FootRigCradle";node.add_child(cradle_look)
	kit.begin(cradle_look,"cradle")
	var pad: Vector3 = AssemblyRuntime.vec(spec.sole_pad_size)
	var reach: float = body.x/2-SIDE-.01
	kit.tube("cradle_tube",bearing+Vector3(-reach,0,0),bearing+Vector3(reach,0,0),.07,"moving","mast_cheek",12)
	for side in [-1,1]:kit.tube("tube_cap",bearing+Vector3(side*(reach-.02),0,0),bearing+Vector3(side*reach,0,0),.076,"grip","cradle_tube",12)
	# The ring's shaft, out over the bogie's sill to the hub's flange.
	var ring_at: float = rig.RING_AT
	kit.tube("ring_shaft",bearing+Vector3(reach,0,0),bearing+Vector3(ring_at,0,0),SHAFT.radius,"metal","cradle_tube",10)
	kit.tube("ring_flange",bearing+Vector3(ring_at-.02,0,0),bearing+Vector3(ring_at,0,0),.055,"grip","ring_shaft",10)
	for contact in spec.contacts:
		var at: Vector3 = AssemblyRuntime.vec(contact)
		var s := _side(int(signf(at.x)));var member := "cradle_side_"+s
		var seat: float = at.y-pad.y
		kit.span(member,Vector3(at.x-pad.x/2,seat-.03,at.z-pad.z/2-.02),Vector3(at.x+pad.x/2,seat,at.z+pad.z/2+.16),"moving","cradle_tube")
		kit.span("cradle_web_"+s,Vector3(at.x-.02,seat-.12,at.z-pad.z/2+.05),Vector3(at.x+.02,seat-.03,at.z+pad.z/2+.09),"moving",member)
		# The member's clamp on the tube, gusseted to the web fore and aft.
		var clamp := "tube_clamp_"+s
		kit.span(clamp,Vector3(at.x-.045,bearing.y-.085,bearing.z-.085),Vector3(at.x+.045,seat-.03,bearing.z+.085),"moving","cradle_tube")
		for end in [-1,1]:
			kit.gusset("clamp_gusset",Vector3(at.x,seat-.12,bearing.z+end*.085),Vector3(0,0,end),Vector3.DOWN,.10,.035,.04,"moving",clamp)
			kit.block("clamp_bolt",Vector3(at.x+signf(at.x)*.047,bearing.y-.05,bearing.z+end*.055),Vector3(.006,.022,.022),"metal",clamp)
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
	var tie_z: float = bearing.z-TIE
	var tie_x: float = absf(float(spec.contacts[0][0]))-pad.x/2
	kit.span("cradle_tie",Vector3(-tie_x,seat_y-.06,tie_z-.04),Vector3(tie_x,seat_y,tie_z+.04),"moving","cradle_side_w")
	for side in [-1,1]:
		kit.gusset("tie_gusset",Vector3(side*tie_x,seat_y-.03,tie_z+.04),Vector3(0,0,1),Vector3(-side,0,0),.08,.08,.012,"moving","cradle_tie")
		kit.span("bolt_housing",Vector3(side*.22-.05,seat_y-.15,tie_z-.05),Vector3(side*.22+.05,seat_y-.06,tie_z+.05),"frame","cradle_tie")
		kit.tube("back_bolt",Vector3(side*.22,seat_y-.155,tie_z),Vector3(side*.22,seat_y+pad.y,tie_z),.018,"metal","bolt_housing")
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
	tilt_barrel = Kit.moving_part(tilt_root,"cylinder","Barrel","tilt_barrel","tilt_base")
	tilt_rod = Kit.moving_part(tilt_barrel,"cylinder","Rod","tilt_rod","tilt_barrel")

# Drag chain -----------------------------------------------------------------
func _chain() -> void:
	chain = MultiMeshInstance3D.new();chain.name = "DragChain";rig.add_child(chain)
	var links := MultiMesh.new();links.transform_format = MultiMesh.TRANSFORM_3D
	links.mesh = Kit.painted(Kit.plain_box(CHAIN.link),"grip");links.instance_count = int(CHAIN.count)
	chain.multimesh = links
	chain.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

## The upper run's length with the tow point at `tow_z` and the chain flat:
## the two runs share what the loop leaves.
func _chain_upper(tow_z: float) -> float:
	return (int(CHAIN.count)*float(CHAIN.pitch)-PI*float(CHAIN.radius)-(chain_fixed-tow_z))/2

## The chain's path for the tow point at `tow_z`, `drop` below the floor: the
## lower run lies in the tray from the fixed end, loops over, and the upper
## run comes back to the tow bracket. Parked, the upper run hangs down the pit.
func _pose_chain(tow_z: float, drop: float) -> void:
	var key := [snappedf(tow_z,.0005),snappedf(drop,.0005)]
	if key == _chain_key:return
	_chain_key = key
	var r: float = CHAIN.radius;var pitch: float = CHAIN.pitch;var count: int = CHAIN.count
	var x: float = x0+CHAIN.x;var fixed: float = chain_fixed
	var y0: float = float(CHAIN.bed)+float(CHAIN.link.y)/2;var y1: float = y0+2*r
	# Hanging, the upper run is the hypotenuse down to the tow bracket.
	var upper: float = _chain_upper(tow_z)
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
## The guides' ends lie on the leg rig's table: they index with it.
func ride_table(table_x: float) -> void:
	if not is_equal_approx(guide_ends.position.x,table_x-x0):guide_ends.position.x = table_x-x0

## Follow the mechanism: `frame` is the support's frame (the cradle's
## transform), `sink` how far the pit lift is down.
func pose(frame: Transform3D, sink: float) -> void:
	var at := places(frame,sink)
	var axis: Vector3 = frame*bearing
	cradle_look.position = frame.basis.inverse()*Vector3(0,at.lifted,0)
	deck.position = at.deck;bogie.position = at.bogie;out = at.out
	for k in stages.size():stages[k].position = at.stages[k]
	# The tilt cylinder aims its rod at the crank pin and takes up the length.
	var tilt := _tilt_reach(frame,at.lifted,tilt_root.global_position)
	tilt_barrel.rotation.x = tilt.x
	tilt_rod.position.z = tilt.y
	_pose_chain(axis.z+float(CHAIN.tow),sink)

## Where the moving groups stand with the cradle at `frame`: {deck, bogie,
## stages, lifted: how far the drawn cradle rides above the solids, out: how
## many mast stages are fully out}. Moves nothing: the manual's ghost asks for
## the rig at its next stop.
func places(frame: Transform3D, sink: float) -> Dictionary:
	var axis: Vector3 = frame*bearing
	# The drawn trunnion's height over the rails' floor. The mechanism holds the
	# support lower than the structure can follow at home (withdrawn low at
	# dispatch: under the collapsed mast) and while it turns low at the leg rig
	# (through the bogie's plating). There the drawn cradle rides higher, in
	# the mast head's bearings and clear of the plating, and meets the solids
	# again at both ends of the move.
	if _deepest < 0 or not frame.basis.is_equal_approx(_turned):
		_turned = frame.basis;_deepest = 0.0
		for corner in cradle_reach:_deepest = maxf(_deepest,-(frame.basis*corner).y)
	var height: float = maxf(maxf(axis.y+sink,axis_low),float(PLATE.top)+_deepest)
	var rise: float = height-axis_low
	var result := {"lifted":height-(axis.y+sink),"deck":Vector3(0,-sink,0),"bogie":Vector3(axis.x,-sink,axis.z),"stages":[],"out":0}
	for k in stages.size():
		var stop: float = stroke*float(STAGES[k].share)
		if k < stages.size()-1 and rise > stop-.002:result.out += 1
		result.stages.append(Vector3(axis.x,-sink+float(STAGES[k].top)+(rise if k == stages.size()-1 else minf(rise,stop)),axis.z))
	return result

## How the tilt cylinder reaches the crank pin from its root at `root`: its
## barrel's turn, and its rod's place along the barrel.
func _tilt_reach(frame: Transform3D, lifted: float, root: Vector3) -> Vector2:
	var reach: Vector3 = frame*crank+Vector3(0,lifted,0)-root
	return Vector2(atan2(reach.y,-reach.z),-clampf(Vector2(reach.y,reach.z).length()/float(TILT.scale),.66,.91))

## The whole rig as it will stand with its cradle at `frame`, out of its pit, for
## rig_target.gd show_parts: the cradle with its ring, the bogie, the mast and
## the tilt cylinder. It rolls about a metre in a tip too, so no row ghosts the
## cradle without it. `with_deck` adds the pit's lift deck.
func ghost_parts(frame: Transform3D, with_deck: bool) -> Array:
	var at := places(frame,0.0)
	var world: Transform3D = rig.global_transform
	var parts: Array = [{"node":cradle_look,"pose":Transform3D(Basis.IDENTITY,Vector3(0,at.lifted,0))*frame},{"node":bogie,"pose":world.translated_local(at.bogie)}]
	for k in stages.size():parts.append({"node":stages[k],"pose":world.translated_local(at.stages[k]),"without":tilt_root})
	var root: Transform3D = parts[-1].pose*tilt_root.transform
	var tilt := _tilt_reach(frame,at.lifted,root.origin)
	var barrel: Transform3D = root*Transform3D(Basis(Vector3.RIGHT,tilt.x),tilt_barrel.position)
	parts.append({"node":tilt_barrel,"pose":barrel,"without":tilt_rod})
	parts.append({"node":tilt_rod,"pose":barrel*Transform3D(tilt_rod.basis,Vector3(tilt_rod.position.x,tilt_rod.position.y,tilt.y))})
	if with_deck:parts.append({"node":deck,"pose":world.translated_local(at.deck)})
	return parts
