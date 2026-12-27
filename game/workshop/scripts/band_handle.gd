extends WorkshopEquipment
## Bench proof of the over-centre clamp. The crank pin moves on the handle's
## circle. The cup follows the line between the claw's two ears. The strip
## bows over eight shoes without moving the pivots out of their knuckles.
const RigTarget = preload("res://scripts/rig_target.gd")
const FinishedCopy = preload("res://scripts/finished_copy.gd")
const LABELS = {"open":"Swing the clamp handle open","shut":"Snap the clamp handle shut"}
const OPEN = "Close the clamp handle before fitting the pin."
const UNTRIED = "Swing the clamp handle open and shut first."
const SENSITIVITY := .006
var bands := {}
var flex: RefCounted
var ghost: RigTarget
var guided := ""
var stop := 0.0

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "band_handle"
	ghost = RigTarget.new(game.runtime)
	ghost.name = "BandTarget"
	add_child(ghost)
	for owner in game.model.assemblies:
		var spec: Dictionary = game.runtime.definition(owner).get("band",{})
		if spec.is_empty():continue
		if flex==null:flex = preload("res://scripts/strap_flex.gd").new(spec)
		var groups: Dictionary = spec.groups
		var state := {"spec":spec,"made":{},"at":0.0,"drawn":0.0,"poses":{},"solids":true,"dragging":false}
		bands[owner] = state
		for family in groups:
			for sid in groups[family]:
				game.runtime.mounted_poses[owner+"."+sid] = _pose.bind(owner,sid)

func _filled(owner: String, sid: String) -> bool:
	return not str(game.model.assemblies[owner].slots[sid]).is_empty()

func _pose(owner: String, sid: String) -> Transform3D:
	return bands[owner].poses.get(sid,Transform3D.IDENTITY)*game.runtime.local_slot_pose(owner,sid,false)

func _motion(owner: String, at: float) -> Dictionary:
	var spec: Dictionary = bands[owner].spec
	var groups: Dictionary = spec.groups
	var result := {}
	if is_zero_approx(at):return result
	var pivot := AssemblyRuntime.vec(spec.pivot)
	var pin := AssemblyRuntime.vec(spec.crank)
	var peg := AssemblyRuntime.vec(spec.hook)
	var spin := Basis(Vector3.UP,deg_to_rad(spec.travel)*at)
	var swung := pivot+spin*(pin-pivot)
	# A closed band holds the cup in compression. First let the springs out,
	# then let the released length through the claw open the two straps.
	var span := pin.distance_to(peg)
	var relaxed := span-float(spec.release)
	var length := maxf(relaxed,swung.distance_to(peg))
	var loss := span-length
	var cross := peg.z-swung.z
	var along := sqrt(maxf(0.0,length*length-cross*cross))
	var draw := clampf((swung.x+along-peg.x)*.5,0.0,spec.draw)
	var gap: float = draw/spec.draw*spec.spread
	var left := Vector3(-draw,0,gap)
	var right := Vector3(draw,0,gap)
	var front := Vector3(0,0,-gap)
	var handle := Transform3D(spin,pivot-spin*pivot+left)
	var rod := Vector3(along,0,cross).normalized()
	var turn_link := Basis(Vector3.UP,(peg-pin).signed_angle_to(rod,Vector3.UP))
	var link := Transform3D(turn_link,swung-turn_link*pin+left)
	for family in ["BP-309","BP-311","H-08025","D-20055"]:
		for sid in groups[family]:result[sid] = handle
	for family in ["BP-306","N-24","W-24"]:
		for sid in groups[family]:result[sid] = link
	result[groups["BP-307"][0]] = link.translated(-rod*loss)
	var springs: Array = groups["BP-308"]
	for i in springs.size():
		result[springs[i]] = link.translated(-rod*loss*(1.0-(i+.5)/springs.size()))
	for family in ["BP-303","BP-310","BP-312"]:
		for sid in groups[family]:result[sid] = Transform3D(Basis.IDENTITY,left)
	result[groups["BP-304"][0]] = Transform3D(Basis.IDENTITY,right)
	for family in ["BP-305","P-03025"]:
		for i in 3:result[groups[family][i]] = Transform3D(Basis.IDENTITY,[front,right,left][i])
	for family in ["BP-302","D-08060"]:
		for i in 8:
			var angle := deg_to_rad(67.5-45.0*floori(i/2.0))
			var direction := Vector3(cos(angle)*(1.0 if i%2==0 else -1.0),0,-sin(angle))
			result[groups[family][i]] = Transform3D(Basis.IDENTITY,direction*gap/cos(PI/8))
	return result

func _mesh(owner: String, sid: String) -> MeshInstance3D:
	for child in game.runtime.node(owner).get_children():
		if child is MeshInstance3D and child.get_meta("slot_id","") == sid:return child
	return null

func _station(owner: String) -> bool:
	return str(game.model.assemblies[owner].location).begins_with("station:")

func _ready_to_turn(owner: String) -> bool:
	var groups: Dictionary = bands[owner].spec.groups
	var pin: String = groups["BP-312"][0]
	return _station(owner) and not _filled(owner,pin) and game.model.slot_definition(owner,pin).requires.all(func(s):return _filled(owner,s))

func busy_reason(subject: String) -> String:
	var owner := subject.trim_prefix("build:")
	if bands.has(owner) and _station(owner) and not game.model.assemblies[owner].history.is_empty():
		return "Leave the clamp band on the workbench."
	return ""

func placement_error(owner: String, slot: String) -> String:
	if not bands.has(owner) or slot != bands[owner].spec.groups["BP-312"][0]:return ""
	if not _ready_to_turn(owner):return ""
	if bands[owner].made.has("open") and bands[owner].at != 0.0:return OPEN
	return "" if bands[owner].made.has("shut") else UNTRIED

func refusal_controls(reason: String) -> Array[Dictionary]:
	if reason not in [UNTRIED,OPEN]:return []
	return controls().filter(func(entry):
		var owner: String = entry.on_build
		return placement_error(owner,bands[owner].spec.groups["BP-312"][0]) == reason)


func _offer(owner: String) -> bool:
	return owner=="booster_band_2" and _station(owner) and game.model.bare_piece(owner) and game.model.milestone("booster_band_1","ready")

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for owner in bands:
		if not _station(owner):continue
		var group: Dictionary = bands[owner].spec.groups
		var extra := {"allowed":[game.assembly_node(owner)],"on_build":owner,"on_work":true}
		if _offer(owner):
			var strap := _mesh(owner,group["BP-301"][0])
			if strap == null:continue
			extra.point = strap.global_transform*Vector3(.364,0,0)
			extra.verb = "Swap"
			result.append(control_entry(strap,"swap:"+owner,"Finished band",.08,extra))
		elif _ready_to_turn(owner):
			for sid in group["BP-311"]:
				var grip := _mesh(owner,sid)
				if grip == null:continue
				result.append(control_entry(grip,"swing:"+owner,"Clamp handle",.06,extra.merged(
					{"input":"drag","point":grip.global_transform*grip.mesh.get_aabb().get_center()})))
	return result

func action_error(action: String) -> String:
	var owner := action.get_slice(":",1)
	if action.begins_with("swap:"):
		return FinishedCopy.new(game).shortage(owner) if _offer(owner) else "Finish the first clamp band."
	if bands.has(owner) and _ready_to_turn(owner):return ""
	if bands.has(owner) and not _filled(owner,bands[owner].spec.groups["BP-312"][0]):return "Finish fitting the clamp handle."
	return "Leave the pinned clamp band on the workbench."

func request(action: String) -> String:
	var error := action_error(action)
	if error.is_empty() and action.begins_with("swap:"):
		FinishedCopy.new(game).complete(action.get_slice(":",1))
	return error

func drag(action: String, motion: Vector2, reset := false) -> void:
	if reset or not action.begins_with("swing:") or not action_error(action).is_empty():return
	var owner := action.get_slice(":",1)
	var spec: Dictionary = bands[owner].spec
	var view: Basis = game.camera.global_basis
	var axis: Vector3 = game.runtime.node(owner).global_basis.y
	var grip := _mesh(owner,spec.groups["BP-311"].back())
	if grip == null:return
	var pivot: Vector3 = game.runtime.node(owner).global_transform*AssemblyRuntime.vec(spec.pivot)
	var tangent := axis.cross((grip.global_position-pivot).normalized())
	var pull := motion.x*tangent.dot(view.x)-motion.y*tangent.dot(view.y)
	if absf(tangent.dot(view.z))>.9:pull = motion.x
	turn(owner,bands[owner].at+pull*SENSITIVITY/deg_to_rad(spec.travel))

func turn(owner: String, value: float) -> void:
	if not _ready_to_turn(owner):return
	var state: Dictionary = bands[owner]
	state.at = 0.0 if value < .015 else 1.0 if value > .985 else value
	if state.at > 0.0:state.made.erase("shut")
	# A held grip can still back away from the stop. Show the stop in
	# green first, and only tick the manual when the player lets go there.
	state.dragging = _held(owner)
	if not state.dragging:_released(state)
	_draw(owner)
	if guided == owner:RigTarget.show_ready(ghost.material,state.at == stop)

func _held(owner: String) -> bool:
	var drag: Dictionary = game.desktop_input.dragged() if game.get("desktop_input") != null else {}
	return drag.get("controller") == self and drag.get("action") == "swing:"+owner

func _released(state: Dictionary) -> void:
	state.dragging = false
	if state.at == 1.0:state.made.open = true
	if state.at == 0.0 and state.made.has("open"):state.made.shut = true

func physics(_delta: float) -> void:
	for owner in bands:
		if bands[owner].dragging and not _held(owner):_released(bands[owner])
		_draw(owner)
	_follow_stand()

func _draw(owner: String) -> void:
	var state: Dictionary = bands[owner]
	if state.drawn!=state.at:
		state.poses = _motion(owner,state.at)
		state.drawn = state.at
		state.solids = false
		var motion: Transform3D = state.poses.get(state.spec.groups["BP-303"][0],Transform3D.IDENTITY)
		for strap in state.spec.groups["BP-301"]:
			var strip := _mesh(owner,strap)
			if strip != null:flex.apply(strip,motion.origin.z/state.spec.spread)
		for sid in game.model.assemblies[owner].slots:
			var visual := _mesh(owner,sid)
			if visual != null:visual.transform = _pose(owner,sid)
	elif not state.solids:
		state.solids = true
		game.refresh_assembly_collision(owner)
		if _filled(owner,state.spec.groups["BP-312"][0]):
			var body: Node3D = game.runtime.node(owner)
			if body.has_meta("assembly_render_group"):body.get_meta("assembly_render_group").refresh()

func supplied(owner: String, sid: String) -> void:
	if bands.has(owner) and sid==bands[owner].spec.groups["BP-312"][0]:
		bands[owner].made = {"open":true,"shut":true}
		bands[owner].at = 0.0

func manual_commands() -> Array:return LABELS.keys()
func command_label(action: String, _task: String = "") -> String:return LABELS.get(action,"")
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}

func manual_state() -> Dictionary:
	var done: Array = []
	for owner in bands:
		for step in bands[owner].made:done.append(owner+"/"+step)
	return {"done":",".join(done)}

func manual_proves(condition: Dictionary) -> bool:
	var owner := str(condition.get("owner",""))
	return bands.has(owner) and bands[owner].made.has(str(condition.get("turned","")))

func manual_control_actions(_objective: Dictionary) -> Array:
	var owner := str(game.manual_progress.tracked().get("owner",""))
	return ["swing:"+owner] if bands.has(owner) else []

## The stand rolls without changing the manual. Keep the target parts in
## the band frame and move the single outline root with that frame.
func _follow_stand() -> void:
	if guided.is_empty() or not ghost.visible:return
	var pose: Transform3D = game.runtime.node(guided).global_transform
	if ghost.global_transform != pose:ghost.global_transform = pose

func refresh_ghost() -> void:
	guided = ""
	var guide = game.get("manual_control_guidance")
	if not guide is Object or guide.get("machine")!=self:ghost.clear();return
	var owner := str(game.manual_progress.tracked().get("owner",""))
	if not bands.has(owner) or not _ready_to_turn(owner):ghost.clear();return
	guided = owner
	stop = 1.0 if guide.objective.command=="open" else 0.0
	var poses := _motion(owner,stop)
	var parts := []
	for family in ["BP-309","BP-311","BP-306","BP-307"]:
		for sid in bands[owner].spec.groups[family]:
			var piece := _mesh(owner,sid)
			if piece != null:parts.append({"node":piece,"pose":poses.get(sid,Transform3D.IDENTITY)*game.runtime.local_slot_pose(owner,sid,false)})
	ghost.show_parts(parts,owner+"/"+str(stop))
	_follow_stand()
	RigTarget.show_ready(ghost.material,bands[owner].at == stop)

func capture() -> Dictionary:
	var saved := {}
	for owner in bands:saved[owner] = {"at":bands[owner].at,"made":bands[owner].made.duplicate()}
	return saved

func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid clamp handle state."]
	if not data is Dictionary or data.size()!=bands.size():return bad
	var model: AssemblyModel = game.model if candidate==null else candidate
	for owner in bands:
		var state: Variant = data.get(owner)
		if not state is Dictionary or not state.get("at") is float or not state.get("made") is Dictionary:return bad
		if not is_finite(state.at) or state.at<0 or state.at>1:return bad
		for step in state.made:
			if not LABELS.has(step) or state.made[step]!=true:return bad
		if state.made.has("shut") and (not state.made.has("open") or state.at > 0.0):return bad
		var pin: String = bands[owner].spec.groups["BP-312"][0]
		var slots: Dictionary = model.assemblies[owner].slots
		if not str(slots[pin]).is_empty() and (state.at!=0 or not state.made.has("shut")):return bad
		if state.at>0 or not state.made.is_empty():
			if not model.slot_definition(owner,pin).requires.all(func(s):return not str(slots[s]).is_empty()):return bad
	return []

func apply(data: Dictionary) -> void:
	for owner in bands:
		bands[owner].dragging = false
		bands[owner].at = data[owner].at
		bands[owner].made = data[owner].made.duplicate()
		bands[owner].poses = _motion(owner,data[owner].at)
		bands[owner].drawn = -1.0
