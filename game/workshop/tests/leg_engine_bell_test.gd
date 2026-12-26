extends "res://tests/kit/leg_engine_bench.gd"
## The calf engine's bell, by hand: from its bare liner on the next bench to the clamp round its joint.
func run() -> void:
	await begin()
	await build_pages("Bronze liner","Bell on")
	finish("LEG_ENGINE_BELL")
