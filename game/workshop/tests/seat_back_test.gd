extends "res://tests/kit/seat_bench.gd"

func run() -> void:await exercise(1,3)

func hand_page(step: Dictionary) -> bool:
	if step.definition.title=="Back hoop":
		var uid: String = game.model.find_item("ch-700-l","bin")
		expect(game.model.carry_item(uid).is_empty(),"hold the left eared block")
		expect(game.components.placement_error(build,"CH-700-R__001",uid)=="Wrong side","opposite block takes priority over full hands")
		game.model.release_item("bin")
	return await super(step)
