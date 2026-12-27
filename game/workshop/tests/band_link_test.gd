extends "res://tests/kit/band_bench.gd"

func run() -> void:
	await begin()
	await supply_pages_before(1)
	if await fit_pages(1,2):await round_trip()
	finish("BAND_LINK")
