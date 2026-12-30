extends "res://tests/core_nose_input_test.gd"

func run() -> void:
	await section(10,10)
	finish("CORE_RING_INPUT")
