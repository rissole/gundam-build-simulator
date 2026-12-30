extends "res://tests/arm_tray_test.gd"

func run() -> void:
	await exercise("arm_cooler",0,17,[2, 8])
