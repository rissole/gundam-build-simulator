extends Node3D
## The one-sided leg holder's solids (design/game/leg-holder-and-gantry-grip.md,
## Revision 3.1): transfer table with both galleries, the mastless bogie and its
## cradles, one outboard strongback per hand (beam, trunnion, struts, heads and
## noses posed by the clamp release), the tailstock portal with its spindle
## carriage and fork, the sole pallet on the foot rig or the fork (either of
## the two; sole_pallets.gd draws them elsewhere), the headstock and the two
## bay towers.
## Holder members are written for the left hand in leg axes (x lateral with the
## outer side -x, y along the leg from the sole, z toward the rear) and mirror in
## x for the right hand. One record per member; motion records are shared by
## rendering and collision sweeps, so `geometry()` always returns every member
## (absent ones are `hidden`).
var game: Node3D
var spec: Dictionary
var pieces: Dictionary = {}
var hardware: Array[RID] = []
## Query-only shapes are separate from live physics shapes: look-ahead must
## never resize the actual holder. One reusable box per authored member.
var query_boxes: Dictionary = {}
var _materials: Dictionary = {}
const RigPanel = preload("res://scripts/leg_rig_panel.gd")
const HANDS = {"left":-1,"right":1}
const KINDS = {"steel":"506971","contact":"e8b46b","deck":"6f7f86","dark":"263a43","guard":"d9a441","collision":"263a43","collision_contact":"263a43"}
## Solids a look file draws; the second kind touches the robot by design.
const UNDRAWN = ["collision","collision_contact"]
const HolderLook = preload("res://scripts/leg_holder_look.gd")
const StationLook = preload("res://scripts/leg_station_look.gd")
const RIDE = preload("res://scripts/leg_rig_panel.gd").RIDE
const CLAMP_HANDLE = preload("res://scripts/leg_rig_panel.gd").CLAMP_HANDLE
## The leg cart's ride step: its deck's member; its ramps' names start with it.
const STEP = "CradleBogie_step"
## The station's drawn structure (foot clamp, table, walkways, leg cart): its
## records here are UNDRAWN kinds, and apply_geometry poses it from them.
var station: RefCounted
var walkways: Dictionary = {}
## The strongbacks', bay towers' and hip clamp's drawn structure: their records
## here are UNDRAWN kinds and pose it in apply_geometry.
var holder_look: HolderLook

func setup(workshop: Node3D, definition: Dictionary) -> void:
	game = workshop;spec = definition
	for kind in KINDS:_materials[kind] = game.material(Color(KINDS[kind]),.4)
	# One shared unit box, scaled per member: fewer unique meshes to draw.
	var unit := BoxMesh.new()
	for record in geometry(rest_pose()):
		var visual := MeshInstance3D.new();visual.mesh = unit;visual.material_override = _materials[record.kind]
		visual.name = record.id;add_child(visual)
		var piece: Dictionary = {"visual":visual,"solid":record.solid}
		if record.solid:
			var body = StaticBody3D.new();body.name = record.id+"Collision";add_child(body);body.collision_layer = PhysicsLayers.WORLD
			var shape = CollisionShape3D.new();shape.shape = BoxShape3D.new();body.add_child(shape)
			body.set_meta("layout_piece",record.id)
			piece.body = body;piece.shape = shape;hardware.append(body.get_rid())
		pieces[record.id] = piece
	station = StationLook.new();station.build(self,spec,_leaf_segments())
	walkways = station.walkways
	holder_look = HolderLook.new();holder_look.setup(self)
	apply_geometry(geometry(rest_pose()))

## The fresh rig: left hand active and gripping at the build station, walkways
## at STOW (B7), tailstock open with its carriage parked high, headstock parked.
func rest_pose() -> Dictionary:
	var station: float = spec.station_x
	return {"hand":-1,"release":0.0,"holder":lying_frame(station,float(spec.home_z)),"bogie_x":station,"bogie_z":float(spec.home_z),
		"table_x":station,"galleries":[0.0,0.0],"tail":{"axis":float(spec.tailstock.parked_axis),"quill":0.0,"roll":0.0},
		"head":{"travel":0.0,"axis":float(spec.lying_y),"roll":0.0},"towers":{},"pallet":null}

## The holder frame lying on the bogie with its trunnion at `z`.
func lying_frame(x: float, z: float) -> Transform3D:
	return Transform3D(Basis(Vector3.RIGHT,PI/2),Vector3(x,float(spec.lying_y),z-float(spec.holder.trunnion.y)))

## The tailstock spindle frame: the leg frame at the build station, on the
## carriage's axis and rolled with it. The faceplate is fixed to it (3.2).
func spindle_frame(axis: float, roll_deg: float) -> Transform3D:
	return Transform3D(Basis(Vector3.RIGHT,PI/2)*Basis(Vector3.UP,deg_to_rad(roll_deg)),
		Vector3(float(spec.station_x),axis,float(spec.home_z)-float(spec.holder.trunnion.y)))

## The pallet frame on the fork: the arm slides (`quill` m: 0 OPEN, 0.25 HOLD,
## 0.85 ENGAGED) carry it along the lane; at ENGAGED it is the seat pose.
func slide_frame(axis: float, quill: float, roll_deg: float) -> Transform3D:
	return spindle_frame(axis,roll_deg)*Transform3D(Basis.IDENTITY,Vector3(0,quill-float(spec.tailstock.quill.engaged),0))

## Every member's record for one pose. Each mechanism's records depend on a
## few pose inputs only; a sweep that moves one mechanism rebuilds just that
## one (the others come from `_sections`, keyed by their inputs).
func geometry(at: Dictionary) -> Array[Dictionary]:
	var records: Array[Dictionary] = []
	var active: int = at.hand
	records.append_array(_section("table",[at.table_x,at.galleries,at.get("gallery_high"),at.get("rams",[false,false])],func(add):_table(add,at)))
	records.append_array(_section("bogie",[at.bogie_x,at.bogie_z],func(add):_bogie(add,at)))
	for hand in [-1,1]:
		var frame: Transform3D = at.holder if hand==active else lying_frame(at.bogie_x,at.bogie_z)
		var release: float = at.release if hand==active else 5.0
		records.append_array(_section("strongback%d"%hand,[frame,release],func(add):_strongback(add,"L" if hand<0 else "R",frame,hand,release)))
	records.append_array(_section("tailstock",[at.tail],func(add):_tailstock(add,at)))
	records.append_array(_section("pallet",[at.pallet],func(add):_pallet(add,at)))
	records.append_array(_section("headstock",[at.head],func(add):_headstock(add,at)))
	records.append_array(_section("towers",[at.towers],func(add):_towers(add,at)))
	return records

## Cached records per mechanism: {name: {"key", "records"}}. Records are
## read-only to callers (apply_geometry and queries never modify them).
var _sections: Dictionary = {}
func _section(name: String, key: Array, build: Callable) -> Array[Dictionary]:
	var hit: Dictionary = _sections.get(name,{})
	if not hit.is_empty() and hit.key == key:return hit.records
	var records: Array[Dictionary] = []
	# `travel` (0-1) is a small stroke the box doesn't show: the shot pins'.
	var add = func(id: String, frame: Transform3D, lo: Vector3, hi: Vector3, kind: String = "steel", solid: bool = true, hidden: bool = false, travel: float = 0.0):
		records.append({"id":id,"pose":frame*Transform3D(Basis.IDENTITY,(lo+hi)/2),"size":(hi-lo).abs(),"contact":kind in ["contact","collision_contact"],"kind":kind,"solid":solid,"hidden":hidden,"travel":travel})
	build.call(add)
	_sections[name] = {"key":key.duplicate(true),"records":records}
	return records

## The knee ram's davit (kit ram_davit): its mast's distance from the table's
## centre line and place along the deck, the slings' top pins above the deck, the
## arm's reach and how far it folds back.
const RAM_MAST = 3.04
const RAM_Z = 14.5
const RAM_PINS = 2.15
const RAM_REACH = 2.39
const RAM_FOLD = 80.0

## The davit's frame on its deck: +z outboard, its arm reaching along -z when out.
static func ram_frame(side: int, table_x: float, deck: float) -> Transform3D:
	return Transform3D(Basis(Vector3(0,0,-side),Vector3.UP,Vector3(side,0,0)),Vector3(table_x+side*RAM_MAST,deck,RAM_Z))

## Its arm, `out` 0 folded toward the hip end of the deck .. 1 over the knee.
static func ram_turn(side: int, out: float) -> Basis:
	return Basis(Vector3.UP,side*deg_to_rad(RAM_FOLD)*(1.0-out))

static func _span(hand: float, a: float, b: float) -> Vector2:
	return Vector2(minf(hand*a,hand*b),maxf(hand*a,hand*b))

func _table(add: Callable, at: Dictionary) -> void:
	var t: Dictionary = spec.table;var x: float = at.table_x;var w: float = t.half_width
	var world := Transform3D.IDENTITY
	add.call("TransferTable",world,Vector3(x-w,0,t.z[0]),Vector3(x+w,t.thickness,t.z[1]),"collision")
	var g: Dictionary = spec.galleries
	for side in [-1,1]:
		var name: String = "Gallery"+("L" if side<0 else "R")
		var value: float = at.galleries[0 if side<0 else 1]
		var out: float = clampf(value,0,1)
		var deck: float = lerpf(g.heights[1],at.get("gallery_high",g.heights[2]),clampf(value-1,0,1))
		var thick: float = g.thickness
		var d := _span(side,g.deck[0],g.deck[1])
		add.call(name+"_Deck",world,Vector3(x+d.x,deck-thick,g.z[0]),Vector3(x+d.y,deck,g.z[1]),"collision")
		# The leaf slides out to |x| 1.65, cut back over both fold sweeps.
		var inner: float = lerpf(g.deck[0]+.02,g.leaf,out)
		var leaf := _span(side,inner,inner+(g.deck[0]-g.leaf))
		var high: bool = value>1.001
		var segments: Array = _leaf_segments()
		for k in segments.size():
			var seg: Vector2 = segments[k]
			add.call(name+"_Leaf_%d"%k,world,Vector3(x+leaf.x,deck-thick+.01,seg.x),Vector3(x+leaf.y,deck-.01,seg.y),"collision")
			# HIGH work edge: a 0.10 toe board and a low rail at the leaf edge.
			var edge := _span(side,inner,inner+.04)
			add.call(name+"_ToeBoard_%d"%k,world,Vector3(x+edge.x,deck,seg.x),Vector3(x+edge.y,deck+.10,seg.y),"collision",true,not high)
			add.call(name+"_LowRail_%d"%k,world,Vector3(x+edge.x,deck+.46,seg.x),Vector3(x+edge.y,deck+.50,seg.y),"collision",true,not high)
		# The outer rail stands on side clamps outside the deck edge (kit R1), in
		# line with the stair's outer rail: the stair's full 0.55 m reaches the
		# deck (the 0.52 m player passes) and the walking surface stays clear.
		var outer := _span(side,g.deck[1],g.deck[1]+.04)
		add.call(name+"_GuardRail",world,Vector3(x+outer.x,deck+g.guard-.08,g.z[0]),Vector3(x+outer.y,deck+g.guard,g.z[1]),"collision")
		# The knee ram's davit on the deck's edge beam (knee_ram.gd): its mast, and
		# its arm and hoisted ram while they are folded over the deck.
		var davit := ram_frame(side,x,deck);var folded := davit*Transform3D(ram_turn(side,0.0),Vector3.ZERO)
		var away: bool = at.get("rams",[false,false])[0 if side<0 else 1]
		add.call(name+"_RamMast",davit,Vector3(-.06,-.165,-.04),Vector3(.135,2.81,.054),"collision")
		add.call(name+"_RamArm",folded,Vector3(-.07,RAM_PINS+.08,-RAM_REACH),Vector3(.07,RAM_PINS+.26,-.06),"collision",true,away)
		add.call(name+"_RamBar",folded,Vector3(-.17,RAM_PINS-.33,-2.17),Vector3(.17,RAM_PINS+.08,-1.42),"collision",true,away)
		var head_end := _span(side,g.deck[0],g.deck[1])
		add.call(name+"_EndRail",world,Vector3(x+head_end.x,deck+g.guard-.08,g.z[1]-.04),Vector3(x+head_end.y,deck+g.guard,g.z[1]),"collision")
		# Knee-high at the inner foot corner: the rolled calf passes over it.
		var foot_end := _span(side,g.deck[0],g.stair.x[0])
		add.call(name+"_FootRail",world,Vector3(x+foot_end.x,deck+.46,g.z[0]),Vector3(x+foot_end.y,deck+.50,g.z[0]+.04),"collision")
		# The deck's end bar closes once the deck leaves LOW, and so does the
		# stair-head bar on the stair's top posts: the stair never leads into air. The end
		# bar is one bar, as drawn: from the stair the lever shows under it, so a walkway
		# left HIGH can be brought down.
		var stair := _span(side,g.stair.x[0],g.stair.x[1])
		var at_low: bool = deck<=g.heights[1]+.02
		add.call(name+"_Gate",world,Vector3(x+stair.x,deck+g.guard-.08,g.z[0]),Vector3(x+stair.y,deck+g.guard,g.z[0]+.05),"collision",true,at_low)
		var rise: float = g.heights[1]
		add.call(name+"_StairBar",world,Vector3(x+stair.x,rise,g.stair.z[1]-.08),Vector3(x+stair.y,rise+g.guard,g.stair.z[1]-.04),"collision",true,at_low)
		for k in g.towers.size():
			var tz: Array = g.towers[k]
			var tx := _span(side,g.tower_x[0],g.tower_x[1])
			# Telescoping ram: it ends under the deck at every height (kit M).
			add.call(name+"_Tower_%d"%k,world,Vector3(x+tx.x,t.thickness,tz[0]),Vector3(x+tx.y,deck-thick,tz[1]),"collision")
		# Stair: a hidden walking ramp from the table edge to the LOW deck, under
		# the kit's treads (41 degrees in today's footprint, decision B14).
		var run: float = g.stair.z[1]-g.stair.z[0]
		var pitch: float = atan2(rise,run);var length: float = sqrt(run*run+rise*rise)
		var mid := Vector3(x+(stair.x+stair.y)/2,rise/2-.05*cos(pitch),(g.stair.z[0]+g.stair.z[1])/2+.05*sin(pitch))
		var ramp := Transform3D(Basis(Vector3.RIGHT,-pitch),mid)
		add.call(name+"_StairRamp",ramp,Vector3(-(stair.y-stair.x)/2,-.05,-length/2),Vector3((stair.y-stair.x)/2,.05,length/2),"collision")
		# Only the open (table edge) side's rail collides (kit S2/S3, narrower
		# than 0.7 m), just outside the ramp.
		var rail_x: float = (stair.x-.02 if side<0 else stair.y+.02)
		add.call(name+"_StairRail",ramp,Vector3(rail_x-(stair.x+stair.y)/2-.02,g.guard-.08,-length/2),Vector3(rail_x-(stair.x+stair.y)/2+.02,g.guard,length/2),"collision")

## Leaf segments in world z: the deck run with the two fold-sweep cuts removed.
func _leaf_segments() -> Array:
	var g: Dictionary = spec.galleries
	var sole: float = float(spec.home_z)-float(spec.holder.trunnion.y)
	var result: Array = [];var start: float = g.z[0]
	for cut in g.cuts:
		var a: float = sole+float(cut[0]);var b: float = sole+float(cut[1])
		if a>start+.01:result.append(Vector2(start,a))
		start = maxf(start,b)
	if g.z[1]>start+.01:result.append(Vector2(start,g.z[1]))
	return result

func _bogie(add: Callable, at: Dictionary) -> void:
	var b: Dictionary = spec.holder.bogie;var x: float = at.bogie_x;var z: float = at.bogie_z
	var world := Transform3D.IDENTITY
	for side in [-1,1]:
		var m := _span(side,b.member[0],b.member[1])
		add.call("CradleBogie_%d"%side,world,Vector3(x+m.x,b.y[0],z+b.z[0]),Vector3(x+m.y,b.y[1],z+b.z[1]),"collision")
		for k in b.wheel.z.size():
			var w: Vector3 = AssemblyRuntime.vec(b.wheel.size)
			var c := Vector3(x+side*float(b.wheel.x),w.y/2,z+float(b.wheel.z[k]))
			add.call("CradleWheel_%d_%d"%[side,k],world,c-w/2,c+w/2,"collision_contact")
		# Snug open-top cradles under each strongback's beam (beam bottom 0.50).
		var beam: Array = spec.holder.beam[0]
		var sole: float = z-float(spec.holder.trunnion.y)
		for k in b.cradles.size():
			var cz: Array = b.cradles[k]
			var base := _span(side,float(beam[0])-b.wall,float(beam[1])+b.wall)
			add.call("CradleSeat_%d_%d"%[side,k],world,Vector3(x+base.x,b.y[1],sole+cz[0]),Vector3(x+base.y,b.cradle_y[1],sole+cz[1]),"collision")
			for wall in [0,1]:
				var wx := _span(side,float(beam[0])-b.wall,float(beam[0])) if wall==0 else _span(side,float(beam[1]),float(beam[1])+b.wall)
				add.call("CradleWall_%d_%d_%d"%[side,k,wall],world,Vector3(x+wx.x,b.cradle_y[1],sole+cz[0]),Vector3(x+wx.y,b.wall_top,sole+cz[1]),"collision")
	add.call("CradleBogie_rear",world,Vector3(x-b.member[1],b.cross_y[0],z+b.cross[0]),Vector3(x+b.member[1],b.cross_y[1],z+b.cross[1]),"collision")
	# The ride step: its deck, the crosshead and arm that carry it, the bar's
	# post, and the ramps that walk you up onto it from behind and from outboard.
	var r: Dictionary = RIDE
	for piece in [[STEP,r],["CradleBogie_ride_head",r.head],["CradleBogie_ride_arm",r.arm]]:
		var box: Dictionary = piece[1]
		add.call(piece[0],world,Vector3(x+box.x[0],box.y[0],z+box.z[0]),Vector3(x+box.x[1],box.y[1],z+box.z[1]),"collision")
	var post: Vector3 = r.post+Vector3(x,0,z)
	add.call("CradleBogie_ride_post",world,post+Vector3(-.035,0,-.035),post+Vector3(.035,.80,.035),"collision")
	var mid := Vector3(x+(r.x[0]+r.x[1])/2,r.y[1],z+(r.z[0]+r.z[1])/2)
	var half := Vector3((r.x[1]-r.x[0])/2,0,(r.z[1]-r.z[0])/2)
	var fall: float = float(r.y[1])-float(r.toe)
	var ways := {"s":Vector3.FORWARD,"e":Vector3.RIGHT}
	for side in ways:
		var out: Vector3 = ways[side];var run: float = r.ramp[side];var slope := atan2(fall,run)
		var along := Vector3.UP.cross(out)
		var down := out*cos(slope)-Vector3.UP*sin(slope)
		var wide: float = absf(along.dot(half))
		add.call(STEP+"_ramp_"+side,Transform3D(Basis(along,down.cross(along),down),mid+out*absf(out.dot(half))),
			Vector3(-wide,-.01,0),Vector3(wide,0,Vector2(fall,run).length()),"collision")

## One strongback in its frame: release 0 gripping, 0-1 pins out, 1-3 noses
## retract into the head sleeves, 3-5 struts fold down beside the beam.
func _strongback(add: Callable, hand_name: String, frame: Transform3D, hand: float, release: float) -> void:
	var h: Dictionary = spec.holder
	var beam := _span(hand,h.beam[0][0],h.beam[0][1])
	add.call("CradleBeam_"+hand_name,frame,Vector3(beam.x,h.beam[1][0],h.beam[2][0]),Vector3(beam.y,h.beam[1][1],h.beam[2][1]),"collision")
	# The clamp handle's bracket under the foot end (leg_rig_panel.gd), clear of
	# the handle's own swing; its valve is no more solid than the beam's own.
	var pivot_at: Vector3 = CLAMP_HANDLE;var stem := _span(hand,pivot_at.x-.05,pivot_at.x+.05)
	add.call("CradleBeam_"+hand_name+"_stem",frame,Vector3(stem.x,pivot_at.y+.075,h.beam[2][0]),Vector3(stem.y,h.beam[1][0],pivot_at.z+.08),"collision")
	var t: Array = h.trunnion.box
	var tx := _span(hand,t[0][0],t[0][1])
	add.call("CradleTrunnion_"+hand_name,frame,Vector3(tx.x,t[1][0],t[2][0]),Vector3(tx.y,t[1][1],t[2][1]),"collision")
	var fold: float = clampf((release-3)/2,0,1);var retract: float = clampf((release-1)/2,0,1)
	for i in h.stations.size():
		var station: String = ["shin","fork"][i]
		var y: float = h.stations[i]
		var pivot := Vector3(0,y+float(h.strut.pivot[0]),float(h.strut.pivot[1]))
		var folded: Transform3D = frame*Transform3D(Basis.IDENTITY,pivot)*Transform3D(Basis(Vector3.RIGHT,-PI/2*fold),Vector3.ZERO)*Transform3D(Basis.IDENTITY,-pivot)
		var s: float = h.strut.section/2
		var sx := _span(hand,h.strut.x-s,h.strut.x+s)
		var head: Dictionary = h.head
		add.call("CradleStrut_%s_%s"%[hand_name,station],folded,Vector3(sx.x,y-s,head.half),Vector3(sx.y,y+s,h.strut.root_z),"collision")
		var hx := _span(hand,head.x[0],head.x[1])
		add.call("CradleHead_%s_%s"%[hand_name,station],folded,Vector3(hx.x,y-head.half,-head.half),Vector3(hx.y,y+head.half,head.half),"collision",true,false,clampf(release,0,1))
		var nose: Dictionary = h.noses[i]
		var nx := _span(hand,lerpf(h.nose_x[0],h.retracted_x[0],retract),lerpf(h.nose_x[1],h.retracted_x[1],retract))
		add.call("CradleNose_%s_%s"%[hand_name,station],folded,Vector3(nx.x,nose.y[0],nose.z[0]),Vector3(nx.y,nose.y[1],nose.z[1]),"collision_contact" if retract<1 else "collision")

func _tailstock(add: Callable, at: Dictionary) -> void:
	var t: Dictionary = spec.tailstock;var x: float = spec.station_x
	var world := Transform3D.IDENTITY
	for side in [-1,1]:
		var leg := _span(side,t.legs[0],t.legs[1])
		add.call("TailstockLeg_%d"%side,world,Vector3(x+leg.x,0,t.z[0]),Vector3(x+leg.y,t.top,t.z[1]),"collision")
	add.call("TailstockCrosshead",world,Vector3(x-t.legs[1],t.top-t.crosshead,t.z[0]),Vector3(x+t.legs[1],t.top,t.z[1]),"collision")
	var axis: float = at.tail.axis
	add.call("TailstockCarriage",world,Vector3(x-t.legs[0],axis-t.carriage_half,t.z[0]),Vector3(x+t.legs[0],axis+t.carriage_half,t.z[1]),"collision")
	# The faceplate is fixed at the carriage's north face; each arm is a sleeve
	# and a slide telescoping 0.85 m along the lane, its tip slot on the lug pin.
	var spindle := spindle_frame(axis,at.tail.roll)
	var f: Dictionary = t.face
	var back: float = -t.arm_length+.05
	var sleeve_end: float = back+float(t.sleeve)
	var tip: float = sleeve_end+float(at.tail.quill)
	add.call("TailstockFace",spindle,Vector3(-f.half_x,back-f.depth,-f.half_y),Vector3(f.half_x,back,f.half_y),"collision")
	for side in [-1,1]:
		var arm := _span(side,t.arm[0],t.arm[1])
		add.call("TailstockArmSleeve_%d"%side,spindle,Vector3(arm.x,back,-t.arm_half),Vector3(arm.y,sleeve_end,t.arm_half),"collision_contact")
		var slide := _span(side,t.arm[0]+.02,t.arm[1]-.02)
		add.call("TailstockArm_%d"%side,spindle,Vector3(slide.x,tip-float(t.sleeve),-t.slide_half),Vector3(slide.y,tip,t.slide_half),"collision_contact")

## The sole pallet in its sole frame (`at.pallet`): a plate under the six pads
## with the centre opening, two lug pins at the axis and four lift lugs on the
## side edges (Revision 3.3). Hidden while no pallet is on the foot rig or fork.
func _pallet(add: Callable, at: Dictionary) -> void:
	var p: Dictionary = spec.pallet
	var frame: Transform3D = at.pallet if at.pallet is Transform3D else Transform3D(Basis.IDENTITY,Vector3(0,-50,0))
	var hidden: bool = not at.pallet is Transform3D
	var w: float = p.width/2;var o: float = p.opening;var top: float = -.002;var bottom: float = top-float(p.thickness)
	var z0: float = p.centre-p.length/2;var z1: float = p.centre+p.length/2
	add.call("Pallet_toe",frame,Vector3(-w,bottom,z0),Vector3(w,top,-o),"contact",true,hidden)
	add.call("Pallet_heel",frame,Vector3(-w,bottom,o),Vector3(w,top,z1),"contact",true,hidden)
	for side in [-1,1]:
		var sx := _span(side,o,w)
		add.call("Pallet_side_%d"%side,frame,Vector3(sx.x,bottom,-o),Vector3(sx.y,top,o),"contact",true,hidden)
		var pin := _span(side,p.pins[0],p.pins[1])
		var mid: float = (top+bottom)/2
		add.call("PalletPin_%d"%side,frame,Vector3(pin.x,mid-p.pin/2,-p.pin/2),Vector3(pin.y,mid+p.pin/2,p.pin/2),"contact",true,hidden)
	var lug: Dictionary = p.get("lugs",{})
	if lug.is_empty():return
	var n := 0
	for dz in [-float(lug.z),float(lug.z)]:
		for side in [-1,1]:
			n += 1
			var lx := _span(side,lug.x[0],lug.x[1]);var z: float = float(p.centre)+dz;var half: float = float(lug.length)/2
			add.call("PalletLug_%d"%n,frame,Vector3(lx.x,bottom,z-half),Vector3(lx.y,top+float(lug.top),z+half),"contact",true,hidden)

## Headstock: a carriage on its cross-track, a lifting column and an arm to the
## lined idler cup. `travel` 0 parked .. 0.7 at the lane (cup retracted) .. 1
## cup closed on the ball.
func _headstock(add: Callable, at: Dictionary) -> void:
	var hs: Dictionary = spec.headstock;var travel: float = at.head.travel
	var x: float = lerpf(hs.parked_x,spec.station_x,clampf(travel/.7,0,1))
	var back: float = (1-clampf((travel-.7)/.3,0,1))*float(hs.retract)
	var axis: float = at.head.axis;var tz: Array = hs.track_z
	var world := Transform3D.IDENTITY
	add.call("HeadstockCarriage",world,Vector3(x-.5,0,tz[0]),Vector3(x+.5,.5,tz[1]),"collision")
	var column_z: float = (tz[0]+tz[1])/2
	add.call("HeadstockColumn",world,Vector3(x-.25,.5,column_z-.2),Vector3(x+.25,axis+.25,column_z+.2),"collision")
	var sole: float = float(spec.home_z)-float(spec.holder.trunnion.y)
	var cup_end: float = sole+float(hs.cup.y[1])+back
	add.call("HeadstockArm",world,Vector3(x-.2,axis-.2,cup_end),Vector3(x+.2,axis+.2,column_z-.2),"collision")
	var cup := Transform3D(Basis(Vector3.RIGHT,PI/2)*Basis(Vector3.UP,deg_to_rad(at.head.roll)),Vector3(x,axis,sole+back))
	var half: float = hs.cup.half
	# The hand wheel's drive: a low housing beside the track, under the roll ring's
	# path and closed up to the parked carriage, and the upright the wheel bolts to.
	var wheel: Dictionary = hs.wheel;var box: Array = wheel.drive
	add.call("HeadstockDrive",world,Vector3(box[0][0],0,box[2][0]),Vector3(box[0][1],box[1][1],box[2][1]),"collision")
	add.call("HeadstockDrivePost",RigPanel.drive_post(wheel),Vector3(-.06,box[1][1],-.06),Vector3(.06,float(wheel.at[1])+.1,.06),"collision")
	add.call("HeadstockCup",cup,Vector3(-half,hs.cup.y[0],-half),Vector3(half,hs.cup.y[1],half),"collision_contact")

## A fixed tower at each bay stop: base plate, column, a carriage on its inboard
## face and the slew drive that takes the trunnion.
func _towers(add: Callable, at: Dictionary) -> void:
	var tw: Dictionary = spec.towers;var world := Transform3D.IDENTITY
	for lane in HANDS:
		var side: float = HANDS[lane];var x: float = spec.lanes[lane]
		var state: Dictionary = at.towers.get(lane,{})
		var y: float = state.get("y",float(spec.tilt.low));var tilt: float = state.get("tilt",0.0)
		var base := _span(side,tw.base[0],tw.base[1])
		add.call("BayTowerBase_"+lane,world,Vector3(x+base.x,0,tw.base_z[0]),Vector3(x+base.y,.05,tw.base_z[1]),"collision")
		var column := _span(side,tw.x[0],tw.x[1])
		add.call("BayTowerColumn_"+lane,world,Vector3(x+column.x,.05,tw.z[0]),Vector3(x+column.y,tw.top,tw.z[1]),"collision")
		var carriage := _span(side,float(tw.carriage[0])+.15,float(tw.carriage[1]))
		add.call("BayTowerCarriage_"+lane,world,Vector3(x+carriage.x,y-.5,tw.z[0]),Vector3(x+carriage.y,y+.5,tw.z[1]),"collision")
		var slew := _span(side,float(tw.carriage[0]),float(tw.carriage[0])+.15)
		var mid := Vector3(x+(slew.x+slew.y)/2,y,(tw.z[0]+tw.z[1])/2)
		add.call("BayTowerSlew_"+lane,Transform3D(Basis(Vector3.RIGHT,deg_to_rad(90-tilt)),mid),Vector3(-(slew.y-slew.x)/2,-.5,-.5),Vector3((slew.y-slew.x)/2,.5,.5),"collision_contact")

## Members that stand on the floor or the table and slide with it: the table
## itself and the gallery towers and stairs.
static func grounded(id: String) -> bool:
	return id=="TransferTable" or (id.begins_with("Gallery") and (id.contains("_Tower") or id.contains("_Stair")))

## Query shapes for the sole pallet alone in a given sole frame (the foot rig
## sweeps the pallet it carries).
func pallet_query(frame: Transform3D) -> Array[Dictionary]:
	return _queries(pallet_records(frame))

## The sole pallet's member records in a given sole frame: one pallet type,
## so sole_pallets.gd draws the pallets off the rig from these.
func pallet_records(frame: Transform3D) -> Array[Dictionary]:
	var records: Array[Dictionary] = []
	var add = func(id: String, f: Transform3D, lo: Vector3, hi: Vector3, kind: String = "steel", solid: bool = true, hidden: bool = false):
		records.append({"id":id,"pose":f*Transform3D(Basis.IDENTITY,(lo+hi)/2),"size":(hi-lo).abs(),"contact":kind in ["contact","collision_contact"],"kind":kind,"solid":solid,"hidden":hidden})
	_pallet(add,{"pallet":frame})
	return records

func query_geometry(at: Dictionary, only: Callable = Callable()) -> Array[Dictionary]:
	var records: Array[Dictionary] = []
	for record in geometry(at):
		if only.is_valid() and not only.call(record.id):continue
		records.append(record)
	return _queries(records)

func _queries(records: Array[Dictionary]) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for record in records:
		if not record.solid or record.hidden:continue
		if not query_boxes.has(record.id):query_boxes[record.id] = BoxShape3D.new()
		var shape: BoxShape3D = query_boxes[record.id]
		if not shape.size.is_equal_approx(record.size):shape.size = record.size
		result.append({"shape":shape,"world":record.pose,"margin":-.003,"id":record.id})
	return result

func apply_geometry(records: Array[Dictionary]) -> void:
	for record in records:
		var piece: Dictionary = pieces[record.id]
		var visual: MeshInstance3D = piece.visual
		var shown_now: bool = not record.hidden and not record.kind in UNDRAWN
		if visual.visible != shown_now:visual.visible = shown_now
		var shown := Transform3D(record.pose.basis*Basis.from_scale(record.size),record.pose.origin)
		if not visual.transform.is_equal_approx(shown):visual.transform = shown
		if not piece.solid:continue
		var body: StaticBody3D = piece.body
		var layer: int = 0 if record.hidden else PhysicsLayers.WORLD
		if body.collision_layer != layer:body.collision_layer = layer
		var pose := Transform3D(record.pose.basis.orthonormalized(),record.pose.origin)
		if body.global_transform != pose:
			body.global_transform = pose
			body.force_update_transform();PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,body.global_transform)
		if not piece.shape.shape.size.is_equal_approx(record.size):piece.shape.shape.size = record.size
	if station != null:station.pose(records)
	if holder_look != null:holder_look.pose(records)

## The drawn part a ghost of `member`'s next stop copies: its own box when no
## look draws it.
func drawn(member: String) -> Node3D:
	for look in [station,holder_look]:
		var node: Node3D = look.drawn(member)
		if node != null:return node
	return pieces[member].visual

## Bodies that move with the active leg's pallet or that the foot rig touches.
func pallet_rids() -> Array[RID]:
	var result: Array[RID] = []
	for id in pieces:
		if str(id).begins_with("Pallet") and pieces[id].solid:result.append(pieces[id].body.get_rid())
	return result

## Whether `body` is a deck, leaf, stair, the table or the cart's step: the
## player rides these.
func walk_surface(body: CollisionObject3D) -> bool:
	if body==null or not is_ancestor_of(body):return false
	var id: String = str(body.get_meta("layout_piece",""))
	return id=="TransferTable" or (id.begins_with("Gallery") and not id.contains("_Ram")) or id.begins_with(STEP)
