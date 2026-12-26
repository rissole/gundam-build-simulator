extends "res://scripts/rig_builder.gd"
## The Foot cradle's structure and look (design/game/rig-redesign/foot.md,
## "Foot jig" table; language Part B): the roll head column on its base plate,
## the head carriage on guide rails with the slewing ring, the yoke with its
## hinge tube and horns, the clamp beams that spring up about that tube on two
## spring struts, their haunch and rail, the rear jaw bars, the toe carriage,
## the lead screw, the core prop, the pit plate with its nosing and the kit
## table. Drawn from the foot_jig layout data with rig_builder.gd, one mesh per
## group that moves as one (the fixed frame, the ring's rotor with the yoke,
## the beam frame, each rear jaw bar, the toe carriage, the core prop, each
## strut's body, rod and coil). Every piece
## names what carries it, so rig_support_chain_test walks each chain to the
## floor, and records its box, so foot_rig_test reads every piece of the roll
## frame against the foot and the sole pallet. Standard fittings (the slewing
## ring, the head's guide rails) are rig kit GLBs merged into the same meshes.
## Nothing here collides: the cradle keeps its own solids (foot_jig.gd).

## The foot rig's drawing: its guides, wheel flanges and chain tray cross the pit's edge.
const RigLook = preload("res://scripts/foot_rig_look.gd")
const HOSE := .0125
## The core prop's screw: metres it climbs for a turn of its jack.
const PROP_LEAD := .08
## Hazard stripes this long on a band's edge are 100 mm wide (language B2).
const BAND := .1414
## The hinge tube the clamp beams tip about, and each spring strut's two pins
## from its line (up, toward the heel): the body's base pin on the beam's tail
## and the rod's eye on the yoke's horn. The tail swings from behind the hinge
## to under it, 38 degrees short of the line through the horn pin, so the
## spring pushes all the way up: 0.715 m between pins down, 0.972 m up. The
## base pin sits in the kit cylinder's clevis, slimmed (bore, bore, length).
const HINGE_TUBE := .042
## How far up the horn plate its bracing fin reaches from the hinge tube.
const HORN_BRACE := .55
const RAM_TAIL := Vector2(.085,-.17)
const RAM_HORN := Vector2(.80,-.15)
const RAM_SCALE := Vector3(.72,.72,1.076)
## A spring strut along its line, metres from the base pin (`low` seat, body
## `body` long) and from the rod's eye (`high` seat, rod `rod` long): a damper
## 42 mm across inside a coil of 16 mm bar, 86 mm over all, so it stands
## inside the kit cylinder's place beside the horn plate. The coil is drawn
## `free` long, eight working turns, and squeezed or stretched between the
## seats: 0.50 m with the beams down, 0.76 m up.
const STRUT := {"low":.10,"high":.09,"plate":.012,"body":.47,"rod":.60,"free":.63,"radius":.035,"wire":.008,"turns":8.0}

# Shared dimensions (world unless noted; "local" is the beam frame, whose
# origin is the roll pivot).
var spec: Dictionary
var ax: float
var ay: float
var z0: float
var west: float
var east: float
var north: float
var face: float
var top: float
## World z of the head plate's front, where the slewing ring bolts on.
var mount: float
## Local z of the rotor's face, where the yoke hub bolts on.
var rotor_face: float

func build(jig: Node3D) -> void:
	spec = jig.spec
	var hc: Vector3 = AssemblyRuntime.vec(spec.head.center);var hs: Vector3 = AssemblyRuntime.vec(spec.head.size)
	ax = jig.axis.x;ay = jig.axis.y;z0 = hc.z
	west = hc.x-hs.x/2;east = hc.x+hs.x/2;north = hc.z-hs.z/2;face = hc.z+hs.z/2;top = hc.y+hs.y/2
	mount = face+.126;rotor_face = mount+.10-z0
	_roll_head(jig)
	_pit(jig)
	_kit_table()
	finish()
	_prop_drive(jig)
	begin(jig.roll_pivot,"FootCradleRotor")
	fitting("ring_rotor","slewing_ring",Transform3D(Basis.IDENTITY,Vector3(0,0,mount-z0)),"ring_stator",["Rotor"],["steel"])
	# The yoke's hub plate is the rotor's face.
	tube("yoke_hub",Vector3(0,0,rotor_face),Vector3(0,0,rotor_face+.03),.34,"moving","ring_rotor",20)
	_yoke(jig)
	finish()
	_beam_frame(jig)
	_struts(jig)
	_jaw_bars(jig)
	_toe_carriage(jig)
	_prop(jig)

func _mesh(parent: Node3D, title: String, mesh: Mesh, role: String, at: Vector3) -> MeshInstance3D:
	var node := MeshInstance3D.new();node.name = title;node.mesh = painted(mesh,role)
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# Readable sibling names (ToeJaw, ToeJaw2): tests find them by name.
	node.position = at;parent.add_child(node,true)
	return node

## A plate standing on a face: `outline` in metres (u out of the face, v up).
static func _out(at: Vector3, away: Vector3) -> Transform3D:
	return Transform3D(Basis(away,Vector3.UP,away.cross(Vector3.UP)),at)

# Fixed frame ----------------------------------------------------------------
## The roll head: the column on its base plate, grout pad and anchors; the
## head carriage on two guide rails with the slewing ring and the box of its
## holding brake. No motor: the player's hand on the roll ring turns it.
func _roll_head(jig: Node3D) -> void:
	begin(jig,"FootCradle")
	span("head_grout",Vector3(west-.12,0,north-.12),Vector3(east+.12,.02,face+.12),"foundation","floor")
	span("head_base",Vector3(west-.10,.02,north-.10),Vector3(east+.10,.05,face+.10),"foundation","head_grout")
	for x: float in [west-.05,ax,east+.05]:
		for z: float in [north-.05,face+.05]:bolt(Vector3(x,.05,z),Vector3.UP,1.6)
	box("head_column",Vector3(ax,(top+.05)/2,z0),Vector3(east-west,top-.05,face-north),"frame","head_base",Basis.IDENTITY,.012)
	span("head_cap",Vector3(west+.02,top,north+.02),Vector3(east-.02,top+.02,face-.10),"foundation","head_column")
	for x: float in [west+.06,east-.06]:
		for z: float in [north+.06,face-.14]:bolt(Vector3(x,top+.02,z),Vector3.UP)
	# Gusset feet on the north face and both sides. The beams' roots sweep past
	# the south face, so it carries none.
	var gusset := PackedVector2Array([Vector2(0,0),Vector2(.09,0),Vector2(0,.24)])
	for k in 2:prism("head_gusset_n%d"%k,gusset,_out(Vector3(ax+(-.38 if k==0 else .38),.05,north),Vector3.FORWARD),.016,"frame","head_base")
	prism("head_gusset_w",gusset,_out(Vector3(west,.05,z0),Vector3.LEFT),.016,"frame","head_base")
	prism("head_gusset_e",gusset,_out(Vector3(east,.05,z0),Vector3.RIGHT),.016,"frame","head_base")
	# Guide rails and carriage blocks (kit) on the south face. Kept inside the
	# beams' swept circle: nothing here is more than 0.77 m from the roll axis.
	var along := Basis(Vector3(0,1,0),Vector3(0,0,1),Vector3(1,0,0))
	for side: int in [-1,1]:
		var name := "w" if side < 0 else "e";var x: float = ax+side*.40
		fitting("head_rail_"+name,"rail_carriage",Transform3D(along*Basis.from_scale(Vector3(.94,1,1)),Vector3(x,.99,face)),"head_column",["RailCarriage"])
		for k in 2:fitting("head_block_%s%d"%[name,k],"rail_carriage",Transform3D(along,Vector3(x,.74+.56*k,face)),"head_rail_"+name,["Carriage"])
	box("head_plate",Vector3(ax,(.62+ay+.55)/2,face+.106),Vector3(1.0,ay+.55-.62,.04),"frame","head_block_w0",Basis.IDENTITY,.006)
	fitting("ring_stator","slewing_ring",Transform3D(Basis.IDENTITY,Vector3(ax,ay,mount)),"head_plate",["SlewingRing","Pinion"],["graphite"])

## The pit under the cradle: a slotted floor plate in four panels inside a
## 50 mm yellow nosing, striped bands on the floor at both ends, the core
## prop's coaming, well and screw jack, and its drive from the chain's post:
## the shaft down the post's side, a bevel box at its foot and, over the shaft
## that runs on to the pit's edge under the floor, a flat cover plate you walk on.
## The foot rig (foot_rig_look.gd) shares the pit: its lift deck lies 4 mm
## over the plate, its guides, wheel flanges and chain tray cross the south
## edge through gaps in the nosing, and its cradle and sole pallet #1 rise
## round the coaming, which stays inside the pallet's centre opening.
func _pit(jig: Node3D) -> void:
	var pit: Dictionary = spec.pit
	var x0: float = pit.x[0];var x1: float = pit.x[1];var pz0: float = pit.z[0];var pz1: float = pit.z[1]
	var panels := 4;var run: float = (pz1-pz0)/panels
	for k in panels:
		var size := Vector3(x1-x0-.008,.007,run-.006)
		var slots: Array = []
		for ix in 4:
			for iz in 4:slots.append({"rect":Rect2(Vector2(size.z*((iz+.5)/4-.5)-.0175,size.x*((ix+.5)/4-.5)-.15),Vector2(.035,.30)),"depth":.005})
		var plate := Transform3D(Basis.IDENTITY,Vector3((x0+x1)/2,.0065,pz0+run*(k+.5)))
		_add("deck",Geometry.box(size,.002,{"1+":slots}),plate)
		_piece("pit_plate_%d"%k,plate,size,"floor","deck")
	for side: int in [-1,1]:
		var name := "w" if side < 0 else "e";var edge: float = x0 if side < 0 else x1
		span("pit_nosing_"+name,Vector3(edge,.003,pz0-.05),Vector3(edge+side*.05,.016,pz1+.05),"marking","floor")
		var end: float = pz0 if side < 0 else pz1
		if side < 0:span("pit_nosing_n",Vector3(x0,.003,end),Vector3(x1,.016,end+side*.05),"marking","floor")
		stripes("pit_band_"+name,Vector3((x0+x1)/2,.0045,end+side*.12),Vector3(0,0,-.05),Vector3((x0-x1)/2-.05,0,0),BAND,"floor","marking")
	# The south nosing stops either side of what the foot rig runs across it:
	# the chain tray, and each guide with the wheel flange inside it.
	var tray: float = ax+float(RigLook.CHAIN.x);var gauge: float = RigLook.GAUGE;var rail: float = RigLook.RAIL.x/2
	var gaps: Array = [[tray-.075,tray+.075],[ax-gauge-rail-.01,ax-gauge+rail+.025],[ax+gauge-rail-.025,ax+gauge+rail+.01]]
	var from := x0;var n := 0
	for gap: Array in gaps+[[x1,x1]]:
		# Shorter than 0.1 m between two gaps: left out.
		if float(gap[0])-from >= .1:
			span("pit_nosing_s%d"%n,Vector3(from,.003,pz1),Vector3(gap[0],.016,pz1+.05),"marking","floor");n += 1
		from = maxf(from,gap[1])
	# The prop rises through a 6 mm plate coaming round its pads, out of a
	# dark well. The foot rig's cradle rises round it: its side members stand
	# 9 mm outside, and its back-bolt housings come up 10 mm behind the pads,
	# so the south wall has 2 mm each side. The bogie's belly passes 20 mm
	# over it. The screw climbs out of its jack, hung under the coaming below
	# the floor.
	var p: Dictionary = spec.prop
	var pz: float = p.z;var half: float = float(p.column)/2
	var wall := .006
	var lo := Vector3(ax-.325,-.4,pz-half-.005);var hi := Vector3(ax+.325,.04,pz+.142)
	var mid := (lo+hi)/2;var tall := hi.y-lo.y
	box("prop_collar_n",Vector3(mid.x,mid.y,lo.z-wall/2),Vector3(hi.x-lo.x+2*wall,tall,wall),"foundation","floor",Basis.IDENTITY,.002)
	box("prop_collar_s",Vector3(mid.x,mid.y,hi.z+wall/2),Vector3(hi.x-lo.x+2*wall,tall,wall),"foundation","floor",Basis.IDENTITY,.002)
	box("prop_collar_w",Vector3(lo.x-wall/2,mid.y,mid.z),Vector3(wall,tall,hi.z-lo.z),"foundation","floor",Basis.IDENTITY,.002)
	box("prop_collar_e",Vector3(hi.x+wall/2,mid.y,mid.z),Vector3(wall,tall,hi.z-lo.z),"foundation","floor",Basis.IDENTITY,.002)
	box("prop_well",Vector3(mid.x,.0085,mid.z),Vector3(hi.x-lo.x,.011,hi.z-lo.z),"graphite","floor",Basis.IDENTITY,.001)
	span("prop_jack",Vector3(ax-.13,lo.y-.22,lo.z-.005),Vector3(ax+.13,lo.y,pz+.13),"foundation","prop_collar_n")
	# The chain's post is the kit's own; the shaft comes down beside it.
	var shaft := _shaft(jig)
	span("prop_shaft_box",Vector3(shaft.x-.05,0,shaft.z-.07),Vector3(shaft.x+.07,.17,shaft.z+.07),"foundation","floor")
	for z: float in [-.045,.045]:bolt(Vector3(shaft.x+.05,.17,shaft.z+z),Vector3.UP)
	span("prop_shaft_cover",Vector3(x1+.06,.003,shaft.z-.09),Vector3(shaft.x-.05,.014,shaft.z+.09),"deck","floor")

## The foot of the prop's drive shaft, on the chain post's side toward the prop's
## line, no nearer the rolling foot than the post is (world).
func _shaft(jig: Node3D) -> Vector3:
	var wheel: Vector3 = jig.prop_wheel()
	return Vector3(wheel.x-RigControls.OWN.chain.CHAIN_OUT-.05,0,wheel.z+RigControls.OWN.chain.POST_SHAFT)

## What the prop's chain turns where you see it: the shaft down its post, a
## yellow clamp round it to show the turn (foot_jig._pose turns it).
func _prop_drive(jig: Node3D) -> void:
	var under: float = jig.prop_wheel().y-.095
	jig.prop_shaft = Node3D.new();jig.prop_shaft.name = "PropShaft";jig.add_child(jig.prop_shaft);jig.prop_shaft.position = _shaft(jig)
	begin(jig.prop_shaft,"FootCradlePropShaft")
	tube("prop_shaft",Vector3(0,.165,0),Vector3(0,under,0),.021,"metal","prop_shaft_box",6)
	for y: float in [.24,1.72]:tube("prop_shaft_coupling",Vector3(0,y,0),Vector3(0,y+.09,0),.034,"grip","prop_shaft",8)
	box("prop_shaft_clamp",Vector3(.008,1.0,0),Vector3(.078,.05,.045),"moving","prop_shaft",Basis.IDENTITY,.004)
	finish()

## The kit table: SHS 60 legs on foot plates with levelling feet, an apron, a
## deck top with a rubber mat (its top is the table's), a lower shelf.
func _kit_table() -> void:
	var c: Vector3 = AssemblyRuntime.vec(spec.kit_table.center);var s: Vector3 = AssemblyRuntime.vec(spec.kit_table.size)
	var x0 := c.x-s.x/2;var x1 := c.x+s.x/2;var tz0 := c.z-s.z/2;var tz1 := c.z+s.z/2;var height := c.y+s.y/2
	for ix in 2:
		for iz in 3:
			var x: float = [x0+.05,x1-.05][ix];var z: float = [tz0+.05,c.z,tz1-.05][iz]
			var leg := "table_leg_%d%d"%[ix,iz]
			span(leg+"_plate",Vector3(x-.06,0,z-.06),Vector3(x+.06,.012,z+.06),"foundation","floor")
			tube(leg+"_foot",Vector3(x,.012,z),Vector3(x,.035,z),.018,"metal",leg+"_plate")
			span(leg,Vector3(x-.03,.035,z-.03),Vector3(x+.03,height-.045,z+.03),"frame",leg+"_foot")
	for ix in 2:
		var x: float = [x0+.05,x1-.05][ix]
		span("table_apron_%d"%ix,Vector3(x-.03,height-.125,tz0+.02),Vector3(x+.03,height-.045,tz1-.02),"frame","table_leg_%d0"%ix)
		span("table_stretcher_%d"%ix,Vector3(x-.03,.14,tz0+.02),Vector3(x+.03,.20,tz1-.02),"frame","table_leg_%d0"%ix)
	for iz in 2:
		var z: float = [tz0+.05,tz1-.05][iz]
		span("table_end_apron_%d"%iz,Vector3(x0+.02,height-.125,z-.03),Vector3(x1-.02,height-.045,z+.03),"frame","table_leg_0%d"%(iz*2))
	box("table_shelf",Vector3(c.x,.21,c.z),Vector3(s.x-.05,.02,s.z-.05),"deck","table_stretcher_0")
	box("table_top",Vector3(c.x,height-.024,c.z),Vector3(s.x,.042,s.z),"deck","table_leg_00",Basis.IDENTITY,.003)
	box("table_mat",Vector3(c.x,height-.0015,c.z),Vector3(s.x-.06,.003,s.z-.06),"graphite","table_top",Basis.IDENTITY,.001)

# Yoke -------------------------------------------------------------------------
## What rolls with the rotor but does not tip: a tapered web bolted to the hub
## plate with a cap plate, and through its foot the hinge tube the clamp beams
## turn on (a wing gusset each side). At each end of the tube a horn plate
## stands up to the pin of that side's spring strut, a gusset at its foot;
## inside each beam a stop arm reaches back over the beam's tail, a rubber pad
## under it: the beams bear up on those pads when they are down. The struts'
## dampers draw the beams back down: their lines come through the ring's bore
## to a union on the hub and down the web into the tube.
## The west horn and strut stand 1.10 m out, outside the toe clamp's open
## handle, which swings past them when the beams tip. The east ones stand at
## 0.94 m: in a roll that end swings under the axis, 73 mm over the floor.
func _yoke(jig: Node3D) -> void:
	var b: Dictionary = spec.beams
	var by: float = b.y;var beam_top: float = by+float(b.size[1])/2
	var r := rotor_face
	var h: Vector3 = jig.hinge()
	var web_low := by+.105
	for k in 12:
		if k < 8 or k > 10:bolt(Vector3(cos(TAU*k/12)*.29,sin(TAU*k/12)*.29,r+.03),Vector3.BACK)
	prism("yoke_web",PackedVector2Array([Vector2(-.22,-.2),Vector2(.22,-.2),Vector2(.45,web_low),Vector2(-.45,web_low)]),Transform3D(Basis.IDENTITY,Vector3(0,0,r+.08)),.10,"moving","yoke_hub")
	span("yoke_cap",Vector3(-.24,-.2,r+.03),Vector3(.24,-.184,r+.13),"moving","yoke_web")
	for x: float in [-.15,.15]:bolt(Vector3(x,-.225,r+.13),Vector3.BACK,1.3)
	var ram_w: float = b.ram_x[0];var ram_e: float = b.ram_x[1]
	# The tube runs 10 mm past each horn's outer face: its ends stand proud of the plates.
	tube("hinge_tube",Vector3(-ram_w-.085,h.y,h.z),Vector3(ram_e+.085,h.y,h.z),HINGE_TUBE,"moving","yoke_web",14)
	var horn_pin := Vector3(0,h.y+RAM_HORN.x,h.z+RAM_HORN.y)
	var across := Basis(Vector3.BACK,Vector3.UP,Vector3.LEFT)
	for side: int in [-1,1]:
		var name := "w" if side < 0 else "e"
		var ram_x: float = ram_w if side < 0 else ram_e
		prism("yoke_wing_"+name,PackedVector2Array([Vector2(side*.25,-.205),Vector2(side*.52,h.y+.04),Vector2(side*.43,h.y-.05)]),Transform3D(Basis.IDENTITY,Vector3(0,0,h.z)),.016,"moving","yoke_web")
		# The horn: a 30 mm plate outside the strut, from a boss round the tube up to the pin.
		prism("horn_"+name,PackedVector2Array([Vector2(h.z-.07,h.y-.03),Vector2(h.z+.03,h.y-.06),Vector2(h.z+.07,h.y+.02),Vector2(horn_pin.z+.055,horn_pin.y+.03),
			Vector2(horn_pin.z,horn_pin.y+.06),Vector2(horn_pin.z-.055,horn_pin.y+.02),Vector2(horn_pin.z-.05,horn_pin.y-.04)]),
			Transform3D(across,Vector3(side*(ram_x+.0625),0,0)),.025,"moving","hinge_tube")
		# The plate stands 0.9 m off the tube: a fin braces its inner face to
		# the tube, in the one strip the strut and the tipping frame leave free.
		gusset("horn_gusset_"+name,Vector3(side*(ram_x+.05),h.y+HINGE_TUBE-.004,h.z),Vector3(-side,0,0),Vector3.UP,.10,HORN_BRACE,.012,"moving","hinge_tube")
		tube("horn_boss_"+name,Vector3(side*(ram_x+.05),horn_pin.y,horn_pin.z),Vector3(side*(ram_x+.02),horn_pin.y,horn_pin.z),.035,"moving","horn_"+name,10)
		tube("horn_pin_"+name,Vector3(side*(ram_x+.085),horn_pin.y,horn_pin.z),Vector3(side*(ram_x-.04),horn_pin.y,horn_pin.z),.016,"metal","horn_"+name,10)
		# The stop arm over the beam's tail and its pad.
		prism("tail_stop_"+name,PackedVector2Array([Vector2(h.z-.24,beam_top+.01),Vector2(h.z-.16,beam_top+.01),Vector2(h.z+.03,h.y-.02),Vector2(h.z+.03,h.y+.02),
			Vector2(h.z,h.y+.045),Vector2(h.z-.24,beam_top+.09)]),Transform3D(across,Vector3(side*float(b.x),0,0)),.02,"moving","hinge_tube")
		block_span("tail_pad_"+name,Vector3(side*(float(b.x)-.03),beam_top,h.z-.24),Vector3(side*(float(b.x)+.03),beam_top+.01,h.z-.16),"pad","tail_stop_"+name)
	# The dampers' lines: a union on the hub's centre, where the roll only
	# twists them, then down the web's face into the hinge tube, which feeds
	# both struts' swivel collars. They lie 15 mm behind the clamp rods' arc.
	tube("beams_union",Vector3(0,0,r+.03),Vector3(0,0,r+.085),.04,"metal","yoke_hub",12)
	for k in 2:
		var x: float = -.02+.04*k
		polyline("beams_line%d"%k,[Vector3(x,-.03,r+.045),Vector3(x,-.16,r+.045),Vector3(x,-.16,r+.13+HOSE),Vector3(x,h.y+.03,r+.13+HOSE)],HOSE,"pad","hinge_tube",2)

## The two spring struts that throw the beams up, drawn to the rig kit's
## measures and paint: a slim damper whose body pivots on the kit clevis on
## the beam's tail and whose rod's eye stays on the yoke's horn pin, and
## round it a coil spring between two seats, squeezed while the beams are
## latched down (foot_jig._pose aims each strut and fits its coil): three
## draw calls a side.
func _struts(jig: Node3D) -> void:
	var h: Vector3 = jig.hinge()
	var low: float = float(STRUT.low)+float(STRUT.plate);var high: float = float(STRUT.high)+float(STRUT.plate)
	# The seats stand 1 mm proud of the coil: 5 mm off the horn's plate.
	var seat_r: float = float(STRUT.radius)+float(STRUT.wire)+.001
	for side: int in [-1,1]:
		var name := "w" if side < 0 else "e"
		var ram_x: float = float(spec.beams.ram_x[0 if side < 0 else 1])
		var root := Node3D.new();root.name = "ClampBeamStrut";jig.beams.add_child(root,true)
		# A strut swings and stretches as the beams tip, so a rigid copy of the
		# beams would stand it out of place: no ghost, outline or pickup surface
		# (the marker's three readers) takes it.
		root.set_meta("visual_only",true)
		# Its line runs along -z: turned round, toward the heel.
		root.transform = Transform3D(Basis(Vector3.UP,PI),Vector3(side*ram_x,h.y+RAM_TAIL.x,h.z+RAM_TAIL.y))
		var aim := Node3D.new();aim.name = "Aim";root.add_child(aim)
		begin(aim,"ClampBeamStrutBody")
		tube("strut_eye_"+name,Vector3(-.016,0,0),Vector3(.016,0,0),.022,"frame","ram_base_"+name,10)
		tube("strut_body_"+name,Vector3(0,0,-.015),Vector3(0,0,-float(STRUT.body)),.021,"frame","strut_eye_"+name,12)
		tube("strut_gland_"+name,Vector3(0,0,-float(STRUT.body)+.03),Vector3(0,0,-float(STRUT.body)-.004),.026,"grip","strut_body_"+name,12)
		tube("strut_seat_"+name,Vector3(0,0,-float(STRUT.low)),Vector3(0,0,-low),seat_r,"metal","strut_body_"+name,16)
		finish()
		var rod := Node3D.new();rod.name = "Rod";aim.add_child(rod)
		begin(rod,"ClampBeamStrutRod")
		tube("strut_rod_eye_"+name,Vector3(-.016,0,0),Vector3(.016,0,0),.026,"frame","horn_pin_"+name,10)
		tube("strut_rod_"+name,Vector3(0,0,.024),Vector3(0,0,float(STRUT.rod)),.011,"chrome","strut_rod_eye_"+name,10)
		tube("strut_cap_"+name,Vector3(0,0,float(STRUT.high)),Vector3(0,0,high),seat_r,"metal","strut_rod_"+name,16)
		finish()
		# The coil stands on the body's seat and reaches the rod's.
		var coil := MeshInstance3D.new();coil.name = "Coil"
		coil.mesh = painted(coil_mesh(float(STRUT.free),float(STRUT.radius),float(STRUT.wire),float(STRUT.turns)),"screw")
		coil.position = Vector3(0,0,-low)
		coil.set_meta("platform_kit_mesh",true)
		var across: float = 2*(float(STRUT.radius)+float(STRUT.wire))
		coil.set_meta("platform_kit_pieces",[{"id":"strut_coil_"+name,"xf":Transform3D(Basis(Vector3.RIGHT,PI/2),Vector3(0,0,-float(STRUT.free)/2)),
			"size":Vector3(across,float(STRUT.free),across),"carried_by":"strut_seat_"+name,"role":"screw","round":true}])
		aim.add_child(coil)
		jig.struts.append({"aim":aim,"rod":rod,"coil":coil,"horn":Vector3(side*ram_x,h.y+RAM_HORN.x,h.z+RAM_HORN.y),"seat":low+high,"free":float(STRUT.free)})

# Beam frame -----------------------------------------------------------------
## Everything that tips with the beams about the yoke's hinge tube: the cross
## member on its hinge lugs, both beams with their haunches and rails, the
## struts' tail shelves, the STOW stops, the rear jaws' slide plates, the
## handwheel's gearbox and the lead screw's bearing block, the rear clamp
## toggle's bracket, and the rear clamps' linkage: a torque shaft under each
## beam and the rods across the cross member through a bell crank.
## Sole pallet #1 rises under the beams to HANDOVER (foot_rig_test reads every
## piece here against it): its lift lugs stand against the beams' outer faces
## up to 48 mm over the beams' undersides, 1.24 m and 4.14 m from the beams'
## root, and its plate 52 mm under them from 1.0 m on. So what hangs under a
## beam stays inside the beam's width, and what stands on its outer face stays
## off the lugs' places or above them.
func _beam_frame(jig: Node3D) -> void:
	var b: Dictionary = spec.beams;var c: Dictionary = spec.carriage
	var bx: float = b.x;var by: float = b.y;var bw: float = b.size[0];var bh: float = b.size[1]
	var root: float = float(b.z[0])-z0;var tip: float = float(b.z[1])-z0
	var beam_top := by+bh/2;var beam_low := by-bh/2;var outer := bx+bw/2;var inner := bx-bw/2
	var r := rotor_face
	var cross_top := by+.10
	var first: float = float(spec.rear_jaws.z[0])-z0
	var h: Vector3 = jig.hinge()
	begin(jig.beams,"FootCradleBeams")
	# The cross member hangs from the yoke's hinge tube by two lugs a side,
	# bored round the tube; the yoke's web stands 5 mm over it.
	box("yoke_cross",Vector3(0,by,r+.09),Vector3(2*outer,.20,.12),"moving","hinge_lug_w0",Basis.IDENTITY,.008)
	var lug := PackedVector2Array([Vector2(h.z-.065,cross_top),Vector2(h.z+.02,cross_top),Vector2(h.z+.055,h.y),Vector2(h.z+.03,h.y+.05),Vector2(h.z-.03,h.y+.05),Vector2(h.z-.055,h.y)])
	for side: int in [-1,1]:
		var name := "w" if side < 0 else "e"
		for k in 2:
			prism("hinge_lug_%s%d"%[name,k],lug,Transform3D(Basis(Vector3.BACK,Vector3.UP,Vector3.LEFT),Vector3(side*[.55,.66][k],0,0)),.02,"moving","hinge_tube")
		# The strut's body pivots on a clevis (kit) on a shelf off the beam's
		# tail, a web plate under it; a swivel collar on the hinge tube feeds
		# its damper through a hose loop that turns with the beams.
		var ram_x: float = float(b.ram_x[0 if side < 0 else 1])
		var tail := Vector3(side*ram_x,h.y+RAM_TAIL.x,h.z+RAM_TAIL.y)
		var seat := tail.y-.10*RAM_SCALE.y
		gusset("ram_web_"+name,Vector3(side*outer,seat-.02,tail.z),Vector3(side,0,0),Vector3.DOWN,ram_x+.058-outer,seat-.02-beam_low,.02,"moving","beam_"+name)
		span("ram_shelf_"+name,Vector3(side*outer,seat-.02,tail.z-.07),Vector3(side*(ram_x+.058),seat,tail.z+.07),"moving","ram_web_"+name)
		fitting("ram_base_"+name,"cylinder",Transform3D(Basis(Vector3.UP,PI)*Basis.from_scale(RAM_SCALE),tail),"ram_shelf_"+name,["BaseClevis"])
		tube("ram_swivel_"+name,Vector3(side*.845,h.y,h.z),Vector3(side*.875,h.y,h.z),.06,"metal","hinge_tube",12)
		polyline("ram_hose_"+name,[Vector3(side*.86,h.y,h.z-.062),Vector3(side*.86,h.y+.01,h.z-.13),Vector3(side*(ram_x-.085),tail.y-.045,tail.z),Vector3(side*(ram_x-.05),tail.y-.045,tail.z)],
			HOSE,"pad","ram_swivel_"+name)
		# The beam (its solid is foot_jig's).
		box("beam_"+name,Vector3(side*bx,by,(root+tip)/2),Vector3(bw,bh,tip-root),"moving","yoke_cross",Basis.IDENTITY,.008)
		# Root haunch: 0.30 m deep at the yoke, back to the beam's depth in
		# 0.8 m, under the beam's inner half; the clamp shaft runs under the outer half.
		var haunch := .042
		prism("beam_haunch_"+name,PackedVector2Array([Vector2(root,beam_low),Vector2(root+.8,beam_low),Vector2(root,beam_low-.14)]),
			Transform3D(Basis(Vector3.BACK,Vector3.UP,Vector3.LEFT),Vector3(side*(inner+.005+haunch/2),0,0)),haunch,"moving","beam_"+name)
		# A gusset plate in the corner, under the toe carriage's travel.
		prism("yoke_gusset_"+name,PackedVector2Array([Vector2(side*inner,-(r+.15)),Vector2(side*(inner-.32),-(r+.15)),Vector2(side*inner,-(r+.47))]),
			Transform3D(Basis(Vector3.RIGHT,Vector3.FORWARD,Vector3.UP),Vector3(0,beam_low+.006,0)),.012,"moving","yoke_cross")
		# The toe carriage's rail, from the STOW stop to past JOINED.
		var stow: float = float(c.z_joined)-float(c.offsets.stow)-z0-float(c.size[2])/2
		var joined: float = float(c.z_joined)-z0+float(c.size[2])/2
		span("beam_rail_"+name,Vector3(side*bx-.017,beam_top,stow-.07),Vector3(side*bx+.017,beam_top+.016,joined+.07),"metal","beam_"+name)
		span("stow_stop_"+name,Vector3(side*inner+side*.005,beam_top,stow-.05),Vector3(side*outer-side*.005,beam_top+.08,stow-.002),"frame","beam_"+name)
		stripes("stow_band_"+name,Vector3(side*bx,beam_top+.04,stow-.001),Vector3(0,.037,0),Vector3(.007-bw/2,0,0),BAND,"stow_stop_"+name)
		# A wear plate under each rear jaw; the jaw slides out across it.
		for k in spec.rear_jaws.z.size():
			var z: float = float(spec.rear_jaws.z[k])-z0
			span("jaw_slide_%s%d"%[name,k],Vector3(side*(inner-.005),beam_top,z-.12),Vector3(side*(outer+.06),beam_top+.012,z+.12),"metal","beam_"+name)
		# Rear clamp linkage: a torque shaft in two hangers under the beam's
		# outer half, 12 mm or more over the pallet's plate. A crank at each
		# end comes out under the beam and up its outer face: to the jaw bar's
		# pin at one end, to the rod across the yoke at the other.
		var sx := side*(outer-.028);var sy := beam_low-.022
		var yoke_z: float = r+(.169 if side < 0 else .225)
		for k in 2:
			var z: float = [root+.95,first-.55][k]
			span("clamp_hanger_%s%d"%[name,k],Vector3(sx-.019,beam_low-.04,z-.02),Vector3(sx+.019,beam_low,z+.02),"moving","beam_"+name)
		tube("clamp_shaft_"+name,Vector3(sx,sy,yoke_z-.012),Vector3(sx,sy,first-.10),.011,"metal","clamp_hanger_%s0"%name)
		for end: Array in [["yoke",yoke_z-.012,yoke_z+.012,.012,.038,beam_top+.065],["jaw",first-.125,first-.10,.047,.073,beam_top+.10]]:
			var crank := "clamp_%s_"+str(end[0])+"_"+name
			span(crank%"foot",Vector3(side*(outer-.047),beam_low-.04,end[1]),Vector3(side*(outer+float(end[4])),beam_low-.008,end[2]),"moving","clamp_shaft_"+name)
			span(crank%"arm",Vector3(side*(outer+float(end[3])),beam_low-.04,end[1]),Vector3(side*(outer+float(end[4])),end[5],end[2]),"moving",crank%"foot")
		# The rod from this side's arm to the bell crank on the cross member.
		tube("clamp_rod_"+name,Vector3(side*(outer+.025),beam_top+.045,yoke_z),Vector3(-side*.012,beam_top+.045,yoke_z),.009,"metal","clamp_arm_yoke_"+name)
	# The bell crank turns on a seat off the cross member: the west rod pulls
	# one end, the other pushes the east rod, so both jaw bars open outward.
	span("clamp_crank_seat",Vector3(-.05,cross_top-.012,r+.15),Vector3(.05,cross_top,r+.26),"moving","yoke_cross")
	box("clamp_crank",Vector3(0,cross_top+.008,r+.197),Vector3(.036,.016,.10),"moving","clamp_crank_seat",Basis.IDENTITY,.004)
	bolt(Vector3(0,cross_top+.016,r+.197),Vector3.UP,1.4)
	for x: float in [-.3,0,.3]:
		for y: float in [by-.06,by+.06]:bolt(Vector3(x,y,r+.15),Vector3.BACK)
	# West beam, outer face: the handwheel's gearbox (its lamp stands on top),
	# the lead screw to a bearing block by the yoke, the rear clamps' toggle
	# bracket. All of it rides 22 mm or more over the pallet's lift lugs.
	var hub: Vector3 = jig.wheel_hub()
	var screw_x := -outer-.045;var screw_y := by+.04
	box("carriage_gearbox",Vector3(-outer-.085,(by-.10)/2,hub.z),Vector3(.17,-.10-by,.24),"frame","beam_w",Basis.IDENTITY,.01)
	for y: float in [-.15,by+.05]:
		for z: float in [hub.z-.09,hub.z+.09]:bolt(Vector3(-outer-.17,y,z),Vector3.LEFT)
	span("screw_bearing",Vector3(-outer-.085,screw_y-.05,r+.21),Vector3(-outer,screw_y+.05,r+.27),"frame","beam_w")
	var from: float = r+.27;var to: float = hub.z-.12
	jig.lead_screw = _mesh(jig.beams,"CarriageLeadScrew",screw_mesh(to-from,.02,jig.WHEEL_UNITS),"metal",Vector3(screw_x,screw_y,(from+to)/2))
	_piece("lead_screw",Transform3D(Basis.IDENTITY,Vector3(screw_x,screw_y,(from+to)/2)),Vector3(.05,.05,to-from),"carriage_gearbox","metal")
	var toggle: Vector3 = jig.rear_toggle()
	span("rear_toggle_arm",Vector3(toggle.x-.025,by-.03,toggle.z-.05),Vector3(-outer,by+.03,toggle.z+.05),"moving","beam_w")
	gusset("rear_toggle_gusset",Vector3(-outer,by-.03,toggle.z),Vector3.LEFT,Vector3.DOWN,-toggle.x-outer-.03,.05,.012,"moving","beam_w")
	span("rear_toggle_post",Vector3(toggle.x-.025,by+.03,toggle.z-.04),Vector3(toggle.x+.025,toggle.y-.04,toggle.z+.04),"moving","rear_toggle_arm")
	finish()

## Each side's rear jaws ride one flat bar: two black jaw blocks in yellow
## holders, shoes on the beam's wear plates. The rear clamps' handle slides
## the bar (foot_jig.kit_pose), so all four jaws open together; the west bar
## carries the toggle's plunger, and each bar a pin through its crank arm.
func _jaw_bars(jig: Node3D) -> void:
	var j: Dictionary = spec.rear_jaws;var b: Dictionary = spec.beams
	var size: Vector3 = AssemblyRuntime.vec(j.size)
	var beam_top: float = float(b.y)+float(b.size[1])/2
	var jaw_low: float = float(j.y)-size.y/2;var jaw_top: float = float(j.y)+size.y/2
	var back: float = float(j.x)+size.x/2
	var toggle: Vector3 = jig.rear_toggle()
	for side: int in [-1,1]:
		var name := "w" if side < 0 else "e"
		var bar := Node3D.new();bar.name = "RearJawBar";jig.beams.add_child(bar,true)
		jig.rear_jaws.append({"node":bar,"closed":bar.position,"out":Vector3(side*float(jig.REAR_OPEN),0,0)})
		begin(bar,"FootCradleJawBar")
		for k in j.z.size():
			var z: float = float(j.z[k])-z0
			span("jaw_shoe_%s%d"%[name,k],Vector3(side*(back-size.x),beam_top+.012,z-size.z/2),Vector3(side*(back+.02),jaw_low,z+size.z/2),"moving","jaw_slide_%s%d"%[name,k])
			span("jaw_holder_%s%d"%[name,k],Vector3(side*back,beam_top+.012,z-size.z/2),Vector3(side*(back+.02),jaw_top,z+size.z/2),"moving","jaw_shoe_%s%d"%[name,k])
			# The jaw keeps its layout size: the clearance tests read it.
			box("rear_jaw_%s%d"%[name,k],Vector3(side*float(j.x),float(j.y),z),size,"grip","jaw_holder_%s%d"%[name,k],Basis.IDENTITY,.004)
		var z_first: float = float(j.z[0])-z0;var z_last: float = float(j.z[-1])-z0
		span("jaw_bar_"+name,Vector3(side*back,jaw_low+.04,z_first-.14),Vector3(side*(back+.02),jaw_top-.04,z_last+.14),"moving","jaw_holder_%s0"%name)
		tube("jaw_pin_"+name,Vector3(side*back,jaw_low+.07,z_first-.115),Vector3(side*(back+.12),jaw_low+.07,z_first-.115),.008,"moving","jaw_bar_"+name)
		if side < 0:
			span("jaw_plunger_lug",Vector3(-back-.02,jaw_top-.04,toggle.z-.03),Vector3(-back,jaw_top-.015,toggle.z+.03),"moving","jaw_bar_w")
			tube("jaw_plunger",Vector3(-back-.01,jaw_top-.027,toggle.z),Vector3(toggle.x-.02,jaw_top-.027,toggle.z),.010,"moving","jaw_plunger_lug")
		finish()

## The toe carriage: a cross-member of two tubes and three ribs between end
## plates, two carriage blocks on each beam's rail, a slide plate under each
## black toe jaw with its backstop (the toe clamp toggle's post on the west),
## and the lead screw's nut on a hanger outside the west beam. The end plates
## stand 13 mm outside the forefoot's collision box (foot_rig_test).
func _toe_carriage(jig: Node3D) -> void:
	var c: Dictionary = spec.carriage;var b: Dictionary = spec.beams
	var size: Vector3 = AssemblyRuntime.vec(c.size)
	var cy: float = c.y;var bx: float = b.x;var bw: float = b.size[0]
	var beam_top: float = float(b.y)+float(b.size[1])/2
	var inner := bx-bw/2;var outer := bx+bw/2
	var half := size.z/2
	var jaw := Vector3(.1,.22,.22)
	var jaw_low: float = float(c.jaw_y)-jaw.y/2
	var toggle: Vector3 = jig.toe_toggle()
	var open: float = jig.TOE_OPEN
	for side: int in [-1,1]:
		var node := _mesh(jig.carriage_node,"ToeJaw",Geometry.box(jaw,.004),"grip",Vector3(side*float(c.jaw_x),float(c.jaw_y),0))
		jig.toe_jaws.append({"node":node,"closed":node.position,"out":Vector3(side*open,0,0)})
	begin(jig.carriage_node,"FootCradleToeCarriage")
	# The end plates' outer faces, 5 mm off the beams; 12 mm plate.
	var end := inner-.005;var plate := .012
	for side: int in [-1,1]:
		var name := "w" if side < 0 else "e"
		for k in 2:
			var z0b: float = [-half,jaw.z/2][k];var z1b: float = [-jaw.z/2,half][k]
			span("toe_block_%s%d"%[name,k],Vector3(side*(inner-.005),beam_top+.005,z0b),Vector3(side*outer,beam_top+.06,z1b),"moving","beam_rail_"+name)
		span("toe_upstand_"+name,Vector3(side*(end-plate),cy-size.y/2,-half),Vector3(side*end,beam_top+.06,half),"moving","toe_block_%s0"%name)
		# Painted over with the carriage.
		for z: float in [-.125,.125]:bolt(Vector3(side*(end-plate),beam_top+.02,z),Vector3(-side,0,0),1.3,"moving")
		for z: float in [-.04,.04]:bolt(Vector3(side*(end-plate),cy,z),Vector3(-side,0,0),1.3,"moving")
		# West: out to the toggle's post. East: to a backstop behind the open jaw.
		var reach: float = -toggle.x+.025 if side < 0 else float(c.jaw_x)+jaw.x/2+open+.021
		span("toe_slide_"+name,Vector3(side*(inner-.005),beam_top+.004,-jaw.z/2),Vector3(side*reach,jaw_low,jaw.z/2),"moving","toe_block_%s0"%name)
		if side < 0:span("toe_toggle_post",Vector3(toggle.x-.025,jaw_low,-.04),Vector3(toggle.x+.025,toggle.y-.04,.04),"moving","toe_slide_w")
		else:span("toe_backstop",Vector3(reach-.015,jaw_low,-.09),Vector3(reach,jaw_low+.17,.09),"moving","toe_slide_e")
	# The cross-member, inside the carriage's solid (foot_jig's bar).
	var tube_z := .125;var tube_w := .09;var tube_h := size.y-.01
	for k in 2:
		box("toe_tube_"+["n","s"][k],Vector3(0,cy,[-tube_z,tube_z][k]),Vector3(2*(end-plate),tube_h,tube_w),"moving","toe_upstand_w",Basis.IDENTITY,.01)
	for k in 3:
		box("toe_rib_%d"%k,Vector3([-.36,0.0,.36][k],cy,0),Vector3(.05,tube_h-.03,2*tube_z-tube_w),"moving","toe_tube_n",Basis.IDENTITY,.004)
	# The nut rides the screw under a hanger off the north-west block.
	var screw_y: float = float(b.y)+.04
	span("toe_nut_hanger",Vector3(-outer-.10,beam_top-.01,-half),Vector3(-outer,beam_top+.06,-jaw.z/2),"moving","toe_block_w0")
	span("toe_nut",Vector3(-outer-.095,screw_y-.045,-half),Vector3(-outer-.005,beam_top-.01,-half+.12),"moving","toe_nut_hanger")
	finish()

## The core prop: a steel screw out of the well, a yellow crosshead
## under the pad plate, the posts on top, each post capped in black where it
## meets the robot.
func _prop(jig: Node3D) -> void:
	var p: Dictionary = spec.prop
	begin(jig.prop_node,"FootCradleProp")
	# The pad plate's underside; the crosshead hangs 0.10 m under it.
	var under: float = p.column_top;var head := .10
	var plate_z: float = p.pads[0].center[2]
	# The screw climbs without turning, its thread to be seen.
	var bottom := under-2.0;var crown := under-head+.01
	_add("metal",screw_mesh(crown-bottom,.064,PROP_LEAD),Transform3D(Basis(Vector3.RIGHT,-PI/2),Vector3(0,(bottom+crown)/2,0)))
	_piece("prop_screw",Transform3D(Basis.IDENTITY,Vector3(0,(bottom+crown)/2,0)),Vector3(.16,crown-bottom,.16),"prop_jack","metal")
	tube("prop_screw_collar",Vector3(0,under-head-.035,0),Vector3(0,under-head,0),.105,"moving","prop_screw",14)
	box("prop_crosshead",Vector3(0,under-head/2,plate_z),Vector3(.46,head,.21),"moving","prop_screw_collar",Basis.IDENTITY,.012)
	for x: float in [-.17,.17]:
		for way: float in [-1.0,1.0]:bolt(Vector3(x,under-head/2,plate_z+way*.105),Vector3(0,0,way),1.4)
	for k in p.pads.size():
		var at: Vector3 = AssemblyRuntime.vec(p.pads[k].center);var size: Vector3 = AssemblyRuntime.vec(p.pads[k].size)
		if k == 0:
			box("prop_plate",at,size,"moving","prop_crosshead",Basis.IDENTITY,.004)
			continue
		var cap := minf(.008,size.y/4)
		box("prop_post_%d"%k,at-Vector3(0,cap/2,0),size-Vector3(0,cap,0),"moving","prop_plate",Basis.IDENTITY,.002)
		box("prop_pad_%d"%k,at+Vector3(0,size.y/2-cap/2,0),Vector3(size.x,cap,size.z),"grip","prop_post_%d"%k,Basis.IDENTITY,.001)
	finish()
