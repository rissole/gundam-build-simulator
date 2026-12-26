extends "res://tests/kit/leg_engine_bench.gd"
## The calf engine from its crank on, by hand: metering valves and needles.
func run() -> void:
	await begin()
	await build_pages("Metering valves","Needles")
	finish("LEG_ENGINE_THROTTLE")
