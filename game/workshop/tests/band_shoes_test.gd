extends "res://tests/kit/band_bench.gd"

func run() -> void:
	await begin()
	if await hung():
		var pose: Transform3D = game.assembly_frame(BAND)
		var pivot := Vector3(.1,.19,.576)
		var mid: Vector3 = game.stations[station].global_position
		expect((pose*pivot).distance_to(mid+Vector3(-.186,0,.1))<.0002,"the handle pivot faces up over the axle")
		await fit_pages(0,0)
	finish("BAND_SHOES")
