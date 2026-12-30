extends "res://tests/arm_tray_test.gd"

func run() -> void:
	await exercise("arm_cooler",17,32,[22])
