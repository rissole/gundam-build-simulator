extends "res://tests/arm_wrist_power_test.gd"

func run() -> void:
	await exercise("arm_wrist_power",11,23,[12,17,19,22])
