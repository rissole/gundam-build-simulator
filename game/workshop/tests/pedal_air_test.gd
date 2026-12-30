extends "res://tests/kit/pedal_input.gd"

func run() -> void:
	await begin()
	expect(await pages(1,5),"dampers by hand")
	finish("PEDAL_AIR")
