extends "res://tests/core_nose_input_test.gd"

func run() -> void:
	await section(4 if test_part("saddles") else 5,5 if test_part("walls") else 4)
	finish("CORE_CRADLES_INPUT")
