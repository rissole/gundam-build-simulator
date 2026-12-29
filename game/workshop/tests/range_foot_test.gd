extends "res://tests/eye_bench_test.gd"

func run() -> void:
	await section(0,0)

func section(first: int, last: int) -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("head_range"))
	expect(game.equipment.get_equipment("eye_drive").stored(),"Eye on its deck at the range finder boundary")
	station = game.manual_placement_guidance._free_station("head_range")
	work_on("head_range")
	await frames(4)
	if await hung(build):await fit_pages(first,last)
	finish("RANGE")

func taken(sid: String) -> bool:
	return await super(sid)
