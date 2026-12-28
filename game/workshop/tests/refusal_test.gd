extends "res://tests/kit/harness.gd"
## refusal.gd: what a refusal sends the player to, whatever its words. Two machines that
## refuse in the same words each light their own control, the same words said plainly light
## none, and rewording one changes nothing.
const Refusal = preload("res://scripts/refusal.gd")
const Names = preload("res://scripts/player_names.gd")

class Machine extends "res://scripts/equipment.gd":
	var refuses := ""
	var thrown_away := ""
	func _init(id: String) -> void:equipment_id = id
	func placement_error(_owner: String, _slot: String) -> String:
		if not thrown_away.is_empty():ask("kit:handle",thrown_away)
		return "" if refuses.is_empty() else ask("raise",refuses)
	func action_error(_action: String) -> String:return ask("raise","Still up")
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
	# The answer lights its own control, whatever else says the same words.
	expect(lit(registry,rig.ask.bind("kit:handle","Still up")) == ["test_rig kit:handle"],"the rig lights its handle")
	expect(lit(registry,hoist.ask.bind("raise","Still up")) == ["test_hoist raise"],"the hoist, in the same words, lights its own control")
	expect(lit(registry,func():return "Still up").is_empty(),"the same words said plainly light nothing")
	expect(lit(registry,rig.ask.bind("kit:handle","Still up")) == ["test_rig kit:handle"],"and the rig its handle again")
	expect(lit(registry,rig.ask.bind("kit:handle","Lower the handle")) == ["test_rig kit:handle"],"in other words the same handle lights")
	expect(lit(registry,hoist.ask.bind(["raise","hook"],"Unhook or raise")) == ["test_hoist raise","test_hoist hook:piece_1"],"one refusal may light two controls")
	expect(lit(registry,func():return "").is_empty(),"no refusal lights nothing")
	expect(lit(registry,rig.ask.bind("state:up","Raise the rig")) == ["test_rig raise"],"what waits for a state lights the control that sets it")
	# Asks within an ask: the control of the answer that comes back.
	expect(lit(registry,func():
		hoist.ask("raise","Still up")
		return Refusal.asked(rig.ask.bind("kit:handle","Still up"))) == ["test_rig kit:handle"],"an answer thrown away gives way to the next, in the same words")
	expect(lit(registry,func():
		hoist.ask("raise","Still up")
		return Refusal.asked(func():return "Still up")).is_empty(),"to a plain one too")
	expect(lit(registry,func():
		var kept := rig.ask("kit:handle","Still up")
		Refusal.asked(func():
			hoist.ask("raise","Still up")
			return "")
		return kept) == ["test_rig kit:handle"],"a check that says yes takes nothing from it")
	# The registry asks each machine in turn: only the one that refuses is heard.
	rig.thrown_away = "Still up";hoist.refuses = "Still up"
	expect(lit(registry,registry.placement_error.bind("build","slot")) == ["test_hoist raise"],"the machine that refuses, not one asked before it")
	rig.thrown_away = "";hoist.refuses = ""
	# Shown to the player, a refusal keeps its control while other asks go on.
	told(registry,rig.ask("kit:handle","Still up"))
	Refusal.asked(hoist.ask.bind("raise","Still up"));hoist.ask("raise","Still up")
	expect(names(registry.refusal_controls("Still up")) == ["test_rig kit:handle"],"what the player was shown keeps its light")
	expect(names(registry.refusal_controls(hoist.manual_refusal({"command":"hook"}))) == ["test_hoist raise"],"and the manual's own question gets its own")
	expect(names(registry.refusal_controls("Still up")) == ["test_rig kit:handle"],"without moving it")
	Refusal.fresh();told(registry,"Still up")
	expect(registry.refusal_controls("Still up").is_empty() and registry.refusal_controls("Never said").is_empty(),"until it is shown again, plainly")
	# A machine that is held keeps its reason and its control.
	hoist.blocked_reason = hoist.ask("raise","Still up");Refusal.fresh()
	expect(lit(registry,hoist.hold_reason) == ["test_hoist raise"],"a held machine's reason still lights its control later")
	hoist.blocked_reason = "Still up"
	expect(lit(registry,hoist.hold_reason) == ["test_hoist raise"],"the same words in the same ask keep it")
	Refusal.fresh();hoist.blocked_reason = "Still up"
	expect(lit(registry,hoist.hold_reason).is_empty(),"held by something plain, it lights nothing")
	var words := rig.ask("kit:handle","Lower the handle")
	expect(Refusal.sends(words,"test_rig","kit:handle") and not Refusal.sends(words,"test_hoist","kit:handle"),"a test can ask where words lead")
	expect(Refusal.move("gate post") == "Move the gate post" and Refusal.way("Move the gate post").is_empty(),"what no control moves only gets its words")
	expect(Refusal.gantry("upper","open") == "Open the upper gantry" and Refusal.sends("Open the upper gantry","workshop_access","upper_open"),"a shut gantry sends the player to its panel")
	for named in Refusal.DRIVEN_BY:
		expect(Names.EQUIPMENT.get(Refusal.DRIVEN_BY[named][0],"") == named,"%s is still that machine's player name" % named)
	print("REFUSAL ","PASS " if checks.all(func(c):return c.passed) else "FAIL ",checks.size()," checks")
	quit(0 if checks.all(func(c):return c.passed) else 1)

## What the controls of one refusal light, asked and read as the game does.
func lit(registry: EquipmentRegistry, ask: Callable) -> Array:
	return names(registry.answer_controls(Refusal.asked(ask)))

func told(registry: EquipmentRegistry, words: String) -> void:
	Refusal.show(words)
	expect(names(registry.refusal_controls(words)) == names(registry.answer_controls(words)),"the player's words light what they were given with")

func names(entries: Array) -> Array:
	return entries.map(func(entry):return entry.controller.equipment_id+" "+entry.action)
