extends "res://tests/kit/harness.gd"
## Slot state gates on small synthetic definitions: a slot's `requires_state`
## refuses placement, crane delivery and supplied progress with its
## `state_refusal`; a filled gated slot holds the control it depends on and
## the slots it names; a save that contradicts a gate still loads.
const Objectives = preload("res://scripts/manual_objectives.gd")
const ServiceCrane = preload("res://scripts/service_crane.gd")
const Save = preload("res://scripts/workshop_save.gd")

## One lock: "toggle" flips it (a toggle overrides action_effect), "engage" is
## a manual command whose effect is the default action_effect, "stop" is neutral.
class Lock extends "res://scripts/equipment.gd":
	var locked := false
	var moving := false
	var stop_neutral := true
	func manual_commands() -> Array:return ["engage"]
	func manual_state() -> Dictionary:return {"lock":locked}
	func manual_effect(objective: Dictionary) -> Dictionary:return {"lock":true} if objective.get("command","") == "engage" else {}
	func action_effect(action: String) -> Dictionary:
		return {"lock":not locked} if action == "toggle" else super.action_effect(action)
	func neutral_action(action: String) -> bool:return stop_neutral and action == "stop"
	func controls() -> Array[Dictionary]:
		var result: Array[Dictionary] = []
		for action in ["toggle","engage","stop"]:result.append({"type":"equipment","controller":self,"action":action})
		return result
	func action_error(action: String) -> String:return "" if action in ["toggle","engage","stop"] else "Unknown lock control."
	func request(action: String) -> String:
		var error := action_error(action)
		if error.is_empty() and action != "stop":locked = true if action == "engage" else not locked
		return error
	func capture() -> Dictionary:return {"locked":locked}
	func apply(data: Dictionary) -> void:locked = bool(data.locked)

## A panel switch that also performs the lock's toggle.
class Switch extends "res://scripts/equipment.gd":
	func action_error(_action: String) -> String:return ""
	func controls() -> Array[Dictionary]:
		return [{"type":"equipment","controller":self,"action":"flip","performs":{"machine":"test_lock","action":"toggle"}}]

class Receiver extends CraneParticipant:
	func receiving_error(_uid: String = "", _destination: String = "") -> String:return ""

class NullComponents extends RefCounted:
	func sync(_owner: String) -> void:pass
	func sync_all(_owners: Array) -> Dictionary:return {}
	func place_at_home(_owner: String) -> void:pass

class ModelRuntime extends RefCounted:
	var model: AssemblyModel
	var nodes: Dictionary = {}
	func _init(value: AssemblyModel) -> void:model = value
	func definition(owner: String) -> Dictionary:return model.definitions.assemblies[model.assemblies[owner].definition]
	func node(_owner: String):return null

class Fixture extends Node3D:
	var model := AssemblyModel.new()
	var equipment := EquipmentRegistry.new()
	var leg_content: Dictionary = {}
	var part_defs: Dictionary = {}
	var runtime: RefCounted
	var components := NullComponents.new()
	var paused := false

const LOCKED = {"machine":"test_lock","state":{"lock":true}}

func definitions() -> Dictionary:
	return {"version":1,"parts":{
		"base":{"family":"BASE","title":"Base","carry_class":"two_hand"},
		"plate":{"family":"PLATE","title":"Plate","carry_class":"hand"},
		"pin":{"family":"PIN","title":"Pin","carry_class":"pocket"},
		"tab":{"family":"TAB","title":"Tab","carry_class":"pocket"},
		"bolt":{"family":"BOLT","title":"Bolt","carry_class":"pocket"},
		"cover":{"family":"COVER","title":"Cover","carry_class":"hand"},
		"module":{"family":"MODULE","title":"Module","carry_class":"two_hand"}},
		"assemblies":{
			"frame":{"root_slot":"root","work_locations":["fixture"],"slots":{
				"root":{"accepts":"base"},
				"plate":{"accepts":"plate","label":"Top plate","requires_state":LOCKED,"state_refusal":"Engage the lock first."},
				"pin":{"accepts":"pin","requires":["plate"]},
				"bolt":{"accepts":"bolt","label":"Rear bolt","requires_state":LOCKED,"state_refusal":"Engage the lock first.","fitting_only":true},
				"cover":{"accepts":"cover","label":"LG-200 cover","requires_state":{"owner":"side","slot":"tab"},"state_refusal":"Fit the side tab first."},
				"module":{"assembly":"module","milestone":"ready","requires_state":{"all":[LOCKED,{"owner":"frame","slot":"plate"}]},"state_refusal":"Fit the plate first."}},
				"milestones":{"done":["root","plate","pin"]}},
			"side":{"root_slot":"root","work_locations":["fixture"],"slots":{"root":{"accepts":"base"},"tab":{"accepts":"tab"}},"milestones":{"done":["root","tab"]}},
			"module":{"root_slot":"root","work_locations":["station"],"slots":{"root":{"accepts":"module"}},"milestones":{"ready":["root"]}}}}

func scenario() -> Dictionary:
	return {"version":1,"parts":[
		{"instance_id":"base_1","kind":"base"},{"instance_id":"base_2","kind":"base"},
		{"instance_id":"plate_1","kind":"plate"},{"instance_id":"pin_1","kind":"pin"},
		{"instance_id":"tab_1","kind":"tab"},{"instance_id":"bolt_1","kind":"bolt"},{"instance_id":"cover_1","kind":"cover"},
		{"instance_id":"module_1","kind":"module"}],
		"builds":[{"id":"module","definition":"module","base":"module_1","location":"station:prep"}],
		"parents":[{"id":"frame","definition":"frame","base":"base_1"},{"id":"side","definition":"side","base":"base_2"}]}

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
	var panel := Switch.new();panel.game = game;panel.equipment_id = "test_switch";game.add_child(panel)
	game.equipment.register(panel)
	expect(game.equipment.game == game,"the registry takes the workshop from its first machine")

	# Gate: placement refuses with the slot's own reason while the lock is out.
	expect(game.equipment.slot_state_error("frame","pin").is_empty(),"an ungated slot has no state refusal")
	expect(game.equipment.slot_state_error("frame","plate") == "Engage the lock first.","a closed gate refuses with its state_refusal")
	expect(game.equipment.refusal_controls(game.equipment.slot_state_error("frame","plate")).map(func(entry):return entry.action) == ["toggle","engage"],"and lights what sets the state it waits for")
	var slots: Dictionary = game.model.definitions.assemblies.frame.slots
	expect(game.equipment.slot_state_error("frame","module") == "Fit the plate first.","a gate on two things has one reason")
	slots.module.requires_state.all[0] = LOCKED.merged({"refusal":"Lock first"})
	expect(game.equipment.slot_state_error("frame","module") == "Lock first","unless the first of them to fail has its own")
	lock.locked = true
	expect(game.equipment.slot_state_error("frame","module") == "Fit the plate first.","then the next one's is said")
	slots.module.requires_state.all[0] = LOCKED
	expect(game.equipment.slot_state_error("frame","plate").is_empty(),"an open gate accepts")
	lock.moving = true
	expect(game.equipment.slot_state_error("frame","plate") == "Engage the lock first.","a gate refuses while a machine it reads is moving")
	lock.moving = false
	expect(Objectives.proves(game,LOCKED) and not Objectives.proves(game,LOCKED,{"test_lock":{"lock":false}}),"proves can evaluate a substituted machine state")
	expect(not Objectives.proves(game,LOCKED,{"test_lock":{"lock":null}}),"a may-change (null) state never proves a gate")
	var read := Objectives.machines({"all":[LOCKED,{"any":[{"machine":"other","state":{"x":1}},{"owner":"frame","slot":"plate"}]}]})
	expect(read.size() == 2 and read[0] == "test_lock" and read[1] == "other","a condition lists the machines it reads")

	# Fitting only (the engine cradle's bolts go in with the leg rear up, and stay in when it turns
	# back): the same refusal at an empty slot, no hold once it is filled.
	lock.locked = false
	expect(game.equipment.slot_state_error("frame","bolt") == "Engage the lock first.","a fitting-only gate refuses like any other")
	lock.locked = true
	expect(game.model.transfer("bolt","bin","pocket","bolt_1") and game.equipment.slot_state_error("frame","bolt").is_empty() and game.model.install("frame","bolt","bolt_1").ok,"and takes its bolt while it is open")
	expect(game.equipment.control_error(lock,"toggle").is_empty() and game.equipment.hold_error(lock,"toggle").is_empty(),"the filled fitting-only slot leaves its machine free")
	lock.locked = false
	expect(game.equipment.state_gate_errors().is_empty(),"and is no contradiction once the machine has moved on")

	# Crane: the gate refuses offering and seating an empty slot only.
	var crane = ServiceCrane.new();crane.game = game
	var trip := {"receiver_equipment":"test_receiver","load_uid":"module","owner":"frame","slot":"module","receiver_support":""}
	crane.tasks = {"trip":trip};crane.config = {"spec":trip}
	crane.load_owner = "frame";crane.slot = "module";crane.uid = "module"
	lock.locked = false
	expect(crane._ready_error("trip") == "Fit the plate first.","the crane does not offer a trip into a gated slot")
	expect(crane._placement_error() == "Fit the plate first.","travelling to and lowering into a gated slot refuse")
	var before := snapshot(game.model)
	expect(crane._seat() == "Fit the plate first." and snapshot(game.model) == before,"the seat re-checks the gate and lands nothing")
	expect(crane._receiver_error(trip).is_empty(),"the receiver check stays free of the gate, so a return to the source is never refused")

	# Supplied progress fills only open gates.
	Staging.fill(game,"frame",["plate","pin"])
	expect(game.model.assemblies.frame.slots.plate.is_empty() and game.model.assemblies.frame.slots.pin.is_empty(),"supplied progress leaves a closed gate and its dependants unfilled")
	lock.locked = true
	Staging.fill(game,"frame",["plate","pin"])
	expect(not game.model.assemblies.frame.slots.plate.is_empty() and not game.model.assemblies.frame.slots.pin.is_empty(),"supplied progress fills an open gate")
	expect(crane._ready_error("trip").is_empty(),"the crane trip opens once its whole condition holds")

	# Hold: the filled plate keeps the lock in; other actions stay free.
	expect(game.equipment.control_error(lock,"toggle") == "Leave the top plate in place.","a filled gated slot holds its control with one reason")
	expect(game.equipment.hold_error(lock,"toggle") == "Leave the top plate in place.","stage runners meet the same hold")
	expect(game.equipment.control_error(panel,"flip",{"machine":"test_lock","action":"toggle"}) == "Leave the top plate in place.","a control performing for the gated machine is held too")
	expect(game.equipment.control_error(lock,"engage").is_empty(),"an action that keeps the gated state is free")
	expect(game.equipment.control_error(lock,"bogus") == "Unknown lock control.","the machine's own refusal comes first")
	expect(game.equipment.gate_coverage_errors().is_empty(),"every control of a gated machine declares an effect or neutrality")
	lock.stop_neutral = false
	var uncovered := game.equipment.gate_coverage_errors()
	expect(uncovered.size() == 1 and uncovered[0].contains("test_lock control stop"),"an undeclared control of a gated machine is reported")
	lock.stop_neutral = true

	# A gated load already in place: lift-off is never gated, the hold still is.
	var before_mount: Dictionary = game.model.capture()
	expect(game.model.move_assembly("module","held").is_empty() and game.model.install("frame","module","module").ok,"the module mounts")
	lock.locked = false
	expect(crane._slot_gate_error(trip).is_empty() and crane._placement_error() != "Fit the plate first.","an installed load meets no gate on lift-off or reacquire")
	lock.locked = true
	expect(game.equipment.removal_gate_error("frame","plate") == "Leave the module in place.","emptying a slot a filled gate names is refused")

	# Cross-owner slot conditions: the side tab is held by the cover.
	game.model.transfer("tab","bin","pocket","tab_1")
	expect(game.model.install("side","tab","tab_1").ok,"the side tab fits")
	expect(game.equipment.slot_state_error("frame","cover").is_empty(),"the cover's gate opens with the other owner's tab")
	expect(game.model.carry_item("cover_1").is_empty() and game.model.install("frame","cover","cover_1").ok,"the cover fits")
	var held: String = game.equipment.removal_gate_error("side","tab")
	expect(held == "Leave the LG-200 cover in place.","another owner protects the tab")
	expect(game.equipment.state_gate_errors().is_empty(),"a held workshop has no gate contradictions")

	# A save that contradicts a gate loads anyway (warning only).
	var path := "user://slot-gate-test-%d.json"%OS.get_process_id()
	var save := Save.new(game,path)
	var data := {"format":Save.FORMAT,"model":save.normalised_model(),"equipment":game.equipment.save_capture(["work_stands"]),"player":[]}
	data.equipment.test_lock.locked = false
	expect(save.write(data).is_empty(),"a contradicting save writes")
	expect(game.model.restore(before_mount).is_empty(),"Start from before the gated placements")
	expect(save.load_saved(),"a save contradicting a gate still restores")
	expect(FileAccess.file_exists(path) and not game.model.assemblies.frame.slots.cover.is_empty() and not lock.locked,"the save is kept and restored as written")
	var contradictions := game.equipment.state_gate_errors()
	expect(contradictions.size() == 2 and contradictions.all(func(e):return e.begins_with("State gate fails")),"stage start lists each contradiction")
	expect(game.equipment.control_error(lock,"toggle").is_empty(),"re-engaging out of a contradiction is never held")
	Save.delete(path)

	# Content validation shares the manual condition grammar.
	var machines := {"test_lock":["engage"]}
	expect(Objectives.errors(definitions(),machines).is_empty(),"valid slot gates pass content validation")
	var bad := definitions()
	bad.assemblies.frame.slots.plate.requires_state = {"machine":"missing","state":{"lock":true}}
	expect(Objectives.errors(bad,machines).any(func(e):return e.contains("slot plate")),"a gate naming an unknown machine is rejected")
	bad = definitions()
	bad.assemblies.frame.slots.plate.requires_state = {"all":[LOCKED,{"machine":"test_lock","task":"t","phase":"arrived"}]}
	expect(Objectives.errors(bad,machines).any(func(e):return e.contains("machine states only")),"a gate on machine-specific evidence is rejected")
	bad = definitions()
	bad.assemblies.frame.slots.pin.fitting_only = true
	expect(AssemblyModel.new().configure(bad,scenario()).any(func(e):return e.contains("Fitting-only")),"a fitting-only slot without a gate is rejected")
	bad.assemblies.frame.slots.pin.erase("fitting_only")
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
