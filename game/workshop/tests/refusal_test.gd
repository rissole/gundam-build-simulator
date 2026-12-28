extends "res://tests/kit/harness.gd"
## refusal.gd: what a refusal sends the player to, whatever its words. Two machines that
## refuse in the same words each light their own control, and rewording one changes nothing.
const Refusal = preload("res://scripts/refusal.gd")
const Names = preload("res://scripts/player_names.gd")

class Machine extends "res://scripts/equipment.gd":
	func _init(id: String) -> void:equipment_id = id
	func action_effect(action: String) -> Dictionary:return {"up":true} if action == "raise" else {}
	func controls() -> Array[Dictionary]:
		var result: Array[Dictionary] = []
		for action in ["raise","kit:handle"]:result.append({"controller":self,"action":action})
		result.append({"controller":self,"action":"hook:piece_1","manual_command":"hook"})
		return result

func _initialize() -> void:call_deferred("run")

func run() -> void:
	var registry := EquipmentRegistry.new()
	var rig := Machine.new("test_rig");var hoist := Machine.new("test_hoist")
	for machine in [rig,hoist]:
		root.add_child(machine);registry.register(machine)
	expect(lit(registry,rig.ask("kit:handle","Still up")) == ["test_rig kit:handle"],"the rig lights its handle")
	expect(lit(registry,hoist.ask("raise","Still up")) == ["test_hoist raise"],"the hoist, in the same words, lights its own control")
	expect(lit(registry,rig.ask("kit:handle","Still up")) == ["test_rig kit:handle"],"and the rig its handle again")
	expect(lit(registry,rig.ask("kit:handle","Lower the handle")) == ["test_rig kit:handle"],"in other words the same handle lights")
	expect(lit(registry,hoist.ask(["raise","hook"],"Unhook or raise")) == ["test_hoist raise","test_hoist hook:piece_1"],"one refusal may light two controls")
	expect(lit(registry,"Never said").is_empty() and lit(registry,"").is_empty(),"words that send the player nowhere light nothing")
	expect(Refusal.sends("Lower the handle","test_rig","kit:handle") and not Refusal.sends("Lower the handle","test_hoist","kit:handle"),"a test can ask where words lead")
	expect(Refusal.move("gate post") == "Move the gate post" and Refusal.way("Move the gate post").is_empty(),"what no control moves only gets its words")
	expect(lit(registry,rig.ask("state:up","Raise the rig")) == ["test_rig raise"],"what waits for a state lights the control that sets it")
	expect(Refusal.gantry("upper","open") == "Open the upper gantry" and Refusal.sends("Open the upper gantry","workshop_access","upper_open"),"a shut gantry sends the player to its panel")
	for named in Refusal.DRIVEN_BY:
		expect(Names.EQUIPMENT.get(Refusal.DRIVEN_BY[named][0],"") == named,"%s is still that machine's player name" % named)
	print("REFUSAL ","PASS " if checks.all(func(c):return c.passed) else "FAIL ",checks.size()," checks")
	quit(0 if checks.all(func(c):return c.passed) else 1)

func lit(registry: EquipmentRegistry, words: String) -> Array:
	return registry.refusal_controls(words).map(func(entry):return entry.controller.equipment_id+" "+entry.action)
