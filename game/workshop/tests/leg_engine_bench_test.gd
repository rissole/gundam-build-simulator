extends "res://tests/kit/leg_engine_bench.gd"
## The calf engine from its bare bulkhead to the crank's first turn: off its shelf in
## aisle 1 onto a bench's long hold, then the pages by hand.
func run() -> void:
	await begin()
	saved_after = "Crankshaft"
	if await hung():
		await build_pages("Rod guide","Turn the crank")
		await lifted()
	finish("LEG_ENGINE_BENCH")
