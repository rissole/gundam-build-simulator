extends "res://tests/kit/leg_engine_bench.gd"

func run() -> void:
	adopt(await boot_workshop("cockpit_floor"))
	expect(Stages.new(game).supply_cockpit("cockpit_floor",12,4).is_empty(),"place the first stud")
	var machine: Node = game.equipment.get_equipment("cockpit_work")
	expect(game.model.stock_pocket("ch-474").ok and driver.select_kind("ch-474"),"keep the stud stack selected")
	await frames(5)
	var grip: Dictionary = machine.controls()[0]
	await aim("first stud",grip.point,Vector3(-6.11,.025,grip.point.z))
	expect(game.selected_kind=="ch-474" and aimed("equipment","action","turn:001"),"turn before fitting the next stud "+told())
	driver.click()
	await frames(2)
	for tick in 10:
		var event := InputEventMouseMotion.new()
		event.relative = Vector2.RIGHT*16
		game.automation.send(event)
		await frames(1)
	driver.click(MOUSE_BUTTON_LEFT,false,false)
	await frames(3)
	expect(machine.made.has("turn:001"),"the turn completes with the pocket selected")
	finish("COCKPIT_STUD")
