extends "res://tests/kit/leg_engine_bench.gd"
## The calf engine's head, by hand: belt, motor, ignition, cover and valve block; then the finished
## engine turns upright for crane pickup.
func run() -> void:
	await begin()
	await build_pages("Belt","Valve block")
	expect(game.model.milestone(BUILD,"ready"),"every page done leaves the engine ready")
	var stale: Array = Roundtrip.stale_solids(game).filter(func(line):return str(line).begins_with(BUILD))
	expect(stale.is_empty(),"built piece by piece, its solids are what its pieces make from nothing: "+str(stale))
	expect(not game.model.move_assembly(BUILD,"held").is_empty(),"the finished engine needs the crane")
	var crane = game.equipment.get_equipment("service_crane")
	expect(game.bodies[BUILD].global_transform.is_equal_approx(crane.layout.crane_contract("upper_engine").source_pose),"the flange clamp shoulders line up with the crane")
	await frames(3);expect(crane_marks()>0,"and the crane's pickup marks light up on it, task "+crane.task)
	await saved()
	finish("LEG_ENGINE_HEAD")
