extends "res://tests/kit/harness.gd"
## Slot state gates on small synthetic definitions: a slot's `requires_state`
## refuses placement, crane delivery and supplied progress with its
## `state_refusal`; a filled gated slot holds the control it depends on.
const Objectives = preload("res://scripts/manual_objectives.gd")
const ServiceCrane = preload("res://scripts/service_crane.gd")

## One lock: "toggle" flips it (a toggle overrides action_effect), "engage" is
## a manual command whose effect is the default action_effect.
class Lock extends "res://scripts/equipment.gd":
	var locked := false
	var moving := false
	func manual_commands() -> Array:return ["engage"]
	func manual_state() -> Dictionary:return {"lock":locked}
	func manual_effect(objective: Dictionary) -> Dictionary:return {"lock":true} if objective.get("command","") == "engage" else {}
	func action_effect(action: String) -> Dictionary:
		return {"lock":not locked} if action == "toggle" else super.action_effect(action)
	func action_error(action: String) -> String:return "" if action in ["toggle","engage"] else "Unknown lock control."
	func request(action: String) -> String:
		var error := action_error(action)
		if error.is_empty():locked = true if action == "engage" else not locked
		return error

class Receiver extends CraneParticipant:
	func receiving_error(_uid: String = "", _destination: String = "") -> String:return ""

class NullComponents extends RefCounted:
	func sync(_owner: String) -> void:pass

class ModelRuntime extends RefCounted:
	var model: AssemblyModel
	func _init(value: AssemblyModel) -> void:model = value
	func definition(owner: String) -> Dictionary:return model.definitions.assemblies[model.assemblies[owner].definition]
	func node(_owner: String):return null

class Fixture extends Node3D:
	var model := AssemblyModel.new()
	var equipment := EquipmentRegistry.new()
	var leg_content: Dictionary = {}
	var runtime: RefCounted
	var components := NullComponents.new()
	var paused := false

const LOCKED = {"machine":"test_lock","state":{"lock":true}}

func definitions() -> Dictionary:
	return {"version":1,"parts":{
		"base":{"family":"BASE","title":"Base","carry_class":"two_hand"},
		"plate":{"family":"PLATE","title":"Plate","carry_class":"hand"},
		"pin":{"family":"PIN","title":"Pin","carry_class":"pocket"},
		"module":{"family":"MODULE","title":"Module","carry_class":"two_hand"}},
		"assemblies":{
			"frame":{"root_slot":"root","work_locations":["fixture"],"slots":{
				"root":{"accepts":"base"},
				"plate":{"accepts":"plate","label":"Top plate","requires_state":LOCKED,"state_refusal":"Engage the lock first."},
				"pin":{"accepts":"pin","requires":["plate"]},
				"module":{"assembly":"module","milestone":"ready","requires_state":{"all":[LOCKED,{"owner":"frame","slot":"plate"}]},"state_refusal":"Fit the plate first."}},
				"milestones":{"done":["root","plate","pin"]}},
			"module":{"root_slot":"root","work_locations":["station"],"slots":{"root":{"accepts":"module"}},"milestones":{"ready":["root"]}}}}

func scenario() -> Dictionary:
	return {"version":1,"parts":[
		{"instance_id":"base_1","kind":"base"},{"instance_id":"plate_1","kind":"plate"},
		{"instance_id":"pin_1","kind":"pin"},{"instance_id":"module_1","kind":"module"}],
		"builds":[{"id":"module","definition":"module","base":"module_1","location":"station:prep"}],
		"parents":[{"id":"frame","definition":"frame","base":"base_1"}]}

func _initialize() -> void:call_deferred("run")

func run() -> void:
	var game := Fixture.new()
	root.add_child(game)
	expect(game.model.configure(definitions(),scenario()).is_empty(),"synthetic gated definitions validate")
	game.runtime = ModelRuntime.new(game.model)
	var lock := Lock.new();lock.game = game;lock.equipment_id = "test_lock";game.add_child(lock)
	game.equipment.register(lock)
	var receiver := Receiver.new();receiver.game = game;receiver.equipment_id = "test_receiver";game.add_child(receiver)
	game.equipment.register(receiver)
	expect(game.equipment.game == game,"the registry takes the workshop from its first machine")

	# Gate: placement refuses with the slot's own reason while the lock is out.
	expect(game.equipment.slot_state_error("frame","pin").is_empty(),"an ungated slot has no state refusal")
	expect(game.equipment.slot_state_error("frame","plate") == "Engage the lock first.","a closed gate refuses with its state_refusal")
	lock.locked = true
	expect(game.equipment.slot_state_error("frame","plate").is_empty(),"an open gate accepts")
	lock.moving = true
	expect(game.equipment.slot_state_error("frame","plate") == "Engage the lock first.","a gate refuses while a machine it reads is moving")
	lock.moving = false
	expect(Objectives.proves(game,LOCKED) and not Objectives.proves(game,LOCKED,{"test_lock":{"lock":false}}),"proves can evaluate a substituted machine state")
	var read := Objectives.machines({"all":[LOCKED,{"any":[{"machine":"other","state":{"x":1}},{"owner":"frame","slot":"plate"}]}]})
	expect(read.size() == 2 and read[0] == "test_lock" and read[1] == "other","a condition lists the machines it reads")

	# Crane receiving: the trip's receiving slot gate refuses like a receiver.
	var crane = ServiceCrane.new();crane.game = game
	var trip := {"receiver_equipment":"test_receiver","load_uid":"module","owner":"frame","slot":"module","receiver_support":""}
	expect(crane._receiver_error(trip) == "Fit the plate first.","crane delivery refuses a gated receiving slot")
	expect(crane._receiver_error({"receiver_equipment":"test_receiver","load_uid":"module","owner":"frame","slot":""}).is_empty(),"a support-only trip has no slot gate")

	# Supplied progress fills only open gates.
	lock.locked = false
	Staging.fill(game,"frame")
	expect(game.model.assemblies.frame.slots.plate.is_empty() and game.model.assemblies.frame.slots.pin.is_empty(),"supplied progress leaves a closed gate and its dependants unfilled")
	lock.locked = true
	Staging.fill(game,"frame")
	expect(not game.model.assemblies.frame.slots.plate.is_empty() and not game.model.assemblies.frame.slots.pin.is_empty(),"supplied progress fills an open gate")
	expect(crane._receiver_error(trip).is_empty(),"the crane trip opens once its whole condition holds")

	# Hold: the filled plate keeps the lock in; other actions stay free.
	expect(game.equipment.control_error(lock,"toggle") == "Remove the top plate first.","a filled gated slot holds its control with one reason")
	expect(game.equipment.hold_error(lock,"toggle") == "Remove the top plate first.","stage runners meet the same hold")
	expect(game.equipment.control_error(lock,"engage").is_empty(),"an action that keeps the gated state is free")
	expect(game.equipment.control_error(lock,"bogus") == "Unknown lock control.","the machine's own refusal comes first")
	expect(game.equipment.state_gate_errors().is_empty(),"a held workshop has no gate contradictions")
	# A contradiction (only a bad save or a bypassed control can make one).
	lock.locked = false
	var contradictions := game.equipment.state_gate_errors()
	expect(contradictions.size() == 1 and contradictions[0].begins_with("frame/plate"),"a filled slot whose gate fails is reported for stage start and save load")
	expect(game.equipment.control_error(lock,"toggle").is_empty(),"re-engaging out of a contradiction is never held")
	lock.locked = true
	var unpin = game.model.undo("frame")
	var unplate = game.model.undo("frame")
	expect(unpin.ok and unplate.ok,"undo empties the gated slot")
	expect(game.equipment.control_error(lock,"toggle").is_empty(),"an empty gated slot holds nothing")

	# Content validation shares the manual condition grammar.
	var machines := {"test_lock":["engage"]}
	expect(Objectives.errors(definitions(),machines).is_empty(),"valid slot gates pass content validation")
	var bad := definitions()
	bad.assemblies.frame.slots.plate.requires_state = {"machine":"missing","state":{"lock":true}}
	expect(Objectives.errors(bad,machines).any(func(e):return e.contains("slot plate")),"a gate naming an unknown machine is rejected")
	bad = definitions()
	bad.assemblies.frame.slots.plate.erase("state_refusal")
	expect(Objectives.errors(bad,machines).any(func(e):return e.contains("state_refusal")),"a gate without a refusal is rejected")
	bad.assemblies.frame.slots.plate.state_refusal = "Please make sure the lock is fully engaged first."
	expect(Objectives.errors(bad,machines).any(func(e):return e.contains("six words")),"a refusal over six words is rejected")
	bad = definitions()
	bad.assemblies.frame.slots.plate.requires_state = []
	expect(not AssemblyModel.validate_definitions(bad).is_empty(),"a malformed gate fails definition validation")

	crane.free()
	game.queue_free()
	await process_frame
	finish()

func finish() -> void:
	print("SLOT_STATE_GATE ","PASS " if checks.all(func(c):return c.passed) else "FAIL ",checks.size()," checks")
	quit(0 if checks.all(func(c):return c.passed) else 1)
