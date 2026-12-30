extends "res://tests/eye_bench_test.gd"

func stack_section(index: int) -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("head_second"))
	work_on("head_second")
	latch = game.equipment.get_equipment("second_drive")
	station = nearest_empty()
	bench = bench_of(station)
	if index or not test_part("first"):
		await supply_bench_pages(index)
	elif not await hung(build):
		return
	var page: Dictionary = pages()[index]
	var split: int = [9,9,5,6,6,7][index]
	if test_part("first"):
		if not await fit_rows(page,page.objectives.slice(0,split)):return
		expect(game.manual_progress.evaluation(build,index).current==split,"First half of "+page.title)
	else:
		for row in page.objectives.slice(0,split):Stages.new(game)._fill(build,row.slots)
		await frames(3)
	if test_part("last"):
		if not await fit_rows(page,page.objectives.slice(split)):return
		expect(page_done(build,index),page.title+" finished")

# One stack spans several of the first eye's pages. A turn to reach
# the focus gears must not use up the turn for fitting the housing.
func taken(sid: String) -> bool:
	moved.clear()
	return await super(sid)
