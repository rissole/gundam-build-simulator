extends "res://tests/kit/leg_engine_bench.gd"

func run() -> void:
	await exercise("cockpit_wheels",3,"spin1")

func exercise(stage: String, before: int, cmd: String) -> void:
	adopt(await boot_workshop(stage))
	var stages := Stages.new(game)
	var error := stages.supply_cockpit(stage,before)
	expect(error.is_empty(),"Prepare "+stage+" "+error)
	var machine: Node = game.equipment.get_equipment("cockpit_work")
	var step: Dictionary = game.manual_progress.chapters().filter(func(c):return c.id==stage)[0].steps[before]
	game.manual_progress.pin(step.owner,step.page)
	for obj in step.definition.objectives:
		if obj.get("command")==cmd:break
		match obj.op:
			"seat":expect(stages._mount_cylinder(obj.slot,step.owner,obj.slot).is_empty(),"seat "+obj.slot)
			"fit":stages._fill(step.owner,obj.slots)
			"operate":machine.work(step.owner,obj.command)
	await frames(8)
	var entries: Array = machine.controls().filter(func(e):return e.action==cmd)
	expect(entries.size()==1,"offer "+cmd)
	if entries.size()==1:
		var row: Dictionary = entries[0]
		var feet := Vector3(-6.15,.025,6.5) if stage=="cockpit_floor" else front(game.runtime.definition(step.owner).only_station)
		await aim(cmd,row.point,feet)
		expect(aimed("equipment","action",cmd),cmd+" in reach "+told())
		driver.click()
		await frames(2)
		for tick in 12:
			var event := InputEventMouseMotion.new()
			event.relative = machine._direction(cmd)*16
			game.automation.send(event)
			await frames(1)
			if tick==4:expect(machine.stroke>0 and machine.stroke<1,"partial stroke")
		driver.click(MOUSE_BUTTON_LEFT,false,false)
		await frames(4)
		expect(machine.made.has(cmd),"finish "+cmd)
		expect(machine.validate(machine.capture()).is_empty(),"save "+cmd)
	finish("COCKPIT_"+cmd.to_upper())
