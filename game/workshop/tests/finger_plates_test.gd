extends "res://tests/eye_bench_test.gd"

func run() -> void:
	await section(0,0)

func section(first: int, last: int) -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("foot"))
	for chapter in game.manual_progress._data.chapters:
		if chapter.id=="arm_finger":chapter.after = []
	game.manual_progress.pin("arm_finger",first)
	work_on("arm_finger")
	latch = game.equipment.get_equipment("finger_drive")
	await frames(4)
	if first>0:await supply_bench_pages(first)
	elif not await hung(build):
		finish("FINGER")
		return
	for i in range(first,last+1):
		if not await fit_pages(i,i):break
		if i==(first+last)/2:await reload_page(i)
	finish("FINGER")

func set_on_bench() -> bool:
	station = game.manual_placement_guidance._free_station(build)
	bench = bench_of(station)
	return await super()

func reload_page(i: int) -> void:
	game.save.path = path
	expect(game.save.save_now().is_empty(),"Save "+pages()[i].title)
	game.free()
	await frames(1)
	adopt(instantiate_workshop(self,{"save_path":path}))
	await frames(8)
	game.set_paused(false)
	latch = game.equipment.get_equipment("finger_drive")
	expect(game.restored_save and page_done(build,i),"Restore "+pages()[i].title)
	preload("res://scripts/workshop_save.gd").delete(path)
