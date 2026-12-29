extends "res://tests/kit/seat_bench.gd"

var repeated := false

func run() -> void:await exercise(34,34)

func gesture(command: String) -> bool:
	# Start at the other shoulder. The counter must advance before tongue one.
	if command=="sit_1":command = "sit_4"
	elif command=="sit_4":command = "sit_1"
	var hand: Node = game.equipment.get_equipment("seat_work")
	await frames(5)
	var entries: Array = hand.controls().filter(func(entry):return entry.action==command)
	expect(not entries.is_empty() and hand.ghost.is_visible_in_tree(),"lit "+command)
	if entries.is_empty():return false
	var point: Vector3 = entries[0].point
	if command=="sit_0":
		await aim(command,point,Vector3(point.x,.025,3.1))
		expect(hand.action_error(command)==hand.Refusal.WRONG_SIDE,"the back of the seat refuses entry")
		await aim(command,point,Vector3(point.x,.025,5.75))
		driver.key(KEY_W)
		await frames(34)
		driver.key(KEY_W,false)
		await frames(5)
		expect(game.player.global_position.z>point.z,"walking into the pan stops in front of the seat")
		await aim(command,point,Vector3(point.x,.025,5.65))
	else:
		expect(hand.sitting,"still seated before "+command)
		var delta: Vector3 = game.bodies[build].global_basis.inverse()*(point-game.camera.global_position)
		var event := InputEventMouseMotion.new()
		event.relative = Vector2(hand.yaw-atan2(-delta.x,-delta.z),hand.pitch-atan2(delta.y,Vector2(delta.x,delta.z).length()))/.0022
		game.automation.send(event)
		await frames(3)
	if command=="sit_5":expect(not game.hud.work_row.is_visible_in_tree(),"release has no turn prompt")
	var ready := aimed("equipment","action",command)
	expect(ready,"aim "+command+" "+told()+" "+shown())
	if not ready:
		var ray := PhysicsRayQueryParameters3D.create(game.camera.global_position,point,game.WORLD_MASK)
		ray.exclude = [game.player.get_rid()]
		print("SIGHT ",game.camera.global_position," to ",point," ",game.get_world_3d().direct_space_state.intersect_ray(ray))
		return false
	await frames(2)
	expect(hand.ghost.material.get_shader_parameter("glow_color")==hand.Target.GHOST_READY_COLOR,"green "+command)
	driver.tap(KEY_E)
	await frames(24 if command=="sit_5" else 10)
	expect(hand.done.has(command),"completed "+command+" "+told())
	if command=="sit_0":
		driver.tap(KEY_ESCAPE)
		expect(game.paused,"Esc pauses while seated")
		driver.tap(KEY_ESCAPE)
		expect(not game.paused and hand.sitting,"Esc resumes without leaving the seat")
		expect(hand.sitting and game.camera.global_basis.z.z<-.8,"the view faces out over the hall")
	if command=="sit_4":
		var rows: Array = steps()[-1].definition.objectives
		var groups := preload("res://scripts/manual_objectives.gd").grouped_rows(game,build,rows,range(rows.size()),[],2)
		expect(groups[2].met==1 and groups[2].total==4,"one tongue latched out of order")
	if command=="sit_2" and not repeated:
		repeated = true
		driver.tap(KEY_Z)
		await frames(10)
		expect(hand.done.has(command),"Z leaves the second tongue latched")
	if command=="sit_5":
		expect(game.player.global_position.distance_to(hand.entry_feet)<.025,"return to free entry point")
		var obstacle := StaticBody3D.new()
		var shape := CollisionShape3D.new()
		shape.shape = BoxShape3D.new()
		shape.shape.size = Vector3(.2,1,.2)
		obstacle.add_child(shape)
		game.add_child(obstacle)
		obstacle.global_position = hand.entry_feet+Vector3.UP*.5
		obstacle.force_update_transform()
		hand._exit()
		expect(not game.save.player_blocked_at(game.player.global_position) and game.player.global_position.distance_to(hand.entry_feet)<.42,"a blocked entry gives the closest clear floor")
		obstacle.free()
		expect(not hand.sitting and not game.desktop_input.modal_active() and game.camera.transform.is_equal_approx(hand.standing_view),"button releases the belts and restores the view")
	return hand.done.has(command)
