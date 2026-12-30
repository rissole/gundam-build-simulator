extends "res://tests/arm_tray_test.gd"

func run() -> void:
	await exercise("arm_tray",15,32,[22,30])
