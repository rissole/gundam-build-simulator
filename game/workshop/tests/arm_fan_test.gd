extends "res://tests/arm_tray_test.gd"

func run() -> void:
	await exercise("arm_cooler",32,48,[42, 46])
