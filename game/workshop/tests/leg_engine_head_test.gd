extends "res://tests/kit/leg_engine_bench.gd"
## The calf engine's head, by hand: belt, motor, ignition, cover and valve block; then the finished
## engine goes up in both hands.
func run() -> void:
	await begin()
	await build_pages("Belt","Valve block")
	expect(game.model.milestone(BUILD,"ready"),"every page done leaves the engine ready")
	var stale: Array = Roundtrip.stale_solids(game).filter(func(line):return str(line).begins_with(BUILD))
	expect(stale.is_empty(),"built piece by piece, its solids are what its pieces make from nothing: "+str(stale))
	await lifted()
	finish("LEG_ENGINE_HEAD")
