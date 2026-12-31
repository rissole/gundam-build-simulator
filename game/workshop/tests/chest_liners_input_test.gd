extends "res://tests/chest_turn_input_test.gd"

func run() -> void:await bearing(25)

func floors(point: Vector3) -> Array:
	# Work outside the 465 mm lip, looking down the insertion path.
	var choices := super(point)
	if point.x>-.7:
		choices.push_front(Vector3(.62,.04,6.03))
	return choices

func bearing(index: int) -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("chest_bearing"))
	drive = game.equipment.get_equipment("socket_fork")
	var pages: Array = game.runtime.definition(ID).manual
	for i in range(25,index):
		for row in pages[i].objectives:
			if row.op=="operate":drive.work(ID,row.command)
			else:Staging.fill(game,ID,row.slots)
	game.manual_progress.pin(ID,index)
	await frames(6)
	for row in pages[index].objectives:
		if row.op=="operate":
			await control(row.command)
			if not drive._done(row.command):break
		else:
			for sid in row.slots:
				await put(ID,sid)
				if not filled(ID,sid):finish("SHOULDER_BEARING");return
	expect(page_done(ID,index),"complete "+pages[index].title)
	finish("SHOULDER_BEARING")
