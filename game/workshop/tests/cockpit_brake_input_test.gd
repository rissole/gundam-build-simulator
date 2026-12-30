extends "res://tests/cockpit_drive_input_test.gd"

func run() -> void:
	await exercise("cockpit_wheels",5,"lock1")
