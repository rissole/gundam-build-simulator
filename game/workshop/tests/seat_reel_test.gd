extends "res://tests/kit/seat_bench.gd"

func run() -> void:await exercise(7,11)

func gesture(command: String) -> bool:
	if command=="tug_0":
		expect(not game.equipment.busy_reason("build:seat_reel").is_empty(),"the untested reel stays on its stand")
		await interrupted_pull()
	var made := await super(command)
	if command=="tug_1":
		expect(game.equipment.busy_reason("build:seat_reel").is_empty(),"the tested reel can be carried")
	return made

## The earlier turns stay complete. Loading a partial pull must still ask for
## the slow pull before the player can test the lock.
func interrupted_pull() -> void:
	var hand: Node = game.equipment.get_equipment("seat_work")
	await frames(3)
	var point: Vector3 = hand.controls()[0].point
	await aim("partial pull",point,front(station,point.x-game.stations[station].global_position.x))
	expect(aimed("equipment","action","tug_0"),"aim at the free belt")
	driver.click()
	await frames(1)
	var motion := InputEventMouseMotion.new()
	motion.relative = Vector2.UP*16
	game.automation.send(motion)
	await frames(1)
	expect(hand.held=="tug_0" and hand.amount>0 and hand.amount<1,"belt partway out")
	path = "user://seat-reel-%d.json"%OS.get_process_id()
	game.save.path = path
	expect(game.save.save_now().is_empty(),"save during the slow pull")
	driver.click(MOUSE_BUTTON_LEFT,false,false)
	await frames(3)
	var loaded: Node = await Roundtrip.boot_isolated(self,path)
	var reel: Node = loaded.equipment.get_equipment("seat_work")
	expect(loaded.restored_save and reel.done==hand.done and not reel.done.has("tug_0"),"restore completed turns only")
	expect(reel.amount==0 and reel.held.is_empty() and reel._active()=="tug_0","repeat the slow pull after loading")
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(path)
