extends "res://tests/arm_wrist_rams_test.gd"

func run() -> void:
	await exercise("arm_wrist_rams",60,69,[61,63,66])
