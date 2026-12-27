extends "res://tests/kit/pump_bench.gd"

func run() -> void:
	await begin()
	await supply_before(2)
	await fit_pages(2,3)
	finish("PUMP_BEARINGS")
