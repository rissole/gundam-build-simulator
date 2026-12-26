extends "res://tests/kit/leg_engine_bench.gd"
## The calf engine from its crank to the carbon lining, by hand: metering valves, needles, the plug
## put together on the next bench, the spring under it and the bricks round the fire.
func run() -> void:
	await begin()
	await build_pages("Metering valves","Carbon lining")
	finish("LEG_ENGINE_THROTTLE")
