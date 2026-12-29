extends WorkshopEquipment
## Hand work on the seat. Commands belong to a specific fitted piece. Removing
## that piece also removes its test or stroke, even when a copy replaces it.
const Target = preload("res://scripts/rig_target.gd")
const Kit = preload("res://scripts/rig_kit.gd")
var moves := {}
var done := {}
var ghost: Target
var mallet: MeshInstance3D
var held := ""
var amount := 0.0
var heading := INF
var grip_angle := 0.0
var refused := false
var last_stroke := ""

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "seat_work"
	ghost = Target.new(game.runtime)
	add_child(ghost)
	for id in game.model.assemblies:
		var d: Dictionary = game.runtime.definition(id)
		for key in d.get("hand_moves",{}):
			moves[key] = d.hand_moves[key].duplicate()
			moves[key].build = id
	if not moves.is_empty():
		mallet = Kit.add(self,"mallet","Mallet")
		mallet.hide()
		game.model.changed.connect(_prune)

func _prune() -> void:
	last_stroke = ""
	for key in done.keys():
		if _piece(key)!=done[key]:done.erase(key)

func _piece(key: String) -> String:
	var move: Dictionary = moves[key]
	return game.model.assemblies[move.build].slots[move.sid]

func _active() -> String:
	var guide = game.get("manual_control_guidance")
	if guide == null or guide.machine != self:return ""
	var key := str(guide.objective.get("command",""))
	if not moves.has(key) or done.has(key) or _piece(key).is_empty():return ""
	if not game.model.assemblies[moves[key].build].location.begins_with("station:"):return ""
	return key

func _mesh(id: String, sid: String) -> MeshInstance3D:
	for node in game.runtime.node(id).get_children():
		if node is MeshInstance3D and node.get_meta("slot_id","")==sid:return node
	return null

func controls() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var key := _active()
	if key.is_empty():return out
	var move: Dictionary = moves[key]
	var node := _mesh(move.build,move.sid)
	if node == null:return out
	var at := node.global_transform*node.mesh.get_aabb().get_center()
	if move.action=="tap":at += node.global_basis.y*.014
	if move.action in ["slow","jerk"]:at += node.global_basis.y*.13
	var label: String = game.model.definitions.parts[game.model.items[_piece(key)].kind].short_title
	var spin: bool = move.action in ["wind","thread","quarter"]
	if spin:preload("res://scripts/equipment_button.gd").set_hold_handler(node,_circle.bind(key,node))
	elif node.has_meta("hold_handler"):node.remove_meta("hold_handler")
	var verb: String = {"slow":"Pull","quarter":"Circle","thread":"Circle","wind":"Circle"}.get(move.action,str(move.action).capitalize())
	out.append(control_entry(node,key,label,.055,{"point":at,"on_work":true,"on_build":move.build,
		"input":"spin" if spin else "drag","allowed":[game.assembly_node(move.build)],"verb":verb,"drag_verb":verb}))
	return out

func _circle(pressed: bool, delta: float, key: String, node: Node3D) -> void:
	if not pressed or _active()!=key:
		game.hud.show_grip(Vector2(-1,-1))
		return
	grip_angle = grip_angle+delta*TAU/1.5 if heading==INF else heading
	game.hud.show_grip(game.camera.unproject_position(node.global_position)+Vector2.UP.rotated(grip_angle)*26)

func action_error(action: String) -> String:
	return "" if action == _active() else "Finish the step"

func drag(key: String, motion: Vector2, reset := false) -> void:
	if reset or key != _active():return
	held = key
	var move: Dictionary = moves[key]
	match move.action:
		"wind","quarter","thread":
			if motion.length()<2:return
			if heading != INF:
				var angle := wrapf(motion.angle()-heading,-PI,PI)
				if absf(angle)<2.1:amount += angle/(PI/2 if move.action=="quarter" else TAU)
			heading = motion.angle()
		"lift":amount -= motion.y/65
		"push":amount -= motion.y/170
		"stretch":amount += motion.x/125.0
		"tap":amount += motion.y/55.0
		"slow","jerk":
			var fast := -motion.y>=24
			if fast and move.action=="slow":refused = true
			if move.action=="jerk":
				if fast:amount = 1.0
			elif not refused:amount -= motion.y/105.0
	amount = clampf(amount,0,1)
	_present(key,amount)

func _pose(move: Dictionary, t: float) -> Transform3D:
	var pose: Transform3D = game.runtime.local_slot_pose(move.build,move.sid,false)
	match move.action:
		"stretch":
			var scale_x := lerpf(.55,1,t)
			pose.basis.x *= scale_x
			pose.origin.x -= (1-scale_x)*.225
		"tap":pose.origin.x += signf(pose.origin.x)*.027*(1-t)
		"slow","jerk":
			var length := (.115 if move.action=="slow" else .008)*t
			pose.basis.y *= 1+length/.31
			pose.origin.y += length/2
		"thread":
			pose.basis = Basis(Vector3.UP,t*TAU)*pose.basis
			pose.origin.y += (1-t)*.014
		"lift","push":
			pose.origin += _slide(move.action,t,true)
		"wind":
			# The loose length shortens onto the turning spool.
			pose.basis.y *= 1+.55*(1-t)
			pose.origin.y += .085*(1-t)
		"quarter":
			pose.basis = Basis(Vector3.RIGHT,(t-1)*PI/2)*pose.basis
	return pose

## The five holes are 20 mm apart. Lift the pin clear between holes and
## let the spring drop it at each detent. Return to the middle for assembly.
func _slide(action: String, t: float, raised: bool) -> Vector3:
	var travel := t*4 if action=="push" else 0.0
	var high := t if action=="lift" else smoothstep(.03,.18,absf(travel-roundf(travel)))
	if action=="push" and travel<.5:high = 1.0
	return Vector3(0,.018*high if raised else 0,(floorf(travel)+smoothstep(.15,.85,fmod(travel,1))-2)*.02)

func _travel(action: String, t: float, reset := false) -> void:
	for sid in game.runtime.definition("pilot_seat").travelling:
		var part := _mesh("pilot_seat",sid)
		if part==null:continue
		var pose: Transform3D = game.runtime.local_slot_pose("pilot_seat",sid,false)
		if not reset:
			var raised: bool = sid.begins_with("CH-704") or sid.begins_with("CH-707") or sid.begins_with("P-")
			pose.origin += _slide(action,t,raised)
		part.transform = pose

func _present(key: String, t: float) -> void:
	var move: Dictionary = moves[key]
	var node := _mesh(move.build,move.sid)
	if node==null:return
	node.transform = _pose(move,t)
	if move.action in ["lift","push"]:_travel(move.action,t)
	if move.action=="tap":
		mallet.visible = true
		mallet.global_transform = Transform3D(Basis(Vector3.RIGHT,.8*(1-t)),node.global_position+Vector3.UP*.08*(1-t))
	if move.action in ["slow","jerk","wind"]:
		for sid in ["CH-723__001","CH-725__001","CH-726__001"]:
			var other := _mesh(move.build,sid)
			if other==null:continue
			var rest: Transform3D = game.runtime.local_slot_pose(move.build,sid,false)
			var spin := (.34*t if move.action=="jerk" else 0.0) if sid=="CH-726__001" else (0.0 if move.action=="jerk" else t*TAU)
			rest.basis = Basis(Vector3.RIGHT,spin)*rest.basis
			other.transform = rest
	ghost.show_parts([{"node":node,"pose":_pose(move,1)}],key)
	ghost.global_transform = game.runtime.node(move.build).global_transform
	Target.show_ready(ghost.material,t>=1)

func physics(_delta: float) -> void:
	if moves.is_empty() or game.paused:return
	var key := _active()
	if not held.is_empty() and (key!=held or game.desktop_input.dragged().get("controller")!=self):
		var move: Dictionary = moves[held]
		var success := key==held and amount>=1
		if key==held:
			_present(held,0 if move.action in ["slow","jerk"] else 1)
			if success:
				work(move.build,held)
				last_stroke = held
			elif move.action in ["slow","jerk"]:game.hud.toast("Pull slowly" if move.action=="slow" else "Jerk the belt")
		held = ""
		heading = INF
		amount = 0
		refused = false
		key = _active()
	mallet.hide()
	if key.is_empty():ghost.clear()
	else:_present(key,amount)

func work(_id: String, key: String) -> void:
	done[key] = _piece(key)
	if moves[key].action=="push":_travel("push",0,true)

func manual_commands() -> Array:return moves.keys()
func command_label(key: String, _task: String = "") -> String:return moves[key].label
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}
func manual_state() -> Dictionary:return {"done":",".join(done.keys())}
func manual_proves(condition: Dictionary) -> bool:return done.has(condition.get("turned",""))
func manual_control_entries(_objective: Dictionary) -> Array[Dictionary]:return controls()
func manual_target(_objective: Dictionary) -> Variant:return ghost.bounds() if ghost.visible else null
func refresh_ghost() -> void:
	var key := _active()
	if key.is_empty():ghost.clear()
	else:_present(key,amount)

## Only the last hand movement can be reversed, before the next part moves.
func undo_stroke() -> void:
	if last_stroke.is_empty() or not done.has(last_stroke):return
	done.erase(last_stroke)
	last_stroke = ""
	game.manual_progress.mark_dirty()

func capture() -> Dictionary:return {"strokes":done.duplicate(),"last":last_stroke}
func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid seat progress"]
	if not data is Dictionary or not data.get("strokes") is Dictionary:return bad
	if data.get("last","")!="" and not data.strokes.has(data.last):return bad
	var model: AssemblyModel = game.model if candidate==null else candidate
	for key in data.strokes:
		if not moves.has(key) or data.strokes[key]=="" or model.assemblies[moves[key].build].slots[moves[key].sid]!=data.strokes[key]:return bad
	return []
func apply(data: Dictionary) -> void:
	done = data.strokes.duplicate()
	last_stroke = data.last
	amount = 0
	held = ""
	heading = INF
	refused = false
