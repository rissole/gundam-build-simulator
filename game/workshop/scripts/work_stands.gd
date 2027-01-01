extends WorkshopEquipment
## Hold R and move the mouse to turn suspended work about the camera axes.
## An amber glow and a bent arrow guide the hand to a hidden place.
## Each station is the parent of its suspended build,
## so a change of basis carries the whole assembly between physics ticks. A hold only takes
## work with room to turn any way (SolidHandling.fits_station()).
## Four machines have a say in how their work goes round: work_freedom(station), the ways
## it is free to go, seat_work(station,pose), how it sits when turned to that, and
## work_goal(station), how the manual wants it now.
## Saved: how the work on each hold is turned.
const Finish = preload("res://scripts/control_finish.gd")
const Outline = preload("res://scripts/interaction_outline.gd")
const Names = preload("res://scripts/player_names.gd")
const MACHINES = ["coil_winder","engine_crank","pump_drive","ring_catch","finger_drive"]
const INK = Color("eef5f4")
## Radians a pixel: a comfortable swipe is about a quarter turn.
const SPEED = .010
const SNAP = PI/4
## How far from its hold's middle work may reach (the long hold's radius).
const ROOM = .8
const HOVER = Color("9fb6be")
const HELD = Color("59f0ba")
## How far (metres) behind the work its contour lies: only the outside of the whole shows.
const BEHIND = .22
## Where a place can be seen from is tried from this many sides, this far off, and a side
## counts as open by how much of what lies within WIDE of it is open too.
const SIDES = 128
const OFF = 1.2
const WIDE = PI/6
## What a way round costs in radians beside its own turn: a place seen edge on, one that
## lands off the crosshair, work tipped over that could have spun, and changing the way
## already shown.
const EDGE_ON = 1.2
const OFF_AIM = 2.0
const TIPPED = .4
const CHANGE = .35
const LOOK_SECONDS = .1
const AWAY_SECONDS = .2
## How far along the bench a place that no turn shows from here is looked for, and how closely.
const STEP_ALONG = "Step along the bench"
const STEP_REACH = 1.8
const STEP = .3
## The room (metres) that person is left at the sides, and the step of the floor they walk over.
const ELBOWS = .02
const KERB = .15
## The shares of the work that the arrow round it takes, the first that is on the screen.
const ARC_SIZES = [1.0,.6,.3]
## How far past the first sight of a place work that only rolls goes, in radians.
const PAST = .25
## Station -> {"pose": how its work is turned from as it was hung, in the bench's frame,
## "hand": where the hand has it, before any snap or catch, "snap"}.
var stands := {}
## Station -> how the player knows it ("stand G", "Workbench 2") and its pads, for send().
var signs := {}
var outline: Node3D
static var _sides: PackedVector3Array = []
static var _beside: Array[PackedInt32Array] = []
var _openings := {}
## The way last shown: {"key","axis"}.
var _kept := {}
var _offered := {}
var _offered_for := ""
var _offered_age := INF
## offer() as the work in the hand was taken.
var _goal := {}
## Station -> the way round to a control the step asks for, and seconds since they were looked for.
var _ways := {}
var _ways_age := INF
## The last answer of wrong_side(): {"key","at","words","open"}, of _spot_for(): {"key","at","spot","away"},
## and of _faces_away(): {"key","at","seen","away","eye","point"}.
var _wrong := {}
var _stepped := {}
var _away := {}
## Which of ARC_SIZES the arrow has, since when, and the view it was tried in: {"size","at","view"}.
var _arrow := {"size":0,"at":0,"view":Transform3D.IDENTITY}

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "work_stands"
	click_operates = false
	var dark: Material = game.material(Color("233940"))
	for bench in preload("res://scripts/workshop_world.gd").benches():
		for spec in bench.stations:
			_hold(spec.id)
			var pad: MeshInstance3D = game.box(self,Vector3(spec.x,bench.top+.025,spec.z),Vector3(.50,.05,.32),dark,true)
			var table := MeshInstance3D.new()
			table.mesh = Finish.mesh("table")
			table.position = Vector3.UP*.026
			table.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			pad.add_child(table)
			game.sign_text(self,spec.letter,Vector3(spec.x,bench.top+.025,spec.z+.162),20,INK,.0014)
			signs[spec.id] = {"named":"stand "+spec.letter,"pads":[pad]}
		if bench.has("span"):
			_hold(bench.span.id)
			signs[bench.span.id] = {"named":bench.title,"pads":bench.stations.map(func(spec):return signs[spec.id].pads[0])}
	# After the ring, each rising pad takes a side plate. Its long dimension
	# lies across the pad, so the same single-axis roll clears the other plate.
	var pads: Dictionary=preload("res://scripts/hangar_layout.gd").layout().workshop.chest_stands
	for owner in ["frame_side_r","frame_side_l"]:
		if not game.model.assemblies.has(owner):continue
		var pad: Array=pads.solids[1 if owner=="frame_side_r" else 0]
		var station:=Node3D.new()
		var id: String=owner+"_pad"
		station.name=id
		station.position=AssemblyRuntime.vec(pads.origin)+Vector3((pad[0]+pad[1])*.5,pad[3]+.52,0)
		station.basis=game.PREP_BASIS
		station.set_meta("accepts_builds",[owner])
		station.set_meta("player_name","Floor stand")
		station.set_meta("work_axis",Vector3.RIGHT)
		station.set_meta("work_length",1.48)
		station.set_meta("work_radius",.51)
		station.set_meta("station_error",_side_error)
		add_child(station)
		game.stations[id]=station
		_hold(id)
	outline = Outline.new()
	outline.outline_material.set_shader_parameter("behind",BEHIND)
	add_child(outline)
	game.model.changed.connect(func():square.call_deferred())

# The floor pads roll about X. With the skin pointing down at rest, a
# quarter roll presents its outside to the pickup fork. It rests on its slanted
# face, so the roll takes that slant out as well.
const PLATE_UPRIGHT = Basis(Vector3.BACK,-PI/2)

func plate_pickup(owner: String) -> Basis:
	return PLATE_UPRIGHT*(game.PREP_BASIS*game.station_hold(owner).basis).inverse()

func _side_error(_build: String) -> String:
	var pads: Node=game.equipment.get_equipment("chest_stands")
	if not pads._up() or pads.moving:return "Raise the floor stands"
	if game.model.assemblies.chest_dock_ring.parent!="chest_base":return "Hang the ring"
	return ""

func _hold(id: String) -> void:
	stands[id] = {"pose":Basis.IDENTITY,"hand":Basis.IDENTITY,"snap":false}

# ------------------------------------------------------------------ what hangs where
## Station -> the build on it.
func hung() -> Dictionary:
	var result := {}
	for id in stands:
		var build := work_on(id)
		if not build.is_empty():result[id] = build
	return result

func work_on(id: String) -> String:
	if not is_instance_valid(game.stations.get(id)):return ""
	for child in game.stations[id].get_children():
		if child is WorkshopPart and child.has_meta("assembly_id") and str(game.model.assemblies[child.get_meta("assembly_id")].location) == "station:"+id:return child.get_meta("assembly_id")
	return ""

## The workbench hold `owner`'s top-level build hangs on, or "".
func hold_of(owner: String) -> String:
	if not game.model.assemblies.has(owner):return ""
	var location := str(game.model.assemblies[game.model.top_level(owner)].location)
	var id := location.trim_prefix("station:")
	return id if location.begins_with("station:") and stands.has(id) else ""

## The build on `id` that only rolls there, or "": one too long to swing round on its
## bench (station_hold `turns` false, the knee cylinder).
func rolling(id: String) -> String:
	var build := work_on(id)
	return "" if build.is_empty() or game.station_turns(build) else build

## A hold that nothing hangs on goes back as it was, so all work is hung the same way.
func square() -> void:
	for id in stands:
		if stands[id].pose == Basis.IDENTITY or not is_instance_valid(game.stations.get(id)):continue
		if not game.stations[id].get_children().any(func(child):return child is CollisionObject3D):set_pose(id,Basis.IDENTITY)

func _machines() -> Array:
	return MACHINES.map(func(id):return game.equipment.get_equipment(id)).filter(func(machine):return machine != null)

## Which ways the work on `id` turns now: ZERO any way, an axis in the bench's frame about
## that alone, null not at all.
func freedom(id: String) -> Variant:
	var build := work_on(id)
	if build.is_empty():return null
	if not game.station_turns(build):return Vector3.RIGHT
	for machine in _machines():
		var way: Variant = machine.work_freedom(id)
		if way == null or way != Vector3.ZERO:return way
	return Vector3.ZERO

func _bench(id: String) -> Basis:
	return (game.stations[id].get_parent() as Node3D).global_basis.orthonormalized()

# ------------------------------------------------------------------ in the hand
## The hold whose work is under the crosshair, in sight and in reach, or "". `fresh` looks
## again; otherwise this frame's aim answers (targeting.gd).
func aimed(fresh := false) -> String:
	var eye: Vector3 = game.camera.global_position
	var nearest: float = game.REACH
	var found := ""
	var works := hung()
	for id in works:
		var build: String = works[id]
		if not game.bodies.has(build) or eye.distance_to(game.stations[id].global_position) > game.REACH+ROOM:continue
		if fresh or game.targeting.discovered(build):
			var hit: Variant = game.targeting.assembly_discovery_hit(build) if fresh else game.targeting._discovery_hits[build]
			if hit == null or eye.distance_to(hit) > nearest:continue
			nearest = eye.distance_to(hit)
			found = id
	return found

## Whether the hand can keep hold of the work on `id`: still there, still turning, in reach.
func holds(id: String) -> bool:
	var build := work_on(id)
	if build.is_empty() or freedom(id) == null:return false
	var box: AABB = game.bodies[build].global_transform*SolidHandling.bounds(game.bodies[build])
	var eye: Vector3 = game.camera.global_position
	return eye.distance_to(eye.clamp(box.position,box.end)) <= game.REACH

## The hold whose work the player is turning now, or "".
func turning() -> String:
	var input = game.get("desktop_input")
	return "" if input == null else input.turning()

func take(id: String) -> void:
	stands[id].hand = stands[id].pose
	# The arrow goes on to the place it showed the way to.
	_goal = offer()

func let_go(id: String) -> void:
	stands[id].snap = false
	stands[id].hand = stands[id].pose

## Shift: the work goes in eighths of a turn.
func snap(id: String, on: bool) -> void:
	if stands[id].snap == on:return
	if not on:stands[id].hand = stands[id].pose
	stands[id].snap = on
	_show(id)

## `motion` in pixels: right takes the near side right, up rolls it up.
func turn(id: String, motion: Vector2) -> void:
	var way: Variant = freedom(id)
	if way == null:return
	var view: Basis = _bench(id).inverse()*game.camera.global_basis.orthonormalized()
	var by := Basis(view.x,motion.y*SPEED)*Basis(view.y,motion.x*SPEED) if way == Vector3.ZERO else Basis(way,motion.dot(_pull(id,way,view))*SPEED)
	stands[id].hand = (by*stands[id].hand).orthonormalized()
	_show(id)

## The way across the screen the near surface goes for a positive turn about `axis`. Seen
## along the axis that is the top.
func _pull(id: String, axis: Vector3, view: Basis) -> Vector2:
	var station: Node3D = game.stations[id]
	var toward: Vector3 = (_bench(id).inverse()*(game.camera.global_position-station.global_position)).normalized()
	var way := axis.cross((toward+view.y*.25).slide(axis).normalized())
	return Vector2(way.dot(view.x),-way.dot(view.y)).normalized()

func set_pose(id: String, pose: Basis) -> void:
	stands[id].hand = pose.orthonormalized()
	_show(id)

func _show(id: String) -> void:
	if turning() != id:_offered_age = INF
	var pose: Basis = stands[id].hand
	if stands[id].snap:pose = snapped_to(pose)
	for machine in _machines():pose = machine.seat_work(id,pose)
	stands[id].pose = pose.orthonormalized()
	if not stands[id].snap:stands[id].hand = stands[id].pose
	_place(id)

func _place(id: String) -> void:
	game.stations[id].basis = stands[id].pose*game.PREP_BASIS
	# The sight checks of this same frame must meet the work where it now is.
	for child in game.stations[id].get_children():
		if child is CollisionObject3D:child.force_update_transform()

static func snapped_to(pose: Basis) -> Basis:
	return Basis.from_euler((pose.get_euler(EULER_ORDER_YXZ)/SNAP).round()*SNAP,EULER_ORDER_YXZ)

## Recheck at click time so a cached direction never blocks a newly visible place.
func hidden_at_aim() -> bool:
	var id := aimed(true)
	return not id.is_empty() and not _look(id).is_empty()

func physics(delta: float) -> void:
	_offered_age += delta
	_ways_age += delta

## Suggested turn for the aimed work, or for the work in the hand. Recheck when the aim or part
## changes, and a few times a second.
func offer() -> Dictionary:
	var held := turning()
	var id := aimed() if held.is_empty() else held
	var target: Dictionary = game.target
	var key := "%s|%s|%s|%s|%s"%[id,target.get("owner",""),target.get("sid",target.get("mount","")),game.selected_kind,game.model.held_item()] if held.is_empty() else "hand|"+held
	if key != _offered_for or _offered_age >= LOOK_SECONDS:
		_offered = {} if id.is_empty() else _look(id) if held.is_empty() else _way_on(id)
		_offered_for = key
		_offered_age = 0.0
	return _offered

## The way last offered. Asking what is lit from in here again would go round for ever.
func last_offer() -> Dictionary:return _offered

func _look(id: String) -> Dictionary:
	for found in _meant(id):
		var way := way_round(id,found)
		if not way.is_empty():return way
	return {}

## The way on for work in the hand, whatever the crosshair meets meanwhile.
func _way_on(id: String) -> Dictionary:
	if _goal.get("station","") != id:return {}
	if not _goal.connection:return way_round(id,controls_on(id).filter(func(found):return found.sid == _goal.sid))
	return way_round(id,[place(_goal.owner,_goal.sid,_goal.child)]) if str(game.model.assemblies[_goal.owner].slots[_goal.sid]).is_empty() else {}

## The places on `id`'s work a click there is for, what it means most first: the hidden one
## aimed at, those the manual shows for the part in hand, or the one the aim settled on; with none
## for the part, the step's own controls on the work. [] when the click has its own answer: a
## place in sight that takes the part (targeting.gd nearest_place()), a control, a dropped part.
func _meant(id: String) -> Array:
	var target: Dictionary = game.target
	var on: String = target.get("owner",target.get("build",""))
	# At a place for something else, or a control behind the work, it still turns for what is in hand.
	if _in_hand() and (not target.get("compatible",true) and hold_of(on) == id or _control_hidden()):
		var child: String = game.held_build()
		var shown := _shown(id,"component" if child.is_empty() else "mount",child)
		if not shown.is_empty():return [shown]
	if not target.is_empty() and (not target.type in ["component","mount","assembly"] or hold_of(on) != id):return []
	if target.get("type","") in ["component","mount"]:
		# A whole module's place is aimed at through the work.
		if not target.get("discovery_only",false) and (target.type == "component" or game.targeting.access(game.targeting.target_receivers(),false).is_empty()):return []
		if _in_hand() and game.targeting.snap_candidate_valid(target):return _hidden(id,target)
	var controls := controls_on(id)
	return [controls,[controls[0]]] if controls.size()>1 else [controls]

## Whether a control is aimed at that the player can't see.
func _control_hidden() -> bool:
	var target: Dictionary = game.target
	return target.get("type","") == "equipment" and not game.targeting.can_see(target.point,game.targeting.target_receivers(),game.targeting.target_allows_body_hit())

func _hidden(id: String, target: Dictionary) -> Array:
	var child: String = target.get("build","")
	var own := place(target.owner,target.get("sid",target.get("mount","")),child)
	if seen(own):return []
	var shown := _shown(id,target.type,child)
	if shown.is_empty():return [[own]]
	# With one of them in sight a click elsewhere on the work turns nothing.
	return [[own],shown] if game.targeting.aim_score(own.point,target.radius) != INF else [shown]

## The places on `id`'s work that the manual shows for what is in hand.
func _shown(id: String, type: String, child: String) -> Array:
	var guidance = game.get("manual_placement_guidance")
	var shown: Array = places(guidance.placements()) if is_instance_valid(guidance) else []
	return shown.filter(func(found):return hold_of(found.owner) == id and found.child == child and game.targeting.snap_candidate_valid({"type":type,"owner":found.owner,"build":child,"sid":found.sid,"mount":found.sid}))

func _in_hand() -> bool:
	return not game.held_build().is_empty() or not game.components.selected_uid(game.selected_kind).is_empty()

## The manual's placements that are connections, as places.
func places(placements: Array) -> Array:
	return placements.filter(func(found):return found.has("sid")).map(func(found):return place(found.owner,found.sid,found.get("build","")))

func place(owner: String, sid: String, child := "") -> Dictionary:
	if child.is_empty():return {"owner":owner,"sid":sid,"child":"","point":game.components.slot_point(owner,sid),"depth":game.components.sight_depth(owner,sid),
		"allowed":game.components.receiving_bodies(owner,sid),"through":game.components.service_access(owner,sid)}
	return {"owner":owner,"sid":sid,"child":child,"point":game.mount_point(sid,owner,child),"depth":.065,
		"allowed":[game.bodies[child],game.assembly_node(game.model.top_level(owner))],"through":game.components.service_access(owner,sid)}

## The controls the current objective asks for that are on `id`'s work (a hand knob).
func controls_on(id: String) -> Array:
	var guidance = game.get("manual_control_guidance")
	if not is_instance_valid(guidance):return []
	return guidance.asked_entries().filter(func(entry):return entry.has("on_build") and hold_of(entry.on_build) == id).map(func(entry):
		return {"owner":entry.on_build,"sid":entry.action,"child":"","control":true,"guide_grip":entry.get("guide_grip",false),"point":entry.point,"depth":.065,"allowed":entry.get("allowed",[]),"through":entry.get("allow_body_hit",false)})

## The player is to take a build to `station`, the one place it is made in: said, and lit.
func send(station: String) -> String:
	if signs.has(station):return ask("place:"+station,"Use "+signs[station].named)
	return ask("place:"+station,Refusal.use(Names.obstacle(game.model,game.stations[station])))

func action_error(action: String) -> String:return "" if action.begins_with("place:") else super(action)

func way_controls(way: Array) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for named in way:
		var station := str(named).trim_prefix("place:")
		for node in signs[station].pads if signs.has(station) else [game.stations[station]]:
			result.append(control_entry(node,str(named),"",0.0,{"point":node.global_position}))
	return result

func seen(found: Dictionary) -> bool:
	if found.get("guide_grip",false) and game.camera.global_position.distance_to(found.point)>game.REACH:return false
	return game.targeting.can_see(found.point,found.allowed,found.through,found.depth)

## The shortest way round that shows the player one of `found`, all on `id`'s work:
## {"station","axis","angle","owner","sid","child","connection"}, the axis in the world and the
## angle in radians the right-handed way, `connection` false for a control. {} when one is in sight as it is, or no turn shows any.
func way_round(id: String, found: Array) -> Dictionary:
	if found.is_empty() or found.any(seen):return {}
	var eye: Vector3 = game.camera.global_position
	var pivot: Vector3 = game.stations[id].global_position
	if found.size() > 1:
		found = found.duplicate()
		found.sort_custom(func(a,b):return (a.point-pivot).angle_to(eye-pivot) < (b.point-pivot).angle_to(eye-pivot))
	var best := {}
	for one in found.slice(0,4):
		var way := _way_to(id,one)
		if not way.is_empty() and (best.is_empty() or way.cost < best.cost):best = way
	if not best.is_empty():_kept = {"key":best.owner+"/"+best.sid,"axis":best.axis}
	return best

func _way_to(id: String, found: Dictionary, from: Vector3 = game.camera.global_position) -> Dictionary:
	var free: Variant = freedom(id)
	var body: CollisionObject3D = game.bodies.get(work_on(id))
	if free == null or body == null:return {}
	var pivot: Vector3 = game.stations[id].global_position
	var eye := from-pivot
	# A grip at the far end can also turn into reach. Further back,
	# the marker on the work brings the player to the stand first.
	var short: bool = found.get("guide_grip",false) and from.distance_to(found.point)>game.REACH
	if short:
		if eye.length()-(found.point-pivot).length()>game.REACH:return {}
	elif found.through or not covers(body,pivot+eye,found.point,found.depth):return {}
	var kept: Vector3 = _kept.axis if _kept.get("key","") == found.owner+"/"+found.sid else Vector3.ZERO
	# Looked for from another spot (_spot_for()), every other turn is enough.
	var ways: Array = _about(_bench(id)*(free as Vector3),kept,1 if from == game.camera.global_position else 2) if free != Vector3.ZERO else _any_way(id,body,found,eye,kept)
	for way in ways:
		if not _shows(body,found,pivot,eye,Quaternion(way.axis,way.angle)):continue
		# On one axis the first that shows it shows it edge on: a little further, if that does too.
		if free != Vector3.ZERO and _shows(body,found,pivot,eye,Quaternion(way.axis,minf(PI,way.angle+PAST))):way.angle = minf(PI,way.angle+PAST)
		return {"station":id,"axis":way.axis,"angle":way.angle,"owner":found.owner,"sid":found.sid,"child":found.child,"connection":not found.has("control"),"cost":way.cost}
	return {}

## Whether `found` is in sight and in reach once the work has gone round by `turn`. The eye
## goes round the work instead; then everything but the work, from where the eye is.
func _shows(body: CollisionObject3D, found: Dictionary, pivot: Vector3, eye: Vector3, turn: Quaternion) -> bool:
	var point: Vector3 = pivot+turn*(found.point-pivot)
	if point.distance_to(pivot+eye) > game.REACH-.02 or (not found.through and covers(body,pivot+turn.inverse()*eye,found.point,found.depth)):return false
	var query := PhysicsRayQueryParameters3D.create(pivot+eye,point,game.WORLD_MASK)
	var mine: Array[RID] = game.targeting._own_bodies()
	mine.append(body.get_rid())
	query.exclude = mine
	var hit: Dictionary = game.get_world_3d().direct_space_state.intersect_ray(query)
	return hit.is_empty() or hit.position.distance_to(point) < found.depth

## Every `stride`th way about one axis, the shortest first.
func _about(axis: Vector3, kept: Vector3, stride: int) -> Array:
	var result: Array = []
	for step in range(stride,25,stride):
		for side in [1,-1]:result.append({"axis":axis*side,"angle":step*PI/24,"cost":step*PI/24-(CHANGE if kept.dot(axis*side) > .5 else 0.0)})
	result.sort_custom(func(a,b):return a.cost < b.cost)
	return result

func _any_way(id: String, body: CollisionObject3D, found: Dictionary, eye: Vector3, kept: Vector3) -> Array:
	var openings := _open_sides(body,found)
	var pivot: Vector3 = game.stations[id].global_position
	var toward := eye.normalized()
	var gaze: Vector3 = -game.camera.global_basis.z if id in [turning(),aimed()] else -toward
	var from := body.global_basis.orthonormalized()
	var sides: Array = openings.map(func(side):
		var way: Vector3 = from*side.from
		return {"way":way,"cost":way.angle_to(toward)+EDGE_ON*(1.0-side.open),"open":side.open})
	sides.sort_custom(func(a,b):return a.cost < b.cost)
	var offset: Vector3 = found.point-pivot
	var turns: Array = []
	var held := _held_ways(id)
	if held.is_empty():
		for side in sides.slice(0,10):
			var first := _arc(side.way,toward)
			# About the line of sight as well, for the place to come up under the crosshair.
			var at: Vector3 = first*offset
			var ahead := gaze.dot(toward)
			var meant: Vector3 = (eye+gaze*(at.dot(toward)-eye.length())/ahead).slide(toward) if ahead < -.1 else Vector3.ZERO
			var twist: float = at.slide(toward).signed_angle_to(meant,toward) if at.slide(toward).length() > .02 and meant.length() > .02 else 0.0
			for share in [0.0,.5,1.0]:turns.append([Quaternion(toward,twist*share)*first,EDGE_ON*(1.0-side.open)])
	else:
		for turn in held:
			for side in sides.slice(0,3):turns.append([turn,EDGE_ON*(1.0-side.open)+1.5*(turn*(side.way as Vector3)).angle_to(toward)])
	var result: Array = []
	for entry in turns:
		var turn: Quaternion = entry[0]
		if turn.w < 0.0:turn = -turn
		var angle := turn.get_angle()
		if angle < .02:continue
		var axis := turn.get_axis().normalized()
		var cost: float = angle+entry[1]+OFF_AIM*(turn*offset-eye).angle_to(gaze)+TIPPED*(1.0-absf(axis.y))-(CHANGE if kept.dot(axis) > .7 else 0.0)
		result.append({"axis":axis,"angle":angle,"cost":cost})
	result.sort_custom(func(a,b):return a.cost < b.cost)
	return result.slice(0,24)

## The turns a machine leaves work that is neither free nor on one axis, or [].
func _held_ways(id: String) -> Array:
	for machine in _machines():
		var ways: Array = machine.work_ways(id) if machine.has_method("work_ways") else []
		if not ways.is_empty():return ways.map(func(way):return (_bench(id)*way*_bench(id).inverse()).get_rotation_quaternion())
	return []

## The shortest turn of `from` onto `to`; straight behind, round the upright.
static func _arc(from: Vector3, to: Vector3) -> Quaternion:
	if from.dot(to) < -.9995:return Quaternion(Vector3.UP.slide(to).normalized() if absf(to.y) < .95 else Vector3.RIGHT.slide(to).normalized(),PI)
	return Quaternion(from,to)

## The sides `found` can be seen from past the work alone: [{"from": in the work's frame,
## "open": 0..1}]. It only changes with the work itself.
func _open_sides(body: CollisionObject3D, found: Dictionary) -> Array:
	var local: Vector3 = body.global_transform.affine_inverse()*found.point
	var key := "%d|%s|%s"%[body.get_instance_id(),body.get_meta("collision_revision",0),local.snappedf(.02)]
	if _openings.has(key):return _openings[key]
	if _openings.size() > 256:_openings.clear()
	_make_sides()
	var pivot: Vector3 = (body.get_parent() as Node3D).global_position
	var from := body.global_basis.orthonormalized()
	var open := PackedByteArray()
	var others: Array[RID] = []
	for side in _sides:open.append(0 if covers(body,pivot+from*side*OFF,found.point,found.depth,others) else 1)
	var result: Array = []
	for i in SIDES:
		if open[i] == 0:continue
		var beside := 0
		for j in _beside[i]:beside += open[j]
		result.append({"from":_sides[i],"open":float(beside)/_beside[i].size()})
	_openings[key] = result
	return result

static func _make_sides() -> void:
	if not _sides.is_empty():return
	for i in SIDES:
		var y := 1.0-2.0*(i+.5)/SIDES
		_sides.append(Vector3(cos(i*2.39996323),0,sin(i*2.39996323))*sqrt(1.0-y*y)+Vector3.UP*y)
	for a in _sides:
		var near := PackedInt32Array()
		for i in SIDES:
			if a.angle_to(_sides[i]) < WIDE:near.append(i)
		_beside.append(near)

## Whether `body` alone hides `point` from `eye`.
func covers(body: CollisionObject3D, eye: Vector3, point: Vector3, depth: float, others: Array[RID] = []) -> bool:
	var query := PhysicsRayQueryParameters3D.create(eye,point,body.collision_layer)
	for attempt in 24:
		query.exclude = others
		var hit: Dictionary = game.get_world_3d().direct_space_state.intersect_ray(query)
		if hit.is_empty():return false
		if hit.collider == body:return hit.position.distance_to(point) > depth
		others.append(hit.rid)
	return true

## Whether the work of the hold `owner` hangs on is what hides `point` from the player.
func hides(owner: String, point: Vector3, depth: float) -> bool:
	var id := hold_of(owner)
	if id.is_empty() or freedom(id) == null:return false
	var body: Variant = game.bodies.get(work_on(id))
	return body != null and covers(body,game.camera.global_position,point,depth)

## The refusal of the aimed place the work hides: with it or another for the part in sight, that is
## where to aim; else the work is to be turned, or where no turn shows the place from here, the
## player to step to where one does. shown_instead() has that place and that spot.
func wrong_side(owner: String, sid: String, child: String) -> String:
	var id := hold_of(owner)
	var key := "%s/%s|%s|%s|%s"%[owner,sid,game.selected_kind,game.camera.global_position.snappedf(.05),stands[id].pose]
	var now := Time.get_ticks_msec()
	if _wrong.get("key","") != key or now-int(_wrong.at) > LOOK_SECONDS*1000:
		var own := place(owner,sid,child)
		var open: Array = ([own]+_shown(id,game.target.get("type","component"),child)).filter(seen)
		open.sort_custom(func(a,b):return game.targeting.off_aim(a.point) < game.targeting.off_aim(b.point))
		var words: String = Refusal.WRONG_SIDE
		if not open.is_empty():words = Refusal.AIM
		elif way_round(id,[own]).is_empty() and _spot_for(owner,sid,child) != null:words = STEP_ALONG
		_wrong = {"key":key,"at":now,"words":words,"open":{} if open.is_empty() else open[0]}
	return _wrong.words

## What the manual is to show while the prompt refuses the aimed place that the work hides:
## {"owner","sid","child","connection"}, the place to aim at instead, or the aimed one with
## "spot", where on the floor to step for it. Or {}.
func shown_instead() -> Dictionary:
	var target: Dictionary = game.target
	var said: String = game.targeting.refusal
	if not said in [Refusal.AIM,STEP_ALONG,Refusal.CLOSER] or not target.get("type","") in ["component","mount"]:return {}
	if hold_of(target.owner).is_empty():return {}
	var sid: String = target.get("sid",target.get("mount",""))
	var child: String = target.get("build","")
	if said == Refusal.AIM:
		if not str(_wrong.get("key","")).begins_with(target.owner+"/"+sid+"|") or Time.get_ticks_msec()-int(_wrong.at) > LOOK_SECONDS*2000 or _wrong.open.is_empty():return {}
		return {"owner":_wrong.open.owner,"sid":_wrong.open.sid,"child":child,"connection":true}
	if said == Refusal.CLOSER and seen(place(target.owner,sid,child)):return {}
	var spot: Variant = _spot_for(target.owner,sid,child)
	return {} if spot == null else {"owner":target.owner,"sid":sid,"child":child,"connection":true,"spot":spot}

## The nearest spot along the bench, or a step back from it, that the player can walk straight to and
## from which the place is in sight or a turn shows it. It stays put while they go there,
## and is looked for again once they go another way or stand on it.
func _spot_for(owner: String, sid: String, child: String) -> Variant:
	return _step_for(hold_of(owner),place(owner,sid,child))

func control_step(entry: Dictionary) -> Variant:
	var id := hold_of(entry.on_build)
	if id.is_empty():return null
	return _step_for(id,{"owner":entry.on_build,"sid":entry.action,"point":entry.point,"control":true,
		"allowed":entry.get("allowed",[]),"through":entry.get("allow_body_hit",false),"depth":.065})

func _step_for(id: String, found: Dictionary) -> Variant:
	var key := "%s/%s|%s"%[found.owner,found.sid,stands[id].pose]
	var now := Time.get_ticks_msec()
	var feet: Vector3 = game.player.global_position
	if _stepped.get("key","") == key:
		var off: float = INF if _stepped.spot == null else feet.distance_to(_stepped.spot)
		if now-int(_stepped.at) < 500 if off == INF else off > STEP/2 and off < _stepped.away+.4:return _stepped.spot
	_stepped = {"key":key,"at":now,"spot":null,"away":0.0}
	var eye: Vector3 = game.camera.global_position-feet
	var bench := _bench(id)
	var along := bench.x if bench.x.dot(found.point-feet) >= 0.0 else -bench.x
	var back := bench.z if bench.z.dot(feet-found.point) >= 0.0 else -bench.z
	for step in range(1,roundi(STEP_REACH/STEP)+1):
		for way in [along*step,along*step+back,-along*step,-along*step+back]:
			var spot: Vector3 = feet+way*STEP
			if (spot+eye).distance_to(found.point) > game.REACH-.05 or not walks_to(feet,spot):continue
			if not game.targeting.can_see(found.point,found.allowed,found.through,found.depth,spot+eye) and (found.has("control") or _way_to(id,found,spot+eye).is_empty()):continue
			_stepped.spot = spot
			_stepped.away = feet.distance_to(spot)
			return spot
	# Rolling a long shaft cannot expose an axial socket. Try looking
	# along the bore from the aisle at the end of the work. Check direct
	# sight as well as the walk before pointing there.
	var axis: Variant = freedom(id)
	if axis is Vector3 and axis.is_equal_approx(Vector3.RIGHT):
		var centre: Vector3 = game.stations[id].global_position
		var end := bench.x if bench.x.dot(found.point-centre)>0 else -bench.x
		for inset in [0.0,.1,.2]:
			var spot: Vector3 = found.point+end*(game.REACH-.35-inset)+back*.76
			spot.y = feet.y
			if (spot+eye).distance_to(found.point)>game.REACH-.05:continue
			if not game.targeting.can_see(found.point,found.allowed,found.through,found.depth,spot+eye) or not walks_to(feet,spot):continue
			_stepped.spot = spot
			_stepped.away = feet.distance_to(spot)
			return spot
	return null

## What the player takes up standing, to ask the hall about.
func _person(at: Vector3) -> PhysicsShapeQueryParameters3D:
	var body: CapsuleShape3D = game.player_collision.shape
	var person := CapsuleShape3D.new()
	person.radius = body.radius+ELBOWS
	person.height = game.player_collision.position.y+body.height/2-KERB
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = person
	query.transform.origin = at+Vector3.UP*(KERB+person.height/2)
	query.collision_mask = game.player.collision_mask
	query.exclude = game.targeting._own_bodies()
	return query

func _floor_at(at: Vector3, asked: PhysicsShapeQueryParameters3D) -> bool:
	var down := PhysicsRayQueryParameters3D.create(at+Vector3.UP*KERB,at+Vector3.DOWN*KERB,asked.collision_mask,asked.exclude)
	var hit: Dictionary = game.get_world_3d().direct_space_state.intersect_ray(down)
	return not hit.is_empty() and hit.normal.y >= cos(game.player.floor_max_angle)

## Whether the player has room to stand at `at`, on a floor.
func stands_free(at: Vector3) -> bool:
	var query := _person(at)
	return game.get_world_3d().direct_space_state.intersect_shape(query,1).is_empty() and _floor_at(at,query)

## Whether the player can walk straight from `from` to `to`, and stand there on the same floor.
func walks_to(from: Vector3, to: Vector3) -> bool:
	var query := _person(to)
	var space: PhysicsDirectSpaceState3D = game.get_world_3d().direct_space_state
	if not space.intersect_shape(query,1).is_empty():return false
	# Sample the path too: a floor on the far side of a gap is no way off a deck.
	var radius: float = game.player_collision.shape.radius
	var steps := ceili(from.distance_to(to)/radius)
	for i in range(steps,0,-1):
		if not _floor_at(from.lerp(to,float(i)/steps),query):return false
	# On the way, as wide as they are: they may well stand against the bench.
	query.shape.radius = radius-.01
	query.transform.origin += from-to
	query.motion = to-from
	return space.cast_motion(query)[0] >= 1.0

# ------------------------------------------------------------------ what it looks like
func _process(_delta: float) -> void:
	var input = game.get("desktop_input")
	# The world runs a few ticks before it has its HUD.
	if input == null or game.get("hud") == null:return
	if not game.started or input.world_blocked() or input.modal_active():
		outline.clear()
		game.hud.offer_work(false)
		return
	var held: String = input.turning()
	var id := held
	if id.is_empty() and input.dragged().is_empty() and input.held_control().is_empty():id = aimed()
	if not id.is_empty() and freedom(id) == null:id = ""
	_outline(id,not held.is_empty())
	_prompt(id,not held.is_empty())
	_point_way()

## A quiet contour round work that turns, brighter in the hand. It takes the place of the pickup's
## white one; anything else under the crosshair keeps its own.
func _outline(id: String, held: bool) -> void:
	var pickup: Node3D = game.interaction_outline
	if id.is_empty() or not held and is_instance_valid(pickup.focused) and pickup.focused != game.bodies[work_on(id)]:
		outline.clear()
		return
	pickup.clear()
	outline.outline_material.set_shader_parameter("outline_color",HELD if held else HOVER)
	outline.outline_material.set_shader_parameter("width_pixels",2.2 if held else 1.5)
	outline.focus(game.bodies[work_on(id)])

func _prompt(id: String, held: bool) -> void:
	if held:game.hud.present_target("")
	var hides: bool = not held and not id.is_empty() and not offer().is_empty()
	# Only the part in hand's own prompt makes way: with empty hands E still lifts the work.
	var alone: bool = hides and _in_hand() and game.target.get("type","") in ["component","mount","equipment"]
	if alone:
		game.hud.present_target("","Hold R","Turn",game.get_viewport().get_visible_rect().size/2,true)
		# A press says what that prompt is for, not what the place would ask for otherwise.
		game.targeting.refusal = Refusal.WRONG_SIDE;game.targeting.refusal_way = {}
	var free: bool = game.hud.target_action.visible if game.hud.target_panel.visible else not game.ghost.visible
	game.hud.offer_work(not held and not alone and not id.is_empty() and (hides or free))

func arrow_on(owner: String, sid: String, point: Vector3, depth := .065) -> String:
	var id := hold_of(owner)
	if id.is_empty() or not _faces_away(id,owner,sid,point,depth):return "place"
	return "work" if turning() != id else ""

## Whether the work on `id` hides the place or control `sid` at `point`: never one a click there
## takes (seen()), and only once it has been hidden for AWAY_SECONDS, so that a look along an edge
## doesn't flicker.
func _faces_away(id: String, owner: String, sid: String, point: Vector3, depth: float) -> bool:
	var key := owner+"/"+sid
	var now := Time.get_ticks_msec()
	# A step to another viewpoint or a turn of the work invalidates the
	# previous ray even during the settling interval.
	var eye: Vector3 = game.camera.global_position
	var known: bool = _away.get("key","") == key and eye.distance_to(_away.eye)<STEP and point.distance_to(_away.point)<depth
	if known and now-int(_away.at) < LOOK_SECONDS*1000:return _away.away
	var body: Variant = game.bodies.get(work_on(id))
	var hidden: bool = body != null and covers(body,game.camera.global_position,point,depth) and not _in_sight(id,owner,sid)
	if not known:_away = {"key":key,"seen":now,"away":hidden}
	if not hidden:_away.seen = now
	_away.away = hidden and (_away.away or now-int(_away.seen) >= AWAY_SECONDS*1000)
	_away.at = now
	_away.eye = eye
	_away.point = point
	return _away.away

func _in_sight(id: String, owner: String, sid: String) -> bool:
	if game.model.assemblies[owner].slots.has(sid):return seen(place(owner,sid))
	return controls_on(id).any(func(found):return found.owner == owner and found.sid == sid and seen(found))

## The arrow on the whole of the work that `owner` is on.
func mark_work(marker: Node3D, owner: String, by: String) -> void:
	var body: CollisionObject3D = game.bodies[work_on(hold_of(owner))]
	var box := SolidHandling.bounds(body)
	marker.mark(body.global_transform*box.get_center(),box,body.global_transform,by)

## The arrow round work that a machine move wants turned, or one
## whose control faces away. For a part in hand it is the manual's (manual_placement_guidance.gd).
func _point_way() -> void:
	var guide = game.get("manual_control_guidance")
	if is_instance_valid(guide) and guide.get("stroke_step") is Vector3 and turning().is_empty():return
	var marker = game.get("manual_cue_marker")
	if not is_instance_valid(marker):return
	var near: Array = hung().keys().filter(func(id):return game.camera.global_position.distance_to(game.stations[id].global_position) <= game.manual_placement_guidance.TURN_RANGE)
	var look := _ways_age >= LOOK_SECONDS
	if look:
		_ways = {}
		_ways_age = 0.0
	for id in near:
		var way := {}
		if is_instance_valid(guide) and id in ["frame_side_r_pad","frame_side_l_pad"]:
			if guide.objective.get("task","")==work_on(id) and guide.objective.get("command","")=="ride_call":
				way=turn_to(id,plate_pickup(work_on(id)))
		for machine in _machines():
			var goal: Variant = machine.work_goal(id)
			if goal is Basis:way = turn_to(id,goal)
		if way.is_empty():
			if look:
				var controls := controls_on(id)
				_ways[id] = way_round(id,controls)
				if _ways[id].is_empty() and not controls.is_empty() and not seen(controls[0]):
					_ways[id] = way_round(id,[controls[0]])
			way = _ways.get(id,{})
		if not way.is_empty():point_way(marker,way)

## The turn that brings `id`'s work to `pose`, or {} when it is there.
func turn_to(id: String, pose: Basis) -> Dictionary:
	var turn: Quaternion = (_bench(id)*pose*stands[id].pose.inverse()*_bench(id).inverse()).get_rotation_quaternion()
	if turn.w < 0.0:turn = -turn
	return {} if turn.get_angle() < .02 else {"station":id,"axis":turn.get_axis().normalized(),"angle":turn.get_angle()}

func point_way(marker: Node3D, way: Dictionary) -> void:
	var body: CollisionObject3D = game.bodies[work_on(way.station)]
	var pivot: Vector3 = game.stations[way.station].global_position
	# Round the lower half of the work, the player's left half (the prompt is on the right), or
	# the near one, whichever of those the axis runs to.
	var half := Vector3.DOWN
	for other in [-game.camera.global_basis.x,game.camera.global_basis.z]:
		if absf(other.dot(way.axis)) > absf(half.dot(way.axis))*1.5:half = other
	var side := 1.0 if half.dot(way.axis) >= 0.0 else -1.0
	var end: Vector3 = way.axis*side
	var box := SolidHandling.bounds(body)
	var far := 0.0
	var reach := 0.0
	for corner in 8:
		var offset := body.global_transform*box.get_endpoint(corner)-pivot
		far = maxf(far,offset.dot(end))
		reach = maxf(reach,offset.slide(end).length())
	# A box's corners overstate a round work's reach. Close to long work the arrow round the whole of
	# it is off the screen: then nearer its middle, and out again once the player has looked round.
	var now := Time.get_ticks_msec()
	var view: Transform3D = game.camera.global_transform
	if now-int(_arrow.at) > AWAY_SECONDS*2000 and not view.is_equal_approx(_arrow.view):_arrow = {"size":0,"at":now,"view":view}
	for size in range(_arrow.size,ARC_SIZES.size()):
		marker.turn_around(end,pivot+end*far*.5*ARC_SIZES[size],reach*.8*ARC_SIZES[size],side)
		if not marker.arc.visible:continue
		_arrow.size = size
		return
	_arrow.size = 0

# ------------------------------------------------------------------ saves
func capture() -> Dictionary:
	var turned := {}
	for id in hung():
		if stands[id].pose == Basis.IDENTITY:continue
		# Untouched since a load, it is saved as it was loaded: nothing drifts save by save.
		var loaded: Dictionary = stands[id].get("loaded",{})
		if not loaded.is_empty() and stands[id].pose == loaded.pose:
			turned[id] = loaded.turn
			continue
		var turn: Quaternion = stands[id].pose.get_rotation_quaternion()
		turned[id] = [turn.x,turn.y,turn.z,turn.w]
	return {"turned":turned}

func validate(data: Variant, _candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid workbench work."]
	if not data is Dictionary or not data.get("turned") is Dictionary:return bad
	for id in data.turned:
		var turn: Variant = data.turned[id]
		if not stands.has(id) or not PoseCodec.valid_vector(turn,4) or absf(Quaternion(turn[0],turn[1],turn[2],turn[3]).length()-1.0) > .001:return bad
	return []

## Saved work was seated already, and the machines may not have their own state back yet: they aren't asked.
func apply(data: Dictionary) -> void:
	for id in stands:
		var turn: Variant = data.get("turned",{}).get(id)
		stands[id].pose = Basis(Quaternion(turn[0],turn[1],turn[2],turn[3]).normalized()) if turn is Array else Basis.IDENTITY
		stands[id].hand = stands[id].pose
		_place(id)
		stands[id].loaded = {"pose":stands[id].pose,"turn":turn} if turn is Array else {}
