extends "res://tests/arm_fingers_test.gd"

func run() -> void:
	await exercise("arm_fingers",33,56,[33,52])
