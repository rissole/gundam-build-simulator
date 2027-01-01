extends Node
## Desktop projection for arbitrary authored component slots and carrying profiles.
const VisualModels = preload("res://scripts/visual_models.gd")
const RenderGroup = preload("res://scripts/assembly_render_group.gd")
const Names = preload("res://scripts/player_names.gd")
const Refusal = preload("res://scripts/refusal.gd")
const Rack = preload("res://scripts/waiting_rack.gd")
## Between a build set down and what it lies on.
const GAP = .002
## Drawer -> a plate as large as its front, for shelf_place().
var _fronts: Dictionary = {}
## Build -> {key, full, pose} of its last set_down_pose(); no pose until it is asked for.
var _set_down := {}
## How many times a build's home was searched for room (the tests hold it down: with all the
## benches full, each search is one of several in the same frame).
var looks := 0
## See _moves(): the count, what it was last counted for, and whether to look again.
var _moved := 0
var _where := []
var _look := true
## See _let_down(): the count it last looked at, and the builds that may have to come down.
var _let_down_for := -1
var _unsure := []
var _unplaced: Array[RID] = []
var game: Node
var held_body: WorkshopPart
var cable := preload("res://scripts/cable_run.gd").new()
## What hangs on the floor hoist over its own place: like the part in hand, it doesn't hide the place.
var hung_body: CollisionObject3D
var presentation: Dictionary = {}
var markers: Array[Dictionary] = []
# Local target bounds move with their assembly, including authored targets that
# lie outside its collision hull. Eligibility and obstruction remain live.
var _candidate_geometry: Dictionary = {}

func _init(workshop: Node) -> void:
	game = workshop
	cable.game = game

func definition(id: String) -> Dictionary:
	return game.model.definitions.assemblies[game.model.assemblies[id].definition]

func frame_source(owner: String) -> String:
	return game.runtime.frame_source(owner)

func title(kind: String) -> String:
	return game.model.definitions.parts[kind].title if game.model.definitions.parts.has(kind) else "Empty pocket"

func setup() -> void:
	presentation = preload("res://scripts/workshop_content.gd").presentation(game.model.definitions)
	invalidate_candidate_geometry()
	if not game.model.changed.is_connected(invalidate_candidate_geometry):
		game.model.changed.connect(invalidate_candidate_geometry)

func invalidate_candidate_geometry() -> void:
	_candidate_geometry.clear()
	_look = true

func candidate_geometry(owner: String) -> Dictionary:
	if _candidate_geometry.has(owner):return _candidate_geometry[owner]
	var records: Array[Dictionary] = []
	var dynamic: Array[Dictionary] = []
	var takes: Dictionary = {}
	var brought: Array[Dictionary] = []
	var bounds = AABB()
	var first = true
	var cells: Dictionary = {}
	var inverse: Transform3D = game.assembly_node(owner).global_transform.affine_inverse()
	var root_slot: String = definition(owner).get("root_slot","")
	for sid in game.model.assemblies[owner].slots:
		var spec: Dictionary = game.model.slot_definition(owner,sid)
		if spec.has("assembly") or sid == root_slot:continue
		var presented: Dictionary = slot_presentation(owner,sid)
		# Two distinct targets with one slot and one physical identity.
		for socket in spec.get("cable_ends",[""]):
			var record = {"sid":sid,"spec":spec,"radius":presented.get("target_radius",0.24),"child_target":spec.get("target_child",presented.get("target_child",""))}
			# Child targets and articulated mounts cannot be frozen in this frame.
			record.dynamic = spec.has("target_child") or presented.has("target_child") or game.runtime.mounted_poses.has(owner+"."+sid)
			if record.dynamic:
				_keep_point(record,spec,presented)
				dynamic.append(record)
			else:
				record.point = inverse*slot_point(owner,sid)
				if not socket.is_empty():
					record.socket = socket
					record.point = inverse*cable.point(socket)
					record.radius = .065
					record.span = 0.0
				bounds = AABB(record.point,Vector3.ZERO) if first else bounds.expand(record.point)
				first = false
				var key := Vector3i((record.point/VIEW_CELL).floor())
				if not cells.has(key):cells[key] = {"index":cells.size(),"bounds":AABB(record.point,Vector3.ZERO),"reach":0.0}
				var cell: Dictionary = cells[key]
				cell.bounds = cell.bounds.expand(record.point)
				cell.reach = maxf(cell.reach,float(record.radius))
				record.cell = cell.index
			# By the part that goes in, for places(): what a machine brings apart.
			if not mover_id(spec).is_empty():brought.append(record)
			else:
				takes.get_or_add(spec.get("accepts",""),[]).append(record)
			records.append(record)
	var result = {"records":records,"dynamic":dynamic,"takes":takes,"brought":brought,"bounds":bounds,"has_static":not first,"cells":cells.values()}
	_candidate_geometry[owner] = result
	return result

## What a moving connection's point is made of, so a frame only has to read its pose.
func _keep_point(record: Dictionary, spec: Dictionary, presented: Dictionary) -> void:
	var d := spec.duplicate()
	d.merge(presented,true)
	if d.has("target_child"):return
	if d.has("target") or d.has("target_position"):record.local = AssemblyRuntime.vec(d.get("target",d.get("target_position",[])))
	elif d.has("target_offset"):record.seat = AssemblyRuntime.vec(d.target_offset)
	else:record.seat = _seat_bounds(d.pose_source).get_center()

func _moving_point(owner: String, record: Dictionary, pose: Transform3D) -> Vector3:
	if record.has("local"):return pose*record.local
	if record.has("seat"):return slot_pose(owner,record.sid)*record.seat
	return slot_point(owner,record.sid)

## A moving connection this far beyond the aim's range is looked up again only every FAR_CALLS calls:
## no machine carries one across FAR_MARGIN in that time, and a change to the model clears them all.
const FAR_MARGIN = 3.0
const FAR_CALLS = 16
const NEAR_MARGIN = 0.6
const NEAR_CALLS = 8
var _far_call := 0

## How far a point is from the aim ray; behind the eye, from the eye itself.
static func _off_ray(offset: Vector3, forward: Vector3) -> float:
	return (offset-forward*maxf(0.0,offset.dot(forward))).length()

## Static connection points grouped in owner-local cells, so a view can skip
## every point of a cell the aim cone cannot reach.
const VIEW_CELL = 0.4
## Covers the component retry widening (at most 0.02) plus float rounding.
const VIEW_MARGIN = 0.03

## 1 for each cell whose points the aim cone might reach, 0 where every point
## scores INF in Targeting.aim_score: the camera ray passes further than any
## point's (widened) radius from the cell's world box.
func _cells_in_view(geometry: Dictionary, pose: Transform3D, eye: Vector3, forward: Vector3) -> PackedByteArray:
	var reach := PackedByteArray()
	reach.resize(geometry.cells.size())
	for cell in geometry.cells:
		var box: AABB = (pose*cell.bounds).grow(cell.reach+VIEW_MARGIN)
		reach[cell.index] = 1 if box.has_point(eye) or box.intersects_ray(eye,forward) != null else 0
	return reach

# Reuse the loose hall mesh for both overlays. Keep aim and collision on
# the source, and never apply a glow material to the shared mesh itself.
var _previews := {}
func preview_mesh(uid: String) -> Mesh:
	if not _previews.has(uid):
		var piece: MeshInstance3D = game._mesh(uid)
		_previews[uid] = piece.mesh
		piece.free()
	return _previews[uid]

func _seat_bounds(uid: String) -> AABB:
	var record: Dictionary = game.source[uid]
	if record.has("deferred"):game.resolve_source(uid)
	return record.mesh.get_aabb()

func slot_pose(owner: String, sid: String) -> Transform3D:
	return game.slot_pose(owner,sid)

func slot_presentation(owner: String, sid: String) -> Dictionary:
	return presentation.get(game.model.assemblies[owner].definition,{}).get("slots",{}).get(sid,{})

func slot_point(owner: String, sid: String) -> Vector3:
	var d = game.model.slot_definition(owner,sid).duplicate()
	d.merge(slot_presentation(owner,sid),true)
	if d.has("target_child"):
		var child: String = game.model.assemblies[owner].slots[d.target_child]
		return slot_point(child,d.target_slot)
	# Authored targets are accessible connection points in the owner's local frame.
	if d.has("target") or d.has("target_position"):
		var point: Array = d.get("target",d.get("target_position",[]))
		return game.assembly_node(owner).global_transform*Vector3(point[0],point[1],point[2])
	if d.has("target_offset"):
		var offset: Array = d.target_offset
		return slot_pose(owner,sid)*Vector3(offset[0],offset[1],offset[2])
	return slot_pose(owner,sid)*_seat_bounds(d.pose_source).get_center()

func selected_uid(kind: String) -> String:
	var held: String = game.model.held_item()
	if not held.is_empty():return held
	return game.model.find_item(kind,"pocket")

## What brings a part too heavy for the hands and puts it in, rolled there by the player: the
## parts trolley or the floor hoist, else null. Both answer the calls below.
const MOVERS = ["parts_trolley","floor_hoist"]
static func mover_id(slot: Dictionary) -> String:
	for id in slot.get("source_supports",[]):
		if id in MOVERS:return id
	return ""

func mover(owner: String, sid: String) -> Node:
	var id := mover_id(game.model.slot_definition(owner,sid))
	return null if id.is_empty() else game.equipment.get_equipment(id)

## What would go in at a connection: what the hands or the pocket hold, or the heavy part
## on the machine that brings it.
func part_for(owner: String, sid: String) -> String:
	var brings := mover(owner,sid)
	return selected_uid(game.selected_kind) if brings == null else brings.piece_for(owner,sid)

## With a `view` (Targeting), owners and connections its scoring pass would
## drop are skipped here: `view.component_owner(owner)` filters owners and
## `view.component_in_view` / `view.discovered` keep only points inside the aim
## cone or on a workpiece the aim ray finds. Order is the authored slot order.
func candidates(view: Object = null) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	var selected: String = game.selected_kind
	var held: String = game.model.held_item()
	if not held.is_empty():selected = game.model.items[held].kind
	var eye: Vector3 = game.camera.global_position
	var range_squared: float = game.SNAP_DISCOVERY_RANGE*game.SNAP_DISCOVERY_RANGE
	# The cell cull measures true distance to the aim ray; Targeting.aim_score
	# agrees only for a unit view axis, so any other camera scale visits all.
	var axis: Vector3 = game.camera.global_basis.z
	var cull: bool = view != null and absf(axis.length()-1.0) < 0.0001
	var far_squared: float = pow(game.SNAP_DISCOVERY_RANGE+FAR_MARGIN,2)
	_far_call = (_far_call+1)%FAR_CALLS
	var turn := _far_call
	var build := _far_call
	for owner in game.model.assemblies:
		if not game.interactable_assembly(owner):continue
		if view != null and not view.component_owner(owner):continue
		var a: Dictionary = game.model.assemblies[owner]
		var geometry = candidate_geometry(owner)
		var pose: Transform3D = game.assembly_node(owner).global_transform
		var nearby = false
		if geometry.has_static:
			var world_bounds: AABB = pose*geometry.bounds
			nearby = eye.distance_squared_to(eye.clamp(world_bounds.position,world_bounds.end)) <= range_squared
		# Every moving connection of a far build at once, each build in its turn.
		build += 1
		var due: bool = build%FAR_CALLS == 0
		if not nearby and not due and eye.distance_to(pose.origin) > geometry.get("moving_reach",INF)+game.SNAP_DISCOVERY_RANGE+FAR_MARGIN:continue
		var moving_reach := 0.0
		var reach := PackedByteArray()
		if cull and nearby:reach = _cells_in_view(geometry,pose,eye,-axis)
		var discovered := -1
		# A distant owner visits only articulated targets, not all its hardware.
		for record in geometry.records if nearby else geometry.dynamic:
			# Out of the cone on a workpiece the aim ray misses: nothing to read.
			if discovered == 0 and not record.dynamic and reach[record.cell] == 0:continue
			var sid: String = record.sid
			var d: Dictionary = record.spec
			if not a.slots[sid].is_empty():continue
			var point: Vector3
			var aimed := true
			if record.dynamic:
				# Empty connections remain discoverable when construction is blocked.
				# A forwarded child target has no physical receiver until it is mounted.
				var child_target: String = record.child_target
				if not child_target.is_empty() and a.slots.get(child_target,"").is_empty():continue
				turn += 1
				if record.has("last"):moving_reach = maxf(moving_reach,record.last.length())
				if record.has("last") and not due:
					var last: Vector3 = pose*record.last
					if turn%FAR_CALLS != 0 and eye.distance_squared_to(last) > far_squared:continue
					# Close by, but well off the aim on work the aim ray misses.
					if cull and turn%NEAR_CALLS != 0 and _off_ray(last-eye,-axis) > record.radius+NEAR_MARGIN:
						if discovered < 0:discovered = 1 if view.discovered(owner) else 0
						if discovered == 0:continue
				point = _moving_point(owner,record,pose)
				record.last = pose.affine_inverse()*point
				moving_reach = maxf(moving_reach,record.last.length())
			else:
				if cull and reach[record.cell] == 0:
					aimed = false
					if discovered < 0:discovered = 1 if view.discovered(owner) else 0
					if discovered == 0:continue
				point = pose*record.point
			if eye.distance_squared_to(point) > range_squared:continue
			if view != null and aimed and not view.component_in_view(owner,point,record.radius):continue
			# Preserve feedback for a wrong variant; selection only affects ranking.
			result.append({"type":"component","owner":owner,"sid":sid,"point":point,"radius":record.radius,"compatible":d.accepts == selected or (not mover_id(d).is_empty() and not part_for(owner,sid).is_empty())})
			if record.has("socket"):result[-1].socket = record.socket
		geometry.moving_reach = moving_reach
	return result

## Open connections that take what the hands, the pocket or the machine that brings it hold,
## where the aim might mean them (Targeting.nearest_place()): inside a connection's own radius, or
## within reach and `slack` (the tangent of an angle) of the part's shape there, `span` across.
func places(view: Object, slack: float) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	var uid: String = selected_uid(game.selected_kind)
	var kind: String = game.model.items[uid].kind if not uid.is_empty() else ""
	var eye: Vector3 = game.camera.global_position
	var forward: Vector3 = -game.camera.global_basis.z
	for owner in game.model.assemblies:
		if not game.interactable_assembly(owner) or not view.component_owner(owner):continue
		var geometry := candidate_geometry(owner)
		if geometry.brought.is_empty() and not geometry.takes.has(kind):continue
		var slots: Dictionary = game.model.assemblies[owner].slots
		var pose: Transform3D = game.assembly_node(owner).global_transform
		for record in geometry.takes.get(kind,[])+geometry.brought:
			var sid: String = record.sid
			if not slots[sid].is_empty():continue
			if record.dynamic and not record.child_target.is_empty() and slots.get(record.child_target,"").is_empty():continue
			var point: Vector3 = slot_point(owner,sid) if record.dynamic else pose*record.point
			var ahead := (point-eye).dot(forward)
			var distance := eye.distance_to(point)
			if ahead < 0.05 or distance > game.SNAP_DISCOVERY_RANGE:continue
			var aside := (point-eye-forward*ahead).length()
			var near: bool = aside <= record.radius+minf(0.02,record.radius*0.25)
			if not near and (distance > game.REACH or aside > ahead*slack+_span(record)):continue
			if not mover_id(record.spec).is_empty() and part_for(owner,sid).is_empty():continue
			result.append({"type":"component","owner":owner,"sid":sid,"point":point,"radius":record.radius,"compatible":true,"near":near,"span":_span(record)})
			if record.has("socket"):result[-1].socket = record.socket
	return result

## Half the length of the part a connection takes, corner to corner.
func _span(record: Dictionary) -> float:
	if not record.has("span"):
		var uid: String = record.spec.get("pose_source","")
		record.span = 0.0 if uid.is_empty() else _seat_bounds(uid).size.length()*0.5
	return record.span

## The box the part fills once fitted: [its pose, its bounds there].
func seat_box(owner: String, sid: String) -> Array:
	return [slot_pose(owner,sid),_seat_bounds(game.model.slot_definition(owner,sid).pose_source)]

## How far in front of a logical point the receiver surface may sit. The default
## matches a fastener head. A hollow seat with a solid collision proxy is larger.
func sight_depth(owner: String, sid: String) -> float:
	return float(game.model.slot_definition(owner,sid).get("sight_depth",0.065))

func service_access(owner: String, sid: String = "") -> bool:
	var a: Dictionary = game.model.assemblies[owner]
	var d: Dictionary = definition(owner)
	var policy: String = game.model.slot_definition(owner,sid).get("service_access",d.get("service_access","surface"))
	if policy == "assisted":return true
	# The open preparation fixture exposes internal connections. This explicit
	# recipe policy belongs to the workpiece and never depends on the reader.
	var root: String = game.model.top_level(owner)
	return policy == "open_station" and game.model.assemblies[root].location.begins_with("station:") and game.model.assembly_access_error(owner,sid).is_empty() and not game.model.milestone(owner,"enclosed")

func receiving_bodies(owner: String, sid: String = "") -> Array:
	var body: Node3D = game.assembly_node(owner)
	var allowed: Array = [body]
	# A mounted child shares its root's compound collision. Expose that receiver
	# only under the same explicit service/access policy that exposes the child.
	if service_access(owner,sid):
		var root: Node3D = game.assembly_node(game.model.top_level(owner))
		if root != body:allowed.append(root)
	for child in game.bodies.values():
		if body.is_ancestor_of(child):allowed.append(child)
	return allowed

func access(check_approach: bool = true) -> String:
	if game.target.get("discovery_only",false):return game._snap_guidance_message()
	var wrong := wrong_part(game.target.owner,game.target.sid,part_for(game.target.owner,game.target.sid))
	if not wrong.is_empty():return wrong.error
	var equipment_error: String = game.equipment_access_error(game.target.owner)
	if not equipment_error.is_empty():return equipment_error
	var gate_error: String = EquipmentRegistry.gate_error(game,game.target.owner,game.target.sid)
	if not gate_error.is_empty():return gate_error
	var brings := mover(game.target.owner,game.target.sid)
	if brings != null:
		var away: String = brings.away_error(game.target.owner,game.target.sid)
		if not away.is_empty():return away
	if game.camera.global_position.distance_to(game.target.point) > game.REACH:return Refusal.CLOSER
	var owner: String = game.target.owner
	var policy_error: String = game.model.assembly_access_error(owner,game.target.sid)
	if not policy_error.is_empty():return policy_error
	var body: Node3D = game.assembly_node(owner)
	if not game._visible(game.target.point,receiving_bodies(owner,game.target.sid),service_access(owner,game.target.sid),sight_depth(owner,game.target.sid)):
		var request: String = game.targeting.stand_request(game.target.point,owner,sight_depth(owner,game.target.sid))
		if not request.is_empty():return request
		return game.targeting.sight_refusal(game.target.point,receiving_bodies(owner,game.target.sid),service_access(owner,game.target.sid),sight_depth(owner,game.target.sid))
	var spec: Dictionary = game.model.slot_definition(owner,game.target.sid)
	if spec.has("cable_ends"):
		var reason := cable.refusal(game.target,spec)
		if not reason.is_empty():return reason
	if check_approach and is_instance_valid(held_body):
		var at := slot_pose(owner,game.target.sid)
		if spec.has("cable_ends"):at = Transform3D(held_body.global_basis,game.target.point)
		return game._carry_placement_error(at,held_body,body)
	return ""

## Whether `uid` isn't what goes in at a connection next: {} when it is, else
## {"error": one line naming the right part, "kind": that part when it waits in
## another pocket}. Said before any machine's reason, so a wrong screw never
## sends the player off to move a machine (playtest 2026-12-24). A connection
## only a machine or a whole build can fill gives its own reasons instead.
func wrong_part(owner: String, sid: String, uid: String) -> Dictionary:
	var model = game.model
	var next: String = model.next_connection(owner,sid)
	var spec: Dictionary = model.slot_definition(owner,next)
	# The outer winding comes from the winder, not the hands: its reason is the winder's.
	if spec.get("wound",false):return {}
	var selected: String = model.items[uid].kind if model.items.has(uid) else ""
	var by_hand: bool = not spec.has("assembly") and not spec.get("support_required",false)
	var carry: String = model.definitions.parts[spec.accepts].carry_class if by_hand else ""
	# Until what a connection waits on is in, no machine move helps: a bolt under
	# the sole asks for its sole carrier, not for the foot on its side.
	if next != sid and (carry != "pocket" or selected == spec.accepts):return {"error":model.waits_for(spec,uid),"kind":""}
	if carry not in ["pocket","hand","two_hand"] or selected == spec.accepts:return {}
	if not model.held_item().is_empty():
		var family: String = model.definitions.parts[spec.accepts].family
		var carried: String = model.definitions.parts[model.items[model.held_item()].kind].family
		if family.left(-2)==carried.left(-2) and [family.right(2),carried.right(2)] in [["-L","-R"],["-R","-L"]]:
			return {"error":Refusal.WRONG_SIDE,"kind":""}
		return {"error":Refusal.HANDS_FULL,"kind":""}
	if carry != "pocket":return {"error":"Get the %s" % Names.inline(Names.part(model,spec.accepts)),"kind":""}
	var pocketed: bool = model.pocket_for(spec.accepts) >= 0
	if pocketed:return {"error":"Wrong pocket" if selected.is_empty() else "Wrong part","kind":spec.accepts}
	return {"error":"Get the %s" % Names.pocket_part(model,spec.accepts),"kind":""}

## A legacy child recipe may expose hardware owned by its receiving assembly.
## Keep that guidance with presentation, while model ownership/rules stay generic.
## A machine that asks for what already hangs or lies on it leaves the hands out: `by_hand` false.
func placement_error(owner: String, sid: String, uid: String, by_hand := true) -> String:
	var wrong := wrong_part(owner,sid,uid)
	if not wrong.is_empty():return wrong.error
	var equipment_error: String=game.equipment.placement_error(owner,sid)
	if not equipment_error.is_empty():return equipment_error
	var a: Dictionary = game.model.assemblies[owner]
	if a.parent.is_empty() and game.model.items.has(uid) and game.model.items[uid].kind in presentation.get(a.definition,{}).get("parent_hardware",[]):
		return "%s goes on first" % Names.line(Names.brief(Names.assembly(game.model,owner)))
	var brings := mover(owner,sid)
	if brings != null:
		if by_hand and game.model.hands_occupied():return Refusal.HANDS_FULL
		if uid.is_empty() and str(a.slots[sid]).is_empty():return brings.fetch_error(owner,sid)
		return game.model.placement_error(owner,sid,uid,brings.equipment_id)
	return game.model.placement_error(owner,sid,uid)

## The same for a whole build: a machine that has a say in it is asked before the model.
func mount_error(owner: String, sid: String, build: String) -> String:
	var error: String = game.equipment.placement_error(owner,sid)
	return error if not error.is_empty() else game.model.placement_error(owner,sid,build)

func attach() -> void:
	var t: Dictionary = game.target
	var item = part_for(t.owner,t.sid)
	var wrong := wrong_part(t.owner,t.sid,item)
	if not wrong.is_empty():
		game.hud.toast(wrong.error)
		# The right part's card answers the click once.
		if game.hud.get("pocket_bar") != null:game.hud.pocket_bar.pulse(wrong.kind)
		return
	var error: String = game.targeting.crouch_first(Refusal.asked(access))
	if not error.is_empty():game.hud.toast(error);return
	error = Refusal.asked(placement_error.bind(t.owner,t.sid,item))
	if not error.is_empty():game.hud.toast(error);return
	if mover(t.owner,t.sid) != null:
		error = Refusal.asked(mover(t.owner,t.sid).slide_in.bind(t.owner,t.sid,item))
		if not error.is_empty():game.hud.toast(error)
		game.hud.refresh();return
	if t.has("socket") and cable.first.is_empty():
		cable.start(item,t.socket)
		return
	var result: Dictionary = game.model.install(t.owner,t.sid,item)
	if not result.ok:game.hud.toast(result.error);return
	if t.has("socket"):cable.finish()
	# Later plugs travel together if all three pieces are in the pockets.
	# Keep the single-piece path for a partly stocked or restored plug.
	var group: Array=game.model.slot_definition(t.owner,t.sid).get("pocket_group",[])
	var stock:=group.map(func(sid):return game.model.find_item(game.model.slot_definition(t.owner,sid).accepts,"pocket"))
	if not stock.has(""):
		for i in group.size():
			if not game.equipment.placement_error(t.owner,group[i]).is_empty():break
			if not game.model.install(t.owner,group[i],stock[i]).ok:break
	if is_instance_valid(held_body):held_body.queue_free();held_body = null
	sync(t.owner)
	if t.owner=="left_leg" and t.sid=="upper_feeds":
		game.equipment.get_equipment("line_couplings").engine.guide_upper(game)
	if definition(t.owner).has("pump"):
		game.equipment.get_equipment("pump_drive").fitted(t.owner,t.sid)
	if definition(t.owner).has("engine") or definition(t.owner).has("screw_stars"):
		game.equipment.get_equipment("engine_cart").fitted(t.owner,t.sid)
	# The fitted part is its own confirmation: no success toast.
	game.hud.refresh()

func collect(kind: String, all_stock: bool = false, uid: String = "") -> void:
	var location = "loose" if not uid.is_empty() else "bin"
	if game.model.definitions.parts[kind].carry_class == "pocket":
		var progress = game.get("manual_progress")
		var list = progress.get("list") if progress != null else null
		var result: Dictionary = game.model.stock_pocket(kind,list.keeps if list != null else Callable())
		if not result.ok:game.hud.toast(result.error);return
	else:
		if uid.is_empty():uid = game.model.find_item(kind,"bin")
		var error: String = game.model.carry_item(uid)
		if not error.is_empty():game.hud.toast(error);return
		if game.loose.has(uid):
			held_body = game.loose[uid]
			game.loose.erase(uid)
		else:
			game._spawn_loose(uid,true)
			held_body = game.loose[uid]
			game.loose.erase(uid)
		if uid == cable.uid:cable.resume(held_body)
		held_body.held = true
		held_body.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
		held_body.freeze = true
		held_body.linear_velocity = Vector3.ZERO
		held_body.angular_velocity = Vector3.ZERO
		_ignore_carried(held_body)
	game.hud.refresh()

## Puts an already model-held identity into the hands, starting from `at`.
func hold_at(uid: String, at: Transform3D) -> void:
	game._spawn_loose(uid)
	var body: WorkshopPart = game.loose[uid];game.loose.erase(uid)
	body.global_transform = at;body.held = true;body.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC;body.freeze = true
	body.linear_velocity = Vector3.ZERO;body.angular_velocity = Vector3.ZERO
	_ignore_carried(body)
	held_body = body

## Fitting or returning a carried part frees its loose body. Remove its
## exception first so live player clearance queries never read a dead RID.
func _ignore_carried(body: WorkshopPart) -> void:
	var forget: Callable = game.player.remove_collision_exception_with.bind(body)
	if body.tree_exiting.is_connected(forget):return
	body.add_collision_exception_with(game.player)
	game.player.add_collision_exception_with(body)
	body.tree_exiting.connect(forget,CONNECT_ONE_SHOT)

## Kind -> its seats [owner, slot, degrees], for kinds with a seat that has
## `hand_turn_deg`.
var _turned: Dictionary = {}
var _turned_for := -1

## Degrees a part is held turned about the grip's upright, for the seat it goes
## to next: the right leg's knee axle is the left's, come at from the other side,
## so it is held the other way round (slot `hand_turn_deg`). The seat is the first
## open one that is ready for it, else the first open one.
func hand_turn(kind: String) -> float:
	var assemblies: Dictionary = game.model.assemblies
	if _turned_for != assemblies.size():
		_turned_for = assemblies.size();_turned = {}
		var kinds := {};var seats := {}
		for owner in assemblies:
			var slots: Dictionary = definition(owner).get("slots",{})
			for sid in slots:
				var accepts := str(slots[sid].get("accepts",""))
				if slots[sid].has("hand_turn_deg"):kinds[accepts] = true
				if not seats.has(accepts):seats[accepts] = []
				seats[accepts].append([owner,sid,float(slots[sid].get("hand_turn_deg",0.0))])
		for each in kinds:_turned[each] = seats[each]
	var first := NAN
	for seat in _turned.get(kind,[]):
		var fitted: Dictionary = assemblies[seat[0]].slots
		if not str(fitted.get(seat[1],"")).is_empty():continue
		if definition(seat[0]).slots[seat[1]].get("requires",[]).all(func(sid):return not str(fitted.get(sid,"")).is_empty()):return seat[2]
		if is_nan(first):first = seat[2]
	return 0.0 if is_nan(first) else first

func drop(to_bin: bool = false) -> void:
	if not cable.uid.is_empty() and game.model.held_item() == cable.uid:to_bin = false
	var uid: String = game.model.release_item("bin" if to_bin else "loose")
	if uid.is_empty():return
	if to_bin:held_body.queue_free()
	elif uid == cable.uid:
		game.loose[uid] = held_body
		cable.park(held_body)
	else:
		held_body.held = false
		held_body.freeze = false
		held_body.gravity_scale = 1
		game.loose[uid] = held_body
	held_body = null
	game.hud.refresh()

func physics(delta: float) -> void:
	if game.paused:return
	_let_down()
	if is_instance_valid(held_body):game.apply_carry_intent(held_body,delta)
	if not cable.first.is_empty():cable.physics(delta)

func sync(owner: String) -> void:
	sync_all([owner])

## Several builds at once: a build's solids hold all that is mounted in it, so they are
## made once, after the last of them. Returns the top builds whose solids it made.
func sync_all(owners: Array) -> Dictionary:
	var remade: Dictionary = {}
	for owner in owners:
		if _sync_parts(owner):remade[game.model.top_level(owner)] = true
	for root in remade:game.refresh_assembly_collision(root)
	update_service_view()
	return remade

func _sync_parts(owner: String) -> bool:
	var node: Node3D = game.assembly_node(owner)
	var a: Dictionary = game.model.assemblies[owner]
	var d = definition(owner)
	var existing: Dictionary = {}
	var changed = false
	for child in node.get_children():
		if child.has_meta("component_uid"):
			var uid: String = child.get_meta("component_uid")
			if not a.slots.values().has(uid):node.remove_child(child);child.queue_free();changed = true
			else:existing[uid] = child
	for sid in a.slots:
		var uid: String = a.slots[sid]
		if uid.is_empty() or d.slots[sid].has("assembly") or sid == d.get("root_slot",""):continue
		if existing.has(uid):continue
		# A type may have source instances with different baked mesh orientations.
		# Match the slot/preview geometry; component_uid retains the consumed piece.
		var mesh = game._mesh(d.slots[sid].pose_source)
		node.add_child(mesh)
		mesh.global_transform = slot_pose(owner,sid)
		mesh.set_meta("component_uid",uid)
		mesh.set_meta("slot_id",sid)
		RenderGroup.tag_slot_visual(mesh,d.slots[sid])
		changed = true
	sync_attachments(owner)
	if refresh_model_variants(owner,false):changed = true
	if changed:node.set_meta("visual_revision",int(node.get_meta("visual_revision",0))+1)
	return changed

## Installed model variants (visual-models.json `installed`): a part whose
## assembly is mounted, at any depth, in the variant's assembly shows that
## model (the PV-200 cartridge's LOD1 in the pelvis). Also run on every model
## change, since mounts don't all pass through sync(). Returns true on a swap.
func refresh_model_variants(owner: String, refresh_view := true) -> bool:
	var node: Node3D = game.assembly_node(owner)
	if node == null:return false
	var data: Dictionary = VisualModels.registry()
	var changed := false
	for child in node.get_children():
		if not child is MeshInstance3D or not child.has_meta(VisualModels.INSTALLED_META):continue
		var uid: String = child.get_meta("source_uid","")
		var within := VisualModels.variant_assembly(data,uid,game.part_number(uid))
		if within.is_empty():continue
		var installed := _mounted_in(owner,within)
		if installed == child.get_meta(VisualModels.INSTALLED_META):continue
		VisualModels.apply_part(child,uid,game.part_number(uid),game.source[uid].transform,data,installed)
		changed = true
	if changed and refresh_view:
		node.set_meta("visual_revision",int(node.get_meta("visual_revision",0))+1)
		if node.has_meta("assembly_render_group"):node.get_meta("assembly_render_group").refresh()
	return changed

## Whether `owner` is, or is mounted at any depth in, an assembly of `definition_id`.
func _mounted_in(owner: String, definition_id: String) -> bool:
	var id := owner
	while game.model.assemblies.has(id):
		if game.model.assemblies[id].definition == definition_id:return true
		id = game.model.assemblies[id].parent
	return false

## Visual-only models (visual-models.json attachments). Also run on every model
## change, since mounts and unmounts don't all pass through sync().
func sync_attachments(owner: String) -> void:
	var node: Node3D = game.assembly_node(owner)
	if node == null:return
	var shown := func(entry: Dictionary) -> bool:return _attachment_shown(owner,entry)
	var anchor := func(entry: Dictionary) -> Transform3D:return _attachment_anchor(owner,entry)
	# They add no collision, so only the visual revision moves.
	if VisualModels.sync_attachments(node,game.model.assemblies[owner].definition,shown,anchor):
		node.set_meta("visual_revision",int(node.get_meta("visual_revision",0))+1)

func _attachment_shown(owner: String, entry: Dictionary) -> bool:
	var assembly: Dictionary = game.model.assemblies[owner]
	if assembly.slots.get(entry.slot,"").is_empty():return false
	if not entry.get("milestone","").is_empty() and not game.model.milestone(owner,entry.milestone):return false
	# Shown only once the assembly is mounted, e.g. a leg on the pelvis, so it
	# never covers connections still worked on at the rig.
	var parent: String = entry.get("parent_assembly","")
	if parent.is_empty():return true
	return game.model.assemblies.has(assembly.parent) and game.model.assemblies[assembly.parent].definition == parent

## "source": the model shares the assembly's source coordinates, placed through
## the slot so it follows slot motion; "slot": the model origin is the slot pose.
func _attachment_anchor(owner: String, entry: Dictionary) -> Transform3D:
	var pose: Transform3D = game.runtime.local_slot_pose(owner,entry.slot)
	if entry.get("frame","source") == "slot":return pose
	var source_id: String = game.model.slot_definition(owner,entry.slot).get("pose_source","")
	return pose*game.source[source_id].transform.affine_inverse() if game.source.has(source_id) else pose

func update_service_view() -> void:
	for id in game.model.assemblies:
		var body: Node3D = game.assembly_node(id)
		var d = definition(id)
		var closed: bool = game.model.milestone(id,"enclosed")
		# Some assemblies move until the last pin goes in. Batch their rigid
		# pieces only at that milestone, including across a saved game load.
		# A mount's latch still moves on the bench then: it waits until the mount is on the chest.
		var movable: bool = d.has("merge_after") and (not game.model.milestone(id,d.merge_after) or d.get("merge_mounted",false) and game.model.assemblies[id].parent.is_empty())
		# Assisted connection access does not change the fitted shell's appearance.
		# Open ends and exterior lands remain usable while the housing is opaque.
		for mesh in body.get_children():
			if not mesh is MeshInstance3D or not mesh.has_meta("slot_id"):continue
			var slot: Dictionary = d.slots[mesh.get_meta("slot_id")]
			if d.has("merge_after") and not slot.has("render"):
				mesh.set_meta(RenderGroup.SEPARATE_META,true if movable else null)
			# A part-wound layer shows its turns instead (coil_winder.gd).
			mesh.visible = not (closed and slot.get("enclosed",false)) and not mesh.get_meta("wound_hidden",false)
			# The same lower hoses now move with their end block (line_couplings.gd).
			if slot.has("replaced_at") and game.model.milestone(id,slot.replaced_at):mesh.visible=false
		if body.has_meta("assembly_render_group"):
			body.get_meta("assembly_render_group").refresh()


func make_build(owner: String) -> void:
	var d: Dictionary = definition(owner)
	var uid: String = game.model.assemblies[owner].slots[d.root_slot]
	var body = WorkshopPart.new()
	body.uid = uid;body.kind = game.model.items[uid].kind;body.name = owner.to_pascal_case()
	body.collision_layer = PhysicsLayers.LOOSE_PARTS;body.collision_mask = game.WORLD_MASK
	game.add_child(body)
	body.mass = 2.0
	game.bodies[owner] = body
	game.runtime.register_node(owner,body)
	if not d.get("drawer_root",false):draw_root(owner)
	body.add_collision_exception_with(game.player);game.player.add_collision_exception_with(body)
	# Prepared trees are synced together once every child body exists.
	if game.builds[owner].has("prepared"):return
	game.refresh_assembly_collision(owner)
	place_at_home(owner)

func draw_root(owner: String) -> void:
	var root: String = definition(owner).root_slot
	var uid: String = game.model.assemblies[owner].slots[root]
	var visual: MeshInstance3D = game._mesh(uid)
	game.bodies[owner].add_child(visual)
	visual.transform = game.runtime.local_slot_pose(owner,root)
	visual.set_meta("component_uid",uid)
	visual.set_meta("slot_id",root)

func place_at_home(owner: String) -> void:
	if Rack.home(game,owner):return
	var body: WorkshopPart = game.bodies[owner]
	body.global_transform = home_pose(owner)
	body.linear_velocity = Vector3.ZERO
	body.angular_velocity = Vector3.ZERO
	# Leaning on its shelf like the stock beside it, it stays as put.
	if game.builds[owner].get("home_shelf",false):body.stand_still(body.global_transform)

## Open decks indexed by the drawing on the shelf.
var rests := {}

func finished_rest(owner: String) -> Node3D:
	var family: String = game.builds[owner].get("finished_rest","")
	if family.is_empty() or not game.model.milestone(owner,"ready"):return null
	return rests.get(family)

## A separate deck for finished work, the waiting rack, or the original stock location.
func home_pose(owner: String) -> Transform3D:
	var deck := finished_rest(owner)
	if deck != null:
		var pose := deck.global_transform.rotated_local(Vector3.UP,PI)
		if owner in ["head_eye","head_second"]:
			pose = pose.translated_local(Vector3.RIGHT*(.21 if owner=="head_eye" else -.21))
		return pose.translated(Vector3.UP*(GAP-(Transform3D(pose.basis,Vector3.ZERO)*SolidHandling.bounds(game.bodies[owner])).position.y))
	if Rack.has(owner):return Rack.pose(game,owner)
	# A first piece with a place in the parts hall stands as that shelf shows it.
	var shown: Node3D = _on_shelf(owner)
	if shown != null:
		return shown.global_transform.translated(shelf_aside(owner))*game.runtime.local_slot_pose(owner,String(game.runtime.definition(owner).root_slot)).affine_inverse()
	# Homes locate the starting piece, which may be offset from the
	# assembly frame. A recovered build can also have parts below it.
	var root := String(definition(owner).root_slot)
	var offset: Vector3 = game.runtime.local_slot_pose(owner,root).origin
	var angles := AssemblyRuntime.vec(game.builds[owner].get("home_rotation_degrees",[0,0,0]))
	var basis := Basis.from_euler(angles*PI/180.0)
	var pose := Transform3D(basis,game.home_position(owner)-basis*offset)
	var top: float = preload("res://scripts/hangar_layout.gd").layout().workshop.parts_hall.benches[0].top
	pose.origin.y += maxf(0,top-(pose*SolidHandling.bounds(game.bodies[owner])).position.y)
	return pose

## Two builds' first pieces on one shelf stand side by side: how far off its middle.
func shelf_aside(owner: String) -> Vector3:
	var shown := _on_shelf(owner)
	if shown == null:return Vector3.ZERO
	var home: Dictionary = game.builds[owner]
	return shown.get_parent().global_basis*Vector3(home.get("home_aside",0),0,home.get("home_forward",0))

## The shelf's own display of a build's bare first piece, or null: it has no place among
## the parts, or the shelves don't stand yet.
func _on_shelf(owner: String) -> Node3D:
	var kind := shelf_kind(owner)
	if kind.is_empty():return null
	var bin: Node3D = game.bins[kind]
	if not bin.get_meta("drawer",false):return bin.get_node_or_null("ShelfPart")
	# A drawer shows nothing: the first pieces lie in it, one place for all of them.
	if not bin.has_node("FirstPiece"):
		var inside := Node3D.new()
		inside.name = "FirstPiece"
		inside.position = Vector3(0,-.05,-.05)
		bin.add_child(inside)
	return bin.get_node("FirstPiece")

## The drawer a build's bare first piece still lies in, or null.
func drawer_of(owner: String) -> Node3D:
	var shelf := shelf_of(owner)
	return shelf if shelf != null and shelf.get_meta("drawer",false) else null

## The kind whose shelf a build's bare first piece stands on, or "".
func shelf_kind(owner: String) -> String:
	if finished_rest(owner)!=null or not game.builds[owner].get("home_shelf",false):return ""
	var kind: String = definition(owner).slots[definition(owner).root_slot].accepts
	return kind if game.bins.get(kind) != null else ""

## Whether `owner` is still the bare first piece its shelf shows: that place is always its
## own, and its box may cut the shelf it lies on.
func _bare_on_shelf(owner: String) -> bool:
	return _on_shelf(owner) != null and game.model.assemblies[owner].history.is_empty()

## A part's place on its own shelf, as the shelf shows it, or its drawer's front: {"mesh","at"}, {} when
## it has none.
func shelf_place(uid: String) -> Dictionary:
	if uid == cable.uid and not uid.is_empty():return {}
	var bin = game.bins.get(game.model.items.get(uid,{}).get("kind",""))
	if not bin is Node3D or not bin.is_visible_in_tree():return {}
	var shown: MeshInstance3D = bin.get_node_or_null("ShelfPart")
	if shown != null:return {"mesh":shown.mesh,"at":shown.global_transform}
	if not bin.has_meta("front"):return {}
	if not _fronts.has(bin):
		_fronts[bin] = BoxMesh.new()
		_fronts[bin].size = Vector3(bin.get_meta("front").x,bin.get_meta("front").y,.012)
	return {"mesh":_fronts[bin],"at":bin.global_transform*Transform3D(Basis.IDENTITY,Vector3(0,0,.276))}

## The shelf a build's bare first piece stands on, or null when it is anywhere else.
func shelf_of(owner: String) -> Node3D:
	var shown := _on_shelf(owner)
	if shown == null or game.model.assemblies[owner].location != "loose":return null
	return shown.get_parent() if game.bodies[owner].global_position.distance_to(home_pose(owner).origin) < .05 else null

## The front of the shelving's solid (part_storage.gd _unit), from the middle of a shelf.
const SHELF_FRONT := .268

## A build on its shelf starts inside the cabinet's solid, which would push a deep one out through
## its back. The hands take it from just in front of the shelf instead.
func _draw_out(owner: String) -> void:
	var shown := _on_shelf(owner)
	var body: WorkshopPart = game.bodies[owner]
	if shown == null or body.global_position.distance_to(home_pose(owner).origin) > .05:return
	var shelf: Node3D = shown.get_parent()
	var back: float = (shelf.global_transform.affine_inverse()*body.global_transform*SolidHandling.bounds(body)).position.z
	body.stand_still(body.global_transform.translated(shelf.global_basis.z*maxf(0.0,SHELF_FRONT+.002-back)))

## Once the shelves stand: every bare first piece with a place there goes into it.
func stand_on_shelves() -> void:
	for owner in game.builds:
		var assembly: Dictionary = game.model.assemblies[owner]
		if _on_shelf(owner) != null and assembly.location == "loose" and assembly.parent.is_empty() and assembly.history.is_empty():place_at_home(owner)

## Where `owner` goes back to from the hands: its home, or beside it when what is fitted has
## made it too long or deep for that. A finished hip cylinder is twice its bare barrel, so
## it lies further out along its own length and as much higher as its flange needs. With no
## room there (finished, it is taller than its shelf) it lies on the floor in front.
func set_down_pose(owner: String) -> Variant:
	if Rack.has(owner):return Rack.pose(game,owner)
	var place := _place(owner)
	if not place.has("pose"):place.pose = _room_before_home(owner)
	return place.pose

## Whether `owner` finds no room at its home.
func home_full(owner: String) -> bool:
	return not Rack.has(owner) and _place(owner).full

func _place(owner: String) -> Dictionary:
	var key := [game.model.assemblies[owner].history.size(),_moves()]
	if _set_down.get(owner,{}).get("key") != key:
		var pose: Variant = _room_at_home(owner)
		_set_down[owner] = {"key":key,"full":pose == null}
		if pose != null:_set_down[owner].pose = pose
	return _set_down[owner]

## How often a build, or a part big enough to stand in one's place, has gone somewhere else.
## Most changes to the model are neither: a washer pocketed, a bolt fitted.
func _moves() -> int:
	if not _look:return _moved
	_look = false
	var where := []
	for build in game.builds:
		var assembly: Dictionary = game.model.assemblies[build]
		where.append([assembly.location,assembly.parent,assembly.history.size() if assembly.location == "loose" else 0])
	var items: Dictionary = game.model.items
	for uid in items:
		if items[uid].location == "loose":where.append(uid)
	if where != _where:
		_where = where
		_moved += 1
	return _moved

## What `owner` may overlap: itself, the player, what is in the hands and what a load has
## still to place.
func _others(owner: String) -> Array[RID]:
	var result: Array[RID] = [game.bodies[owner].get_rid(),game.player.get_rid()]
	if is_instance_valid(held_body):result.append(held_body.get_rid())
	var held: String = game.held_build()
	if not held.is_empty():result.append(game.bodies[held].get_rid())
	result.append_array(_unplaced)
	return result

## Whether `solids` overlap nothing at `pose`. The one that does goes first next time: a
## place that is no good is mostly no good for the same solid as the one before it.
func _fits(solids: Array[CollisionShape3D], pose: Transform3D, others: Array[RID]) -> bool:
	var space: PhysicsDirectSpaceState3D = game.get_world_3d().direct_space_state
	for index in solids.size():
		var solid := solids[index]
		if SolidHandling.Sweep.overlap(space,solid.shape,pose*solid.transform,game.WORLD_MASK,others,0.0).is_empty():continue
		solids.remove_at(index);solids.push_front(solid)
		return false
	return true

## `pose` let down on to what is under it, by `far` at most and never closer than 1 mm.
func _lowered(solids: Array[CollisionShape3D], pose: Transform3D, far: float, others: Array[RID]) -> Transform3D:
	var down := 0.0
	for step in [.01,GAP]:
		while down+step < far+.0001 and _fits(solids,pose.translated(Vector3.DOWN*(down+step+.001)),others):down += step
	return pose.translated(Vector3.DOWN*down)

func _room_at_home(owner: String) -> Variant:
	looks += 1
	var home := home_pose(owner)
	if _bare_on_shelf(owner):return home
	var body: WorkshopPart = game.bodies[owner]
	var box: AABB = home*SolidHandling.bounds(body)
	var along := Vector3.RIGHT if box.size.x > box.size.z else Vector3.BACK
	# The cameras share one deck. If the first stands in the middle, search
	# across the shelf for the second foot, never out over the aisle.
	var shared := owner in ["head_eye","head_second"] and finished_rest(owner)!=null
	if shared:along = home.basis.x
	var others := _others(owner)
	var solids := SolidHandling.shapes(body)
	for slide in 7:
		for lift in 5:
			for side in [-1.0,1.0]:
				var pose := home.translated(along*side*slide*.05+Vector3.UP*lift*.015)
				# It stands still there, so it is let down on to what is under it.
				if _fits(solids,pose,others):return _lowered(solids,pose,.06,others)
	return null

## The nearest clear floor the open side of its home looks on to, `owner` lying down there.
func _room_before_home(owner: String) -> Variant:
	var home := home_pose(owner)
	var body: WorkshopPart = game.bodies[owner]
	var solid: AABB = SolidHandling.bounds(body)
	var others := _others(owner)
	var solids := SolidHandling.shapes(body)
	var size: Vector3 = (home*solid).size
	var turns: Array = [Basis.IDENTITY,Basis(Vector3.UP,PI/2)]
	if size.y > maxf(size.x,size.z):turns = [Basis(Vector3.RIGHT,PI/2),Basis(Vector3.BACK,PI/2)]
	var from: Vector3 = (home*solid).get_center()
	from.y = home.origin.y
	for out in range(4,18):
		for slide in [0.0,.2,-.2,.4,-.4,.6,-.6,.8,-.8]:
			for side in [Vector3.RIGHT,Vector3.LEFT,Vector3.BACK,Vector3.FORWARD]:
				var over: Vector3 = from+side*out*.1+side.cross(Vector3.UP)*slide
				if not _ray(from,over).is_empty():continue
				var floor_hit := _ray(over,over+Vector3.DOWN*3)
				if floor_hit.is_empty() or floor_hit.position.y > .1:continue
				for turn in turns:
					var pose := Transform3D(turn*home.basis,Vector3.ZERO)
					var box: AABB = pose*solid
					pose.origin = Vector3(over.x-box.get_center().x,floor_hit.position.y+GAP-box.position.y,over.z-box.get_center().z)
					if _fits(solids,pose,others):return pose
	return null

func _ray(from: Vector3, to: Vector3) -> Dictionary:
	return game.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from,to,PhysicsLayers.WORLD))

## Sets the held `owner` back there, where it stands still. Returns the refusal, or "" when
## it is done, or when something has come into the place that glowed: then the glow has moved,
## and the next click takes it.
func put_home(owner: String) -> String:
	if game.model.items.has(owner):
		drop(true)
		return ""
	if Rack.has(owner):return Rack.put(game,owner)
	var glowed: Variant = _set_down.get(owner,{}).get("pose")
	var body: WorkshopPart = game.bodies[owner]
	var pose: Variant = set_down_pose(owner)
	if pose != null and not _fits(SolidHandling.shapes(body),pose,_others(owner)):
		_set_down.erase(owner)
		pose = set_down_pose(owner)
	if pose == null:return Refusal.use("workbench")
	if glowed != null and not pose.is_equal_approx(glowed):return ""
	if (pose*SolidHandling.bounds(body)).grow(.2).has_point(game.player.global_position+Vector3.UP*.1):
		return Refusal.STEP_BACK
	var error: String = game.model.move_assembly(owner,"loose")
	if not error.is_empty():return error
	if body.get_parent() != game:body.reparent(game)
	body.stand_still(pose)
	game.refresh_assembly_collision(owner)
	# Only a successful Place earns the trip. Load recovery also stands
	# carried builds on their decks, without going through this action.
	if finished_rest(owner)!=null and game.runtime.definition(owner).has("drive"):
		var drive = game.equipment.get_equipment(game.runtime.definition(owner).drive)
		if drive.pending()=="shelve" and drive.stored():drive.work(owner,"shelve")
	return ""

## Whether a build off the waiting rack was set down and stands still where it was put,
## not on the shelf it starts from.
func stands_still(build: String) -> bool:
	var assembly: Dictionary = game.model.assemblies[build]
	return assembly.parent.is_empty() and assembly.location == "loose" and game.bodies[build].freeze and not Rack.has(build) and shelf_of(build) == null

## Every one of them, for the save: {build: pose}, posed as PoseCodec does.
func standing() -> Dictionary:
	var result := {}
	for build in game.builds.keys().filter(stands_still):result[build] = PoseCodec.pose(game.bodies[build].global_transform.orthonormalized())
	return result

## A build that stands still comes down when what it stood on is taken.
func _let_down() -> void:
	if _let_down_for != _moves():
		_let_down_for = _moves()
		_unsure = game.builds.keys().filter(stands_still)
	for build in _unsure.duplicate():
		var body: WorkshopPart = game.bodies[build]
		var pose := body.global_transform
		if stands_still(build):pose = _lowered(SolidHandling.shapes(body),pose,.01,_others(build))
		if pose == body.global_transform:_unsure.erase(build)
		else:body.stand_still(pose)

## Places loose builds after a load or a fall, one after the other so no two share a place:
## those that stood still where they `stood` (from standing()), those with room at home there,
## and the rest where the hands would set them down.
func place_loose(builds: Array, stood: Dictionary = {}) -> void:
	var left: Array = builds.filter(func(build):
		var assembly: Dictionary = game.model.assemblies[build]
		return assembly.parent.is_empty() and assembly.location == "loose" and not Rack.home(game,build))
	_unplaced.assign(left.map(func(build):return game.bodies[build].get_rid()))
	for turn in 3:
		for build in left.duplicate():
			var solids := SolidHandling.shapes(game.bodies[build])
			var others := _others(build)
			var pose: Variant = null
			if turn == 0:
				if stood.has(build):
					pose = PoseCodec.to_pose(stood[build])
					pose = _lowered(solids,pose,.3,others) if _fits(solids,pose,others) else null
			elif turn == 1:
				# Lying on its shelf it touches it.
				if _bare_on_shelf(build) or _fits(solids,home_pose(build).translated(Vector3.UP*.001),others):pose = home_pose(build)
			else:
				_set_down.erase(build)
				pose = set_down_pose(build)
				# With no room anywhere it still isn't thrown about.
				if pose == null:pose = home_pose(build)
			if pose == null:continue
			left.erase(build)
			_unplaced.erase(game.bodies[build].get_rid())
			if turn == 1:place_at_home(build)
			else:game.bodies[build].stand_still(pose)
	_set_down.clear()

func make_markers() -> void:
	for owner in game.builds:
		for descriptor in presentation.get(game.model.assemblies[owner].definition,{}).get("markers",[]):
			var marker = MeshInstance3D.new()
			var sphere = SphereMesh.new();sphere.radius = .009;sphere.height = .018
			marker.mesh = sphere;marker.material_override = game.material(Color("79d8b8"),0,true)
			marker.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			game.add_child(marker);marker.visible = false
			markers.append({"owner":owner,"spec":descriptor,"node":marker})

func update_markers() -> void:
	for record in markers:
		var owner: String = record.owner
		var a: Dictionary = game.model.assemblies[owner]
		var complete = false
		if not a.parent.is_empty():complete = not game.model.assemblies[a.parent].slots.get(a.parent_slot+"/"+record.spec.parent_completion,"").is_empty()
		var point: Vector3 = slot_point(owner,record.spec.slot)
		record.node.visible = game.interactable_assembly(owner) and not complete and game.camera.global_position.distance_to(point)<3.5 and game.targeting.can_see(point,[game.assembly_node(owner),game.foot])
		record.node.global_position = point

func interact(all_stock: bool = false) -> void:
	var target: Dictionary = game.target
	if target.is_empty():game.hud.toast("Nothing there");return
	if target.type == "equipment":
		if target.get("input","") == "place":game.hud.toast("Click to place");return
		var error: String = game.targeting.press_error()
		if error.is_empty():error = Refusal.asked(target.controller.request.bind(target.action))
		_report_request(target,error)
		return
	if target.type == "component":
		var owner: String = game.model.top_level(target.owner)
		if not game.builds.has(owner):game.hud.toast("Stays where it is");return
		var previous_target: Dictionary = target
		game.target = {"type":"assembly","build":owner,"point":target.get("discovery_hit",target.point)}
		interact(all_stock)
		game.target = previous_target
		return
	var error: String = game.targeting.press_error()
	if not error.is_empty():game.hud.toast(error);return
	if game.hands.payload_holder() != null:game.hud.toast(game.hands.error());return
	match target.type:
		"bin":collect(target.kind,all_stock)
		"assembly":
			var owner: String = target.build
			var assembly: Dictionary = game.model.assemblies[owner]
			if not assembly.parent.is_empty():game.hud.toast(Refusal.FITTED);return
			if assembly.location == "held":return
			# A fixture may hold a build on its station.
			var held_by: String = game.equipment.busy_reason("build:"+owner)
			if not held_by.is_empty():game.hud.toast(held_by);return
			var carry_error: String = game.model.move_assembly(owner,"held")
			if not carry_error.is_empty():game.hud.toast(carry_error);return
			var body: WorkshopPart = game.bodies[owner]
			_draw_out(owner)
			body.reparent(game)
			game.square_benches()
			body.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC;body.freeze = true
			body.linear_velocity = Vector3.ZERO;body.angular_velocity = Vector3.ZERO
			body.held = true;body.gravity_scale = 0
			body.collision_layer = PhysicsLayers.LOOSE_PARTS;body.collision_mask = game.WORLD_MASK
		"loose":collect(game.model.items[target.uid].kind,false,target.uid)
	game.hud.refresh()

## Equipment motion is its own confirmation. Speak only on refusal, or when an
## accepted request is held and nothing visibly moves.
func _report_request(target: Dictionary, error: String) -> void:
	if not error.is_empty():game.hud.toast(error);return
	var held = target.controller.get("blocked_reason")
	if held is String and not held.is_empty():game.hud.toast(target.controller.hold_reason())
	elif target.get("success_toast",false):game.hud.toast(target.controller.status_text(),true)

func attach_target() -> void:
	var target: Dictionary = game.target
	if target.get("type","") == "equipment" and target.controller.click_operates:
		if target.get("input","") == "pickup":game.hud.toast("Press E");return
		var error: String = game.targeting.press_error()
		if error.is_empty():error = Refusal.asked(target.controller.request.bind(target.action))
		_report_request(target,error)
		return
	if target.get("type","") == "component":attach();return
	var error: String = game.targeting.press_error()
	if not error.is_empty():game.hud.toast(error);return
	var owner: String = target.get("build",game.held_build())
	if not owner.is_empty() and game.model.assemblies[owner].location == "held":
		if target.type == "prep":
			var station: String = target.get("station","prep")
			error = game.model.move_assembly(owner,"station:"+station)
			if not error.is_empty():game.hud.toast(error);return
			game.suspend_build(owner,station)
		elif target.type == "mount":
			var result: Dictionary = game.model.install(target.owner,target.mount,owner)
			if not result.ok:game.hud.toast(result.error);return
			game.mount_build(owner)
		else:game.hud.toast(Refusal.WRONG_PLACE)
	else:game.hud.toast("Press E" if not game.targeting.offered_key.is_empty() else Refusal.EMPTY_HANDED)
	game.hud.refresh()
