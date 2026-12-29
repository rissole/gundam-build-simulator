extends "res://tests/kit/pump_bench.gd"

func run() -> void:
	await begin()
	await supply_before(4)
	await fit_pages(4,6)
	finish("PUMP_SPIN")
