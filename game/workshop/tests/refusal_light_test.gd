extends "res://tests/kit/harness.gd"
## What a refusal lights in the workshop, read as the player meets it (hud.gd toast(), the aimed
## prompt in targeting.gd). Real machines that say the same words in turn each light their own
## control, and the same words said plainly light none (PT8 review,
## 2026-12-29: "Blocked by the ..." from the parts trolley lit the floor hoist).
const Refusal = preload("res://scripts/refusal.gd")
var game: Node

func _initialize() -> void:call_deferred("run")

func run() -> void:
	game = await boot_workshop()
	var hoist: Node = game.equipment.get_equipment("floor_hoist")
	var bench: Node = game.stations["prep"]
	var words: String = hoist._clear_of(bench)
	expect(words.begins_with("Blocked by the "),"the hoist names what it is up against: "+words)
	expect(toasted(hoist._clear_of.bind(bench)) == ["floor_hoist push"],"its push bar glows: "+str(lit()))
	expect(toasted(func():return "Blocked by the %s" % words.trim_prefix("Blocked by the ")).is_empty(),"the parts trolley's same words light nothing: "+str(lit()))
	expect(toasted(hoist._clear_of.bind(bench)) == ["floor_hoist push"],"the hoist's light its bar again: "+str(lit()))
	# Asked again by the way, by a cue or a ghost, it stays where the player was sent.
	Refusal.fresh();await frames(3)
	expect(lit() == ["floor_hoist push"],"and it holds while the workshop goes on asking: "+str(lit()))
	# The crane's: from a machine under it, and to its rider, already up there (crane_ride.gd).
	expect(toasted(Refusal.crane.bind(Refusal.RAISE_CRANE)) == ["service_crane ride:teleport"],"a machine under the crane sends the player to its teleporter: "+str(lit()))
	expect(toasted(func():return Refusal.RAISE_CRANE).is_empty(),"\"Raise the crane\" said plainly lights nothing: "+str(lit()))
	print("REFUSAL_LIGHT ","PASS " if checks.all(func(c):return c.passed) else "FAIL ",checks.size()," checks")
	quit(0 if checks.all(func(c):return c.passed) else 1)

## The controls that glow for the refusal just toasted.
func toasted(ask: Callable) -> Array:
	game.hud.toast(Refusal.asked(ask))
	return lit()

func lit() -> Array:
	var guide: Node = game.manual_control_guidance
	if guide.lit_left <= 0.0:return []
	return game.equipment.refusal_controls(guide.lit_reason).map(func(entry):return entry.controller.equipment_id+" "+entry.action)
