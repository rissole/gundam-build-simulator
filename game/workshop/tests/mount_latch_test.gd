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
	driver.tap(KEY_9)
	await frames(2)
	for corner in [Vector3(.076,-.01,.076),Vector3(.076,-.01,-.076),Vector3(.07,-.01,.05),Vector3(-.076,-.01,.076)]:
		await aim("workbench, at the mount's base",game.runtime.node(build).to_global(corner),front(station))
		if target().get("type","") == "assembly":break
	expect(target().get("build","") == build and key_line() == "" and shown().contains("Finish the mount"),"half done, the mount says so and offers no carry: "+shown().replace("\n"," | ")+" / "+key_line())
	driver.tap(KEY_E)
	await frames(4)
	expect(game.model.assemblies[build].location == "station:"+station,"and E leaves it on the stand")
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

## The ring let go of in mid-pull, past where the stud comes free: once by a save with the hand still on it.
func tried(command: String) -> bool:
	if command == "free" and not await saved_half():return false
	return await super(command)

func saved_half() -> bool:
	var before: Dictionary = latch.capture()
	if not await at_hand("pull"):return false
	await stroke("ring",out(),.8,true)
	expect(not latch.mounts[build].caught and not latch.mounts[build].open and not made("free"),"held at 56 of 70 pixels, the stud is free and the ring not yet out")
	driver.tap(KEY_ESCAPE)
	await frames(2)
	var filename := "user://mount-half-%d.json"%OS.get_process_id()
	game.save.path = filename
	var error: String = game.save.save_now()
	var loaded: Node = await Roundtrip.boot_isolated(self,filename)
	var there: Node = loaded.equipment.get_equipment("mount_latch")
	await frames(20)
	expect(error.is_empty() and loaded.restored_save and there.mounts[build].made.has("shut") and there.busy_reason("build:"+build).is_empty(),"saved like that and loaded, the ring is home and the mount may go: "+error)
	var old := before.duplicate(true)
	old[build] = {"made":{"pull":true,"push":true,"test":true},"open":false,"caught":false}
	expect(there.validate(old).is_empty(),"a save from before, which left that out, still loads")
	there.apply(old)
	await frames(20)
	expect(there.mounts[build].made.has("shut"),"and is put right")
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(filename)
	if game.paused:driver.tap(KEY_ESCAPE)
	await frames(2)
	await let_go()
	expect(made("free") and made("shut") and is_zero_approx(latch._out(build)),"let go there, the springs take the ring home and the test is passed")
	latch.apply(before)
	await frames(6)
	return not made("free")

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
