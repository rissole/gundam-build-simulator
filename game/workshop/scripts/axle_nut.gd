extends WorkshopEquipment
## The heavy nut of a booster axle, on the axle block (tools/author_thrust.py). E held and the mouse
## circled, it spins down its thread and keeps some of its swing while the hand is on it. When it
## meets the thrust ring it takes that and the side plate down with it, onto the cone. Once the first
## axle is made by hand, a finished one is offered for the second while it stands bare.
const EquipmentButton = preload("res://scripts/equipment_button.gd")
const RigTarget = preload("res://scripts/rig_target.gd")
const WayArrows = preload("res://scripts/way_arrows.gd")
const NutWind = preload("res://scripts/nut_wind.gd")
const FinishedCopy = preload("res://scripts/finished_copy.gd")
const FIRST := "booster_axle_1"
const SECOND := "booster_axle_2"
const START := "booster_axle_3"
const ENGINE := "booster_engine_2"
const INNER := {"plug":"booster_fuel_plug_2","axle_3":START,"axle_4":"booster_axle_4","pump":"booster_pump_2","chamber":"booster_chamber_2"}
const LABELS = {"engine_swap":"Swap in the finished engine","spin":"Spin the axle nut down","swap":"Swap in the finished axle"}
const UNSPUN := "Spin the axle nut down"
const FINISH := "Finish the axle"
const DONE := {"spin":true}
## Metres: the plate stands this far up the cone until the nut draws it home, and the nut has this far
## to go before it meets the ring.
const PROUD := .006
const FREE := .040
## Turns down to the ring, and with the plate from there.
const TURNS := 5.0
const DRAWN := 1.0
## Turns a second lost each second by a nut the hand has stopped pushing, and the most it keeps.
const DRAG := 1.6
const SWING := 2.5
## Where the nut is taken hold of, and the arrowheads round its rim.
const RIM := .138
const ABOVE := .021
const AROUND := .155
const HEAD := .8
## Turns between two arrowheads.
const APART := .07
var axles := {}
var ghost: RigTarget
var arrows: WayArrows
var grip: NutWind
## Turns a second of the nut in hand.
var swing := 0.0
var guided := ""

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "axle_nut"
	grip = NutWind.new(game)
	ghost = RigTarget.new(game.runtime)
	ghost.name = "NutTarget"
	add_child(ghost)
	arrows = WayArrows.new()
	add_child(arrows)
	arrows.setup(game.runtime)
	for id in [FIRST,SECOND,START,INNER.axle_4]:
		if not game.model.assemblies.has(id):continue
		var spec: Dictionary = game.runtime.definition(id).axle
		axles[id] = {"spec":spec,"wound":0.0,"made":{}}
		for sid in [spec.plate,spec.ring,spec.nut]:game.runtime.mounted_poses[id+"."+sid] = _pose.bind(id,sid)

## How far the nut still stands off its seat after so much of its way.
static func height(wound: float) -> float:
	var free := TURNS/(TURNS+DRAWN)
	return PROUD+FREE*(1.0-wound/free) if wound < free else PROUD*(1.0-wound)/(1.0-free)

## The axle stands on its tongue: up is against its own first axis.
func _pose(id: String, sid: String, wound := INF) -> Transform3D:
	var way: float = axles[id].wound if wound == INF else wound
	var seat: Transform3D = game.runtime.local_slot_pose(id,sid,false)
	var up := height(way)
	if sid != axles[id].spec.nut:return seat.translated(Vector3.LEFT*minf(up,PROUD))
	return Transform3D(Basis(Vector3.LEFT,(1.0-way)*(TURNS+DRAWN)*TAU)*seat.basis,seat.origin+Vector3.LEFT*up)

func _filled(id: String, sid: String) -> bool:return not str(game.model.assemblies[id].slots[sid]).is_empty()

func _mesh(id: String, sid: String) -> MeshInstance3D:
	for child in game.runtime.node(id).get_children():
		if child is MeshInstance3D and child.get_meta("slot_id","") == sid:return child
	return null

func _show(id: String) -> void:
	for sid in [axles[id].spec.plate,axles[id].spec.ring,axles[id].spec.nut]:
		var mesh := _mesh(id,sid)
		if mesh != null:mesh.transform = _pose(id,sid)

func _on_block(id: String) -> bool:return str(game.model.assemblies[id].location).begins_with("station:")
func _can_spin(id: String) -> bool:return axles.has(id) and not axles[id].made.has("spin") and _on_block(id) and _filled(id,axles[id].spec.nut)
func finished(id: String) -> bool:return axles[id].made == DONE and game.model.milestone(id,"ready")

## The finished axle, for the second while nothing is on it.
func _offer() -> bool:return axles.has(SECOND) and _on_block(SECOND) and game.model.bare_piece(SECOND) and finished(FIRST)

## What is taken hold of: the nut's rim towards the player.
func _spot(id: String) -> Vector3:
	var frame: Transform3D = game.runtime.node(id).global_transform
	var middle: Vector3 = frame*_pose(id,axles[id].spec.nut).origin
	var up: Vector3 = -frame.basis.x.normalized()
	return middle+(game.camera.global_position-middle).slide(up).normalized()*RIM+up*ABOVE

func _engine_offer() -> bool:
	if not axles.has(START) or not _on_block(START) or not game.model.bare_piece(START):return false
	return game.model.assemblies[ENGINE].location == "support:plate_rack_3" and game.model.milestone("booster_engine_1","ready") and game.model.assemblies[INNER.chamber].location == "support:chamber_bed_over_2"

func _engine_copy() -> RefCounted:
	var copy := FinishedCopy.new(game)
	copy.racked = ["BP-212__002"]
	return copy

func _engine_error() -> String:
	if not _engine_offer():return Refusal.FITTED
	var cart: Node = game.equipment.get_equipment("engine_cart")
	if cart.engine != ENGINE or cart.way != 1.0:return Refusal.MOVING if cart.blocked_reason.is_empty() else cart.blocked_reason
	if game.model.hands_occupied():return Refusal.HANDS_FULL
	if game.model.items["BP-212__002"].location != "support:plate_rack_4":return "Base plate missing"
	return _engine_copy().shortage(ENGINE,INNER.values(),true)

func _swap_engine() -> String:
	var copy := _engine_copy()
	var error: String = copy.exchange([ENGINE]+INNER.values(),func():
		var model: AssemblyModel = game.model
		model.assemblies[ENGINE].location = "support:engine_cart_2"
		for sid in INNER:
			var child: String = INNER[sid]
			copy.fill(child)
			copy.fill(ENGINE)
			var supported: bool = model.slot_definition(ENGINE,sid).get("support_required",false)
			model.assemblies[child].location = "support:crane_rigging" if supported else "held"
			var result: Dictionary = model.install_supported(ENGINE,sid,child,"crane_rigging") if supported else model.install(ENGINE,sid,child)
			if not result.ok:return str(result.error)
		game.equipment.get_equipment("engine_frame").work(INNER.chamber,"screws")
		return copy.fill(ENGINE))
	if not error.is_empty():return error
	game.equipment.get_equipment("engine_cart").settle()
	for child in INNER.values():game.mount_build(child)
	game.refresh_assembly_collision(ENGINE)
	return ""

func _swap_point(id := SECOND) -> Vector3:
	var frame: Transform3D = game.runtime.node(id).global_transform
	var up: Vector3 = -frame.basis.x.normalized()
	return frame.origin+(game.camera.global_position-frame.origin).slide(up).normalized()*.148

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if _engine_offer():
		var axle: Node3D = game.assembly_node(START)
		result.append(control_entry(axle,"engine_swap","Finished engine",.12,{"verb":"Swap","allowed":[axle],"on_build":START,"on_work":true,"point":_swap_point(START)}))
	if _offer():
		var axle: Node3D = game.assembly_node(SECOND)
		result.append(control_entry(axle,"swap:"+SECOND,"Finished axle",.12,{"verb":"Swap","allowed":[axle],"on_build":SECOND,"on_work":true,"point":_swap_point()}))
	for id in axles:
		var nut := _mesh(id,axles[id].spec.nut) if _can_spin(id) else null
		if nut == null:continue
		if not nut.has_meta("hold_handler"):EquipmentButton.set_hold_handler(nut,_hold.bind(id))
		result.append(control_entry(nut,"spin:"+id,"Axle nut",.06,{"verb":"Spin","input":"spin","drag_target":self,"allowed":[game.assembly_node(id)],
			"on_build":id,"on_work":true,"point":_spot(id)}))
	return result

func action_error(action: String) -> String:
	if action == "engine_swap":return _engine_error()
	if action.begins_with("swap:"):return FinishedCopy.new(game).shortage(SECOND,[],true) if _offer() else "Finish the first axle"
	if not _can_spin(action.get_slice(":",1)):return Refusal.FITTED
	return Refusal.HANDS_FULL if game.model.hands_occupied() else ""

func request(action: String) -> String:
	var error := action_error(action)
	if error.is_empty() and action == "engine_swap":return _swap_engine()
	if error.is_empty() and action.begins_with("swap:"):
		var copy: RefCounted = FinishedCopy.new(game)
		error = copy.exchange([SECOND],func():
			copy.empty_hands()
			return copy.fill(SECOND))
	return error

## Its screws bear on the ring only once the nut is down.
func placement_error(id: String, sid: String) -> String:
	return ask("spin:"+id,UNSPUN) if axles.has(id) and sid in axles[id].spec.screws and _can_spin(id) else ""

## Half made it stays on the block, and finished it is the crane's.
func busy_reason(subject: String) -> String:
	var id := subject.trim_prefix("build:")
	return FINISH if axles.has(id) and _on_block(id) and not game.model.bare_piece(id) and not finished(id) else ""

func drag(_action: String, motion: Vector2, _reset := false) -> void:grip.move(motion)

func _hold(on: bool, delta: float, id: String) -> void:
	if not on:
		if grip.held == id:grip.let_go()
		swing = 0.0
		return
	if grip.held.is_empty():
		if not action_error("spin:"+id).is_empty():return
		grip.take(id)
	if grip.held != id or grip.spent:return
	if game.camera.global_position.distance_to(_spot(id)) > float(game.REACH)+.2:grip.finish();return
	var turned: float = grip.turns(delta,game.runtime.node(id).global_transform*_pose(id,axles[id].spec.nut).origin)
	var state: Dictionary = axles[id]
	# Free on its thread it swings on; with the plate to pull it goes only as far as it is turned.
	if state.wound < TURNS/(TURNS+DRAWN):
		swing = turned/maxf(delta,.001) if turned < 0.0 else clampf(maxf(turned/maxf(delta,.001),swing-DRAG*delta),0.0,maxf(SWING,turned/maxf(delta,.001)))
		turned = swing*delta
	else:swing = 0.0
	if turned == 0.0:return
	state.wound = clampf(state.wound+turned/(TURNS+DRAWN),0.0,1.0)
	_show(id)
	if state.wound == 1.0:
		state.made.spin = true
		grip.finish()

func physics(_delta: float) -> void:
	if not game.paused and not guided.is_empty():_target()

func supplied(id: String, sid: String) -> void:
	if axles.has(id) and sid == axles[id].spec.nut:work(id)

## The nut as the hand leaves it, for supplied work and the walks.
func work(id: String, _command := "spin") -> void:
	axles[id].wound = 1.0
	axles[id].made = DONE.duplicate()
	_show(id)

# ------------------------------------------------------------------ manual
func manual_commands() -> Array:return LABELS.keys()
func command_label(action: String, _task: String = "") -> String:return LABELS.get(action,"")
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}
func manual_state() -> Dictionary:return {"done":",".join(axles.keys().filter(func(id):return axles[id].made.has("spin")))}
func manual_proves(condition: Dictionary) -> bool:
	var id := str(condition.get("owner",""))
	return axles.has(id) and axles[id].made.has(str(condition.get("turned","")))

func _entries(action: String) -> Array[Dictionary]:return controls().filter(func(entry):return entry.action == action)
func way_controls(way: Array) -> Array[Dictionary]:return _entries(str(way[0]))

## The finished axle is lit, and arrowed to, until the page's first piece is in hand or its pocket picked: then that
## piece's place is. What only lies in another pocket (left from the first axle) doesn't hide it.
func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	if objective.op == "fit":
		var id := START if objective.command == "engine_swap" else SECOND
		var offer := "engine_swap" if id == START else "swap:"+SECOND
		if not action_error(offer).is_empty() or objective.slots.any(func(sid):return game.model.slot_definition(id,sid).accepts in kinds_in_hand()):return []
		var offered := _entries(offer)
		for entry in offered:entry.leads = true
		return offered
	var action: String = "spin:"+str(game.manual_progress.tracked().get("owner",""))
	return _entries(action) if action_error(action).is_empty() else ([] as Array[Dictionary])

func _manual_refusal(objective: Dictionary) -> String:
	return action_error("spin:"+str(game.manual_progress.tracked().get("owner",""))) if objective.op == "operate" else ""

func refresh_ghost() -> void:
	var guide = game.get("manual_control_guidance")
	var id := str(game.manual_progress.tracked().get("owner",""))
	guided = id if guide is Object and guide.get("machine") == self and guide.objective.get("command","") == "spin" and axles.has(id) else ""
	_target()

## The nut down on its seat, green once it is there, and the way round to it.
func _target() -> void:
	if guided.is_empty() or not (_can_spin(guided) or grip.held == guided):
		ghost.clear()
		arrows.clear()
		return
	var state: Dictionary = axles[guided]
	var nut: String = state.spec.nut
	var frame: Transform3D = game.runtime.node(guided).global_transform
	ghost.show_parts([{"node":_mesh(guided,nut),"pose":frame*_pose(guided,nut,1.0)}],guided)
	RigTarget.show_ready(ghost.material,state.wound == 1.0)
	if grip.held == guided:arrows.clear();return
	# The way of the spot nearest the player, by the nut's own motion.
	var now := _pose(guided,nut)
	var up: Vector3 = -frame.basis.x.normalized()
	var spot: Vector3 = (frame*now).affine_inverse()*(frame*now.origin+(game.camera.global_position-frame*now.origin).slide(up).normalized()*AROUND+up*ABOVE)
	arrows.along([-2,-1,0,1].map(func(step):return frame*_pose(guided,nut,state.wound+step*APART/(TURNS+DRAWN))*spot),game.camera.global_position,HEAD)

# ------------------------------------------------------------------ save
func capture() -> Dictionary:
	var saved := {}
	for id in axles:saved[id] = {"wound":axles[id].wound,"made":axles[id].made.duplicate()}
	return saved

func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid axle nut state."]
	if not data is Dictionary or data.size() != axles.size():return bad
	var model: AssemblyModel = game.model if candidate == null else candidate
	for id in axles:
		var state: Variant = data.get(id)
		if not state is Dictionary or not state.get("wound") is float or not state.get("made") is Dictionary:return bad
		if not is_finite(state.wound) or state.wound < 0.0 or state.wound > 1.0:return bad
		if state.wound > 0.0 and str(model.assemblies[id].slots[axles[id].spec.nut]).is_empty():return bad
		if state.made not in [{},DONE] or state.made.has("spin") != (state.wound == 1.0):return bad
		if state.wound < 1.0 and axles[id].spec.screws.any(func(sid):return not str(model.assemblies[id].slots[sid]).is_empty()):return bad
	return []

func apply(data: Dictionary) -> void:
	for id in axles:
		axles[id].merge({"wound":data[id].wound,"made":data[id].made.duplicate()},true)
		_show(id)
