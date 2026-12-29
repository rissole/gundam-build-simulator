extends "res://tests/kit/pump_bench.gd"

func run() -> void:
	await begin()
	await supply_before(14)
	if await hung(SECOND):
		if await fit_pages(0,0):await round_trip()
	finish("PUMP_SWEEP")
