extends "res://tests/kit/leg_engine_bench.gd"

func run() -> void:
	adopt(await boot_workshop("cockpit_wheels"))
	expect(Stages.new(game).supply_cockpit("cockpit_wheels",0,1).is_empty(),"start the first bearing")
	var machine: Node = game.equipment.get_equipment("cockpit_work")
	await frames(4)
	var entry: Dictionary = machine.controls()[0]
	var bearing: MeshInstance3D = entry.node
	var seat: Transform3D = game.runtime.local_slot_pose("drive_1","CH-402__001",false)
	await aim("bearing",entry.point,front("prep7"))
	expect(aimed("equipment","action",entry.action),"reach the bearing "+told())
	driver.click()
	await frames(2)
	expect(bearing.position.distance_to(seat.origin)>.05,"a click leaves the bearing proud")
	var direction: Vector2 = machine._direction(entry.action)
	for pixels in [1,41,-21,32,32]:
		var event := InputEventMouseMotion.new()
		event.relative = direction*pixels
		game.automation.send(event)
		await frames(2)
		if pixels==1:expect(machine.stroke>0 and machine.stroke<.02,"one pixel starts the press")
		if pixels==41:expect(is_equal_approx(machine.stroke,42.0/85),"half press")
		if pixels==-21:expect(is_equal_approx(machine.stroke,21.0/85),"draw the bearing back")
	driver.click(MOUSE_BUTTON_LEFT,false,false)
	await frames(2)
	expect(bearing.transform.is_equal_approx(seat) and machine.made.has(entry.action),"bearing seats at full travel")
	finish("COCKPIT_PRESS")
