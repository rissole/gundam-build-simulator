extends "res://tests/kit/pedal_input.gd"

func run() -> void:
	await begin()
	expect(await pages(6,9),"plate, brackets and pedals by hand")
	finish("PEDAL_PLATE")
