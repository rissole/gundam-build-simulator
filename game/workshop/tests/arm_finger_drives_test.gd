extends "res://tests/arm_fingers_test.gd"

func run() -> void:
	await exercise("arm_fingers",3,33,[13])
