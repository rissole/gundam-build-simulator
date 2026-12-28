class_name EquipmentRegistry
extends RefCounted
## Workshop equipment in interaction order. Every aggregate visits that order,
## so the first registered answer wins. It also carries the player, and the
## load in their hands, with whatever moving body they stand on.
const Codec = preload("res://scripts/pose_codec.gd")
const Sweep = preload("res://scripts/motion_sweep.gd")
const Motion = preload("res://scripts/equipment_motion.gd")
const Objectives = preload("res://scripts/manual_objectives.gd")
const Names = preload("res://scripts/player_names.gd")
const Refusal = preload("res://scripts/refusal.gd")
var _deck_cargo = preload("res://scripts/loose_deck_cargo.gd").new()
## How far above a deck a jumping player still counts as riding it. A full jump
## (JUMP_SPEED 5.2 m/s against 14 m/s² gravity) peaks at 0.97 m; dropping the rider
## any lower would make their own lift see them as an intruder and hold mid-shaft.
const RIDE_HOP = 1.05
var _items: Array = []
## The workshop, for slot state gates; the first registered machine supplies it.
var game: Node
## Slot state gates by machine id: [{owner, slot, condition}], rebuilt only
## when the model's definitions or assembly set change.
var _gates: Variant = null
var _gates_key: Array = []
## Lookup by equipment_id; get_equipment() is called from many per-frame paths.
var _by_id: Dictionary = {}
## Each machine's capture at its most recent stop (or first tick). A save uses it
## for a machine that is still moving, so motion is never saved halfway.
var _rest: Dictionary = {}
var _was_moving: Dictionary = {}
## Each machine's blocked_reason after the last tick, to toast a new hold once.
var _held: Dictionary = {}
## Where the player last stood with nothing under them moving. A save taken mid-ride
## uses it: that is the deck at the stop the ride left, where the machine reloads.
var steady_player: Variant = null
## Each machine's manual state after the last tick; a difference means an arrival,
## a pin or a connector changed, so the manual recomputes once instead of polling.
signal manual_state_changed
var _manual_states: Dictionary = {}

## Pickup targeting shares its contour with the first waiting loose obstacle.
func obstruction_target() -> Node3D:
	for equipment in all():
		var hit: Dictionary = equipment.motion_obstruction
		if equipment.get("moving") != true or hit.get("kind","") != "part":continue
		var body = hit.get("collider")
		if is_instance_valid(body):return body as Node3D
	return null

func register(equipment: Node) -> void:
	if get_equipment(equipment.equipment_id) != null:
		push_error("Duplicate equipment: "+equipment.equipment_id)
		return
	if game == null:game = equipment.get("game")
	_items.append(equipment)
	_by_id[equipment.equipment_id] = equipment

func get_equipment(id: String) -> Node:
	var equipment: Variant = _by_id.get(id)
	if equipment == null:return null
	if is_instance_valid(equipment):return equipment
	_by_id.erase(id)
	return null

func all() -> Array:
	if not _items.all(func(equipment):return is_instance_valid(equipment)):
		_items = _items.filter(func(equipment):return is_instance_valid(equipment))
		for id in _by_id.keys():
			if not is_instance_valid(_by_id[id]):_by_id.erase(id)
	return _items.duplicate()

func ids() -> Array:
	return all().map(func(equipment):return equipment.equipment_id)

func _detect_manual_changes(items: Array) -> void:
	var changed := false
	for equipment in items:
		var state: Dictionary = equipment.manual_state()
		if state.is_empty() or _manual_states.get(equipment.equipment_id) == state:continue
		_manual_states[equipment.equipment_id] = state
		changed = true
	if changed:manual_state_changed.emit()

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for equipment in all():result.append_array(equipment.controls())
	return result

func physics(delta: float) -> void:
	var items = all()
	var game: Node = items[0].game if not items.is_empty() else null
	_deck_cargo.refresh(game,items)
	var floor = rider_floor(game)
	var before = floor.global_transform if floor != null else Transform3D.IDENTITY
	for equipment in items:
		Refusal.fresh()
		equipment.physics(delta)
	Refusal.fresh()
	_deck_cargo.move_cargo(game)
	_remember_rest(items)
	_report_holds(items,game)
	_detect_manual_changes(items)
	if game == null or not is_instance_valid(game.get("player")):return
	if floor == null or not is_instance_valid(floor):
		steady_player = game.player.global_transform
		return
	var moved = floor.global_transform*before.affine_inverse()
	if moved.is_equal_approx(Transform3D.IDENTITY):
		if not items.any(func(equipment):return equipment.get("moving") == true and equipment.carries(floor)):steady_player = game.player.global_transform
		return
	game.player.global_position = moved*game.player.global_position
	game.player.rotate_y(moved.basis.get_euler().y)
	var carried = carried_body(game)
	if carried != null:carried.global_transform = moved*carried.global_transform
	# Later queries this tick see the new poses. Jolt applies a kinematic floor's
	# pose only at the next step, so the player moves before equipment does.
	for body in [floor,game.player,carried]:
		if body != null:PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,body.global_transform)

## Only still-loose cargo is excluded; pickup/shelf transfer takes effect immediately.
func loose_passengers(equipment: Node) -> Array[CollisionObject3D]:
	return _deck_cargo.passengers(equipment.game,equipment)

## The body under the player's feet, allowing a short hop, or null.
static func rider_floor(game: Node) -> CollisionObject3D:
	if game == null:return null
	# A suspended descender just above a deck is not that deck's passenger.
	var registry = game.get("equipment")
	var rope = registry.get_equipment("rope_access") if registry!=null else null
	if rope!=null and rope.attached() and rope.hanging:return null
	var player = game.get("player") as CharacterBody3D
	if not is_instance_valid(player) or not player.is_inside_tree():return null
	var excluded: Array[RID] = [player.get_rid()]
	var carried = carried_body(game)
	if carried != null:Sweep.collect_rids(carried,excluded)
	var query = PhysicsRayQueryParameters3D.create(player.global_position+Vector3.UP*0.1,player.global_position-Vector3.UP*RIDE_HOP,PhysicsLayers.ALL,excluded)
	var hit = player.get_world_3d().direct_space_state.intersect_ray(query)
	return hit.collider as CollisionObject3D if not hit.is_empty() else null

## The component or build in the player's hands, which travels with a rider.
static func carried_body(game: Node) -> CollisionObject3D:
	if game == null:return null
	var components = game.get("components")
	if is_instance_valid(components):
		var held = components.get("held_body") as CollisionObject3D
		if is_instance_valid(held):return held
	if game.has_method("held_build"):
		var owner: String = game.held_build()
		var bodies = game.get("bodies")
		if not owner.is_empty() and bodies is Dictionary:return bodies.get(owner) as CollisionObject3D
	return null

func access_error(owner: String) -> String:
	var outer := Refusal.open()
	for equipment in all():
		Refusal.fresh()
		var error: String = equipment.access_error(owner)
		if not error.is_empty():return Refusal.close(outer,error)
	return Refusal.close(outer,"")

func placement_error(owner: String, sid: String) -> String:
	var outer := Refusal.open()
	for equipment in all():
		Refusal.fresh()
		var error: String=equipment.placement_error(owner,sid)
		if not error.is_empty():return Refusal.close(outer,error)
	return Refusal.close(outer,"")

## Slot state gates. A slot may declare `requires_state`, a manual condition
## (ManualObjectives.proves: {machine, state}, {owner, slot}, {all}, {any}),
## and `state_refusal`, one short reason. Hand placement, hand mounting, crane
## delivery into an empty slot and supplied progress refuse the slot with that
## reason while the condition fails, or while a machine it reads is moving. A
## condition under {all} may carry its own `refusal`, said while it is the first to fail.
## Gates refuse actions; they are not save invariants. A filled slot also holds
## its machines in that state (`_broken_gate`), unless the slot says
## `fitting_only`: a bolt fitted on the raised, rolled leg lets it turn back.
func slot_state_error(owner: String, sid: String) -> String:
	var outer := Refusal.open()
	return Refusal.close(outer,_slot_state_error(owner,sid))

func _slot_state_error(owner: String, sid: String) -> String:
	if game == null or not game.model.assemblies.has(owner):return ""
	var spec: Dictionary = game.model.slot_definition(owner,sid)
	var condition = spec.get("requires_state")
	if not condition is Dictionary or condition.is_empty():return ""
	var refusal: String = str(spec.get("state_refusal","Machine isn't ready"))
	var machines: Array = Objectives.machines(condition).map(get_equipment).filter(func(machine):return machine != null)
	if not machines.any(func(machine):return machine.get("moving") == true) and Objectives.proves(game,Objectives._bind(condition,owner)):return ""
	for part in condition.get("all",[condition]):
		if Objectives.proves(game,Objectives._bind(part,owner)):continue
		refusal = str(part.get("refusal",refusal))
		# What sets the state it waits for lights (WorkshopEquipment.way_controls()).
		if part.has("state"):refusal = Refusal.to(part.machine,part.state.keys().map(func(key):return "state:"+str(key)),refusal)
		break
	# The machine it waits on may first need something else done.
	var own := refusal
	for machine in machines:own = machine.gate_refusal(own,machines)
	if not own.is_empty():return own
	# No machine has anything left to do: a part is missing.
	var next: String = game.model.next_connection(owner,sid)
	return game.model.fit_first(game.model.slot_definition(owner,next)) if next != sid else refusal

## Every gated slot that holds its machines, indexed by each machine id its condition reads and by
## "slot:<owner>/<slot>" for each slot it names.
func _gate_index() -> Dictionary:
	if game == null:return {}
	var key: Array = [game.model.definitions,game.model.assemblies.size()]
	if _gates is Dictionary and is_same(_gates_key[0],key[0]) and _gates_key[1] == key[1]:return _gates
	_gates_key = key
	var index: Dictionary = {}
	for owner in game.model.assemblies:
		var slots: Dictionary = game.model.definitions.assemblies[game.model.assemblies[owner].definition].get("slots",{})
		for sid in slots:
			var condition = slots[sid].get("requires_state")
			if not condition is Dictionary or condition.is_empty() or slots[sid].get("fitting_only",false):continue
			# A shared definition's gate may name its own instance ("@self").
			condition = Objectives._bind(condition,owner)
			var keys: Array[String] = Objectives.machines(condition)
			for named in Objectives.slots(condition):keys.append("slot:"+named)
			for id in keys:
				if not index.has(id):index[id] = []
				index[id].append({"owner":owner,"slot":sid,"condition":condition})
	_gates = index
	return index

## Filled gated slots under `key` whose gate holds now but not with `states`.
func _broken_gate(key: String, states: Dictionary) -> String:
	for gate in _gate_index().get(key,[]):
		if str(game.model.assemblies[gate.owner].slots[gate.slot]).is_empty():continue
		if Objectives.proves(game,gate.condition) and not Objectives.proves(game,gate.condition,states):
			return "Held by the "+_gate_label(gate.owner,gate.slot)
	return ""

## A control may not leave a state that a filled slot's gate depends on.
## `next_state` is the part of the machine's manual_state() the control would
## change (WorkshopEquipment.action_effect); a null value means "may change".
func state_hold_error(machine: Object, next_state: Dictionary) -> String:
	if next_state.is_empty() or game == null:return ""
	var id: String = str(machine.get("equipment_id"))
	if not _gate_index().has(id):return ""
	var after: Dictionary = machine.manual_state().duplicate()
	after.merge(next_state,true)
	return _broken_gate(id,{id:after})

## A machine must not lift a seat another filled slot depends on.
func removal_gate_error(owner: String, sid: String) -> String:
	var named: String = owner+"/"+sid
	return _broken_gate("slot:"+named,{"slot:"+named:false})

## A slot's thing inside a refusal: its plain name, lower-cased as in a
## sentence, without the part number ("PV-103 · Rotary baseplate" -> "rotary
## baseplate"); a name that is a part number ("LG-200 cover") keeps its case.
func _gate_label(owner: String, sid: String) -> String:
	var spec: Dictionary = game.model.slot_definition(owner,sid)
	var label := str(spec.get("label",""))
	if label.is_empty() and spec.has("assembly"):
		var definition: Dictionary = game.model.definitions.assemblies[spec.assembly]
		label = str(definition.get("short_title",definition.get("title","")))
	if label.is_empty() and spec.has("accepts"):label = Names.part(game.model,str(spec.accepts))
	if label.is_empty():label = sid.replace("_"," ").replace("/"," ")
	return Names.brief(label)

## A control's refusal as the player meets it: the machine's own reason, then
## any slot state gate holding the machine, or a machine the control performs for.
func control_error(controller: Object, action: String, performs: Dictionary = {}) -> String:
	var outer := Refusal.open()
	return Refusal.close(outer,_control_error(controller,action,performs))

func _control_error(controller: Object, action: String, performs: Dictionary) -> String:
	var error: String = controller.action_error(action)
	if not error.is_empty():return error
	error = hold_error(controller,action)
	if error.is_empty() and not performs.is_empty():
		var other: Node = get_equipment(str(performs.get("machine","")))
		if other != null:error = hold_error(other,str(performs.get("action","")))
	return error

## Only the slot state gate's hold on one control action.
func hold_error(controller: Object, action: String) -> String:
	if not controller.has_method("action_effect") or not _gate_index().has(controller.get("equipment_id")):return ""
	return state_hold_error(controller,controller.action_effect(action))

## Gated machines' current controls (or those of `machine_ids`) that declare
## neither a state effect nor state neutrality, so a hold could not see them.
func gate_coverage_errors(machine_ids: Array = []) -> Array[String]:
	var errors: Array[String] = []
	var index := _gate_index().duplicate()
	for id in machine_ids:index[id] = true
	for equipment in all():
		for entry in equipment.controls():
			var targets: Array = [[equipment,str(entry.get("action",""))]]
			var performs = entry.get("performs",{})
			if performs is Dictionary and not performs.is_empty():targets.append([get_equipment(str(performs.get("machine",""))),str(performs.get("action",""))])
			for target in targets:
				var machine = target[0]
				if machine == null or not index.has(machine.equipment_id):continue
				if machine.action_effect(target[1]).is_empty() and not machine.neutral_action(target[1]):
					errors.append(machine.equipment_id+" control "+target[1]+" declares no state effect.")
	return errors

## Callers whose workshop may carry no registry (small test fixtures) ask here.
static func gate_error(workshop: Object, owner: String, sid: String) -> String:
	var registry = workshop.get("equipment")
	return registry.slot_state_error(owner,sid) if registry != null and registry.has_method("slot_state_error") else ""

static func control_refusal(workshop: Object, controller: Object, action: String, performs: Dictionary = {}) -> String:
	var registry = workshop.get("equipment")
	return registry.control_error(controller,action,performs) if registry != null and registry.has_method("control_error") else controller.action_error(action)

## Filled slots whose gate fails now. A development check at stage start; a
## save load only warns.
func state_gate_errors() -> Array[String]:
	var errors: Array[String] = []
	if game == null:return errors
	var seen: Dictionary = {}
	for gates in _gate_index().values():
		for gate in gates:
			var key: String = gate.owner+"/"+gate.slot
			if seen.has(key):continue
			seen[key] = true
			if str(game.model.assemblies[gate.owner].slots[gate.slot]).is_empty():continue
			if not Objectives.proves(game,gate.condition):errors.append("State gate fails for filled slot "+key+".")
	return errors

## The handling equipment's status is included for confirmation feedback.
func drop() -> Dictionary:
	for equipment in all():
		var result: Dictionary = equipment.drop()
		if result.get("handled",false):
			result["status"] = equipment.status_text()
			return result
	return {"handled":false,"error":""}

## The build to move before `build` can be worked on on `station`, or "".
func in_the_way(build: String, station: String) -> String:
	for equipment in all():
		var other: String = equipment.in_the_way(build,station)
		if not other.is_empty():return other
	return ""

## The controls the refusal `words` sends the player to: the one they were shown, or the answer
## manual_refusal() just gave (refusal.gd). Right after asking anything else, use answer_controls().
func refusal_controls(words: String) -> Array[Dictionary]:
	var result := controls_at(Refusal.take(words))
	if not words.is_empty():
		for equipment in all():result.append_array(equipment.refusal_controls(words))
	return result

## The answer as the player reads it. An error that names a control names one that goes now: where
## all it would light refuse too, their refusal is read instead, and so on. What only holds the
## player up for now (Refusal.passing()) leaves it as it is, and so do two that wait on each other.
func lead(words: String) -> String:
	var first := Refusal.way(words)
	var said := words;var sent := first;var heard: Array[String] = []
	while true:
		heard.append(said)
		var next := _their_refusal(sent)
		if next.is_empty() or Refusal.passing(next.words):break
		if next.words in heard:return Refusal.again(words,first)
		said = next.words;sent = next.sent
	return Refusal.again(said,sent)

## Why none of the controls `sent` leads to goes, {"words","sent"}, or {} when one does.
func _their_refusal(sent: Dictionary) -> Dictionary:
	var result: Dictionary = {}
	for entry in controls_at(sent):
		var own := Refusal.asked(control_error.bind(entry.controller,str(entry.action),entry.get("performs",{})))
		if own.is_empty():return {}
		if result.is_empty() or Refusal.passing(own):result = {"words":own,"sent":Refusal.way(own)}
	return result

func answer_controls(words: String) -> Array[Dictionary]:return controls_at(Refusal.way(words))

func controls_at(sent: Dictionary) -> Array[Dictionary]:
	var machine = get_equipment(sent.machine) if not sent.is_empty() else null
	return machine.way_controls(sent.way) if machine != null else ([] as Array[Dictionary])

func busy_reason(subject: String, except_id: String = "") -> String:
	var outer := Refusal.open()
	for equipment in all():
		if equipment.equipment_id == except_id:continue
		Refusal.fresh()
		var reason: String = equipment.busy_reason(subject)
		if not reason.is_empty():return Refusal.close(outer,reason)
	return Refusal.close(outer,"")

func detach_error(owner: String, milestone: String = "") -> String:
	var outer := Refusal.open()
	for equipment in all():
		Refusal.fresh()
		var error: String = equipment.detach_error(owner,milestone)
		if not error.is_empty():return Refusal.close(outer,error)
	return Refusal.close(outer,"")

func travel_error(carrier_id: String, from: float, to: float) -> String:
	var outer := Refusal.open()
	for equipment in all():
		if equipment.equipment_id == carrier_id:continue
		Refusal.fresh()
		var error: String = equipment.travel_error(carrier_id,from,to)
		if not error.is_empty():return Refusal.close(outer,error)
	return Refusal.close(outer,"")

func carrier_moved(carrier_id: String) -> void:
	for equipment in all():
		if equipment.equipment_id != carrier_id:equipment.carrier_moved(carrier_id)

func payload_holder() -> Node:
	for equipment in all():
		if not equipment.hand_payload().is_empty():return equipment
	return null

func capture() -> Dictionary:
	var result = {}
	for equipment in all():result[equipment.equipment_id] = equipment.capture()
	return result

## Captures a machine only when it comes to rest (and on its first tick), never every frame.
func _remember_rest(items: Array) -> void:
	for equipment in items:
		var id: String = equipment.equipment_id
		var moving: bool = equipment.get("moving") == true
		if not moving and _was_moving.get(id,true):_rest[id] = equipment.capture()
		_was_moving[id] = moving

## Records a stopped machine's state change that moved nothing (a switch at
## rest), which `_remember_rest` never sees.
func record_rest(equipment: Node) -> void:
	if equipment.get("moving") == true:return
	_rest[equipment.equipment_id] = equipment.capture()

## Errors always show text: a machine that becomes held by an obstruction or an
## unmet condition says why once, on the red banner. Its first tick after start or load
## only records, so a restored hold stays quiet until it changes. Machines that
## print their own reason (`reports_holds_itself`) are skipped.
func _report_holds(items: Array, game: Node) -> void:
	for equipment in items:
		var reason = equipment.get("blocked_reason")
		if not reason is String or equipment.get("reports_holds_itself") == true:continue
		var id: String = equipment.equipment_id
		var known: bool = _held.has(id)
		if known and reason != _held[id] and not reason.is_empty() and game != null and is_instance_valid(game.get("hud")):game.hud.tell(equipment.hold_reason())
		_held[id] = reason

## Save state for every machine except `skipped`: live when at rest, otherwise
## its last stop.
func save_capture(skipped: Array = []) -> Dictionary:
	var result = {}
	for equipment in all():
		var id: String = equipment.equipment_id
		if id in skipped:continue
		var moving: bool = equipment.get("moving") == true
		var state: Dictionary = (_rest[id] if moving and _rest.has(id) and not equipment.saves_in_motion() else equipment.capture()).duplicate(true)
		if moving and equipment.saves_in_motion():
			for still in [["moving",false],["blocked_reason",""]]:
				if state.has(still[0]):state[still[0]] = still[1]
		result[id] = state
	return result

## Applies save_capture() output, in interaction order, to the machines it lists.
func apply_saved(data: Dictionary) -> void:
	for equipment in all():
		if data.has(equipment.equipment_id):equipment.apply(data[equipment.equipment_id])
	_rest.clear()
	_was_moving.clear()
	_held.clear()

func validate(data: Variant, candidate: AssemblyModel, world: Dictionary) -> Array[String]:
	if not Codec.same_keys(data,ids()):return ["Equipment identities changed."]
	for equipment in all():
		if not data[equipment.equipment_id] is Dictionary:return ["Invalid "+equipment.equipment_id+" snapshot."]
		var errors: Array[String] = equipment.validate(data[equipment.equipment_id],candidate,world)
		if not errors.is_empty():return errors
	return []

func apply(data: Dictionary) -> void:
	for equipment in all():equipment.apply(data[equipment.equipment_id])
	_held.clear()
