extends "res://tests/kit/seat_bench.gd"

func run() -> void:await exercise(7,11)

func gesture(command: String) -> bool:
	if command=="tug_0":
		expect(not game.equipment.busy_reason("build:seat_reel").is_empty(),"the untested reel stays on its stand")
	var made := await super(command)
	if command=="tug_1":
		expect(game.equipment.busy_reason("build:seat_reel").is_empty(),"the tested reel can be carried")
	return made
