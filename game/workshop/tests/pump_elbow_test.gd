extends "res://tests/kit/pump_bench.gd"

func run() -> void:
	await begin()
	await supply_before(10)
	await fit_pages(10,10)
	finish("PUMP_ELBOW")
