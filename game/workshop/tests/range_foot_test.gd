extends "res://tests/eye_bench_test.gd"

func run() -> void:
	await section(0,0)

func section(first: int, last: int) -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("head_range"))
	expect(game.equipment.get_equipment("eye_drive").stored(),"Eye on its deck at the range finder boundary")
	station = game.manual_placement_guidance._free_station("head_range")
	work_on("head_range")
	latch = game.equipment.get_equipment("range_drive")
	await frames(4)
	if first>0:await supply_bench_pages(first)
	elif not await hung(build):
		finish("RANGE")
		return
	for i in range(first,last+1):
		if not await fit_pages(i,i):break
		if i==(first+last)/2:await reload_page(i)
	finish("RANGE")

func reload_page(i: int) -> void:
	game.save.path = path
	expect(game.save.save_now().is_empty(),"Save "+pages()[i].title)
	game.free()
	await frames(1)
	adopt(instantiate_workshop(self,{"save_path":path}))
	await frames(8)
	game.set_paused(false)
	latch = game.equipment.get_equipment("range_drive")
	expect(game.restored_save and page_done(build,i),"Restore "+pages()[i].title)
	preload("res://scripts/workshop_save.gd").delete(path)

func tried(command: String) -> bool:
	await frames(4)
	if not await at_hand(command):return false
	expect(latch.arrows.visible,command+" direction before touching")
	if command in ["press","raise"]:
		await drag_axis(4)
		await let_go()
		expect(not latch.made.has(command) and is_zero_approx(latch.amount),"Partial "+command+" returns")
		if not await at_hand(command):return false
	await drag_axis(12)
	expect(latch.amount>=1 and latch.arrows.visible,command+" reaches stop")
	check_solids()
	await let_go()
	expect(latch.made.has(command),command+" by hand")
	return latch.made.has(command)

func drag_axis(ticks: int) -> void:
	driver.click()
	await frames(2)
	for tick in ticks:
		var motion := InputEventMouseMotion.new()
		motion.relative = latch.screen_axis(latch.pending())*9
		game.automation.send(motion)
		await frames(1)

func taken(sid: String) -> bool:
	if sid.begins_with("HD-667"):await pose_to(station,Basis(Vector3.UP,-PI/3 if sid.ends_with("001") else PI/3))
	if sid.begins_with("HD-665-R"):await pose_to(station,Basis.IDENTITY)
	if sid.begins_with("HD-668"):await pose_to(station,Basis(Vector3.UP,PI/2))
	if sid.begins_with("R-10"):await pose_to(station,Basis(Vector3.UP,-PI/2))
	if sid.begins_with("HD-673"):await pose_to(station,Basis.IDENTITY)
	if sid.begins_with("L-06006"):await pose_to(station,Basis(Vector3.UP,PI))
	return await super(sid)
