extends "res://tests/kit/pump_bench.gd"

func run() -> void:
	await begin()
	await supply_before(7)
	await fit_pages(7,9)
	finish("PUMP_VOLUTE")
