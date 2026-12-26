extends "res://tests/kit/crane_ride_check.gd"
## The chest's base on its lift, by real input: both side beams (CH-101) ride from
## their rack onto the raised chest lift.

const BEAMS := ["side_beam_1","side_beam_2"]

func run() -> void:
	if not await start("chest_base"):finish_as("CHEST_BASE_INPUT");return
	bind()
	expect(game.model.assemblies.chest_base.location=="support:chest_beam_rack_1" and game.model.items["CH-101__002"].location=="support:chest_beam_rack_2","both beams stand in their rack")
	ends_clear(BEAMS,"chest_base")
	ways_clear(BEAMS,"chest_base")
	if await ride_route("side_beam_1",20.0):
		await ride_route("side_beam_2",20.0)
	finish_as("CHEST_BASE_INPUT")
