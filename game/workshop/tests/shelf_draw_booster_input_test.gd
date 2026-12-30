extends "res://tests/shelf_draw_input_test.gd"
## Both pickup distances for every booster build on a shelf.

func run() -> void:
	await draw_from_shelves(true)
