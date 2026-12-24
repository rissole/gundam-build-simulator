extends "res://tests/kit/harness.gd"
## Look-demo equipment clearance (design/game/equipment-clearance-2026-12-20.md).
## The approved-look foot, legs and hip are coarse inflated boxes in each load's
## own frame. Every state they pass through is posed with the real equipment
## geometry functions (leg rig snapshot, foot rig and carrier poses, heavy module
## rig and gantry hook frames, access frames, crane routes) and measured with
## physics shape queries. Clearance is how far every face of an envelope box can
## grow before it touches a collider (box-inflation distance, conservative at
## corners). One fresh workshop boot; no stage replay, motion or rendering.
const MARGIN = .5
## Below this the test records a pass or fail; above it nothing is reported.
const SEARCH = 1.2
const ENV_LAYER = 1 << 12
## Moving holder members against fixed equipment, floor and table: equipment
## to equipment needs no coarse-part margin, only daylight.
const HOLDER_WORLD = .05
## Deferred rows are a ratchet: one entry per rule, member family, envelope and
## state family with its worst clearance. A new entry or a worse clearance
## fails. Rewrite after a deliberate change with WRITE_CLEARANCE_RATCHET=1.
const RATCHET_PATH = "res://tests/equipment_clearance_deferred.json"

## Robot coordinates (X right, Y forward, Z up, metres) per the approved
## envelopes; converted below into each load's own frame.
## Leg: hip/ankle at robot X ±1.10; leg-local = (X−hipX, Z, −Y). Boxes are
## written for the left leg (outer side −X) and mirrored for the right.
const LEG_BOXES = [
	{"id":"thigh","x":[-2.25,-0.10],"y":[-1.00,1.00],"z":[5.10,8.55],"armour":true},
	{"id":"hip_ball","x":[-1.55,-0.65],"y":[-0.45,0.45],"z":[8.55,9.65],"socket":true},
	{"id":"calf","x":[-2.10,-0.10],"y":[-1.75,0.65],"z":[1.00,5.10],"armour":true},
	{"id":"ankle_guards","x":[-1.83,-0.37],"y":[-0.90,1.00],"z":[0.00,1.60],"armour":true},
	{"id":"foot_shell","x":[-1.83,-0.37],"y":[-0.90,2.46],"z":[0.00,0.70],"armour":true}]
## Hip: pelvis-local = (X, Z−9.2, −Y). `hip_body` joins the existing hip's
## housings and lower lugs (Z8.49) with the fixed armour (caps to |X|1.81, the
## rear centre skirt to Y−1.00, the central front plate's face at Y+.92);
## `waist` holds the bands and the existing yoke/cradle (to Z11.42). Rings,
## stop cages, rear side skirts, outer plates and front guards go on at the
## gantry after the legs.
const HIP_BOXES = [
	{"id":"hip_body","x":[-1.81,1.81],"y":[-1.00,0.92],"z":[8.49,10.40]},
	{"id":"waist","x":[-1.10,1.10],"y":[-0.80,0.80],"z":[10.40,11.42]},
	{"id":"rear_centre_skirt","x":[-0.60,0.60],"y":[-1.00,-0.90],"z":[8.95,10.45],"armour":true},
	{"id":"socket_cap_L","x":[-1.81,-1.24],"y":[-0.45,0.45],"z":[9.85,10.40],"armour":true},
	{"id":"socket_cap_R","x":[1.24,1.81],"y":[-0.45,0.45],"z":[9.85,10.40],"armour":true},
	{"id":"waist_bands","x":[-1.10,1.10],"y":[-0.80,0.80],"z":[10.40,11.25],"armour":true}]
const HIP_LATE_BOXES = [
	{"id":"socket_rings_L","x":[-2.01,-1.24],"y":[-0.81,0.81],"z":[8.49,9.40]},
	{"id":"socket_rings_R","x":[1.24,2.01],"y":[-0.81,0.81],"z":[8.49,9.40]},
	{"id":"rear_side_skirt_L","x":[-1.62,-0.60],"y":[-1.00,-0.90],"z":[8.95,10.45],"armour":true},
	{"id":"rear_side_skirt_R","x":[0.60,1.62],"y":[-1.00,-0.90],"z":[8.95,10.45],"armour":true},
	{"id":"outer_plate_L","x":[-2.20,-1.84],"y":[-0.50,0.50],"z":[9.00,10.35],"armour":true},
	{"id":"outer_plate_R","x":[1.84,2.20],"y":[-0.50,0.50],"z":[9.00,10.35],"armour":true},
	{"id":"front_guard_L","x":[-1.70,-0.37],"y":[0.90,1.08],"z":[7.85,10.35],"armour":true},
	{"id":"front_guard_R","x":[0.37,1.70],"y":[0.90,1.08],"z":[7.85,10.35],"armour":true}]

var game: Node
var space: PhysicsDirectSpaceState3D
var rail
var cradle
var access
var supports
var carrier
var fixture
var blockout
var env_bodies: Array[StaticBody3D] = []
var rows: Array[Dictionary] = []
var deferred_kinds: Dictionary = {}
var deferred: Dictionary = {}
var measured: Dictionary = {}
var beams_nearer: Dictionary = {}
var query := PhysicsShapeQueryParameters3D.new()
var probe := BoxShape3D.new()

func _initialize() -> void:run.call_deferred()

func run() -> void:
	game=instantiate_workshop(self)
	await frames(2)
	game.set_paused(true)
	space=game.get_world_3d().direct_space_state
	rail=game.equipment.get_equipment("leg_rail");cradle=rail.layout.cradle
	access=game.equipment.get_equipment("workshop_access")
	supports=game.equipment.get_equipment("module_supports")
	carrier=game.equipment.get_equipment("foot_carrier")
	fixture=game.equipment.get_equipment("foot_jig")
	blockout=game.leg_layout.blockout
	query.shape=probe;query.collide_with_areas=false
	_leg_states()
	_foot_envelope()
	_foot_states()
	_hip_states()
	_empty_return_sweeps()
	_report()
	var passed=checks.all(func(c):return c.passed)
	print("EQUIPMENT_CLEARANCE ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free();quit(0 if passed else 1)

# --- Envelopes --------------------------------------------------------------

static func _robot_box(entry: Dictionary, mirror: bool = false) -> Dictionary:
	var x: Array=entry.x
	if mirror:x=[-float(entry.x[1]),-float(entry.x[0])]
	return {"id":entry.id,"armour":entry.get("armour",false),"socket":entry.get("socket",false),"x":x,"y":entry.y,"z":entry.z}

## Robot-coordinate box → {center,size} in a frame whose local axes are
## (X−ox, Z−oz, −(Y−oy)).
static func _local(box: Dictionary, origin: Vector3) -> Dictionary:
	var lo=Vector3(float(box.x[0])-origin.x,float(box.z[0])-origin.z,-(float(box.y[1])-origin.y))
	var hi=Vector3(float(box.x[1])-origin.x,float(box.z[1])-origin.z,-(float(box.y[0])-origin.y))
	return {"id":box.id,"armour":box.armour,"socket":box.get("socket",false),"center":(lo+hi)/2,"size":hi-lo}

func leg_boxes(leg: String) -> Array:
	var right=leg=="right_leg";var hip_x=1.10 if right else -1.10
	return LEG_BOXES.map(func(entry):return _local(_robot_box(entry,right),Vector3(hip_x,0,0)))

## The foot assembly's own origin sits 0.8 above and 0.7 ahead of the sole point
## under the ankle (`foot_carrier.root_offset`).
func foot_boxes() -> Array:
	var offset: Vector3=AssemblyRuntime.vec(game.leg_layout.layout().foot_carrier.root_offset)
	var result: Array=[]
	for entry in LEG_BOXES:
		if not entry.id in ["ankle_guards","foot_shell"]:continue
		var box=_local(_robot_box(entry),Vector3(-1.10,0,0))
		box.center-=offset;result.append(box)
	return result

func hip_boxes(late: bool) -> Array:
	var list: Array=HIP_BOXES+(HIP_LATE_BOXES if late else [])
	return list.map(func(entry):return _local(_robot_box(entry),Vector3(0,0,9.2)))

# --- Measurement ------------------------------------------------------------

func _rid_name(info: Dictionary) -> String:
	var node=info.get("collider")
	if node is Node:
		for key in ["blockout_id","layout_piece"]:
			if node.has_meta(key):return str(node.get_meta(key))
		# Unnamed equipment solids: the owning equipment and the node name.
		var owner: Node=node.get_parent()
		while owner!=null and owner!=game and str(owner.get("equipment_id")) in ["","<null>"]:owner=owner.get_parent()
		var prefix: String=str(owner.get("equipment_id")) if owner!=null and owner!=game else "world"
		return prefix+"/"+str(node.name).replace("@","")
	return str(info.get("rid"))

func _hits(at: Transform3D, size: Vector3, grow: float, mask: int, exclude: Array[RID]) -> Array[Dictionary]:
	probe.size=(size+Vector3.ONE*2*grow).max(Vector3.ONE*.002)
	query.transform=at;query.collision_mask=mask;query.exclude=exclude
	return space.intersect_shape(query,64)

## Largest growth (from −limit to SEARCH) before the box touches something, per
## collider found within SEARCH.
func _clearances(at: Transform3D, size: Vector3, mask: int, exclude: Array[RID]) -> Array[Dictionary]:
	var result: Array[Dictionary]=[]
	var found=_hits(at,size,SEARCH,mask,exclude)
	var seen: Dictionary={}
	for info in found:
		if seen.has(info.rid):continue
		seen[info.rid]=true
		var others: Array[RID]=exclude.duplicate()
		for other in found:
			if other.rid!=info.rid and not others.has(other.rid):others.append(other.rid)
		var lo=-minf(size.x,minf(size.y,size.z))/2+.002;var hi=SEARCH
		for step in 14:
			var mid=(lo+hi)/2
			if _hits(at,size,mid,mask,others).is_empty():lo=mid
			else:hi=mid
		result.append({"name":_rid_name(info),"clearance":snappedf(lo,.01)})
	return result

func _set_envelopes(loads: Array) -> void:
	var index=0
	for item in loads:
		for box in item.boxes:
			if index>=env_bodies.size():
				var body=StaticBody3D.new();body.collision_layer=ENV_LAYER;body.collision_mask=0
				var shape=CollisionShape3D.new();shape.shape=BoxShape3D.new();body.add_child(shape)
				game.add_child(body);env_bodies.append(body)
			var body: StaticBody3D=env_bodies[index]
			body.get_child(0).shape.size=box.size
			body.set_meta("blockout_id",item.name+":"+box.id)
			body.global_transform=item.frame*Transform3D(Basis.IDENTITY,box.center)
			body.collision_layer=ENV_LAYER
			PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,body.global_transform)
			index+=1
	for i in range(index,env_bodies.size()):env_bodies[i].collision_layer=0

## One state: `loads` [{name, frame, boxes, check, in_socket}] against the
## posed equipment; `holder` [{id, pose, size, contact}] is the machine
## supporting the load, excluded from the equipment pass (`holder_rids`) and
## checked against every envelope instead. `rest` marks a load resting on its
## rig, where the floor under the rig is not an obstacle.
func measure(equipment: String, state: String, loads: Array, holder: Array = [], holder_rids: Array[RID] = [], rest: bool = false, holder_world: bool = false) -> void:
	measured[equipment]=measured.get(equipment,0)+1
	_set_envelopes(loads)
	var exclude: Array[RID]=holder_rids.duplicate()
	if rest:exclude.append(blockout.pieces.floor.body.get_rid())
	for item in loads:
		if not item.get("check",true):continue
		for box in item.boxes:
			# The ball enters the hip socket on the last of the rise.
			if box.socket and item.get("in_socket",false):continue
			var at: Transform3D=item.frame*Transform3D(Basis.IDENTITY,box.center)
			for hit in _clearances(at,box.size,PhysicsLayers.WORLD,exclude):
				_row(equipment,state,item.name+":"+box.id,hit.name,hit.clearance,_required(box.id,hit.name),hit.name)
	for member in holder:
		var mine: Array[RID]=[]
		# Extended noses pass through windows in the outer pads to the structure
		# (user approval 2026-12-21; _pad_windows checks they fit them): never an
		# armour finding. Retracted noses are structure like the heads.
		if member.id.begins_with("CradleNose") and member.contact:continue
		for hit in _clearances(member.pose,member.size,ENV_LAYER,mine):
			if member.contact:
				# Contacts touch the structure by design; only armour plates
				# they would pass through are recorded.
				if not ARMOUR.any(func(word):return hit.name.contains(word)):continue
				_row(equipment,state,hit.name,member.id+" (contact)",hit.clearance,0.0,member.id)
			else:_row(equipment,state,hit.name,member.id+" (holder)",hit.clearance,MARGIN,member.id)
	# The moving leg holder against the floor, table and fixed equipment, loaded
	# and empty (the bogie rides the floor).
	if not holder_world:return
	for member in holder:
		if member.id.begins_with("CradleBogie"):continue
		for hit in _clearances(member.pose,member.size,PhysicsLayers.WORLD,exclude):
			_row(equipment,state,"holder:"+member.id,hit.name,hit.clearance,HOLDER_WORLD,member.id)

const ARMOUR = ["skirt","plate","guard_","cap_","band","thigh","calf"]

## The sole is the robot's ground datum, exact in every model: a standing foot
## at the bottom of the rise keeps the rig's fixed 0.2 m above the floor.
## A sole pallet under it is exact equipment geometry and keeps the same.
func _required(box_id: String, collider: String) -> float:
	if collider=="floor" and (box_id in ["foot_shell","ankle_guards"] or box_id.begins_with("pallet_")):return .15
	return MARGIN

func _row(equipment: String, state: String, load_box: String, other: String, clearance: float, required: float, member: String) -> void:
	if clearance>=SEARCH-.01:return
	var row={"equipment":equipment,"state":state,"envelope":load_box,"collider":other,"member":member,"clearance":clearance,"required":required,"pass":clearance>=required-.005}
	row.deferred=_deferral(row) if not row.pass else ""
	rows.append(row)
	if row.deferred.is_empty():return
	deferred_kinds[row.deferred]=deferred_kinds.get(row.deferred,0)+1
	var key=" | ".join([row.deferred,_family(member),_envelope_key(row),_state_family(state)])
	if not deferred.has(key) or clearance<deferred[key]:deferred[key]=clearance

static func _family(name: String) -> String:
	var strip=RegEx.create_from_string("[_-]?-?\\d+(\\.\\d+)?")
	return strip.sub(name.get_slice("/",name.get_slice_count("/")-1),"",true)

## Whose envelope: the leg the state moves ("own"), another leg, or the load.
static func _envelope_key(row: Dictionary) -> String:
	var load: String=row.envelope.get_slice(":",0);var box: String=row.envelope.get_slice(":",1)
	if load.ends_with("_leg"):
		if row.state.contains("queued"):return "queued leg:"+box
		return ("own:" if row.state.begins_with(load) else "other leg:")+box
	return row.envelope

static func _state_family(state: String) -> String:
	var result=RegEx.create_from_string("\\s*\\(.*?\\)").sub(state,"",true)
	result=RegEx.create_from_string("(left|right)_leg |, leg \\d+ at \\d+%|path [\\d.]+|-?\\d+°").sub(result,"",true)
	return result.strip_edges()

## Failures that need a design decision before equipment can change (see the
## clearance document's proposals). They are reported, held by the ratchet.
## P1 and P3 (the leg holder) are resolved by the one-sided outboard holder
## (design/game/leg-holder-and-gantry-grip.md, Revision 3.1): no leg rows defer.
func _deferral(row: Dictionary) -> String:
	# R3.1-T (the tailstock portal over the foot dispatch) is resolved: the
	# dispatch moved 1.70 m south and the fork telescopes (Revision 3.2).
	# P2 (the gantry's hold through the rear skirts) is resolved: the grip
	# takes the PV-100 horns in the rear outer windows (gantry grip, Part 2).
	if _beams_up(row):return BEAMS_UP
	return ""

## B3, the Foot cradle's tip-up clamp beams: a known shortfall, decided with
## the design. Their hinge sits above the beams, so raised they stand 0.26 m
## toward the foot: 0.46-0.48 m from the coarse foot shell and 0.37-0.41 m from
## pallet #2, under the 0.5 m margin. The user approved the design on
## 2026-12-23 from the sketch that showed it. The drawn pieces clear the
## armoured foot by 361 mm and its pallet by 250 mm (clamp_beams_test).
## Only the tipping frame's own solids defer, against the foot shell and
## pallet #2's toe box, while the foot stands on the foot rig at dispatch or
## the crane lands the right foot there. Any other solid, box or state fails,
## and so do these once nearer than the ratchet.
const BEAMS_UP = "B3 raised clamp beams"
const BEAMS_UP_SOLIDS = ["ClampBeamCollision","ClampBeamCrossCollision","ToeCarriageBarCollision"]
static func _beams_up(row: Dictionary) -> bool:
	var solid: String=row.member
	if not solid.begins_with("foot_jig/") or not _family(solid) in BEAMS_UP_SOLIDS:return false
	var state: String=row.state
	if state.begins_with("foot on the carrier, path "):
		return row.envelope=="foot:foot_shell" and float(state.get_slice("path ",1))<=1.0
	if RegEx.create_from_string("^right_foot crane trip, leg [56] at ").search(state)!=null:
		return row.envelope in ["right_foot:foot_shell","pallet_2:pallet_toe"]
	return false

## What `action` measures, kept out of the report and the ratchet: its
## deferred entries and its rows.
func _apart(action: Callable) -> Dictionary:
	var kept: Array=[rows,deferred,deferred_kinds,measured]
	rows=[];deferred={};deferred_kinds={};measured={}
	action.call()
	var found: Dictionary={"deferred":deferred,"rows":rows}
	rows=kept[0];deferred=kept[1];deferred_kinds=kept[2];measured=kept[3]
	return found

# --- Leg rig ----------------------------------------------------------------

## A leg rig joint state (rail._state() shape). Defaults: the leg lying at its
## hip notch, clamps engaged, headstock parked, tailstock AWAY holding the
## pallet, the strongback-side gallery stowed and the other LOW.
func _rail_state(leg: String, values: Dictionary) -> Dictionary:
	var lane="right" if leg=="right_leg" else "left"
	var tail: Dictionary=rail.spec.tailstock
	var state={"index_x":float(rail.spec.lanes[lane]),"travel_z":float(rail.spec.home_z),"tilt_deg":0.0,"rise_m":0.0,"roll_deg":0.0,"roll_height_m":0.0,"release":0.0,"engaged":true,"lane":lane,
		"headstock":0.0,"tail_carriage":0.0,"tail_quill":float(tail.quill.hold),"latched":true,"gallery_l":0.0 if lane=="left" else 1.0,"gallery_r":0.0 if lane=="right" else 1.0}
	state.merge(values,true)
	return state

## Build-station states: galleries LOW, heads gripping (headstock on the ball,
## tailstock ENGAGED on the pallet's lug pins).
func _station(values: Dictionary = {}) -> Dictionary:
	var result={"index_x":float(rail.spec.station_x),"gallery_l":1.0,"gallery_r":1.0,"headstock":1.0,"tail_quill":float(rail.spec.tailstock.quill.engaged)}
	result.merge(values,true)
	return result

func _cradle_records(state: Dictionary) -> Array:
	var records: Array=cradle.geometry(rail.snapshot_pose(state))
	cradle.apply_geometry(records)
	return records

## Solid, visible holder members (wheels roll on the floor by design).
func _holder(records: Array) -> Array:
	return records.filter(func(r):return r.solid and not r.hidden and not r.id.begins_with("CradleWheel"))

## Members that move with the strongbacks and bogie, for the holder-against-
## world pass; the fixed portal, headstock, table, galleries and towers are the
## world they must clear (the beam rests in the bogie cradles by design).
static func _moving_member(id: String) -> bool:
	for prefix in ["CradleBeam","CradleTrunnion","CradleStrut","CradleHead","CradleNose"]:
		if id.begins_with(prefix):return true
	return false

func _docked(leg: String) -> Transform3D:
	return rail.snapshot_pose(_rail_state(leg,{"travel_z":float(rail.spec.bay_z),"tilt_deg":90.0,"rise_m":float(rail.spec.dock_rise)})).frame

func _access(values: Dictionary) -> void:
	blockout.apply_frames(access.frames_at(values))

func _hip_docked(late: bool) -> Dictionary:
	return {"name":"hip","frame":Layout().authored_pose(supports.spec.receiver_pose),"boxes":hip_boxes(late),"check":false}

static func Layout():return preload("res://scripts/hangar_layout.gd")

## Measures one leg-rig state: the leg's envelopes against the posed world,
## every holder member against the envelopes, and the moving holder members
## against the world including the rig's own fixed members (table, galleries,
## towers, portal, headstock).
func _leg_rig_row(label: String, state: Dictionary, loads: Array) -> void:
	var records=_cradle_records(state)
	var holder: Array=_holder(records)
	# A gripping headstock's arm and cup hold the hip ball: contacts.
	if float(state.headstock)>=.5:
		holder=holder.map(func(r):
			if not r.id.begins_with("Headstock"):return r
			var held: Dictionary=r.duplicate();held.contact=true;return held)
	measure("leg rig",label,loads,holder,cradle.hardware,false,false)
	var moving: Array=holder.filter(func(r):return _moving_member(r.id))
	var own: Array[RID]=[]
	for record in records:
		if not _moving_member(record.id) and not record.id.begins_with("CradleBogie") and not record.id.begins_with("CradleSeat") and not record.id.begins_with("CradleWall") and not record.id.begins_with("CradleWheel"):continue
		if cradle.pieces.has(record.id) and cradle.pieces[record.id].has("body"):own.append(cradle.pieces[record.id].body.get_rid())
	# At the bay the trunnion sits in the tower carriage's slew drive.
	if absf(float(state.travel_z)-float(rail.spec.bay_z))<=.001:
		for id in ["BayTowerCarriage_"+state.lane,"BayTowerSlew_"+state.lane]:own.append(cradle.pieces[id].body.get_rid())
	for member in moving:
		# Noses seat in the leg's windows; struts and heads are structure.
		if member.contact:continue
		for hit in _clearances(member.pose,member.size,PhysicsLayers.WORLD,own):
			_row("leg rig",label,"holder:"+member.id,hit.name,hit.clearance,HOLDER_WORLD,member.id)

## The outer pad windows (design: look change 2, approved 2026-12-21), leg
## frame y from the sole: LG-410 mid-calf for the shin nose, LG-210's
## lower-edge notch for the fork nose.
const PAD_WINDOWS = {"shin":[2.69,2.91],"fork":[5.98,6.22]}

## Each pickup nose lies inside its pad window along the leg.
func _pad_windows() -> void:
	var holder: Dictionary=rail.spec.holder
	for i in holder.stations.size():
		var station: String=["shin","fork"][i]
		var band: Array=holder.noses[i].y;var window: Array=PAD_WINDOWS[station]
		expect(float(band[0])>=float(window[0])-.001 and float(band[1])<=float(window[1])+.001,"the "+station+" nose (y "+str(band)+") lies inside its pad window "+str(window))

func _leg_states() -> void:
	_pad_windows()
	var lift_max: float=rail._lift_max()
	var q: Dictionary=rail.spec.tailstock.quill
	for leg in ["left_leg","right_leg"]:
		var boxes=leg_boxes(leg)
		var other="left_leg" if leg=="right_leg" else ""
		var states: Array=[]
		_access({})
		states.append(["lying at the build station, heads gripping",_station(),{}])
		for release in [1.0,2.0,3.0,4.0,5.0]:states.append(["releasing at the build station (release %d)"%int(release),_station({"release":release}),{}])
		states.append(["lifting on the heads (lift half)",_station({"release":5.0,"roll_height_m":lift_max/2}),{}])
		for roll in range(0,181,15):
			states.append(["bare leg rolled %d° on the heads"%roll,_station({"release":5.0,"roll_height_m":lift_max,"roll_deg":float(roll)}),{}])
		states.append(["bare leg rolled 180° on the heads, galleries HIGH",_station({"release":5.0,"roll_height_m":lift_max,"roll_deg":180.0,"gallery_l":2.0,"gallery_r":2.0}),{}])
		states.append(["lying at the build station, heads parked",_station({"headstock":0.0,"tail_quill":float(q.hold)}),{}])
		states.append(["lying at its hip notch",{},{}])
		if leg=="left_leg":states.append(["lying at the parking notch",{"index_x":float(rail.spec.lanes.parking)},{}])
		for z in [17.0,20.0,23.0,26.0]:states.append(["lying, travelling to the bay (z %.0f)"%z,{"travel_z":z},{}])
		var open={"8.4":1.0,"rear":1.0}
		for tilt in [10.0,20.0,30.0,40.0,50.0,60.0,70.0,75.0,80.0,85.0,90.0]:states.append(["tilting at the bay stop (%d°)"%int(tilt),{"travel_z":float(rail.spec.bay_z),"tilt_deg":tilt},open])
		for rise in [.6,float(rail.spec.dock_rise)]:states.append(["rising into the hip (%.1f m)"%rise,{"travel_z":float(rail.spec.bay_z),"tilt_deg":90.0,"rise_m":rise},open])
		for item in states:
			_access(item[2])
			var state=_rail_state(leg,item[1])
			var frame: Transform3D=rail.snapshot_pose(state).frame
			var loads=[{"name":leg,"frame":frame,"boxes":boxes,"in_socket":float(state.rise_m)>0}]
			if not other.is_empty():loads.append({"name":other,"frame":_docked(other),"boxes":leg_boxes(other),"check":false})
			if item[2].has("8.4"):loads.append(_hip_docked(false))
			_leg_rig_row(leg+" "+item[0],state,loads)
		# Clamps release and the empty holder returns past the docked leg.
		var docked=_docked(leg)
		var returning: Array=[]
		for release in [1.0,2.0,3.0,4.0,5.0]:returning.append(["release step %d at the dock"%int(release),{"release":release}])
		var bay=float(rail.spec.bay_z)
		for pose in [[1.2,90.0,bay],[0.0,90.0,bay],[0.0,45.0,bay],[0.0,0.0,bay],[0.0,0.0,20.0]]:
			returning.append(["empty holder returning (rise %.1f, tilt %d°, z %.1f)"%pose,{"release":5.0,"engaged":false,"rise_m":pose[0],"tilt_deg":pose[1],"travel_z":pose[2]}])
		for item in returning:
			_access({"8.4":1.0,"rear":1.0})
			var values={"travel_z":bay,"tilt_deg":90.0,"rise_m":float(rail.spec.dock_rise)};values.merge(item[1],true)
			var loads=[{"name":leg,"frame":docked,"boxes":boxes,"check":false},_hip_docked(false)]
			if not other.is_empty():loads.append({"name":other,"frame":_docked(other),"boxes":leg_boxes(other),"check":false})
			_leg_rig_row(leg+" "+item[0],_rail_state(leg,values),loads)
	# NEXT LEG, then the empty right hand's GRAB beside the queued right leg on
	# the table (tailstock open, the pallet back on the foot rig).
	var queued: Transform3D=cradle.lying_frame(float(rail.spec.station_x),float(rail.spec.home_z))
	_access({})
	for release in [5.0,4.0,3.0,2.0,1.0,0.0]:
		var state=_rail_state("right_leg",_station({"release":release,"engaged":false,"headstock":0.0,"tail_carriage":1.0,"tail_quill":0.0,"latched":false}))
		var loads=[{"name":"right_leg","frame":queued,"boxes":leg_boxes("right_leg")},{"name":"left_leg","frame":_docked("left_leg"),"boxes":leg_boxes("left_leg"),"check":false}]
		_leg_rig_row("empty right hand gripping the queued right leg (release %d)"%int(release),state,loads)
	# Rig parked empty at its table; both legs docked under the finished hip.
	_cradle_records(_rail_state("right_leg",_station({"release":5.0,"engaged":false,"headstock":0.0})))
	for values in [{},{"8.4":1.0,"rear":1.0}]:
		_access(values)
		var loads=[{"name":"left_leg","frame":_docked("left_leg"),"boxes":leg_boxes("left_leg"),"in_socket":true},{"name":"right_leg","frame":_docked("right_leg"),"boxes":leg_boxes("right_leg"),"in_socket":true}]
		measure("gantry","both legs docked, lower gantry "+("open" if values.has("8.4") else "closed"),loads)
	_access({})
	# Back to the live rig pose.
	_cradle_records(rail._state())

# --- Foot rig, crane and carrier ---------------------------------------------

## The coarse foot boxes hold the FA-02 foot: every source in
## assets/foot-fa02/sources.json (foot frame: x inner, y up from the sole, -z
## forward) lies inside foot_shell or ankle_guards, the ankle at robot X −1.10.
func _foot_envelope() -> void:
	var boxes: Array=LEG_BOXES.filter(func(entry):return entry.id in ["foot_shell","ankle_guards"])
	var outside: Array=[]
	var records: Dictionary=preload("res://scripts/foot_sources.gd").data().sources
	for uid in records:
		var lo: Array=records[uid].bounds.source[0];var hi: Array=records[uid].bounds.source[1]
		var held: bool=boxes.any(func(entry):
			var e:=1e-4
			return float(lo[0])-1.10>=float(entry.x[0])-e and float(hi[0])-1.10<=float(entry.x[1])+e \
				and -float(hi[2])>=float(entry.y[0])-e and -float(lo[2])<=float(entry.y[1])+e \
				and float(lo[1])>=float(entry.z[0])-e and float(hi[1])<=float(entry.z[1])+e)
		if not held:outside.append(uid)
	expect(outside.is_empty(),"the coarse foot boxes hold every FA-02 foot source "+str(outside.slice(0,4)))

func _foot_states() -> void:
	var boxes=foot_boxes()
	# The frame-up jig rolls the foot from upright to sole-out (0°–90°).
	var clamps: Array[RID]=fixture.hardware.duplicate()
	for degrees in [0,30,60,90]:
		fixture.roll_deg=float(degrees);fixture._pose()
		var pose: Transform3D=game.runtime.node("foot").global_transform
		measure("foot rig","foot rolled %d° on the foot jig"%degrees,[{"name":"foot","frame":pose,"boxes":boxes}],[],clamps,true)
	fixture.roll_deg=0.0;fixture._pose()
	var carrier_rids: Array[RID]=[];preload("res://scripts/motion_sweep.gd").collect_rids(carrier,carrier_rids)
	# Sole pallet #1 rides the sole support under the foot (foot T04).
	carrier_rids.append_array(cradle.pallet_rids())
	# The right foot arrives after the left foot left the cradle: clamp beams up, sole support up.
	var foot_location: String=game.model.assemblies.foot.location
	game.model.assemblies.foot.location="support:foot_carrier";fixture.rear_clamps_closed=false;fixture.beams_deg=90.0;fixture._pose()
	carrier.park=0.0;carrier._pose()
	# Leg holder Revision 3.3: the right foot rides the crane on pallet #2 (its
	# plate, pins and lift lugs travel with it; its store bodies are the load's
	# own), and empty pallet #1 rides from the foot rig to its rest.
	var pallets=game.equipment.get_equipment("sole_pallets")
	var root_to_sole: Vector3=-AssemblyRuntime.vec(game.leg_layout.layout().foot_carrier.root_offset)
	var pallet_boxes: Array=[];var right_pallet: Array=[]
	for record in cradle.pallet_records(Transform3D.IDENTITY):
		var box={"id":"pallet_"+str(record.id).trim_prefix("Pallet").trim_prefix("_").to_lower(),"armour":false,"socket":false,"center":record.pose.origin,"size":record.size}
		pallet_boxes.append(box);right_pallet.append(box.merged({"center":record.pose.origin+root_to_sole},true))
	for task in ["right_foot","empty_pallet"]:
		var route: Array=game.leg_layout.crane_contract(task).route
		# The source store holds the foot at the first pose; the carrier
		# receives it over the last two legs (approach and set-down). Pallet #1
		# leaves the foot rig and lands on the rest pads.
		var source: Array[RID]=clamps.duplicate()
		var landing: Array[RID]=carrier_rids
		var loads: Array=[{"name":task,"boxes":boxes},{"name":"pallet_2","boxes":right_pallet}]
		if task=="right_foot":
			var store_prefix=task+"_store_"
			for id in blockout.pieces:
				if id.begins_with(store_prefix) and blockout.pieces[id].has("body"):source.append(blockout.pieces[id].body.get_rid())
			# The stand's braces stand as near the resting pallet as its masts do.
			source.append_array(pallets.right_rids());source.append_array(pallets.brace_rids)
		else:
			source.append_array(carrier_rids)
			landing=pallets.hardware
			loads=[{"name":"pallet_1","boxes":pallet_boxes}]
		for leg in range(route.size()-1):
			for t in [0.0,.5]:
				var pose: Transform3D=route[leg].interpolate_with(route[leg+1],t)
				var rids: Array[RID]=clamps
				if leg==0 and t==0.0:rids=source
				elif leg>=route.size()-3:rids=landing
				measure("crane",task+" crane trip, leg %d at %d%%"%[leg+1,int(t*100)],loads.map(func(item):return item.merged({"frame":pose})),[],rids)
	# The empty rig awaits the foot: strongback deployed, headstock parked,
	# tailstock parked high and OPEN.
	var awaiting=_rail_state("left_leg",_station({"headstock":0.0,"tail_carriage":1.0,"tail_quill":0.0,"latched":false}))
	_cradle_records(awaiting)
	for path in [0.0,.5,1.0,1.5,2.0,2.5,3.0]:
		carrier.path=path;carrier._pose()
		var holder: Array=[]
		var rids: Array[RID]=carrier_rids.duplicate()
		# On the last stretch the foot enters the holder's noses at the seat.
		if path>=2.0:
			rids.append_array(cradle.hardware)
			holder=_holder(cradle.geometry(rail.snapshot_pose(awaiting)))
		measure("foot carrier","foot on the carrier, path %.1f"%path,[{"name":"foot","frame":carrier.pose_at(path),"boxes":boxes}],holder,rids)
	# The B3 deferral's guard on the real pose: the raised beams 5 cm nearer
	# the foot at dispatch (_report holds the result against the ratchet).
	carrier.path=0.0;carrier._pose()
	beams_nearer=_apart(func():
		fixture.beams.position.z+=.05
		for body in fixture.solids:
			body.force_update_transform()
			PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,body.global_transform)
		measure("foot carrier","foot on the carrier, path 0.0",[{"name":"foot","frame":carrier.pose_at(0.0),"boxes":boxes}],[],carrier_rids)).deferred
	fixture._pose()
	carrier.path=0.0;carrier.park=1.0;carrier._pose()
	game.model.assemblies.foot.location=foot_location;fixture.beams_deg=0.0;fixture._pose()

# --- Heavy module rig, crane and gantry --------------------------------------

func _hip_states() -> void:
	var template: Transform3D=Layout().authored_pose(supports.spec.templates.pelvis)
	var rig_rids: Array[RID]=blockout.rids_for_groups(["bulky_fixture"])
	for h in [0.0,1.0]:
		blockout.apply_frames(supports.frames_at(h,0.0,supports.jaws))
		var frame=template.translated(Vector3.UP*h*float(supports.spec.height_travel))
		measure("heavy module rig","hip on the rig, "+("lowered" if h==0 else "raised"),[{"name":"hip","frame":frame,"boxes":hip_boxes(false)}],_rig_members(h),rig_rids,true)
	blockout.apply_frames(supports.frames_at(0.0,0.0,supports.jaws))
	var gantry: Array[RID]=[]
	for id in blockout.pieces:
		if _gantry_member(id):
			var piece: Dictionary=blockout.pieces[id]
			if piece.has("body"):gantry.append(piece.body.get_rid())
	# The hip rides rearward 1.30 m above its seat with the hooks open, then
	# descends vertically onto the noses (gantry grip, H6). The slide toward the
	# gantry and the descent are sampled every 10 %, with the gantry's arms,
	# noses, heads and open hooks as members: contacts may not pass through
	# armour, and arms and handles keep the 0.5 m margin.
	var route: Array=game.leg_layout.crane_contract("pelvis").route
	var last=route.size()-1
	var members: Array=_gantry_members()
	var none: Array[RID]=[]
	for leg in range(last):
		var near=leg>=last-3
		var steps: Array=[0.0,.5] if not near or leg==last-1 else range(10).map(func(i):return i/10.0)
		for t in steps:
			var pose: Transform3D=route[leg].interpolate_with(route[leg+1],t)
			# The rig holds the hip at the first pose.
			var rids: Array[RID]=rig_rids if leg==0 and t==0.0 else gantry if near else none
			measure("crane","hip crane trip, leg %d at %d%%"%[leg+1,int(t*100)],[{"name":"hip","frame":pose,"boxes":hip_boxes(false)}],members if near else [],rids,leg==0 and t==0.0)
	# Seated, with the hooks open, closed and part-way through their stroke
	# (lifted, then swinging); the finished armour with them closed.
	for stroke in [1.0,.75,.5,0.0]:
		blockout.apply_frames(supports.frames_at(0.0,0.0,[stroke,stroke,stroke,stroke]))
		members=_gantry_members()
		var late=stroke==0.0
		for values in ([{},{"8.4":1.0,"rear":1.0}] if stroke in [0.0,1.0] else [{}]):
			_access(values)
			var hooks="hooks closed" if stroke==0.0 else "hooks open" if stroke==1.0 else "hooks at %d%%"%int(stroke*100)
			var label="hip on the gantry, "+hooks+(", finished armour" if late else "")+", lower gantry "+("open" if values.has("8.4") else "closed")
			measure("gantry",label,[{"name":"hip","frame":Layout().authored_pose(supports.spec.receiver_pose),"boxes":hip_boxes(late)}],members,gantry)
	blockout.apply_frames(supports.frames_at(0.0,0.0,[1.0,1.0,1.0,1.0]))
	_access({})

func _members_for(ids: Array, contact: Callable) -> Array:
	var result: Array=[]
	for id in ids:
		var piece: Dictionary=blockout.pieces[id]
		if not piece.has("body") or piece.body.collision_layer==0:continue
		result.append({"id":id,"pose":piece.shape.global_transform,"size":piece.shape.shape.size,"contact":contact.call(id)})
	return result

func _rig_members(_h: float) -> Array:
	var ids: Array=blockout.group_pieces.bulky_fixture.map(func(piece):return piece.spec.id)
	# Risers, inserts and jaws carry the hip; the crossbeam saddle takes its
	# existing lower lugs. Those are contacts (armour pass-through only). The
	# feet are the rig's base on the floor under the resting hip, so like the
	# floor they are left out; nothing else stands near the hip.
	ids=ids.filter(func(id):return not id.begins_with("bulky_foot_"))
	return _members_for(ids,func(_id):return true)

static func _gantry_member(id: String) -> bool:
	return id.begins_with("gantry_arm_") or id.begins_with("gantry_bearing_") or id.begins_with("gantry_jaw_")

func _gantry_members() -> Array:
	var ids: Array=blockout.pieces.keys().filter(_gantry_member)
	# Contacts (gantry grip classes): the bearing noses, heads, post bracket and
	# dowels, the hook posts, bosses, fingers and pins. Structure, 0.5 m from the
	# hip: the arms behind Y −1.50 and the handle levers.
	return _members_for(ids,func(id):return not id.begins_with("gantry_arm_") and not id.ends_with("_handle"))

# --- Empty holder return ------------------------------------------------------

## The real rig sweep (`motion_error`) for the empty holder's way home after the
## left leg docks (tailstock AWAY holding the pallet at the station), then NEXT
## LEG and the right hand's GRAB beside the queued right leg on the table. In a
## fresh workshop both legs hold no parts yet, so this proves the holder clears
## the floor, table, galleries, towers and fixed equipment; parts are covered by
## stage replay.
func _empty_return_sweeps() -> void:
	var saved={"active":rail.active_assembly,"lane":rail.lane,"engaged":rail.engaged}
	_place("left_leg",_docked("left_leg"))
	_access({"8.4":1.0,"rear":1.0})
	rail.active_assembly="left_leg";rail.lane="left";rail.engaged=false
	var bay=float(rail.spec.bay_z);var home=float(rail.spec.home_z);var dock=float(rail.spec.dock_rise)
	var chain=[{"tilt_deg":90.0,"rise_m":dock,"travel_z":bay},{"tilt_deg":90.0,"travel_z":bay},{"tilt_deg":45.0,"travel_z":bay},{"tilt_deg":0.0,"travel_z":bay},{"tilt_deg":0.0,"travel_z":home},
		{"tilt_deg":0.0,"travel_z":home,"index_x":float(rail.spec.station_x)}]
	var errors: Array=[]
	for i in range(chain.size()-1):
		var a=_rail_state("left_leg",{"release":5.0,"engaged":false});a.merge(chain[i],true)
		var b=_rail_state("left_leg",{"release":5.0,"engaged":false});b.merge(chain[i+1],true)
		var error: String=rail.motion_error(a,b)
		if not error.is_empty():errors.append(str(chain[i+1])+": "+error+" "+str(rail.motion_obstruction.get("collider","")))
	# NEXT LEG switches the active hand; GRAB closes release 5 → 0 with the
	# tailstock open and the pallet back on the foot rig (foot T06).
	rail.active_assembly="right_leg";rail.lane="right";rail.engaged=true;rail.load_geometry.invalidate()
	for release in [5.0,4.0,3.0,2.0,1.0]:
		var values=_station({"headstock":0.0,"tail_carriage":1.0,"tail_quill":0.0,"latched":false})
		var a=_rail_state("right_leg",values);a.release=release
		var b=_rail_state("right_leg",values);b.release=release-1
		var error: String=rail.motion_error(a,b,true)
		if not error.is_empty():errors.append("grab %d→%d: "%[int(release),int(release-1)]+error)
	expect(errors.is_empty(),"the empty holder lowers and tilts back, drives home, indexes to the station and the right hand grips the queued right leg: "+str(errors))
	rail.active_assembly=saved.active;rail.lane=saved.lane;rail.engaged=saved.engaged
	rail._pose()
	_access({})

func _place(assembly: String, frame: Transform3D) -> void:
	var node: Node3D=game.runtime.node(assembly)
	node.global_transform=frame
	for id in [assembly]+game.runtime.descendants(assembly):
		var body=game.runtime.node(id)
		if body is CollisionObject3D:
			body.force_update_transform()
			PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,body.global_transform)

# --- Report -----------------------------------------------------------------

func _report() -> void:
	rows.sort_custom(func(a,b):return a.clearance<b.clearance)
	var failures: Array=[]
	for row in rows:
		var status="PASS" if row.pass else "DEFER" if not row.deferred.is_empty() else "FAIL"
		print("CLEARANCE ",status," %-16s | %-60s | %-28s | %-44s | %6.2f / %.2f"%[row.equipment,row.state,row.envelope,row.collider,row.clearance,row.required])
		if status=="FAIL":failures.append(row)
	for kind in deferred_kinds:print("DEFERRED ",kind,": ",deferred_kinds[kind]," rows")
	# The left foot no longer rides the crane (built on the foot jig): right foot only.
	var expected={"leg rig":107,"gantry":6,"foot rig":4,"crane":15,"foot carrier":7,"heavy module rig":2}
	expect(expected.keys().all(func(id):return measured.get(id,0)>=expected[id]),"every equipment family is measured in its states: "+str(measured))
	expect(failures.is_empty(),"every look-demo envelope clears posed equipment by its margin, apart from the deferred shortfalls: "+str(failures.size())+" failures")
	_ratchet()
	_beams_guard()
	write_evidence("res://verification/equipment-clearance.json",{"scope":"coarse look-demo envelopes against posed equipment solids; no player, motion or rendered acceptance","margin":MARGIN,"deferred":deferred,"rows":rows})

func _ratchet() -> void:
	var keys: Array=deferred.keys();keys.sort()
	if not OS.get_environment("WRITE_CLEARANCE_RATCHET").is_empty():
		var out={}
		for key in keys:out[key]=deferred[key]
		var file=FileAccess.open(RATCHET_PATH,FileAccess.WRITE);file.store_string(JSON.stringify(out,"  ",true)+"\n");file.close()
		print("RATCHET written: ",keys.size()," entries")
	var baseline: Variant=JSON.parse_string(FileAccess.get_file_as_string(RATCHET_PATH)) if FileAccess.file_exists(RATCHET_PATH) else null
	expect(baseline is Dictionary,"deferred-row ratchet exists: "+RATCHET_PATH)
	if not baseline is Dictionary:return
	var worse: Array=_worse(deferred,baseline)
	for key in baseline:
		if not deferred.has(key) or deferred[key]>float(baseline[key])+.005:print("RATCHET improved (tighten with WRITE_CLEARANCE_RATCHET=1): ",key)
	expect(worse.is_empty(),"no deferred entry is new or worse than the ratchet ("+str(keys.size())+" entries): "+str(worse))

## Entries of `found` the ratchet does not hold, or holds at a larger clearance.
static func _worse(found: Dictionary, baseline: Dictionary) -> Array:
	var worse: Array=[]
	var keys: Array=found.keys();keys.sort()
	for key in keys:
		if not baseline.has(key):worse.append("new "+key+" = "+str(found[key]))
		elif found[key]<float(baseline[key])-.005:worse.append("worse "+key+": "+str(baseline[key])+" → "+str(found[key]))
	return worse

## The B3 deferral stays as narrow as its facts. The raised beams 5 cm nearer
## the foot (measured in _foot_states) are worse than the ratchet; and each
## deferred row, were it another solid, another box or another state, fails.
func _beams_guard() -> void:
	var baseline: Variant=JSON.parse_string(FileAccess.get_file_as_string(RATCHET_PATH)) if FileAccess.file_exists(RATCHET_PATH) else null
	if not baseline is Dictionary:return
	var caught: Array=_worse(beams_nearer,baseline)
	expect(beams_nearer.size()>=2 and caught.size()==beams_nearer.size() and caught.all(func(line):return line.begins_with("worse ")),
		"the raised clamp beams 5 cm nearer the foot are worse than the ratchet in every entry: "+str(caught))
	var held: Array=rows.filter(func(row):return row.deferred==BEAMS_UP)
	var slipped: Array=[]
	for row in held:
		for change in [{"member":"foot_jig/ClampBeamHornCollision"},{"member":"foot_jig/ClampBeamHingeCollision"},{"member":"foot_jig/FootJigRingCollision"},{"member":"leg_rail/ClampBeamCollision"},
				{"envelope":str(row.envelope).get_slice(":",0)+":ankle_guards"},{"envelope":"pallet_1:pallet_toe"},
				{"state":"foot on the carrier, path 1.5"},{"state":"right_foot crane trip, leg 4 at 50%"},{"state":"empty_pallet crane trip, leg 1 at 0%"}]:
			var other: Dictionary=row.merged(change,true)
			if not _deferral(other).is_empty():slipped.append(str(change))
	expect(held.size()>=20 and slipped.is_empty(),"the same shortfall from another solid, box or state is a failure, not a deferral (%d rows tried): "%held.size()+str(slipped.slice(0,4)))
