extends "res://tests/backpack_struts_input_test.gd"
## Exercise the mounted door before the backpack occupies the rear opening.
var door_controls: Node

func run() -> void:
	if await start("backpack"):
		hang()
		door_controls = game.equipment.get_equipment("core_controls")
		for id in ["rear_12.4","rear_13.6"]:
			if not await clip_in(id) or not await cycle() or not await climb_out():break
		if checks.all(func(check):return check.passed):
			var error := await landed()
			expect(error.is_empty() and pack.active,"backpack lands after relocking "+error)
			expect(not door_controls.action_error(door_controls.UNLOCK).is_empty(),"backpack blocks the lever")
	finish_as("CORE_ROPES")

func cycle() -> bool:
	var c := door_controls
	var rig: Node = game.equipment.get_equipment("module_supports")
	for key in [c.UNLOCK,c.OPEN,c.CLOSED,c.LOCKED]:
		var entries: Array = c.controls().filter(func(entry):return entry.action==key)
		expect(not entries.is_empty(),"offered "+key+" "+c._current())
		if entries.is_empty():return false
		var point: Vector3 = entries[0].point
		if key==c.UNLOCK:
			var through := point+Vector3.FORWARD*1.8
			expect(not game.targeting.can_see(point,entries[0].allowed,true,.065,through),"the shell hides the grip from the nose")
		var why := await aim(point,func():return game.target.get("action")==key)
		driver.key(KEY_W,false)
		expect(why.is_empty(),rope.attachment+" reaches "+key+" "+why)
		if not why.is_empty():return false
		driver.key(KEY_E)
		await frames(2)
		expect(c.active==key,"hold "+key)
		var event := InputEventMouseMotion.new()
		event.relative = Vector2(0,-265) if key==c.UNLOCK else Vector2(-260 if key==c.OPEN else 260,0)
		game.automation.send(event)
		await rest(156)
		driver.key(KEY_E,false)
		await frames(6)
		var done: bool = not c.lever.home if key==c.UNLOCK else c.door.angle>90 if key==c.OPEN else c.made.has(key)
		expect(done,key+" angle "+str(c.door.angle)+" lever "+str(c.lever.angle))
		expect(rig.order_error("backpack").is_empty()==(key==c.LOCKED),"backpack gate after "+key)
		if not done:return false
	return true
