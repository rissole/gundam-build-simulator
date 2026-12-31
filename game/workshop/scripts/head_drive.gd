extends WorkshopEquipment
const Motion = preload("res://scripts/hand_motion.gd")
## Shared drawer, moving seats, controls and shelf for small bench assemblies.
var build_id: String
var labels: Dictionary
const Target = preload("res://scripts/rig_target.gd")
const Core = preload("res://scripts/core_parts.gd")
var made := {}
var triggers := {}
var seats := {}
var amount := 0.0
var grip := ""
var winding: RefCounted
var arrows: Node3D
var head: MeshInstance3D
const Names = preload("res://scripts/player_names.gd")


func setup_drive(workshop: Node, source := Core.EYE) -> void:
	game = workshop
	if not game.model.assemblies.has(build_id):return
	game.model.changed.connect(_unpack)
	triggers = game.runtime.definition(build_id).get("triggers",{})
	var data := Core.data(source)
	for sid in game.runtime.definition(build_id).slots:
		seats.get_or_add(data.sources[sid].family,[]).append(sid)
		game.runtime.mounted_poses[build_id+"."+sid] = pose.bind(sid)
	winding = preload("res://scripts/nut_wind.gd").new(game)
	arrows = Target.new(game.runtime)
	add_child(arrows)
	arrows.material.render_priority = 11
	arrows.material.set_shader_parameter("dim_alpha",.95)
	head = preload("res://scripts/way_arrows.gd").arrowhead()
	add_child(head)

func _unpack() -> void:
	if game.model.assemblies[build_id].location == "loose" and game.model.bare_piece(build_id):return
	if _mesh(game.runtime.definition(build_id).root_slot)==null:
		game.components.draw_root(build_id)
		game.refresh_assembly_collision(build_id)
	if game.model.changed.is_connected(_unpack):game.model.changed.disconnect(_unpack)

func pending() -> String:
	for key in triggers:
		if not made.has(key):
			return key if not str(game.model.assemblies[build_id].slots[triggers[key]]).is_empty() else ""
	return ""

func _on_stand() -> bool:
	return not triggers.is_empty() and str(game.model.assemblies[build_id].location).begins_with("station:")

func _mesh(sid: String) -> MeshInstance3D:
	for child in game.runtime.node(build_id).get_children():
		if child is MeshInstance3D and child.get_meta("slot_id","") == sid:return child
	return null

func _rotate(frame: Transform3D, point: Vector3, axis: Vector3, angle: float) -> Transform3D:
	return frame.translated(-point).rotated(axis,angle).translated(point)

func pose(sid: String) -> Transform3D:
	return game.runtime.local_slot_pose(build_id,sid,false)

func show_motion() -> void:
	for node in game.runtime.node(build_id).get_children():
		var sid: String = node.get_meta("slot_id","")
		if node is MeshInstance3D and not sid.is_empty():node.transform = pose(sid)
	game.refresh_assembly_collision(build_id)

func control_entry(node: Node3D, action: String, label: String, radius: float, extra: Dictionary = {}) -> Dictionary:
	var entry := super(node,action,label,radius,extra)
	entry.guide_grip = entry.get("input")=="drag"
	return entry

func direction(_cmd: String) -> Vector3:
	return Vector3.ZERO

func screen_axis(cmd: String) -> Vector2:
	var up: Vector3 = game.runtime.node(build_id).global_basis*direction(cmd)
	var view: Basis = game.camera.global_basis
	var axis := Vector2(up.dot(view.x),-up.dot(view.y))
	return axis.normalized() if axis.length()>.2 else Vector2.DOWN

func drag(action: String, motion: Vector2, reset := false) -> void:
	if reset or not action_error(action).is_empty():return
	var cmd := pending()
	if grip.is_empty():
		grip = cmd
		winding.take(cmd)
	if direction(cmd)!=Vector3.ZERO:
		amount = Motion.slide(Motion.ROWS.head_slide,amount,motion,screen_axis(cmd))
	else:winding.move(motion)
	show_motion()

func winding_sign(_cmd: String) -> float:return 1.0

func turns_needed(_cmd: String) -> float:return 1.0

func handle_grip(delta: float) -> void:
	# Physics can advance more than once between rendered frames. The
	# first mouse motion must start from the same projection as the cue.
	if grip.is_empty():
		refresh_ghost()
		return
	if game.desktop_input.dragged().get("controller") != self:
		var cmd := grip
		grip = ""
		winding.let_go()
		released(cmd)
		return
	if direction(grip)==Vector3.ZERO:
		var entries := controls()
		if entries.is_empty():return
		amount = clampf(amount+winding_sign(grip)*winding.turns(delta,entries[0].point)/turns_needed(grip),0,1)
		show_motion()
	refresh_ghost()

func released(cmd: String) -> void:
	if amount>=1:work(build_id,cmd)

func work(_id: String, command: String) -> void:
	made[command] = true
	amount = 0
	show_motion()
	arrows.clear()
	game.model.changed.emit()

func can_carry() -> bool:return pending()=="shelve" or made.has("shelve")
func is_running() -> bool:return false

func placement_error(owner: String, _sid: String) -> String:
	if owner != build_id or pending().is_empty():return ""
	return ask(pending()+":"+build_id,labels[pending()])

func busy_reason(subject: String) -> String:
	if subject!="build:"+build_id or not _on_stand() or can_carry() or game.model.bare_piece(build_id):return ""
	if is_running():return Refusal.MOVING
	if game.model.hands_occupied():return Refusal.HANDS_FULL
	if not pending().is_empty():return ask(pending()+":"+build_id,labels[pending()])
	for sid in game.runtime.definition(build_id).slots:
		if game.model.assemblies[build_id].slots[sid].is_empty():
			var kind: String = game.model.slot_definition(build_id,sid).accepts
			return "Fit the "+Names.brief(Names.part(game.model,kind))
	return ""

func manual_commands() -> Array:return labels.keys()
func command_label(action: String, _task: String = "") -> String:return labels.get(action,"")
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}
func manual_state() -> Dictionary:return {"done":",".join(made.keys())}
func manual_proves(condition: Dictionary) -> bool:return condition.get("owner")==build_id and made.has(condition.get("turned",""))
func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	return controls() if objective.command == pending() and not game.model.hands_occupied() else []

# Camera motion and R turns do not change the manual or send a drag.
func _process(_delta: float) -> void:
	if arrows!=null and (arrows.visible or _on_stand()):refresh_ghost()

func refresh_ghost() -> void:
	if arrows == null:return
	var guide = game.get("manual_control_guidance")
	if guide==null or guide.get("machine")!=self or game.desktop_input.world_blocked():
		arrows.clear()
		return
	var entries := controls()
	if pending() in ["run","shelve"] or entries.is_empty() or not action_error(entries[0].action).is_empty():
		arrows.clear()
		return
	if grip.is_empty() and not game.targeting.control_accessible(entries[0]):
		# Withdraw the previous frame's tint as soon as the hand loses
		# access, even when two physics ticks precede the next draw.
		if guide.visible_controls.has(entries[0].node):guide.clear()
		arrows.clear()
		return
	var cmd := pending()
	var linear := direction(cmd)!=Vector3.ZERO
	var axis := screen_axis(cmd)
	var at: Vector3 = entries[0].point
	var view: Basis = game.camera.global_basis
	# Keep the chevrons legible against a lit housing and leave the
	# centre bare for the smallest grip. Scale up only at bench distance.
	var pixels: float = game.camera.unproject_position(at).distance_to(game.camera.unproject_position(at+view.x*.02))
	var size := clampf(16.0/maxf(pixels,1.0),1.0,2.5)
	var parts := []
	for i in 3:
		var a := (-.7+.7*i)*winding_sign(cmd)
		var way := Vector3(axis.x,-axis.y,0) if linear else Vector3.RIGHT.rotated(Vector3.FORWARD,a)*winding_sign(cmd)
		var offset := way*(.029+.024*i) if linear else Vector3.UP.rotated(Vector3.FORWARD,a)*.053
		var basis := Basis(way,Vector3.BACK,way.cross(Vector3.BACK)).scaled(Vector3.ONE*.29*size)
		parts.append({"node":head,"pose":Transform3D(view*basis,at+view*offset*size)})
	arrows.show_parts(parts,cmd)
	Target.show_ready(arrows.material,amount>=1)
	arrows.material.set_shader_parameter("bright_alpha",1.0)
	arrows.material.set_shader_parameter("brightness",1.65)

func stored() -> bool:
	if not can_carry() or game.model.assemblies[build_id].location!="loose":return false
	var deck: Node3D = game.components.finished_rest(build_id)
	if deck==null:return false
	var at: Vector3 = deck.to_local(game.bodies[build_id].global_position)
	var level := deck.to_local(game.components.home_pose(build_id).origin).y
	return absf(at.x)<.55 and absf(at.z)<.17 and absf(at.y-level)<.02
