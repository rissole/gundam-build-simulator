extends "res://tests/kit/leg_engine_bench.gd"

func run() -> void:
	adopt(await boot_workshop("cockpit_cage"))
	var stages := Stages.new(game)
	expect(stages.supply_cockpit("cockpit_cage",9).is_empty(),"wire the roof")
	var work: Node = game.equipment.get_equipment("cockpit_work")
	var step: Dictionary = game.manual_progress.chapters().filter(func(c):return c.id=="cockpit_cage")[0].steps[9]
	game.manual_progress.pin(step.owner,step.page)
	await frames(5)
	var entries: Array = work.controls().filter(func(e):return e.action=="light")
	expect(entries.size()==1 and not work.cabin_light.visible,"lens ready and off")
	if entries.size()==1:
		var point: Vector3 = entries[0].point
		await aim("lens",point,Vector3(-6.14,.025,point.z))
		expect(aimed("equipment","action","light"),"reach through the window "+told())
		driver.click()
		await frames(2)
		for tick in 12:
			var event := InputEventMouseMotion.new()
			event.relative = Vector2.UP*16
			game.automation.send(event)
			await frames(1)
		driver.click(MOUSE_BUTTON_LEFT,false,false)
		await frames(3)
		expect(work.made.has("light") and work.cabin_light.visible,"lens lights the cabin")
		var angle: float = work.rotor_angle
		await frames(4)
		expect(work.rotor_angle!=angle,"fan keeps running after release")
	finish("COCKPIT_LIGHT")
