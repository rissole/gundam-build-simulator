extends WorkshopEquipment
## The boosters' fuel plug on its bench stand (tools/author_thrust.py). Its spring holds the valve, the
## seal and the seat ring up out of the plug's mouth until the ring is screwed down on them, by the rigs'
## hand wheels' gesture. Then a fingertip held on the valve opens it, and the spring shuts it again.
const EquipmentButton = preload("res://scripts/equipment_button.gd")
const RigTarget = preload("res://scripts/rig_target.gd")
const WayArrows = preload("res://scripts/way_arrows.gd")
const NutWind = preload("res://scripts/nut_wind.gd")
const LABELS = {"screw":"Screw the seat ring down","press":"Press the fuel valve"}
const NAMES = {"screw":"Seat ring","press":"Fuel valve"}
const VERBS = {"screw":"Screw in","press":"Press"}
const DONE := {"screw":true,"press":true}
## Metres: how far the free spring holds them up, its own length, and how far a finger opens the valve.
const PROUD := .008
const LENGTH := .029
const OPEN := .002
const TURNS := 2.5
## Seconds for the valve to go down under the finger; the spring is quicker.
const DOWN := .25
const UP := .08
## The arrowheads: round the ring on its rim, or over the valve; how far apart and how large.
const RIM := .026
const OVER := .06
const HEAD := .3
## Turns between two arrowheads round the ring.
const APART := .07
var plugs := {}
var ghost: RigTarget
var arrows: WayArrows
var grip: NutWind
## The plug the page works on now, and what it asks for.
var guided := ""
var goal := ""

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "fuel_plug"
	grip = NutWind.new(game)
	ghost = RigTarget.new(game.runtime)
	ghost.name = "PlugTarget"
	add_child(ghost)
	arrows = WayArrows.new()
	add_child(arrows)
	arrows.setup(game.runtime)
	for id in game.model.assemblies:
		var d: Dictionary = game.runtime.definition(id)
		if not d.has("plug"):continue
		plugs[id] = {"spec":d.plug,"wound":0.0,"open":0.0,"made":{},"pressed":false}
		for sid in d.plug.values():game.runtime.mounted_poses[id+"."+sid] = _pose.bind(id,sid)

## Where a piece is: up on the spring, down under the ring, or the valve under the finger.
func _pose(id: String, sid: String, wound := INF, open := INF) -> Transform3D:
	var state: Dictionary = plugs[id]
	var seat: Transform3D = game.runtime.local_slot_pose(id,sid,false)
	var up: float = PROUD*(1.0-(state.wound if wound == INF else wound))
	var down: float = OPEN*(state.open if open == INF else open)
	if sid == state.spec.spring:
		var long := 1.0+(up-down)/LENGTH
		return Transform3D(Basis.from_scale(Vector3(1,long,1))*seat.basis,seat.origin+Vector3.UP*LENGTH/2*(long-1.0))
	if sid == state.spec.valve:return seat.translated(Vector3.UP*(up-down))
	if sid == state.spec.seal:return seat.translated(Vector3.UP*up)
	return Transform3D(Basis(Vector3.UP,up/PROUD*TURNS*TAU)*seat.basis,seat.origin+Vector3.UP*up)

func _mesh(id: String, sid: String) -> MeshInstance3D:
	for child in game.runtime.node(id).get_children():
		if child is MeshInstance3D and child.get_meta("slot_id","") == sid:return child
	return null

func _show(id: String) -> void:
	for sid in plugs[id].spec.values():
		var mesh := _mesh(id,sid)
		if mesh != null:mesh.transform = _pose(id,sid)

func _can(id: String, command: String) -> bool:
	return plugs.has(id) and not plugs[id].made.has(command) and str(game.model.assemblies[id].location).begins_with("station:") \
		and not str(game.model.assemblies[id].slots[plugs[id].spec.ring]).is_empty() and (command == "screw" or plugs[id].made.has("screw"))

func _piece(id: String, command: String) -> String:return plugs[id].spec.ring if command == "screw" else plugs[id].spec.valve

## What is taken hold of: the ring's rim towards the player, or the valve's middle in it.
func _spot(id: String, command: String) -> Vector3:
	var frame: Transform3D = game.runtime.node(id).global_transform*_pose(id,_piece(id,command))
	if command == "press":return frame*Vector3(0,.018,0)
	var toward: Vector3 = (game.camera.global_position-frame.origin).slide(frame.basis.y).normalized()
	return frame.origin+toward*.020+frame.basis.y*.0028

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for id in plugs:
		for command in LABELS:
			var piece := _mesh(id,_piece(id,command)) if _can(id,command) else null
			if piece == null:continue
			var extra := {"verb":VERBS[command],"allowed":[game.assembly_node(id)],"on_build":id,"on_work":true,"point":_spot(id,command)}
			if command == "screw":extra.merge({"input":"spin","drag_target":self})
			if not piece.has_meta("hold_handler"):EquipmentButton.set_hold_handler(piece,_hold.bind(id,command))
			result.append(control_entry(piece,command+":"+id,NAMES[command],.03,extra))
	return result

func action_error(action: String) -> String:
	if not _can(action.get_slice(":",1),action.get_slice(":",0)):return Refusal.FITTED
	return Refusal.HANDS_FULL if game.model.hands_occupied() else ""

func drag(_action: String, motion: Vector2, _reset := false) -> void:grip.move(motion)

## The ring or the valve while E is held on it.
func _hold(on: bool, delta: float, id: String, command: String) -> void:
	if command == "press":
		plugs[id].pressed = on and (plugs[id].pressed or action_error("press:"+id).is_empty()) and _near(id,command)
		return
	if not on:
		if grip.held == id:grip.let_go()
		return
	if grip.held.is_empty():
		if not action_error("screw:"+id).is_empty():return
		grip.take(id)
	if grip.held != id or grip.spent:return
	if not _near(id,command):grip.finish();return
	var turned: float = grip.turns(delta,game.runtime.node(id).global_transform*_pose(id,plugs[id].spec.ring).origin)
	if turned == 0.0:return
	plugs[id].wound = clampf(plugs[id].wound+turned/TURNS,0.0,1.0)
	_show(id)
	if plugs[id].wound == 1.0:
		plugs[id].made.screw = true
		grip.finish()

func _near(id: String, command: String) -> bool:return game.camera.global_position.distance_to(_spot(id,command)) < float(game.REACH)+.2

func physics(delta: float) -> void:
	if game.paused:return
	for id in plugs:
		var state: Dictionary = plugs[id]
		var before: float = state.open
		state.open = clampf(state.open+(delta/DOWN if state.pressed else -delta/UP),0.0,1.0)
		if state.open == before:continue
		if state.open == 1.0:state.top = true
		# Seen open and shut again, it works.
		elif state.open == 0.0 and state.has("top"):
			state.erase("top")
			state.made.press = true
		_show(id)
	# The work goes round on its stand, and the player round the work.
	if not guided.is_empty():_target()

func supplied(id: String, sid: String) -> void:
	if plugs.has(id) and sid == plugs[id].spec.ring:
		plugs[id].wound = 1.0
		plugs[id].made = DONE.duplicate()
		_show(id)

func finished(id: String) -> bool:return plugs[id].made == DONE

## The work of `command` as the hand leaves it, for supplied work and the walks.
func work(id: String, command: String) -> void:
	if command == "screw":plugs[id].wound = 1.0
	plugs[id].made[command] = true
	_show(id)

# ------------------------------------------------------------------ manual
func manual_commands() -> Array:return LABELS.keys()
func command_label(action: String, _task: String = "") -> String:return LABELS.get(action,"")
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}
func manual_state() -> Dictionary:
	var done := []
	for id in plugs:
		for command in plugs[id].made:done.append(id+"/"+command)
	return {"done":",".join(done)}
func manual_proves(condition: Dictionary) -> bool:
	var id := str(condition.get("owner",""))
	return plugs.has(id) and plugs[id].made.has(str(condition.get("turned","")))

func _tracked() -> String:return str(game.manual_progress.tracked().get("owner",""))
func _manual_refusal(objective: Dictionary) -> String:return action_error(str(objective.command)+":"+_tracked())
func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	if not _manual_refusal(objective).is_empty():return []
	return controls().filter(func(entry):return entry.action == str(objective.command)+":"+_tracked())

func refresh_ghost() -> void:
	var guide = game.get("manual_control_guidance")
	guided = _tracked() if guide is Object and guide.get("machine") == self and plugs.has(_tracked()) else ""
	goal = "" if guided.is_empty() else str(guide.objective.command)
	_target()

## The ring screwed home or the valve pressed down, green once it is there, and the way to it.
func _target() -> void:
	if guided.is_empty() or not (_can(guided,goal) or plugs[guided].made.has(goal) and grip.held == guided):
		ghost.clear()
		arrows.clear()
		return
	var state: Dictionary = plugs[guided]
	var frame: Transform3D = game.runtime.node(guided).global_transform
	var sid := _piece(guided,goal)
	ghost.show_parts([{"node":_mesh(guided,sid),"pose":frame*_pose(guided,sid,1.0,1.0 if goal == "press" else 0.0)}],guided+"/"+goal)
	RigTarget.show_ready(ghost.material,state.wound == 1.0 if goal == "screw" else state.has("top"))
	if state.pressed or grip.held == guided:arrows.clear();return
	var seat: Transform3D = frame*_pose(guided,sid)
	if goal == "press":
		arrows.along([OVER,OVER*.7,OVER*.4].map(func(high):return seat*(Vector3.UP*high)),game.camera.global_position,HEAD)
		return
	# The way of the spot nearest the player, on top of the ring, by the ring's own motion.
	var near: Vector3 = (game.camera.global_position-seat.origin).slide(frame.basis.y).normalized()*RIM+frame.basis.y*.006
	var spot: Vector3 = seat.affine_inverse()*(seat.origin+near)
	arrows.along([-2,-1,0,1].map(func(step):return frame*_pose(guided,sid,state.wound+step*APART/TURNS)*spot),game.camera.global_position,HEAD)

# ------------------------------------------------------------------ save
func capture() -> Dictionary:
	var saved := {}
	# Pressed down and still under the finger it works: a load lets go of it.
	for id in plugs:saved[id] = {"wound":plugs[id].wound,"made":DONE.duplicate() if plugs[id].has("top") else plugs[id].made.duplicate()}
	return saved

func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid fuel plug state."]
	if not data is Dictionary or data.size() != plugs.size():return bad
	var model: AssemblyModel = game.model if candidate == null else candidate
	for id in plugs:
		var state: Variant = data.get(id)
		if not state is Dictionary or not state.get("wound") is float or not state.get("made") is Dictionary:return bad
		if not is_finite(state.wound) or state.wound < 0.0 or state.wound > 1.0:return bad
		if state.wound > 0.0 and str(model.assemblies[id].slots[plugs[id].spec.ring]).is_empty():return bad
		if state.made not in [{},{"screw":true},DONE] or state.made.has("screw") != (state.wound == 1.0):return bad
	return []

func apply(data: Dictionary) -> void:
	for id in plugs:
		plugs[id].merge({"wound":data[id].wound,"open":0.0,"made":data[id].made.duplicate(),"pressed":false},true)
		plugs[id].erase("top")
		_show(id)
