extends WorkshopEquipment
## The two combustion chambers on the low bed. Each piece goes on the chamber whose place is lit, the
## second chamber may be swapped for a finished one, and the cooling jacket is turned home by hand
## under the fuel ring's teeth. A jacket or a liner stands upside down on the bed for its seals.
const FinishedCopy = preload("res://scripts/finished_copy.gd")
const RigTarget = preload("res://scripts/rig_target.gd")
const FIRST := "booster_chamber_1"
const SECOND := "booster_chamber_2"
const LABELS = {"turn":"Turn the cooling jacket"}
const UNTURNED := "Turn the cooling jacket"
## The flare's neck flange, where the finished copy is offered, and the jacket's top rim, where it is
## gripped: radius and top, each in its own frame.
const NECK := Vector2(.27,.295)
const RIM := Vector2(.305,.115)
## The jacket goes in this far (radians) short of home, its lugs between the teeth.
const TRAVEL := PI/6
## Where the seals go on: the second wedge ring's place on the bed's deck, its middle half the
## jacket's height up. The liner is as high.
const REST := "chamber_bed_rest"
const REST_AT := Vector3(1.82,.4335,2.05)
const WEDGE := "BP-156__002"
var chambers := {}
var ghost: RigTarget
var guided := ""

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "chamber_build"
	ghost = RigTarget.new(game.runtime)
	ghost.name = "JacketTarget"
	add_child(ghost)
	for id in [FIRST,SECOND]:
		if not game.model.assemblies.has(id) or not game.runtime.definition(id).has("chamber"):continue
		chambers[id] = {"spec":game.runtime.definition(id).chamber,"turn":0.0,"made":{},"drag":false,"dirty":false}
		game.runtime.mounted_poses[id+"."+chambers[id].spec.jacket] = _pose.bind(id)
	if chambers.is_empty():return
	var place := Node3D.new()
	place.name = "ChamberRest"
	add_child(place)
	place.global_position = REST_AT
	place.set_meta("accepts_builds",["booster_jacket_1","booster_jacket_2","booster_liner_1","booster_liner_2"])
	place.set_meta("station_error",_rest_error)
	place.set_meta("work_volume",Vector3.ONE*3.0)
	place.set_meta("work_radius",1.5)
	game.stations[REST] = place

func _rest_error(_build: String) -> String:
	return Refusal.STAND_TAKEN if str(game.model.items.get(WEDGE,{}).get("location","")).begins_with("support:wedge_stand") else ""

func _filled(id: String, sid: String) -> bool:return not str(game.model.assemblies[id].slots[sid]).is_empty()
func _locked(id: String) -> bool:return chambers[id].spec.locks.any(func(sid):return _filled(id,sid))

## The jacket in its chamber's frame, as far round as it has been turned.
func _pose(id: String, value := -1.0) -> Transform3D:
	var seat: Transform3D = game.runtime.local_slot_pose(id,chambers[id].spec.jacket,false)
	return seat.rotated(Vector3.UP,((chambers[id].turn if value < 0.0 else value)-1.0)*TRAVEL)

func _jacket(id: String) -> Node3D:
	return game.runtime.node(game.model.assemblies[id].slots[chambers[id].spec.jacket]) if _filled(id,chambers[id].spec.jacket) else null

func _shell(id: String) -> MeshInstance3D:
	var jacket := _jacket(id)
	if jacket == null:return null
	var root: String = game.runtime.definition(game.model.assemblies[id].slots[chambers[id].spec.jacket]).root_slot
	for child in jacket.get_children():
		if child is MeshInstance3D and child.get_meta("slot_id","") == root:return child
	return null

func _show(id: String) -> void:
	var jacket := _jacket(id)
	if jacket != null:jacket.transform = _pose(id)

func _can_turn(id: String) -> bool:
	return chambers.has(id) and _filled(id,chambers[id].spec.jacket) and not chambers[id].made.has("turn") and not _locked(id)

## With one chamber lit, its pieces don't go on the other. An unturned jacket has no thread for its screws.
func placement_error(id: String, sid: String) -> String:
	if not chambers.has(id):return ""
	var lit := str(game.manual_progress.tracked().get("owner",""))
	if lit != id and chambers.has(lit):return Refusal.AIM
	return ask("turn:"+id,UNTURNED) if sid in chambers[id].spec.locks and _can_turn(id) else ""

func _offer() -> bool:
	return chambers.size() == 2 and game.model.assemblies[SECOND].history.is_empty() and game.model.milestone(FIRST,"ready")

## The point of a round rim nearest the player, `rim` in the frame of `piece`.
func _near(piece: Node3D, rim: Vector2) -> Vector3:
	var up: Vector3 = piece.global_basis.y.normalized()
	return piece.global_position+(game.camera.global_position-piece.global_position).slide(up).normalized()*rim.x+up*rim.y

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if _offer():
		var flare: Node3D = game.assembly_node(SECOND)
		result.append(control_entry(flare,"swap:"+SECOND,"Finished chamber",.06,{"verb":"Swap","allowed":[flare],
			"on_build":SECOND,"on_work":true,"point":_near(flare,NECK)}))
	for id in chambers:
		var shell := _shell(id) if _can_turn(id) else null
		if shell != null:result.append(control_entry(shell,"turn:"+id,"Cooling jacket",.05,{"input":"drag","allowed":[game.assembly_node(id),_jacket(id)],
			"on_build":id,"on_work":true,"point":_near(shell,RIM)}))
	return result

func action_error(action: String) -> String:
	var id := action.get_slice(":",1)
	if action.begins_with("swap:"):return _shortage() if _offer() else "Finish the first chamber"
	if action.begins_with("turn:"):return "" if _can_turn(id) else "Cooling jacket first" if _jacket(id) == null else Refusal.FITTED
	return super(action)

func request(action: String) -> String:
	var error := action_error(action)
	if error.is_empty() and action.begins_with("swap:"):_swap()
	return error

## The jacket and the liner the second chamber gets, by slot: the ones not in the first.
func _inner() -> Dictionary:
	var result := {}
	for sid in [chambers[SECOND].spec.jacket,chambers[SECOND].spec.liner]:
		var wanted: String = game.model.slot_definition(SECOND,sid).assembly
		result[sid] = game.builds.keys().filter(func(id):return game.model.assemblies[id].definition == wanted and game.model.assemblies[id].parent.is_empty())[0]
	return result

func _copy() -> RefCounted:
	return FinishedCopy.new(game,game.runtime.definition(SECOND).slots.keys().filter(func(sid):return not game.model.slot_definition(SECOND,sid).has("assembly")))

func _shortage() -> String:
	var inner := _inner()
	for sid in inner:
		var short: String = FinishedCopy.new(game).shortage(inner[sid])
		if not short.is_empty():return short
	return _copy().shortage(SECOND)

func _swap() -> void:
	var inner := _inner()
	for sid in inner:FinishedCopy.new(game).complete(inner[sid])
	# Each goes in as soon as what it needs is on.
	for sid in inner:
		_copy().complete(SECOND)
		game.model.assemblies[inner[sid]].location = "held"
		var result: Dictionary = game.model.install(SECOND,sid,inner[sid])
		assert(result.ok,str(result))
		game.mount_build(inner[sid])
		if sid == chambers[SECOND].spec.jacket:_home(SECOND)
	game.refresh_assembly_collision(SECOND)

func _home(id: String) -> void:
	chambers[id].turn = 1.0
	chambers[id].made = {"turn":true}
	chambers[id].dirty = true
	_show(id)

func drag(action: String, motion: Vector2, reset := false) -> void:
	if reset or not action.begins_with("turn:") or not action_error(action).is_empty():return
	var id := action.get_slice(":",1)
	var frame: Transform3D = game.runtime.node(id).global_transform
	var view: Basis = game.camera.global_basis
	var tangent := frame.basis.y.cross((game.camera.global_position-frame.origin).slide(frame.basis.y).normalized())
	turn(id,chambers[id].turn+(motion.x*tangent.dot(view.x)-motion.y*tangent.dot(view.y))*.004/TRAVEL)

func turn(id: String, value: float) -> void:
	if not _can_turn(id):return
	var state: Dictionary = chambers[id]
	state.turn = 0.0 if value < .005 else 1.0 if value > .98 else value
	state.drag = true
	state.dirty = true
	_show(id)
	if guided == id:RigTarget.show_ready(ghost.material,state.turn == 1.0)

func _held(id: String) -> bool:
	var grip: Dictionary = game.desktop_input.dragged() if game.get("desktop_input") != null else {}
	return grip.get("controller") == self and grip.get("action") == "turn:"+id

func physics(_delta: float) -> void:
	if game.paused:return
	for id in chambers:
		var state: Dictionary = chambers[id]
		if state.drag and not _held(id):
			state.drag = false
			if state.turn == 1.0:state.made.turn = true
		if state.dirty and not state.drag:
			state.dirty = false
			game.refresh_assembly_collision(id)
	if not guided.is_empty() and ghost.visible:ghost.global_transform = game.runtime.node(guided).global_transform

func supplied(id: String, sid: String) -> void:
	if chambers.has(id) and sid in chambers[id].spec.locks:_home(id)

func manual_commands() -> Array:return LABELS.keys()
func command_label(action: String, _task: String = "") -> String:return LABELS.get(action,"")
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}

func manual_state() -> Dictionary:
	return {"done":",".join(chambers.keys().filter(func(id):return chambers[id].made.has("turn")))}

func manual_proves(condition: Dictionary) -> bool:
	var id := str(condition.get("owner",""))
	return chambers.has(id) and chambers[id].made.has(str(condition.get("turned","")))

func _entries(action: String) -> Array[Dictionary]:
	return controls().filter(func(entry):return entry.action == action)

func way_controls(way: Array) -> Array[Dictionary]:return _entries(str(way[0]))

func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	return _entries(str(objective.command)+":"+str(game.manual_progress.tracked().get("owner","")))

func refresh_ghost() -> void:
	guided = ""
	var guide = game.get("manual_control_guidance")
	var id := str(game.manual_progress.tracked().get("owner",""))
	if not guide is Object or guide.get("machine") != self or not _can_turn(id):ghost.clear();return
	guided = id
	ghost.show_parts([{"node":_shell(id),"pose":_pose(id,1.0)}],id+"/turn")
	RigTarget.show_ready(ghost.material,chambers[id].turn == 1.0)
	ghost.global_transform = game.runtime.node(id).global_transform

func capture() -> Dictionary:
	var saved := {}
	for id in chambers:saved[id] = {"turn":chambers[id].turn,"made":chambers[id].made.duplicate()}
	return saved

func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid cooling jacket position."]
	if not data is Dictionary or data.size() != chambers.size():return bad
	var model: AssemblyModel = game.model if candidate == null else candidate
	for id in chambers:
		var state: Variant = data.get(id)
		if not state is Dictionary or not state.get("made") is Dictionary or not state.get("turn") is float:return bad
		if not is_finite(state.turn) or state.turn < 0.0 or state.turn > 1.0:return bad
		var slots: Dictionary = model.assemblies[id].slots
		var made: bool = state.made.get("turn",false) == true
		if state.made.size() != int(made) or made and state.turn != 1.0:return bad
		if state.turn > 0.0 and str(slots[chambers[id].spec.jacket]).is_empty():return bad
		if not made and chambers[id].spec.locks.any(func(sid):return not str(slots[sid]).is_empty()):return bad
	return []

func apply(data: Dictionary) -> void:
	for id in chambers:
		chambers[id].turn = data[id].turn
		chambers[id].made = data[id].made.duplicate()
		chambers[id].drag = false
		chambers[id].dirty = _jacket(id) != null
		_show(id)
