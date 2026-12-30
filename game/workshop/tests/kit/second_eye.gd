extends "res://tests/eye_bench_test.gd"

func stack(index: int) -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("head_second"))
	work_on("head_second")
	latch = game.equipment.get_equipment("second_drive")
	station = nearest_empty()
	bench = bench_of(station)
	if index:
		await supply_bench_pages(index)
	elif not await hung(build):
		return
	await fit_pages(index,index)
