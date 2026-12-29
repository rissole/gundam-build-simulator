extends "res://tests/kit/pump_bench.gd"

func run() -> void:
	await begin()
	if await hung():await fit_pages(0,1)
	finish("PUMP_WHEEL")
