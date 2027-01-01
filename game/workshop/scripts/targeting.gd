extends RefCounted
## Aim scoring, sightlines, discovery, access, prompts and placement previews.
var game: Node
const Names = preload("res://scripts/player_names.gd")
const Refusal = preload("res://scripts/refusal.gd")
## How far up or down a rope a clear view is looked for, and in what steps (metres).
const ROPE_LOOK_STEP := .2
const ROPE_LOOKS := 10
## How far off the aim may be for what is in hand, as a share of half the view's height, so a place
## far off is no harder to hit than one close up: 12 degrees each way in the usual view.
const PLACE_SLACK := .28
## The same for a dropped part, past its edge: 4 degrees.
const PICKUP_SLACK := .09
## A hole aimed at this straight is meant, whatever else is near (radians).
const STRAIGHT := .035
## A control beside a place is under the crosshair within this of its middle (metres).
const CONTROL_REACH := .06
## How much further off (metres) than the place aimed at a dropped part counts as behind it.
const PLACE_BEHIND := .3
## The place already chosen keeps the aim until another is this much nearer to it (radians).
const PLACE_KEEP := .0035
var pickup_surfaces = preload("res://scripts/pickup_surfaces.gd").new()
var pickup_bodies: Dictionary = {}
## The interact key the visible prompt offers ("E", "Hold E" or ""). E explains a
## failure only for an action its prompt offered.
var offered_key := ""
## What a press on the aimed target would be refused with, or "". A look never says it, only the press
## (user, 2027-01-01); while the player has hold of the control (`acting`) the prompt does (hud.gd).
var refusal := ""
## The control that reason sends the player to (refusal.gd way()).
var refusal_way: Dictionary = {}
var acting := false
# One update_target pass: model and equipment state stay unchanged while it
# scores, so discovery hits and connection checks are shared across candidates.
var _discovery_hits: Dictionary = {}
var _valid_memo: Dictionary = {}
var _fitting_part := false
## Connections seen or not in this pass, and the last place chosen.
var _seen_memo: Dictionary = {}
var _kept_place := ""

func _init(workshop: Node) -> void:
	game = workshop

## Snapshot only the button and callback, never the mutable aiming target.
func latch_control() -> Dictionary:
	var handler = preload("res://scripts/equipment_button.gd").hold_handler(game.target)
	if not handler.is_valid():return {}
	var error := press_error()
	if not error.is_empty():
		game.hud.toast(error)
		return {}
	var latched := {"node":game.target.node,"handler":handler,"controller":game.target.get("controller"),"action":game.target.get("action","")}
	if game.target.get("stands",false):latched.stands = true
	if game.target.has("kit"):latched.merge({"kit":game.target.kit,"kit_id":game.target.kit_id,"stands":game.target.get("stands",false)})
	return latched

func update_target() -> void:
	# A rig kit handle in hand keeps the aim and the prompt (its grip line)
	# while you look and step to move it.
	var in_hand: Dictionary = game.desktop_input.held_control() if game.get("desktop_input") != null else {}
	if in_hand.has("kit") and is_instance_valid(in_hand.kit):
		game.target = in_hand.kit.entry_for(str(in_hand.kit_id))
		if not game.target.is_empty():
			present_target("",false,true)
			update_ghost("")
			return
	# A captured gesture still owns the prompt when the moving grip
	# leaves the crosshair. Recheck the controller's refusal while held.
	var drag: Dictionary = game.desktop_input.dragged() if game.get("desktop_input") != null else {}
	var captured: Dictionary = drag.get("prompt",{})
	if captured.get("type")=="equipment" and is_instance_valid(captured.get("controller")) and is_instance_valid(captured.get("node")):
		game.target = captured
		present_target("",true,true)
		update_ghost("")
		return
	game.target = {}
	pickup_bodies.clear()
	var best: float = INF
	var candidates: Array[Dictionary] = []
	var stacks := {}
	var held = game.held_build()
	var fitting_part = held.is_empty() and not game.components.selected_uid(game.selected_kind).is_empty()
	# No build's middle or shelf opening is 4 m from its origin.
	var eye: Vector3 = game.camera.global_position
	var far_build := float(game.SNAP_DISCOVERY_RANGE)+4.0
	for id in game.builds:
		var location: String = game.model.assemblies[id].location
		if location == "loose" or location.begins_with("station:"):
			var body: WorkshopPart = game.bodies[id]
			if eye.distance_squared_to(body.global_position) > far_build*far_build:continue
			# A build hung off its own origin (a station_hold, the hip cylinder
			# held at mid-length) is aimed at its middle, where its ghost was.
			var centred: bool = location=="loose" or (game.has_method("station_hold") and game.station_hold(id)!=Transform3D.IDENTITY)
			var point: Vector3 = body.global_transform*SolidHandling.bounds(body).get_center() if centred else body.global_position
			if location=="loose" and point.y>1.8 and id.begins_with("core_") and preload("res://scripts/waiting_rack.gd").holds(game,id):
				point.x = (body.global_transform*SolidHandling.bounds(body)).end.x-.003
			# In its own place in the parts hall it is aimed at like the stock beside it.
			var shelf: Node3D = game.components.shelf_of(id)
			if shelf != null:
				# When matching halves share a shelf, take them in stack order.
				# The card and the shelf opening both pick the front piece.
				if game.builds[id].has("home_forward"):
					var earlier: String = game.builds[id].get("behind","")
					var mate: String = game.builds[id].get("behind_slot","")
					if not mate.is_empty() and game.model.assemblies[earlier].slots[mate].is_empty():continue
					if earlier.is_empty() or not game.model.bare_piece(earlier):stacks[shelf] = id
					continue
				candidates.append({"type":"assembly","build":id,"shelf":shelf,"point":_bin_point(shelf)+game.components.shelf_aside(id),"radius":0.35});continue
			candidates.append({"type":"assembly","build":id,"point":point,"radius":0.40})
	if not held.is_empty():
		for station in game.stations:
			# A wrong stand under the aim is one to say so at (_access()).
			if game.has_method("station_accepts") and not game.station_accepts(station,held) and game.own_place(station,held).is_empty():continue
			candidates.append({"type":"prep","build":held,"station":station,"point":game.stations[station].global_position,"radius":0.48})
		for owner in game.model.assemblies:
			if owner == held or not game.interactable_assembly(owner):continue
			for sid in game.model.assemblies[owner].slots:
				var slot: Dictionary = game.model.slot_definition(owner,sid)
				if slot.get("assembly","") != game.model.assemblies[held].definition or not game.model.assemblies[owner].slots[sid].is_empty():continue
				candidates.append({"type":"mount","owner":owner,"build":held,"mount":sid,"point":game.mount_point(sid,owner,held),"radius":0.30})

	# The furthest possible bin point (top of the standing harness)
	# is under 3 m from its origin. Skip transforming distant rows.
	var far_bin := float(game.SNAP_DISCOVERY_RANGE)+3.0
	var straight_ahead := _straight_ahead()
	var bins: Dictionary = game.bins
	for kind in bins:
		var bin: Node3D = bins[kind]
		var stands: Transform3D = bin.global_transform
		if eye.distance_squared_to(stands.origin)>far_bin*far_bin:continue
		# The back of the adjoining cabinet cannot offer its contents.
		if stands.basis.z.dot(eye-stands.origin)<=0:continue
		var point: Vector3 = straight_ahead.point if straight_ahead.get("bin")==bin else _bin_point(bin)
		if eye.distance_squared_to(point) <= game.SNAP_DISCOVERY_RANGE*game.SNAP_DISCOVERY_RANGE:
			if stacks.has(bin):
				candidates.append({"type":"assembly","build":stacks[bin],"kind":kind,"shelf":bin,"point":point,"radius":0.35})
				continue
			candidates.append({"type":"bin","kind":kind,"point":point,"radius":0.35})
		# What a rack keeps for the crane is aimed at by its card or itself, whichever of them.
		var loads: Array = game.storage.racks.loads(kind)
		if not loads.is_empty() and not candidates.is_empty() and candidates[-1].get("kind","") == kind:candidates[-1].load = loads[0]
		for load in loads:
			var met: Dictionary = pickup_surfaces.aim_hit(load,game.camera,game.SNAP_DISCOVERY_RANGE)
			if not met.is_empty():candidates.append({"type":"bin","kind":kind,"point":met.point,"radius":0.35,"load":load})
	for uid in game.loose:
		if is_instance_valid(game.loose[uid]):candidates.append({"type":"loose","uid":uid,"pickup_body":game.loose[uid],"point":game.loose[uid].global_position,"radius":0.12})
	if game.journey != null:candidates = game.journey.filter_candidates(candidates)
	candidates.append_array(game.equipment.controls())
	# Before component culling: discovery sightlines refine these bodies.
	for candidate in candidates:
		if candidate.has("pickup_body"):pickup_bodies[candidate.pickup_body] = true
	_discovery_hits = {}
	_valid_memo = {}
	_seen_memo = {}
	_fitting_part = fitting_part
	var place := nearest_place(candidates)
	# Connections the loop below would drop (outside the aim cone on a workpiece
	# the aim ray misses) are never built; see component_in_view. With a place that
	# takes the part right at the aim, no other connection has anything to say.
	if held.is_empty() and not place.get("near",false):candidates.append_array(game.components.candidates(self))
	var scored: Array[Dictionary] = []
	var focused_connections: Dictionary = {}
	var discovery_hits: Dictionary = _discovery_hits
	var precise_snap = false
	for candidate in candidates:
		var score: float
		if candidate.has("pickup_body"):
			var surface = pickup_surfaces.aim_hit(candidate.pickup_body,game.camera,game.SNAP_DISCOVERY_RANGE)
			if surface.is_empty():continue
			candidate.point = surface.point
			score = surface.score
			if not can_see(candidate.point,[candidate.pickup_body]):continue
		else:
			if game.camera.global_position.distance_to(candidate.point) > game.SNAP_DISCOVERY_RANGE:continue
			score = aim_score(candidate.point,candidate.radius)
			if candidate.has("grip_segments"):
				var ray_end: Vector3 = eye-game.camera.global_basis.z*game.REACH
				for segment in candidate.grip_segments:
					var points := Geometry3D.get_closest_points_between_segments(eye,ray_end,segment[0],segment[1])
					score = minf(score,aim_score(points[1],candidate.radius))
			if score == INF and candidate.type == "component":score = aim_score(candidate.point,candidate.radius+minf(0.02,candidate.radius*0.25))
			if candidate.type == "bin" and score != INF and _drawer_hidden(game.bins[candidate.kind],candidate.point):continue
		# A landing rail can mask the centre while leaving the rim of
		# the 125 mm palm key exposed. Keep centre scoring and reach.
		if score != INF and candidate.type == "equipment" and candidate.controller is WorkAccessLift and candidate.action.begins_with("stop"):
			if game.camera.global_position.distance_to(candidate.point)<=game.REACH and not can_see(candidate.point):
				for y in [.079,-.079]:
					var face: Vector3 = candidate.node.to_global(Vector3(0,y,.003))
					if can_see(face):
						candidate.point = face
						break
		var connection = candidate.type in ["component","mount"]
		var connection_visible = true
		if candidate.type == "component" and score != INF:
			connection_visible = _connection_seen(candidate)
		if score == INF or not connection_visible:
			if not connection:continue
			var owner: String = game.model.top_level(candidate.get("owner",candidate.get("build","")))
			if not discovery_hits.has(owner):discovery_hits[owner] = assembly_discovery_hit(owner)
			if discovery_hits[owner] == null:continue
			candidate["discovery_only"] = true
			candidate["discovery_hit"] = discovery_hits[owner]
			candidate["discovery_obstructed"] = not connection_visible
			# Inspection needs a visible workpiece, not placement permission.
			# Precise ready connections still win over broad workpiece context.
			var offset: Vector3 = candidate.point-game.camera.global_position
			var perpendicular = (offset+game.camera.global_basis.z*offset.dot(-game.camera.global_basis.z)).length()
			score = 0.75+minf(perpendicular,10.0)*0.01
		if candidate.type == "component":
			score -= 1.0 if candidate.get("compatible",false) else 0.12
			if not snap_candidate_valid(candidate,_valid_memo):score += 0.2
			focused_connections[game.model.top_level(candidate.owner)] = true
		if connection_visible and not candidate.get("discovery_only",false) and snap_candidate_valid(candidate,_valid_memo):precise_snap = true
		scored.append({"candidate":candidate,"score":score})
	# One connection stands for them all, at the best score any of them has, so
	# which one the aim means never changes how they rank against the controls,
	# stock and builds around them.
	var meant := aimed_connection(scored)
	var chosen := _part_first(scored,meant)
	if chosen >= 0:
		for entry in scored:
			if entry.candidate.type == "component" and not (precise_snap and entry.candidate.get("discovery_only",false)):scored[chosen].score = minf(scored[chosen].score,entry.score)
	# A small control on the work itself, aimed at, beats a connection the aim
	# misses: a harness latch still answers with bolts for elsewhere in the hand.
	# One in plain sight and ready to work also beats an aimed connection the hand
	# holds nothing for: the latch behind the calf stay still to be fitted. Aimed at
	# more nearly than any connection, it beats one that can't take the part yet: the
	# roll ring's pin beside a stay's holes.
	var on_work := scored.filter(func(entry):return entry.candidate.get("on_work",false))
	var ready_controls := on_work.filter(func(entry):return _control_ready(entry.candidate))
	var control_ready := not ready_controls.is_empty()
	var nearest_connection: float = scored.filter(func(entry):return entry.candidate.type in ["component","mount"] and not entry.candidate.get("discovery_only",false)).reduce(func(least,entry):return minf(least,off_aim(entry.candidate.point)),INF)
	var control_aimed := ready_controls.any(func(entry):return off_aim(entry.candidate.point) < nearest_connection)
	for i in scored.size():
		var entry: Dictionary = scored[i]
		var candidate: Dictionary = entry.candidate
		if candidate.type in ["component","mount"]:
			# A place that answers for the hole aimed at counts as that hole.
			var stands_in: bool = i == chosen and chosen != meant
			if not on_work.is_empty() and candidate.get("discovery_only",false) and not stands_in:continue
			# A selected stack can fit the next hole only after this control.
			# Keep a usable connection, and the refusal of a hole aimed at more nearly than the control.
			if i == chosen and not snap_candidate_valid(candidate,_valid_memo) and _required_control(scored,candidate):continue
			if control_ready and not candidate.get("compatible",true):continue
			if control_aimed and candidate.type == "component" and (stands_in or not snap_candidate_valid(candidate,_valid_memo)):continue
		if precise_snap and candidate.get("discovery_only",false):continue
		if candidate.type == "component" and i != chosen:continue
		if candidate.type == "component" and held.is_empty() and not fitting_part and _later_step(candidate):continue
		# While the manual lights a control on a build, a connection there that takes something else
		# only answers a part that still has a place on that build.
		if candidate.type == "component" and not candidate.get("compatible",false) and (not fitting_part or candidate.get("discovery_only",false) or not _still_goes_on(candidate.owner)) and _control_lit(candidate.owner):continue
		# Stock behind a reachable control can score an exact ray hit
		# even when the stock itself is outside the player's reach.
		if candidate.type=="bin" or candidate.has("shelf"):
			if eye.distance_to(candidate.point)>game.REACH and _control_before(scored,candidate.point,true):continue
			if candidate.type=="bin" and game.bins[candidate.kind].has_meta("front") and _control_before(scored,candidate.point):continue
		# Connection feedback and whole-assembly pickup describe the same object.
		# With a part selected, a nearby connection owns that object's focus instead
		# of trading places with its center as the geometric scores fluctuate.
		if candidate.type == "assembly" and focused_connections.has(candidate.build):continue
		# Stock a machine is at is taken by the machine (floor_hoist.gd).
		if candidate.type == "bin" and scored.any(func(other):return other.candidate.get("on_stock","") == candidate.kind):continue
		# A lock knob aimed at is meant, not the build it sits on (coil_winder.gd).
		if candidate.type == "assembly" and scored.any(func(other):return other.candidate.get("on_build","") == candidate.build):continue
		var score: float = entry.score
		if score < best:
			best = score
			game.target = candidate
	if not place.is_empty():
		var rival := _place_rival(place,scored)
		game.target = place.candidate if rival.is_empty() else rival
	elif game.target.is_empty() and not game.model.hands_occupied():game.target = _near_pickup(candidates)
	var input = game.get("desktop_input")
	if input != null and input.has_method("accepts_target") and not input.accepts_target(game.target):game.target = {}
	_kept_place = _place_key(game.target)
	# Share one current access result between prompt and preview. Actual clicks
	# always recheck access, and incompatible parts never run a placement sweep.
	var access_error = access(target_receivers(),game.target.type == "prep" or snap_candidate_valid(game.target,_valid_memo)) if not game.target.is_empty() else ""
	_valid_memo = {}
	present_target(access_error,false,not in_hand.is_empty() and in_hand.get("node") == game.target.get("node"))
	update_ghost(access_error)

## Whether a place isn't what the manual is at on that build now. Empty hands get no word from it: only a part
## tried there is told what comes first.
func _later_step(place: Dictionary) -> bool:
	var guidance = game.get("manual_placement_guidance")
	var open: Dictionary = guidance.open_connections() if is_instance_valid(guidance) else {}
	if open.has(str(place.owner)+"/"+str(place.sid)):return false
	var build: String = game.model.top_level(place.owner)
	return open.keys().any(func(one):return game.model.top_level(one.get_slice("/",0)) == build)

## Whether the part chosen for the hands has an open place left on `build`.
func _still_goes_on(build: String) -> bool:
	var slots: Dictionary = game.model.assemblies[build].slots
	return slots.keys().any(func(sid):return str(slots[sid]).is_empty() and game.model.slot_definition(build,sid).get("accepts","") == game.selected_kind)

func _required_control(scored: Array[Dictionary], connection: Dictionary) -> bool:
	var guide = game.get("manual_control_guidance")
	if not is_instance_valid(guide):return false
	for entry in scored:
		var control: Dictionary = entry.candidate
		if control.type != "equipment" or control.get("on_build","") != connection.owner or off_aim(control.point) > off_aim(connection.point):continue
		if game.camera.global_position.distance_to(control.point)>game.REACH or not _control_ready(control):continue
		if guide.asked_entries().any(func(e):return e.controller==control.controller and e.action==control.action):return true
	return false

func _control_lit(build: String) -> bool:
	var guide = game.get("manual_control_guidance")
	return is_instance_valid(guide) and guide.asked_entries().any(func(entry):return entry.get("on_build","") == build)

## The ready place nearest to the aim for what is in hand, as {candidate, off, point_off, near}, or
## {}. `off` is the angle to the part's shape there: a rail is aimed at anywhere along it. `near`:
## within the connection's own radius. Further out it has to be in reach and free to take the part.
func nearest_place(candidates: Array[Dictionary]) -> Dictionary:
	var held: String = game.held_build()
	var slack := _slack(PLACE_SLACK)
	var found: Array[Dictionary] = []
	if held.is_empty():
		for candidate in game.components.places(self,tan(slack)):
			var seat: Array = game.components.seat_box(candidate.owner,candidate.sid) if candidate.span > candidate.radius*0.5 else []
			_add_place(found,candidate,candidate.near,seat,slack)
	else:
		var bounds: AABB = SolidHandling.bounds(game.bodies[held])
		for candidate in candidates:
			if candidate.type not in ["mount","prep"] or game.camera.global_position.distance_to(candidate.point) > game.SNAP_DISCOVERY_RANGE:continue
			var pose: Transform3D = game.mount_transform(candidate.mount,candidate.owner,held) if candidate.type == "mount" else game.stations[candidate.station].global_transform*game.station_hold(held)
			_add_place(found,candidate,aim_score(candidate.point,candidate.radius) != INF,[pose,bounds],slack)
	found.sort_custom(func(a,b):return a.rank < b.rank)
	for place in found:
		if _takes_part(place):return place
	return {}

func _add_place(found: Array[Dictionary], candidate: Dictionary, near: bool, seat: Array, slack: float) -> void:
	var point_off := off_aim(candidate.point)
	var off := point_off if seat.is_empty() else minf(point_off,_off_box(seat[0],seat[1]))
	if not near and off > slack:return
	# Of places the aim meets alike, the one it meets nearer its middle, then the nearer one.
	var rank: float = off+point_off*.05+game.camera.global_position.distance_to(candidate.point)*.0013
	if _place_key(candidate) == _kept_place:rank -= PLACE_KEEP
	# Its own copy: scoring marks the shared one as out of the aim.
	found.append({"candidate":candidate.duplicate(),"off":off,"point_off":point_off,"near":near,"rank":rank})

func _place_key(candidate: Dictionary) -> String:
	match candidate.get("type",""):
		"component":return str(candidate.owner)+"/"+str(candidate.sid)+str(candidate.get("socket",""))
		"mount":return str(candidate.owner)+"/"+str(candidate.mount)
		"prep":return str(candidate.station)
	return ""

func _takes_part(place: Dictionary) -> bool:
	var candidate: Dictionary = place.candidate
	if candidate.type != "prep" and not snap_candidate_valid(candidate,_valid_memo):return false
	if candidate.type == "component" and not _connection_seen(candidate):return false
	if place.near and candidate.type == "component":return true
	var aimed: Dictionary = game.target
	game.target = candidate
	var refusal := access(target_receivers(),false)
	game.target = aimed
	return refusal.is_empty()

func _connection_seen(candidate: Dictionary) -> bool:
	var key := _place_key(candidate)
	if not _seen_memo.has(key):_seen_memo[key] = can_see(candidate.point,game.components.receiving_bodies(candidate.owner,candidate.sid),game.components.service_access(candidate.owner,candidate.sid),game.components.sight_depth(candidate.owner,candidate.sid))
	return _seen_memo[key]

## What the aim means before `place`, or {}: a control or a dropped part under the crosshair keeps
## the click. Outside a connection's own radius so do a pickup, a hole that wants another part and
## the place the manual shows, each with its own reason. An `on_aim` surface (the parts trolley) has
## its point wherever the look meets it, even far behind the place: only a rough aim gives way to it.
func _place_rival(place: Dictionary, scored: Array[Dictionary]) -> Dictionary:
	var placed := _place_key(place.candidate)
	var hands_full: bool = game.model.hands_occupied()
	var wanted: Dictionary = {}
	if place.candidate.type == "component" and not place.near:
		var guidance = game.get("manual_placement_guidance")
		if is_instance_valid(guidance):wanted = guidance.open_connections()
	var best := {}
	var least := INF
	for entry in scored:
		var rival: Dictionary = entry.candidate
		var off := off_aim(rival.point)
		var nearer: bool = off < place.off
		var distance: float = game.camera.global_position.distance_to(rival.point)
		var meant := false
		if off >= least:continue
		match rival.type:
			"component":
				if place.near or snap_candidate_valid(rival,_valid_memo):continue
				var cued: bool = wanted.has(_place_key(rival))
				# One out of sight never beats a place in sight that takes the part.
				if rival.compatible:meant = cued and not wanted.has(placed) and _connection_seen(rival)
				elif nearer and not rival.get("discovery_only",false):meant = cued or (off < STRAIGHT and game.model.next_connection(rival.owner,rival.sid) == rival.sid)
			"mount","prep":meant = nearer and not rival.get("discovery_only",false) and _place_key(rival) != placed
			"equipment","loose":
				if rival.has("pickup_body"):
					# One behind a place looked straight at is only what shows past it.
					var behind: bool = place.off < STRAIGHT and distance > game.camera.global_position.distance_to(place.candidate.point)+PLACE_BEHIND
					meant = entry.score < pickup_surfaces.EDGE_SCORE and not hands_full and not behind and distance <= game.REACH
					if meant:off = 0.0
				elif (nearer and not place.near) or (not rival.get("on_aim",false) and off < place.point_off and sin(off)*distance < CONTROL_REACH):meant = can_see(rival.point,rival.get("allowed",[]),rival.get("allow_body_hit",false))
			"bin":
				var takes: bool = not hands_full or game.model.definitions.parts[rival.kind].carry_class == "pocket"
				meant = takes and nearer and not place.near and distance <= game.REACH and can_see(rival.point,[game.bins[rival.kind]]+game.storage.racks.loads(rival.kind))
			"assembly":
				if hands_full or place.near or place.off == 0.0 or distance > game.REACH or rival.build == game.model.top_level(place.candidate.owner):continue
				meant = nearer and can_see(rival.point,[game.bodies[rival.build],rival.shelf]) if rival.has("shelf") else assembly_discovery_hit(rival.build) != null
		if not meant:continue
		best = rival
		least = off
	return best

## The dropped or supported part the aim just misses, when it is on nothing else.
func _near_pickup(candidates: Array[Dictionary]) -> Dictionary:
	var best := {}
	var least := INF
	for candidate in candidates:
		if not candidate.has("pickup_body"):continue
		var hit: Dictionary = pickup_surfaces.near_hit(candidate.pickup_body,game.camera,game.REACH,_slack(PICKUP_SLACK))
		if hit.is_empty() or hit.off >= least or not can_see(hit.point,[candidate.pickup_body]):continue
		least = hit.off
		best = candidate
		best.point = hit.point
	return best

## A share of half the view's height as an angle (radians).
func _slack(share: float) -> float:
	return atan(share*tan(deg_to_rad(game.camera.fov)*0.5))

## How far the aim passes off a box at `pose`, as an angle: 0 where it meets it.
func _off_box(pose: Transform3D, box: AABB) -> float:
	var to_box := pose.affine_inverse()
	var eye: Vector3 = to_box*game.camera.global_position
	var way: Vector3 = (to_box.basis*-game.camera.global_basis.z).normalized()
	if box.has_point(eye) or box.intersects_ray(eye,way) != null:return 0.0
	# The nearest pair of points on the look and the box, each found from the other.
	var at := box.get_center()
	for step in 6:at = (eye+way*maxf(0.0,(at-eye).dot(way))).clamp(box.position,box.end)
	return way.angle_to(at-eye)

## Match the reach and receiver rules of _access without changing the aim.
func control_accessible(control: Dictionary) -> bool:
	return game.camera.global_position.distance_to(control.point)<=game.REACH and can_see(control.point,control.get("allowed",[]),control.get("allow_body_hit",false),control.get("sight_depth",.065))

## A control the player can see and work now.
func _control_ready(control: Dictionary) -> bool:
	return can_see(control.point,control.get("allowed",[]),control.get("allow_body_hit",false),control.get("sight_depth",.065)) and EquipmentRegistry.control_refusal(game,control.controller,control.action,control.get("performs",{})).is_empty()

## Which of the scored connections the aim means (an index, or -1): the best
## rank, then the best score. A wrong part is refused at the hole the manual
## highlights and the player aims at, not by a later step's hole that happens to
## take it (playtest 2026-12-24).
func aimed_connection(scored: Array[Dictionary]) -> int:
	var best := -1
	var best_rank := 0
	var wanted: Variant = null
	var carrying: bool = not game.model.held_item().is_empty()
	for i in scored.size():
		var candidate: Dictionary = scored[i].candidate
		if candidate.type != "component":continue
		var aimed: bool = not candidate.get("discovery_only",false)
		var ready := snap_candidate_valid(candidate,_valid_memo)
		var fits: bool = candidate.get("compatible",false)
		var cued := false
		if (aimed and not ready) or (not aimed and fits):
			if wanted == null:
				var guidance = game.get("manual_placement_guidance")
				wanted = guidance.open_connections() if is_instance_valid(guidance) else {}
			cued = wanted.has(str(candidate.owner)+"/"+str(candidate.sid))
		var rank := connection_rank(aimed,ready,cued,fits and (cued or carrying))
		if best < 0 or rank < best_rank or (rank == best_rank and scored[i].score < scored[best].score):
			best = i
			best_rank = rank
	return best

## `chosen`, or if that hole waits on the very part in hand, where that part goes first: a prompt
## never asks for what the player holds (playtest 2026-12-29). None when that is out of the way.
func _part_first(scored: Array[Dictionary], chosen: int) -> int:
	var held: String = game.model.held_item()
	var kind: String = game.model.items[held].kind if not held.is_empty() else (game.selected_kind if _fitting_part else "")
	if chosen < 0 or kind.is_empty():return chosen
	var hole: Dictionary = scored[chosen].candidate
	var next: String = game.model.next_connection(hole.owner,hole.sid)
	if next == hole.sid or game.model.slot_definition(hole.owner,next).get("accepts","") != kind:return chosen
	for i in scored.size():
		var candidate: Dictionary = scored[i].candidate
		if candidate.type == "component" and candidate.owner == hole.owner and candidate.sid == next:return i
	return -1

## Aimed at and ready for the part in hand; then aimed at and highlighted by the
## manual (`cued`); then, hidden or out of the aim, where the part is `meant` for:
## the step's own part or one in both hands gets the turn cue or its own
## machine's reason, not another hole's; then anything else aimed at; the rest.
static func connection_rank(aimed: bool, ready: bool, cued: bool, meant: bool) -> int:
	if aimed and ready:return 0
	if aimed and cued:return 1
	if meant:return 2
	return 3 if aimed else 4

## In a bay you see through (open arms, framed dividers) a look at one part passes the front of
## another's place. The stock or card the look meets first is meant: {bin, point}, the point where
## the look enters the bay. None where it meets steel first, anything stands before the bay, or the
## bay is out of reach.
func _straight_ahead() -> Dictionary:
	var found := {}
	var nearest := INF
	for kind in game.storage.see_through if game.get("storage") != null else []:
		if not game.bins.has(kind):continue
		var bin: Node3D = game.bins[kind]
		var to_bin: Transform3D = bin.global_transform.affine_inverse()
		var eye: Vector3 = to_bin*game.camera.global_position
		var way: Vector3 = to_bin.basis*-game.camera.global_basis.z
		if way.z > -.01 or eye.z <= .30 or eye.z > game.SNAP_DISCOVERY_RANGE:continue
		var entry := eye+way*(.30-eye.z)/way.z
		var bay: Vector2 = bin.get_meta("bay")
		if entry.x < bay.x or entry.x > bay.y:continue
		var at: float = (bin.get_meta("print_centre").z-eye.z)/way.z
		var hit := eye+way*at
		var thin := false
		if not bin.get_meta("card").has_point(Vector2(hit.x,hit.y)):
			var stock: MeshInstance3D = bin.get_node("ShelfPart")
			var met: Dictionary = pickup_surfaces.ray_hit(stock,game.camera.global_position,-game.camera.global_basis.z,game.SNAP_DISCOVERY_RANGE)
			var box := stock.mesh.get_aabb()
			# A spring wire (CH-879-J) is only looked at along the wire: through its loop the part beside it is meant.
			thin = box.size[box.size.min_axis_index()] < .01 and kind != "ch-879-j"
			if not met.is_empty():at = met.distance
			# A thin ring on edge is looked at through its middle as well.
			elif thin:
				var through: Variant = (stock.global_transform*box).intersects_ray(game.camera.global_position,-game.camera.global_basis.z)
				if through == null:continue
				at = game.camera.global_position.distance_to(through)
			else:continue
		if at < nearest:
			nearest = at
			found = {"bin":bin,"point":bin.global_transform*entry,"thin":thin}
	if found.is_empty() or found.point.distance_to(game.camera.global_position) > game.REACH or not can_see(found.point,[found.bin]):return {}
	for steel in found.bin.get_meta("steel"):
		# From aside the framed sheets beside a thin ring's slot cross its middle: they are looked past.
		var sheet: Vector3 = (steel[1]*steel[0].get_aabb()).size
		if found.thin and sheet[sheet.min_axis_index()] < .01:continue
		if pickup_surfaces.mesh_hit(steel[0],steel[1],game.camera.global_position,-game.camera.global_basis.z)<nearest:return {}
	return found

## Where a bin is aimed at. A hardware bank's drawer: wherever on its own front the
## player looks, since the next one's middle can be nearer than a board's height.
func _bin_point(bin: Node3D) -> Vector3:
	if not bin.has_meta("front"):
		var label := bin.global_transform*Vector3(0,_bin_height(bin),.27)
		var local_eye := bin.to_local(game.camera.global_position)
		if local_eye.z<=.30 or local_eye.z>game.SNAP_DISCOVERY_RANGE:return label
		# A shelf card hangs below the lip. Its printed centre can be
		# closer to the drawer below than to the usual pickup point.
		if bin.has_meta("print_centre"):
			var card := bin.to_global(bin.get_meta("print_centre"))
			if aim_score(card,.35)<aim_score(label,.35):label = card
		if not bin.has_meta("stock_centre"):return label
		var centre: Vector3 = bin.get_meta("stock_centre")
		var opening: Vector2 = bin.get_meta("opening")
		# Score the direction to the display part at the mouth of this
		# shelf. The same reach and sightline tests apply to both points.
		var entry := local_eye.lerp(centre,(local_eye.z-.30)/(local_eye.z-centre.z))
		if absf(entry.x-bin.get_meta("deck_x",0.0))>opening.x or entry.y<0 or entry.y>opening.y:return label
		var point := bin.to_global(entry)
		return point if aim_score(point,.35)<aim_score(label,.35) else label
	var half: Vector2 = bin.get_meta("front")/2
	var to_bin: Transform3D = bin.global_transform.affine_inverse()
	var eye: Vector3 = to_bin*game.camera.global_position
	var way: Vector3 = to_bin.basis*-game.camera.global_basis.z
	var at := Vector3(0,0,.27)
	if way.z < -.01 and eye.z > .27:
		at = eye+way*(.27-eye.z)/way.z
		at = Vector3(clampf(at.x,-half.x,half.x),clampf(at.y,-half.y,half.y),.27)
	return bin.global_transform*at

## Whether something stands before a hardware bank's drawer, or before the spot on
## the bank the player looks at. A drawer is aimed at exactly, so one behind or
## beside a build would outrank the build the player means.
func _drawer_hidden(bin: Node3D, point: Vector3) -> bool:
	if not bin.has_meta("front"):return false
	if not can_see(point,[bin]):return true
	var gaze: Variant = Plane(bin.global_basis.z,point).intersects_ray(game.camera.global_position,-game.camera.global_basis.z)
	return gaze != null and not can_see(gaze,[bin])

## Whether a control aimed at stands nearer than a bank's drawer: the drawer, aimed
## at exactly, would otherwise take every look past the control's middle.
func _control_before(scored: Array[Dictionary], point: Vector3, reachable := false) -> bool:
	var eye: Vector3 = game.camera.global_position
	return scored.any(func(entry):
		var control: Dictionary = entry.candidate
		return control.type == "equipment" and (not reachable or eye.distance_to(control.point)<=game.REACH) and eye.distance_to(control.point) < eye.distance_to(point) and can_see(control.point,control.get("allowed",[]),control.get("allow_body_hit",false)))

## How high up a bin is aimed at: its board, or on a rack whose part stands on
## the floor deck, wherever along the part the player looks.
func _bin_height(bin: Node3D) -> float:
	var top: float = bin.get_meta("stands",0.0)
	if top <= .13:return .13
	var to_bin: Transform3D = bin.global_transform.affine_inverse()
	var eye: Vector3 = to_bin*game.camera.global_position
	var way: Vector3 = to_bin.basis*-game.camera.global_basis.z
	if way.z > -.01 or eye.z <= .27:return .13
	return clampf(eye.y+way.y*(.27-eye.z)/way.z,.13,top)

## Component candidates come only from owners this pass keeps: fixed/mounted
## builds always, a loose workpiece's connections only with a part selected.
func component_owner(owner: String) -> bool:
	# Fixed/mounted builds have no competing pickup action; retain their
	# connection inspection even when no pocket is selected.
	return _fitting_part or not game.builds.has(game.model.top_level(owner))

## A connection update_target can keep: a finite aim score (with its component
## retry widening) or a workpiece the aim ray finds for discovery.
func component_in_view(owner: String, point: Vector3, radius: float) -> bool:
	if aim_score(point,radius) != INF or aim_score(point,radius+minf(0.02,radius*0.25)) != INF:return true
	return discovered(owner)

func discovered(owner: String) -> bool:
	var top: String = game.model.top_level(owner)
	if not _discovery_hits.has(top):_discovery_hits[top] = assembly_discovery_hit(top)
	return _discovery_hits[top] != null

func aim_score(point: Vector3, radius: float) -> float:
	var offset = point-game.camera.global_position
	var ahead = offset.dot(-game.camera.global_basis.z)
	if ahead < 0.05: return INF
	var perpendicular = (offset+game.camera.global_basis.z*ahead).length()
	if perpendicular > radius: return INF
	return perpendicular/radius + ahead*0.008

## How far a point is off the middle of the view, as an angle.
func off_aim(point: Vector3) -> float:
	return (-game.camera.global_basis.z).angle_to(point-game.camera.global_position)

## `from` defaults to the camera; rope guidance judges a predicted hanging eye.
func can_see(point: Vector3, allowed: Array = [], allow_body_hit: bool = false, depth: float = 0.065, from: Variant = null) -> bool:
	var eye: Vector3 = game.camera.global_position if from == null else from
	var lift = game.equipment.get_equipment("chest_lift") if game.get("equipment")!=null else null
	if lift!=null and lift.fork_blocks(eye,point):return false
	var query = PhysicsRayQueryParameters3D.create(eye,point,game.WORLD_MASK)
	var excluded := _own_bodies()
	if allow_body_hit:
		for receiver in allowed:
			if not is_instance_valid(receiver):continue
			if receiver is MeshInstance3D and receiver.has_meta("sight_build"):
				# Substitute the visible surfaces for this compound collider only.
				# The grip itself must be the first surface on the robot.
				var root: Node3D = game.runtime.node(game.model.top_level(receiver.get_meta("sight_build")))
				var direction := eye.direction_to(point)
				var grip: float = pickup_surfaces.mesh_hit(receiver.mesh,receiver.global_transform,eye,direction)
				if grip>eye.distance_to(point)+.002:return false
				if not pickup_surfaces.ray_hit(root,eye,direction,grip-.002).is_empty():return false
				excluded.append(root.get_rid())
				continue
			if receiver is CollisionObject3D:excluded.append(receiver.get_rid())
			for body in game.bodies.values():
				if receiver.is_ancestor_of(body):excluded.append(body.get_rid())
	query.exclude = excluded
	var hit = {}
	# A coarse pickup collider may cover a real opening. Refine only known
	# collectible bodies against their visible mesh, keeping scenery solid.
	for attempt in range(16):
		hit = game.get_world_3d().direct_space_state.intersect_ray(query)
		if hit.is_empty() or not pickup_bodies.has(hit.collider):break
		var surface = pickup_surfaces.ray_hit(hit.collider,eye,(point-eye).normalized(),eye.distance_to(point)+0.002)
		if not surface.is_empty():
			hit.position = surface.point
			break
		excluded.append(hit.collider.get_rid())
		query.exclude = excluded
		if attempt == 15:return false
	if hit.is_empty(): return true
	if allowed.has(hit.collider) and not allow_body_hit and hit.position.distance_to(point) >= depth and (hit.position.distance_to(point) <= depth+0.025 or hit.collider.get_meta("mesh_sight",false)):
		# Check small proxy mismatches and hollow receivers against the visible mesh.
		# Only accept when actual receiver material
		# leaves the connection exposed. Deep/back-side body hits stay blocked.
		var surface = pickup_surfaces.ray_hit(hit.collider,eye,(point-eye).normalized(),eye.distance_to(point))
		if surface.is_empty() or surface.point.distance_to(point) < depth:
			excluded.append(hit.collider.get_rid())
			query.exclude = excluded
			return game.get_world_3d().direct_space_state.intersect_ray(query).is_empty()
	if allowed.has(hit.collider):
		if allow_body_hit:return true
		# A surface at the destination is expected; hitting the back/side far
		# before the target is an occlusion, even on the same assembly.
		# `depth` is the near-surface allowance. Hollow seats whose collision
		# is a solid proxy name a larger one; it is not a view through the part.
		return hit.position.distance_to(point) < depth
	return hit.position.distance_to(point) < 0.025

## What a look never stops at: the player, and what the hands hold.
func _own_bodies() -> Array[RID]:
	var own: Array[RID] = [game.player.get_rid()]
	for body in game.bodies.values():
		if body.held:own.append(body.get_rid())
	for body in [game.components.held_body, game.components.get("hung_body")]:
		if is_instance_valid(body):own.append(body.get_rid())
	return own

func assembly_discovery_hit(owner: String) -> Variant:
	var body: Node3D = game.assembly_node(owner)
	var hit = pickup_surfaces.ray_hit(body,game.camera.global_position,-game.camera.global_basis.z,game.SNAP_DISCOVERY_RANGE)
	if hit.is_empty():return null
	# Refine the visible workpiece, including hollow gaps, before ignoring its
	# receiver collider. Unrelated stands, equipment and scenery remain solid.
	return hit.point if can_see(hit.point,[body],true) else null

## `memo` (one update_target pass, unchanged state) shares the owner's
## equipment interlocks, the selected part and each connection's result.
func snap_candidate_valid(candidate: Dictionary, memo: Variant = null) -> bool:
	# Stock, pickups and controls cannot become attachment previews. Avoid
	# querying every equipment interlock for these non-connection candidates.
	var type: String = candidate.get("type","")
	if type not in ["component","mount"]:return false
	# Another part never goes in, so its connection's machines and rules aren't asked.
	if not candidate.get("compatible",true):return false
	var owner: String = candidate.get("owner",candidate.get("build",""))
	var sid := str(candidate.get("sid",candidate.get("mount","")))
	if memo == null:return _snap_valid(candidate,type,owner,sid,{})
	var key: String = type+"|"+owner+"|"+sid+"|"+str(candidate.get("build",""))
	if not memo.has(key):memo[key] = _snap_valid(candidate,type,owner,sid,memo)
	return memo[key]

func _snap_valid(candidate: Dictionary, type: String, owner: String, sid: String, memo: Dictionary) -> bool:
	var access_key := "access|"+owner
	if not memo.has(access_key):memo[access_key] = game.equipment_access_error(owner)
	if not memo[access_key].is_empty():return false
	if not EquipmentRegistry.gate_error(game,owner,sid).is_empty():return false
	match type:
		"component":
			if not memo.has("uid|"):memo["uid|"] = game.components.selected_uid(game.selected_kind)
			var uid: String = game.components.part_for(owner,sid) if game.components.mover(owner,sid) != null else memo["uid|"]
			return not uid.is_empty() and game.components.placement_error(owner,candidate.sid,uid).is_empty()
		"mount":
			return game.model.assemblies[candidate.build].location == "held" and game.components.mount_error(owner,candidate.mount,candidate.build).is_empty()
	return false

func target_receivers() -> Array:
	match game.target.get("type",""):
		"equipment":return game.target.get("allowed",[])
		"bin":return [game.bins[game.target.kind]]+game.storage.racks.loads(game.target.kind)
		"assembly":return [game.bodies[game.target.build]]+([game.target.shelf] if game.target.has("shelf") else [])
		"loose":return [game.loose[game.target.uid]]
		"component":return game.components.receiving_bodies(game.target.owner,game.target.sid)
		"mount":return [game.bodies[game.target.build],game.assembly_node(game.model.top_level(game.target.owner))]
	return [game.bodies[game.target.build],game.foot] if game.target.has("build") else [game.foot]

func target_object() -> Node3D:
	match game.target.get("type",""):
		"equipment":return game.target.get("node",null)
		"bin":
			var bin: Node3D = game.bins[game.target.kind]
			if game.target.has("load"):return game.target.load
			return bin.get_node("ShelfPart") if bin.has_node("ShelfPart") else bin
		"loose":return game.loose[game.target.uid]
		"assembly":
			var drawer: Node3D = game.components.drawer_of(game.target.build)
			return drawer if drawer != null else game.bodies[game.target.build]
		"component", "mount":return game.assembly_node(game.target.owner)
	return null

func _present_outline(pickup: Node3D = null) -> void:
	if not is_instance_valid(game.interaction_outline):return
	var obstacle: Node3D = game.equipment.obstruction_target() if not game.paused else null
	if pickup != null and not game.paused:game.interaction_outline.focus(pickup)
	elif obstacle != null:game.interaction_outline.focus(obstacle)
	else:game.interaction_outline.clear()

func present_target(access_error: String, captured := false, held := false) -> void:
	var access_way := Refusal.way(access_error)
	offered_key = "";refusal = "";refusal_way = {};acting = held
	if game.target.is_empty() or game.paused:
		game.hud.present_target("")
		_present_outline()
		return
	var receivers = target_receivers()
	var presentation_point: Vector3 = game.target.get("discovery_hit",game.target.point)
	# A prompt should not disclose a connection through unrelated scenery. Keep
	# the target itself so attempting the action can still explain an obstruction.
	# A machine's place already glows for the part in hand, so it says what hides it. So does the control on the
	# work that the manual has its arrow on.
	if not captured and (game.camera.is_position_behind(presentation_point) or (not _machine_place() and not _marked_on_work() and not can_see(presentation_point,receivers,true if game.target.has("discovery_hit") else target_allows_body_hit(),target_sight_depth()))):
		game.hud.present_target("")
		_present_outline()
		return
	var caption = ""
	var detail = ""
	var action_key = ""
	var action_label = ""
	var usable = false
	var pickup_target = false
	match game.target.type:
		"equipment":
			caption = game.target.label
			pickup_target = game.target.get("input","") == "pickup" or game.target.get("outline",false)
			detail = EquipmentRegistry.control_refusal(game,game.target.controller,game.target.action,game.target.get("performs",{}))
			usable = detail.is_empty()
			if usable and game.target.get("input","")=="drag":
				action_key = "Drag"
				action_label = game.target.get("drag_verb",game.target.action.get_slice(":",0).capitalize())
			elif usable:
				action_key = "Click" if game.target.get("input","") == "place" else ("Hold E" if preload("res://scripts/equipment_button.gd").hold_handler(game.target).is_valid() else "E")
				# In hand, a bar you drive with other keys shows those.
				action_key = str(game.target.get("held_key",action_key))
				action_label = game.target.get("verb","Carry") if game.target.get("input","") == "pickup" else ("Place" if game.target.get("input","") == "place" else str(game.target.get("verb","Use")))
		"bin":
			pickup_target = true
			var count: int = game.model.count_at(game.target.kind,"bin")+game.storage.racks.loads(game.target.kind).size()
			var pocket: bool = game.model.definitions.parts[game.target.kind].carry_class == "pocket"
			caption = game.components.title(game.target.kind)
			detail = "" if count > 0 else Refusal.NONE_LEFT
			if count > 0 and game.model.definitions.parts[game.target.kind].carry_class == "equipment":
				# In stock before its machine is: just the name.
				detail = game.model._machine_move("Lift",game.target.kind) if game.model.machine_takes(game.target.kind) else ""
			elif count > 0 and (pocket or not game.model.hands_occupied()):
				action_key = "E"
				action_label = "Take" if pocket else "Carry"
				usable = true
			elif count > 0:detail = Refusal.HANDS_FULL
		"assembly":
			pickup_target = true
			caption = game.build_label(game.target.build)
			# Only the exception is named: a finished assembly needs no label.
			detail = "" if game.build_finished(game.target.build) or game.model.bare_piece(game.target.build) else "Unfinished"
			# Work its bench keeps for now says why at once, not after an E that is refused; finished
			# and kept for a later step, there is nothing left to say or do about it.
			var kept := _kept(game.target.build)
			if game.model.hands_occupied():detail = Refusal.HANDS_FULL
			elif not kept.is_empty():detail = "" if game.build_finished(game.target.build) else kept
			else:
				action_key = "E"
				action_label = "Carry"
				usable = true
		"loose":
			pickup_target = true
			caption = game.components.title(game.model.items[game.target.uid].kind)
			if not game.model.hands_occupied():
				action_key = "E"
				action_label = "Carry"
				usable = true
			else:detail = Refusal.HANDS_FULL
		"prep":
			caption = Names.obstacle(game.model,game.stations[game.target.station]) if _machine_place() else "Workbench stand"
			caption = caption.left(1).to_upper()+caption.substr(1)
			usable = true
		"mount":
			caption = game.model.slot_definition(game.target.owner,game.target.mount).get("label",game.target.mount)
			detail = Refusal.asked(game.components.mount_error.bind(game.target.owner,game.target.mount,game.target.build))
			usable = detail.is_empty()
		"component":
			var spec = game.model.slot_definition(game.target.owner,game.target.sid)
			caption = game.components.title(spec.accepts)
			var selected: String = game.components.part_for(game.target.owner,game.target.sid)
			if game.components.slot_presentation(game.target.owner,game.target.sid).get("selected_caption",false) and game.model.items.has(selected):caption = game.components.title(game.model.items[selected].kind)
			detail = Refusal.asked(game.components.placement_error.bind(game.target.owner,game.target.sid,selected))
			# The wrong part: the one line names the right one, so no title.
			if not game.components.wrong_part(game.target.owner,game.target.sid,selected).is_empty():caption = ""
			usable = detail.is_empty()
	if not access_error.is_empty():
		detail = snap_guidance_message() if game.target.get("type","") in ["component","mount"] and (game.target.get("discovery_only",false) or game.camera.global_position.distance_to(game.target.point) > game.REACH) else Refusal.again(access_error,access_way)
		usable = false
	if not usable:
		action_key = ""
		action_label = ""
	if is_instance_valid(game.interaction_outline):
		# Contours advertise collection, not every available keyboard action.
		_present_outline(target_object() if usable and pickup_target else null)
	# The green geometry is the successful attachment affordance; collection
	# still needs its small keyboard action prompt.
	if usable and action_key.is_empty():
		game.hud.present_target("")
		return
	if not usable and not detail.is_empty():
		if game.get("equipment") is EquipmentRegistry:detail = game.equipment.lead(detail)
		detail = crouch_first(detail)
		var elsewhere := not held and _elsewhere()
		# What a rig would ask for is out of date once its builds are on the robot.
		if elsewhere and game.target.controller is WorkshopEquipment and game.target.controller.all_fitted():detail = Refusal.FITTED
		if held:_heed(detail)
		# A name helps at a drawer or a machine the step uses. A place that won't take the part shows no green.
		elif elsewhere or game.target.type in ["component","mount","prep"]:
			refusal = detail;refusal_way = Refusal.way(detail)
			game.hud.present_target("")
			return
	if not detail.is_empty():caption += ("\n" if not caption.is_empty() else "")+detail
	offered_key = action_key if action_key.ends_with("E") else ""
	refusal = "" if usable else detail
	refusal_way = Refusal.way(refusal)
	game.hud.present_target(caption,action_key,action_label,game.camera.unproject_position(presentation_point),usable)

## Whether the aimed control is on equipment the work at hand doesn't need.
func _elsewhere() -> bool:
	var guide = game.get("manual_control_guidance")
	return game.target.type == "equipment" and is_instance_valid(guide) and not guide.uses(game.target)

## Why a build stays on its bench for now, or "".
func _kept(build: String) -> String:
	return Refusal.asked(game.equipment.busy_reason.bind("build:"+build)) if game.get("equipment") is EquipmentRegistry else ""

## A refusal on the prompt that names a control lights it (manual_control_guidance.gd).
func _heed(refusal: String) -> void:
	var guidance = game.get("manual_control_guidance")
	if not is_instance_valid(guidance):return
	Refusal.show(refusal)
	guidance.read(refusal)

func target_sight_depth() -> float:
	if game.target.get("type","") != "component":return game.target.get("sight_depth",.065)
	return game.components.sight_depth(game.target.owner,game.target.sid)

func target_allows_body_hit() -> bool:
	if game.target.has("pickup_body"):return false
	if game.target.has("load"):return true
	if game.target.get("type","") == "equipment":return game.target.get("allow_body_hit",false)
	if game.target.get("type","") == "component":return game.components.service_access(game.target.owner,game.target.sid)
	if game.target.get("type","") == "mount":return game.components.service_access(game.target.get("owner",game.default_parent_id()),game.target.mount)
	return game.target.get("type","") in ["assembly","loose"]

## Aimed at a place on a machine that takes only the part in hand (the foot
## cradle's prop and toe carriage), not an ordinary workbench stand.
func _machine_place() -> bool:
	return game.target.get("type","") == "prep" and game.stations[game.target.get("station","prep")].has_meta("accepts_builds")

func _marked_on_work() -> bool:
	var guide = game.get("manual_control_guidance")
	return game.target.get("on_work",false) and is_instance_valid(guide) and guide.on_foot_mark() == game.target.get("node") and game.camera.global_position.distance_to(game.target.point) <= game.REACH

## What to do about something between the player's eye and `point`.
func sight_refusal(point: Vector3, allowed: Array = [], allow_body_hit: bool = false, depth: float = 0.065) -> String:
	var eye: Vector3 = game.camera.global_position
	var registry = game.get("equipment")
	var rope = registry.get_equipment("rope_access") if registry != null and registry.has_method("get_equipment") else null
	if rope == null or not rope.attached():return Refusal.UNSEEN
	# On a gantry rope the player only goes up and down: the nearer way that shows it.
	for step in range(1,ROPE_LOOKS+1):
		for way in [-1,1]:
			var from: Vector3 = eye+Vector3.UP*way*step*ROPE_LOOK_STEP
			if from.distance_to(point) > game.REACH or not can_see(point,allowed,allow_body_hit,depth,from):continue
			return "Go lower" if way < 0 else "Go higher"
	return "Try another rope"

## What a press on the aimed target is refused with, "" when it goes.
func press_error() -> String:return crouch_first(access(target_receivers()))

## A refusal about to be shown for too far or no line of sight says "Crouch" where that alone reaches
## and shows the place from here, and "Stand up" to a crouched player. Looked at only then, not while
## places are chosen.
func crouch_first(words: String) -> String:
	if not words in [Refusal.CLOSER,Refusal.UNSEEN] or game.target.is_empty():return words
	var low: bool = game.get("crouched") == true
	const Controller = preload("res://scripts/player_controller.gd")
	var rise: float = (Controller.EYE if low else Controller.crouch_eye(game,game.player.global_position))-game.camera.position.y
	var eye: Vector3 = game.camera.global_position+Vector3.UP*rise
	if (rise <= 0 if low else rise >= 0) or eye.distance_to(game.target.point) > game.REACH:return words
	if low and not Controller.room_to_stand(game):return words
	if not on_foot():return words
	var receivers := target_receivers()
	var through := target_allows_body_hit()
	var depth := target_sight_depth()
	# Some are held by the side that faces the eye, wherever that is.
	var sees: Callable = game.target.get("seen_from",func(from):return can_see(game.target.point,receivers,through,depth,from))
	if not sees.call(eye):return words
	if words==Refusal.CLOSER and _pace_shows(game.target.point,sees):return words
	return Refusal.STAND_UP if low else Refusal.CROUCH

## Whether the player goes where their feet take them: C lowers them on ropes and driven platforms.
func on_foot() -> bool:
	var rope = game.equipment.get_equipment("rope_access")
	if rope != null and rope.attached():return false
	var crane = game.equipment.get_equipment("service_crane")
	if crane != null and crane.ride != null and crane.ride.rider() != null:return false
	var platform = game.equipment.get_equipment("mobile_platform")
	return platform == null or platform.rider() == null

## Try just inside the reach they have now first, so a short step up to a lip counts.
## If the sight line is blocked, try a pace forward and a small move either way.
func _pace_shows(point: Vector3, sees: Callable) -> bool:
	var stands = game.equipment.get_equipment("work_stands")
	if stands == null:return false
	var eye: Vector3 = game.camera.global_position
	var delta := point-eye
	var span: float = game.REACH*game.REACH-delta.y*delta.y
	if span <= 0:return false
	delta.y = 0
	var forward := delta.normalized()
	var side := forward.cross(Vector3.UP)*.35
	var near := maxf(0,delta.length()-sqrt(span))
	var pace := forward*minf(delta.length(),maxf(.4,near+.1))
	var steps := [pace,pace+side,pace-side]
	if near > 0:steps.push_front(forward*(near+.01))
	else:steps.append_array([side,-side])
	var feet: Vector3 = game.player.global_position
	for step: Vector3 in steps:
		if (eye+step).distance_to(point) > game.REACH:continue
		if not stands.walks_to(feet,feet+step) or not sees.call(eye+step):continue
		# Assisted fitting can ignore the receiver. A suggested view still needs
		# a clear line to the mouth of the hole past the fitted parts.
		if game.target.type == "component":
			var owner: Node3D = game.assembly_node(game.target.owner)
			var slot: Dictionary = game.model.slot_definition(game.target.owner,game.target.sid)
			var offset := AssemblyRuntime.vec(slot.get("target_offset",[0,0,0])).normalized()*.02
			var ray: Vector3 = point+owner.global_basis*offset-(eye+step)
			if not pickup_surfaces.ray_hit(owner,eye+step,ray.normalized(),ray.length()).is_empty():continue
		return true
	return false

func access(allowed: Array = [], check_approach: bool = true) -> String:return Refusal.asked(_access.bind(allowed,check_approach))
func _access(allowed: Array, check_approach: bool) -> String:
	if game.target.is_empty(): return "Nothing there"
	if game.target.get("discovery_only",false):return snap_guidance_message()
	if game.target.type == "component":return game.components.access(check_approach)
	if game.target.type == "mount":
		var equipment_error = game.equipment_access_error(game.target.get("owner",game.target.get("build","")))
		if not equipment_error.is_empty():return equipment_error
		var gate_error: String = EquipmentRegistry.gate_error(game,game.target.get("owner",""),game.target.get("mount",""))
		if not gate_error.is_empty():return gate_error
	if game.target.type == "prep" and game.has_method("own_place"):
		var own: String = game.own_place(game.target.get("station","prep"),game.target.build)
		if not own.is_empty():return game.equipment.get_equipment("work_stands").send(own)
	if game.camera.global_position.distance_to(game.target.point) > game.REACH: return Refusal.CLOSER
	if not can_see(game.target.point,allowed,target_allows_body_hit(),target_sight_depth()): return sight_refusal(game.target.point,allowed,target_allows_body_hit(),target_sight_depth())
	if game.target.type == "equipment":return EquipmentRegistry.control_refusal(game,game.target.controller,game.target.action,game.target.get("performs",{}))
	if game.target.type == "prep":
		var station: Node3D = game.stations[game.target.get("station","prep")]
		if not SolidHandling.fits_station(game.bodies[game.target.build],station,game.station_hold(game.target.build),game.station_turns(game.target.build)):return "Too big for that stand"
		if game.has_method("station_error"):
			var refusal: String = game.station_error(game.target.get("station","prep"),game.target.build)
			if not refusal.is_empty():return refusal
		for id in game.builds:
			if id != game.target.build and game.model.assemblies[id].location == "station:"+game.target.get("station","prep"):return Refusal.STAND_TAKEN
	if game.target.type in ["prep","mount"] and game.model.assemblies[game.target.build].location == "held" and check_approach:
		return game._carry_placement_error(game.placement_destination(),game.bodies[game.target.build],game.assembly_node(game.target.owner) if game.target.has("owner") else null)
	return ""

func carry_placement_error(destination: Transform3D, carried: WorkshopPart = null, receiving: PhysicsBody3D = null) -> String:
	if carried == null:
		var held: String = game.held_build()
		if held.is_empty():return Refusal.EMPTY_HANDED
		carried = game.bodies[held]
	if carried.global_position.distance_to(game.camera.global_position) > game.REACH+0.75+maxf(0.0,SolidHandling.bounds(carried).size.length()-1.0)*0.7:
		return "Stuck: step closer"
	var excluded: Array[RID] = [carried.get_rid()]
	for exception in carried.get_collision_exceptions():excluded.append(exception.get_rid())
	if receiving:
		if receiving.has_meta("assembly_id"):receiving = game.assembly_node(game.model.top_level(receiving.get_meta("assembly_id")))
		excluded.append(receiving.get_rid())
		# Both rigid children and large animatable fixtures belong to the receiver.
		# Unrelated workshop supports remain obstacles throughout the approach.
		if receiving.has_meta("assembly_id"):
			for member in game.runtime.descendants(receiving.get_meta("assembly_id"),false):
				var child_body: CollisionObject3D = game.assembly_node(member)
				excluded.append(child_body.get_rid())
	# Only actual receiving owners are excluded; other fixtures stay solid.
	return Names.blocked(game.model,carried,SolidHandling.approach_contact(carried,destination,excluded,game.WORLD_MASK,game.camera.global_position))

func update_ghost(access_result: Variant = null) -> void:
	game.ghost.visible = false
	for child in game.ghost.get_children():child.visible = false
	if game.paused:return
	var distant = snap_guidance_available()
	game.ghost_material.albedo_color = game.SNAP_DISTANT_COLOR if distant else game.SNAP_READY_COLOR
	game.ghost_material.no_depth_test = not game.target.get("discovery_only",false) and game.target.get("type","") == "component" and game.components.slot_presentation(game.target.owner,game.target.sid).get("ghost_no_depth_test",true)
	if game.target.get("type","") == "component":
		if not game.components.placement_error(game.target.owner,game.target.sid,game.components.part_for(game.target.owner,game.target.sid)).is_empty():return
		if not distant and not (game.components.access() if access_result == null else access_result).is_empty():return
		if game.target.has("socket"):
			if game.components.cable.first == game.target.socket:return
			var plug: MeshInstance3D = game.components.cable.plug(game.target.socket)
			game.ghost.mesh = plug.mesh
			game.ghost.global_transform = plug.global_transform
			game.ghost.visible = true
			return
		game.ghost.mesh = game.components.preview_mesh(game.model.slot_definition(game.target.owner,game.target.sid).pose_source)
		game.ghost.global_transform = game.components.slot_pose(game.target.owner,game.target.sid)
		game.ghost.visible = true
		return
	if game.target.is_empty():return
	if not game.target.type in ["mount","prep"]:return
	var owner: String = game.target.build
	if game.model.assemblies[owner].location != "held":return
	if not distant and not (access(target_receivers()) if access_result == null else access_result).is_empty():return
	if game.target.type == "mount" and not game.components.mount_error(game.target.owner,game.target.mount,owner).is_empty():return
	game.ghost.global_transform = game.placement_destination()
	game.ghost.visible = true
	show_assembly_ghost(owner)

func snap_guidance_message() -> String:
	if game.target.get("type","") == "component":
		var reason: String = game.components.placement_error(game.target.owner,game.target.sid,game.components.part_for(game.target.owner,game.target.sid))
		if not reason.is_empty():return reason
	var equipment_error: String = game.equipment_access_error(game.target.get("owner",game.target.get("build","")))
	if not equipment_error.is_empty():return equipment_error
	if game.camera.global_position.distance_to(game.target.point) > game.REACH:return Refusal.CLOSER
	if game.target.get("discovery_obstructed",false) or not can_see(game.target.point,target_receivers(),target_allows_body_hit(),target_sight_depth()):
		var request: String = stand_request(game.target.point,game.target.owner,target_sight_depth()) if game.target.get("type","") in ["component","mount"] and not target_allows_body_hit() else ""
		if not request.is_empty():return request
		return sight_refusal(game.target.point,target_receivers(),target_allows_body_hit(),target_sight_depth())
	return Refusal.AIM

## The refusal of the aimed place on a workbench that its own work hides (work_stands.gd), or "":
## the work is to be turned, or where no turn shows it from here, the player is to move.
func stand_request(point: Vector3, owner: String, depth: float) -> String:
	var registry = game.get("equipment")
	var stands = registry.get_equipment("work_stands") if registry != null and registry.has_method("get_equipment") else null
	if stands == null or not stands.hides(owner,point,depth):return ""
	return stands.wrong_side(owner,game.target.get("sid",game.target.get("mount","")),game.target.get("build",""))

func snap_guidance_available() -> bool:
	# Discovery is feedback only. Placement keeps its normal reach, carrying
	# sweep and access checks; no physics or recipe rule is relaxed here.
	if game.paused or game.target.is_empty() or game.target.get("discovery_obstructed",false):return false
	var distance = game.camera.global_position.distance_to(game.target.point)
	if (distance <= game.REACH and not game.target.get("discovery_only",false)) or distance > game.SNAP_DISCOVERY_RANGE:return false
	if game.camera.is_position_behind(game.target.point):return false
	if not can_see(game.target.point,target_receivers(),target_allows_body_hit(),target_sight_depth()):return false
	if game.target.has("discovery_hit") and not can_see(game.target.discovery_hit,[game.assembly_node(game.model.top_level(game.target.get("owner",game.target.get("build",""))))],true):return false
	return snap_candidate_valid(game.target)

func show_assembly_ghost(owner: String = "") -> void:
	if owner.is_empty():owner = game.target.get("build",game.held_build())
	if owner.is_empty():return
	game.ghost.mesh = null
	var pieces = game.runtime.visual_pieces(owner)
	var key = owner
	for member in game.runtime.descendants(owner):key += ":"+member+":"+str(game.assembly_node(member).get_meta("visual_revision",0))
	if key != game.ghost_assembly_signature:
		for child in game.ghost.get_children():
			game.ghost.remove_child(child)
			child.queue_free()
		for piece in pieces:
			var visual: MeshInstance3D = piece.visual
			var preview = MeshInstance3D.new()
			preview.mesh = visual.mesh
			preview.transform = piece.transform
			preview.material_override = game.ghost_material
			preview.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			preview.set_meta("component_uid",visual.get_meta("component_uid",""))
			preview.set_meta("source_uid",visual.get_meta("source_uid",""))
			preview.set_meta("body_visual",visual)
			game.ghost.add_child(preview)
		game.ghost_assembly_signature = key
	for child in game.ghost.get_children():
		var visual = child.get_meta("body_visual")
		child.visible = is_instance_valid(visual) and visual.visible

func update_markers() -> void:
	game.components.update_markers()

## The part or build in the hands, by name.
