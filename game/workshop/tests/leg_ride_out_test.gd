extends "res://tests/leg_ride_dock_test.gd"
## The ride out to the bay (see leg_ride_dock_test, which goes on from there),
## from the left leg's docking (leg_ride_out_right_test: the right).

func tag() -> String:return "LEG_RIDE_OUT_"+side().to_upper()

func run() -> void:
	if await at_lane():await ride_out()
	finish(tag())
