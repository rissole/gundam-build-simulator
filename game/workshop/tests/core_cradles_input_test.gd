extends "res://tests/core_nose_input_test.gd"

func run() -> void:
	await section(4,5)
	finish("CORE_CRADLES_INPUT")
