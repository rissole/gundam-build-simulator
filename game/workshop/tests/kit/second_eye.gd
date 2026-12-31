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
	var cuts: Array = [[9],[9],[5],[5,7,8],[6,9],[4,8,10]][index]
	var start := 0
	for i in cuts.size()+1:
		var label := "first" if i==0 else "last" if i==cuts.size() else "middle" if i==1 else "late"
		var end: int = cuts[i] if i<cuts.size() else page.objectives.size()
		var rows: Array = page.objectives.slice(start,end)
		if test_part(label):
			if not await fit_rows(page,rows):return
			if end==page.objectives.size():expect(page_done(build,index),page.title+" finished")
			else:expect(game.manual_progress.evaluation(build,index).current==end,"Reached row %d of "%end+page.title)
		elif i<cuts.size():
			for row in rows:Stages.new(game)._fill(build,row.slots)
			await frames(3)
		start = end

# One stack spans several of the first eye's pages. A turn to reach
# the focus gears must not use up the turn for fitting the housing.
func taken(sid: String) -> bool:
	moved.clear()
	return await super(sid)

# Earlier saves put the first camera in the middle of the shared shelf.
# The second camera must find space alongside it without moving the first.
func shelve() -> bool:
	var first: Node3D = game.bodies.head_eye
	var deck: Node3D = game.components.finished_rest("head_eye")
	var here := deck.to_local(first.global_position)
	here.x = 0
	first.global_position = deck.to_global(here)
	await frames(3)
	var before := first.global_transform
	if not await super():return false
	expect(first.global_transform.is_equal_approx(before) and game.equipment.get_equipment("eye_drive").stored(),"The first camera stays on its rest")
	expect(latch.made.has("shelve"),"Placing the second camera completes the trip")
	return true
