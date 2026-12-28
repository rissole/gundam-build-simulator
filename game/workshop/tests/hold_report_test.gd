extends "res://tests/kit/harness.gd"
## Errors always show text: a machine that becomes held says why once.
class FakeHud:
	var messages: Array[String] = []
	func tell(reason: String, _holds: Callable = Callable()) -> void:messages.append(reason)
class FakeGame extends Node:
	var hud = FakeHud.new()
class FakeMachine extends Node:
	var equipment_id := "lift"
	var blocked_reason := ""
class SelfReporting extends FakeMachine:
	var reports_holds_itself := true

func _initialize() -> void:
	var registry = EquipmentRegistry.new()
	var game = FakeGame.new()
	var machine = FakeMachine.new()
	var platform = SelfReporting.new();platform.equipment_id = "platform"
	machine.blocked_reason = "Restored hold."
	registry._report_holds([machine,platform],game)
	expect(game.hud.messages.is_empty(),"the first tick after start or load only records a hold")
	machine.blocked_reason = ""
	registry._report_holds([machine,platform],game)
	machine.blocked_reason = "Clear the lift shaft."
	platform.blocked_reason = "Clear the platform path."
	registry._report_holds([machine,platform],game)
	registry._report_holds([machine,platform],game)
	expect(game.hud.messages == ["Clear the lift shaft."],"a new hold toasts its reason once, got "+str(game.hud.messages))
	machine.blocked_reason = "Clear the deck."
	registry._report_holds([machine,platform],game)
	expect(game.hud.messages.back() == "Clear the deck.","a changed reason toasts again")
	registry._held.clear()
	machine.blocked_reason = "Other."
	registry._report_holds([machine,platform],game)
	expect(game.hud.messages.size() == 2,"a load resets tracking without toasting")
	for node in [game,machine,platform]:node.free()
	print("HOLD_REPORT PASS ",checks.size()," checks");quit()
