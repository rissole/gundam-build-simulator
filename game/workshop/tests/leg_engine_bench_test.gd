extends "res://tests/kit/leg_engine_bench.gd"
## The calf engine from its bare bulkhead to the crank's first turn: off its shelf in
## aisle 1 onto a bench's long hold, then the pages by hand.
func run() -> void:
	await begin()
	saved_after = "Crankshaft"
	await lamps(0)
	if await hung():
		await lamps(1)
		await build_pages("Rod guide","Turn the crank")
		await lifted()
	finish("LEG_ENGINE_BENCH")

## The bench lamps (scripts/bench_lamp.gd): `lit` of the four burn, turned to the work,
## and none stands within reach of what hangs or is lowered there.
func lamps(lit: int) -> void:
	for tick in 20:await physics_frame
	var stands: Node = game.equipment.get_equipment("work_stands")
	var burning: Array = stands.lamps.keys().filter(func(lamp):return lamp.light.visible)
	expect(stands.lamps.size() == 4 and burning.size() == lit,"%d bench lamps, %d lit, wanted %d"%[stands.lamps.size(),burning.size(),lit])
	for lamp in burning:
		var hangs: Array = stands.lamps[lamp].filter(func(id):return game.model.assemblies.values().any(func(build):return build.location == "station:"+id))
		var way: Vector3 = (game.stations[hangs[0]].global_position-lamp.head.global_position).normalized()
		expect((-lamp.head.global_basis.z).dot(way) > .99,"the lamp is turned to the work on "+str(hangs))
	for lamp in stands.lamps:
		for id in stands.lamps[lamp]:
			var at: Vector3 = game.stations[id].global_position;var clear := INF
			for part in lamp.get_children():
				for point: Vector3 in part.mesh.get_faces():
					var seen: Vector3 = part.global_transform*point
					clear = minf(clear,Vector2(seen.x-at.x,seen.z-at.z).length() if seen.y > at.y else seen.distance_to(at))
			expect(clear > game.stations[id].get_meta("work_radius"),"%s clears work on %s: %.2f m"%[lamp.name,id,clear])
