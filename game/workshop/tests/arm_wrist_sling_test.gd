extends "res://tests/arm_wrist_rams_test.gd"

func run() -> void:
	await exercise("arm_wrist_rams",44,60,[56])
