extends "res://tests/kit/mount_bench.gd"

func begin() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("foot"))
	work_on("head_eye")
	for chapter in game.manual_progress._data.chapters:
		if chapter.id == build:chapter.after = []
	await frames(12)

func run() -> void:
	await begin()
	if await hung(build):await fit_pages(0,0)
	finish("EYE_BENCH")
