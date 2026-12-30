extends "res://tests/arm_wrist_power_test.gd"

func run() -> void:
	await exercise("arm_wrist_power",23,29,[23,24,26,27])
