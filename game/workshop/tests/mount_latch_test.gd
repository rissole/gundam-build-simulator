extends "res://tests/kit/mount_bench.gd"
## The rest of the first mount: the end cap shuts the open slide, the ring pulled and pushed in, the
## cone refused until it was, a save with the ring out, and the test stud pressed in, lifted and freed.

func run() -> void:
	await begin()
	await supply_before(4)
	expect(latch._out(build) == 1.0,"before the cap the slide stands open")
	if await fit_pages(4,4):
		await frames(30)
		expect(latch._out(build) == 0.0,"the end cap pushes it shut")
		if await fit_ring() and await fit_pages(6,6):
			expect(game.build_finished(build) and latch.busy_reason("build:"+build).is_empty(),"the mount is finished and may go")
	finish("MOUNT_LATCH")

## The ring's page with the cone tried too early, and saved while the ring is out.
func fit_ring() -> bool:
	game.manual_progress.pin(build,5)
	await frames(3)
	for sid in pages()[5].slots:
		if not await taken(sid) or (await fitted([sid],"Pull ring")).is_empty():return false
	await cone_waits("Pull the ring")
	if not await tried("pull"):return false
	await cone_waits("Push the ring in")
	await saved_open()
	return await tried("push")

func cone_waits(words: String) -> void:
	var cone: String = latch.pieces.cone[0]
	if not await taken(cone):return
	var point: Vector3 = game.components.slot_point(build,cone)
	await aim("workbench, at the cone's place",point,front(station))
	expect(target().get("sid","") == cone and shown().contains(words),"the cone waits: "+told()+" "+shown().replace("\n"," | "))
	click()
	await frames(3)
	expect(not filled(build,cone),"and stays in the hand")
	driver.tap(KEY_1)
	await frames(2)

func saved_open() -> void:
	var filename := "user://mount-%d.json"%OS.get_process_id()
	game.save.path = filename
	var error: String = game.save.save_now()
	var loaded: Node = await Roundtrip.boot_isolated(self,filename)
	var there: Node = loaded.equipment.get_equipment("mount_latch")
	expect(error.is_empty() and loaded.restored_save and there.mounts[build].open and there._out(build) == 1.0 and there.capture() == latch.capture(),"loaded, the ring is still out: "+error)
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(filename)
	await frames(2)
