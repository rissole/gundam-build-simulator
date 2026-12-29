extends WorkshopEquipment
## The boosters' main valve on the low bed: once its disc is screwed to the spindle, a hand rolls it
## a quarter turn, either way round, until it stands edge-on and light comes through the bore. Let go
## open, it stays open.
const RigTarget = preload("res://scripts/rig_target.gd")
const WayArrows = preload("res://scripts/way_arrows.gd")
const COMMAND := "open"
const LABELS = {COMMAND:"Open the valve disc"}
const TRAVEL := PI/2
## Radians a pixel, and the share of the way from which it springs edge-on.
const SPEED := .008
const EDGE_ON := .96
## The arrowheads on the disc's way: how far out from its spindle, and how large.
const RIM := .029
const HEAD := .3
var valves := {}
var ghost: RigTarget
var arrows: WayArrows
## The valve the page has opened now.
var guided := ""

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "chamber_valve"
	ghost = RigTarget.new(game.runtime)
	ghost.name = "ValveTarget"
	add_child(ghost)
	arrows = WayArrows.new()
	add_child(arrows)
	arrows.setup(game.runtime)
	for id in game.model.assemblies:
		var d: Dictionary = game.runtime.definition(id)
		if not d.has("valve"):continue
		valves[id] = {"spec":d.valve,"open":0.0,"made":{},"drag":false}
		for sid in d.valve.turns:game.runtime.mounted_poses[id+"."+sid] = _pose.bind(id,sid)

func _axis(id: String) -> Vector3:return AssemblyRuntime.vec(valves[id].spec.axis)
func _pivot(id: String) -> Vector3:return AssemblyRuntime.vec(valves[id].spec.pivot)

## A piece that turns with the spindle, as far round as the disc is: `open` runs from -1 to 1.
func _pose(id: String, sid: String, open := INF) -> Transform3D:
	var seat: Transform3D = game.runtime.local_slot_pose(id,sid,false)
	var turned := Basis(_axis(id),(valves[id].open if open == INF else open)*TRAVEL)
	return Transform3D(turned,_pivot(id))*Transform3D(seat.basis,seat.origin-_pivot(id))

func _mesh(id: String, sid: String) -> MeshInstance3D:
	for child in game.runtime.node(id).get_children():
		if child is MeshInstance3D and child.get_meta("slot_id","") == sid:return child
	return null

func _show(id: String) -> void:
	for sid in valves[id].spec.turns:
		var mesh := _mesh(id,sid)
		if mesh != null:mesh.transform = _pose(id,sid)

func _can_turn(id: String) -> bool:
	return not valves[id].made.has(COMMAND) and str(game.model.assemblies[id].location).begins_with("station:") \
		and valves[id].spec.screws.all(func(sid):return not str(game.model.assemblies[id].slots[sid]).is_empty())

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for id in valves:
		var disc := _mesh(id,valves[id].spec.disc) if _can_turn(id) else null
		if disc != null:result.append(control_entry(disc,COMMAND+":"+id,"Valve disc",.03,{"input":"drag","allowed":[game.assembly_node(id)],
			"on_build":id,"on_work":true,"point":game.runtime.node(id).global_transform*_pivot(id)}))
	return result

func action_error(action: String) -> String:
	var id := action.get_slice(":",1)
	if not valves.has(id) or not _can_turn(id):return Refusal.FITTED
	return Refusal.HANDS_FULL if game.model.hands_occupied() else ""

## The side of the spindle towards the player goes with the mouse.
func drag(action: String, motion: Vector2, reset := false) -> void:
	if reset or not action_error(action).is_empty():return
	var id := action.get_slice(":",1)
	var frame: Transform3D = game.runtime.node(id).global_transform
	var axis: Vector3 = (frame.basis*_axis(id)).normalized()
	var view: Basis = game.camera.global_basis
	var tangent := axis.cross((game.camera.global_position-frame*_pivot(id)).slide(axis).normalized())
	turn(id,valves[id].open+(motion.x*tangent.dot(view.x)-motion.y*tangent.dot(view.y))*SPEED/TRAVEL)

func turn(id: String, value: float) -> void:
	valves[id].open = signf(value) if absf(value) > EDGE_ON else value
	valves[id].drag = true
	_show(id)
	_target(id)

func _held(id: String) -> bool:
	var grip: Dictionary = game.desktop_input.dragged() if game.get("desktop_input") != null else {}
	return grip.get("controller") == self and grip.get("action") == COMMAND+":"+id

func physics(_delta: float) -> void:
	if game.paused:return
	# The work goes round on its stand, and the player round the work.
	if not guided.is_empty():_target(guided)
	for id in valves:
		var state: Dictionary = valves[id]
		if not state.drag or _held(id):continue
		state.drag = false
		if absf(state.open) == 1.0:state.made[COMMAND] = true
		game.refresh_assembly_collision(id)

## A valve goes on its chamber only once it has been seen to open.
func placement_error(owner: String, sid: String) -> String:
	var held := str(game.held_build()) if game.has_method("held_build") else ""
	if not valves.has(held) or valves[held].made.has(COMMAND) or not game.runtime.definition(owner).slots[sid].has("assembly"):return ""
	return LABELS[COMMAND]

func supplied(id: String, sid: String) -> void:
	if valves.has(id) and sid in valves[id].spec.screws:finish(id)

## Swung open, as a supplied or swapped valve is.
func finish(id: String) -> void:
	valves[id].open = 1.0
	valves[id].made = {COMMAND:true}
	_show(id)

func manual_commands() -> Array:return LABELS.keys()
func command_label(_action: String, _task: String = "") -> String:return LABELS[COMMAND]
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}
func manual_state() -> Dictionary:
	return {"open":",".join(valves.keys().filter(func(id):return valves[id].made.has(COMMAND)))}
func manual_proves(condition: Dictionary) -> bool:
	var id := str(condition.get("owner",""))
	return valves.has(id) and valves[id].made.has(str(condition.get("turned","")))

func _manual_refusal(_objective: Dictionary) -> String:return action_error(COMMAND+":"+str(game.manual_progress.tracked().get("owner","")))

func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	if not _manual_refusal(objective).is_empty():return []
	return controls().filter(func(entry):return entry.action == COMMAND+":"+str(game.manual_progress.tracked().get("owner","")))

func refresh_ghost() -> void:
	var guide = game.get("manual_control_guidance")
	var id := str(game.manual_progress.tracked().get("owner",""))
	guided = id if guide is Object and guide.get("machine") == self and valves.has(id) and _can_turn(id) else ""
	if not guided.is_empty():_target(id)
	else:
		ghost.clear()
		arrows.clear()

## The disc edge-on, green once it stands there.
func _target(id: String) -> void:
	var disc := _mesh(id,valves[id].spec.disc)
	if disc == null or not _can_turn(id):
		ghost.clear()
		arrows.clear()
		return
	var side := signf(valves[id].open) if valves[id].open != 0.0 else 1.0
	ghost.show_parts([{"node":disc,"pose":game.runtime.node(id).global_transform*_pose(id,valves[id].spec.disc,side)}],"%s/%d"%[id,side])
	RigTarget.show_ready(ghost.material,absf(valves[id].open) == 1.0)
	_way(id,side)

## The way still to go, on the edge of the disc that comes up out of the bore.
func _way(id: String, side: float) -> void:
	if _held(id) or absf(valves[id].open) == 1.0:arrows.clear();return
	var frame: Transform3D = game.runtime.node(id).global_transform
	var axis := _axis(id)
	var out := axis.cross(Vector3.UP).normalized()*RIM
	if (frame.basis*axis.cross(out)*side).y < 0.0:out = -out
	arrows.along([0.0,.4,.7,1.0].map(func(share):return frame*(_pivot(id)+out.rotated(axis,lerpf(valves[id].open,side,share)*TRAVEL))),game.camera.global_position,HEAD)

func capture() -> Dictionary:
	var saved := {}
	# Edge-on and still in the hand it is open: a load lets go of it.
	for id in valves:saved[id] = {"open":valves[id].open,"made":{COMMAND:true} if absf(valves[id].open) == 1.0 else {}}
	return saved

func validate(data: Variant, _candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid valve disc position."]
	if not data is Dictionary or data.size() != valves.size():return bad
	for id in valves:
		var state: Variant = data.get(id)
		if not state is Dictionary or not state.get("open") is float or not state.get("made") is Dictionary:return bad
		if not is_finite(state.open) or absf(state.open) > 1.0:return bad
		if state.made != ({COMMAND:true} if absf(state.open) == 1.0 else {}):return bad
	return []

func apply(data: Dictionary) -> void:
	for id in valves:
		valves[id].open = data[id].open
		valves[id].made = data[id].made.duplicate()
		valves[id].drag = false
		_show(id)
