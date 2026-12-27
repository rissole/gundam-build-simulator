extends "res://tests/kit/pump_bench.gd"

func run() -> void:
	await begin()
	await supply_before(11)
	if await fit_pages(11,13):
		expect(game.model.milestone(PUMP,"ready") and not drive.busy_reason("build:"+PUMP).is_empty(),"all 108 parts held for engine installation")
		await round_trip()
	finish("PUMP_HOT")
