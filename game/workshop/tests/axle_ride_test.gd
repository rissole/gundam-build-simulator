extends "res://tests/flange_ride_test.gd"
## Both finished axles by crane with the rider's own keys: the head's two grips take one over its
## shoulder on the axle block, the platform's button swings it from its tongue to lying in the air, and
## it lands with its side plate on the joint flange. The screws are supplied.

func run() -> void:
	if await begin("booster_piped"):
		bind()
		head = game.equipment.get_equipment("engine_head")
		for unit in [1,2]:
			var task := "axle_%d"%unit;var id := "booster_axle_%d"%unit
			# Between the two trips the way back up to the hook is lit, not the load.
			var lit := func():return crane.markers.values().any(func(mark):return mark.visible) or cued_machine_control("service_crane")
			await travel(120,lit)
			expect(tracked() == [ENGINE,2+unit] and lit.call(),task+": the manual asks for it and it is lit: "+str(tracked()))
			if not await ride_route(task,NAN,Vector3.ZERO,HIGH,[] as Array[Vector2],[] as Array[String],turned.bind(task)):break
			expect(str(game.model.assemblies[ENGINE].slots[task]) == id and not page_done(2+unit),task+": it stands on the flange, its screws to come")
			var error: String = Stages.new(game).fill_whole(ENGINE,game.runtime.definition(ENGINE).manual[2+unit].slots)
			await frames(4)
			expect(error.is_empty() and page_done(2+unit),task+": screwed on, its page is done: "+error)
	expect(game.model.integrity_errors().is_empty(),"every piece is in one place: "+str(game.model.integrity_errors()))
	finish_as("AXLE_RIDE")

func on_magnets() -> void:
	lands_clear(game.runtime.node(crane.uid),pieces_of(game.equipment.get_equipment("engine_cart"))+pieces_of(game.runtime.node(ENGINE)),crane.uid+": ")

## Held E on the platform's button swings it down; let go half way it stays, and it doesn't land like that.
func turned(task: String) -> bool:
	var label := task+": "
	await board()
	# Straight up off its shoulder, held C stands it back there.
	var home: Vector3 = crane.source_pose.origin
	leads_to(ride,label)
	await hold_key(KEY_C,func():return on_rests(home),900)
	expect(on_rests(home) and crane.attached_count() == 4,label+"held C stands it back on the block: %s '%s' '%s'"%[crane.load_pose().origin,ride.blocked_reason,crane.blocked_reason])
	await hold_key(KEY_SPACE,func():return ride.phase == "fly",1500)
	expect(ride.carrying(),label+"and it lifts off again: "+ride.blocked_reason+crane.blocked_reason)
	if not ride.carrying():return false
	await board()
	expect(head.over < 1.0 and not ride.ghost_ready or not head.turn_ready(),label+"it isn't ready to land upright")
	await hold_key(KEY_SPACE,func():return head.turn_ready())
	expect(head.turn_ready(),label+"high enough it can turn: "+head.kit_error("over",1))
	if not await at_button(label):return false
	expect(head.arrows.ghost.is_visible_in_tree(),label+"arrowheads show the way")
	driver.key(KEY_E)
	await travel(600,func():return head.over > .5)
	driver.key(KEY_E,false);await frames(45)
	var half: float = head.over
	await frames(20)
	expect(half > .45 and half < .8 and is_equal_approx(head.over,half),label+"let go half way it stays there: %.2f"%half)
	var hung: Transform3D = ride.load_frame
	var saved: Dictionary = crane.capture()
	expect(crane.validate(saved).is_empty(),label+"a save half way: "+str(crane.validate(saved)))
	crane.apply(saved);head.apply({})
	await frames(2)
	expect(ride.load_frame.is_equal_approx(hung) and is_equal_approx(head.over,half),label+"loaded, it hangs as it did")
	await board()
	var said: Array = await heard([KEY_C],240)
	expect(said.back() == "Finish turning",label+"held C over the block says what comes first: "+str(said))
	await hold_key(KEY_SPACE,func():return head.turn_ready())
	if not await at_button(label):return false
	driver.key(KEY_E)
	await travel(600,func():return head.over == 1.0)
	driver.key(KEY_E,false);await frames(ride.ASK_TICKS+2)
	expect(head.over == 1.0 and ride.load_frame.basis.is_equal_approx(crane.receiver_pose.basis),label+"held again it lies as it lands: %.3f %s"%[head.over,head.blocked_reason])
	await board()
	return head.over == 1.0

func at_button(label: String) -> bool:
	driver.look(head.kit.grip_point("over"));await frames(2)
	expect(game.target.get("controller") == head and game.target.get("action") == "kit:over",label+"the rider aims at the button: %s"%game.target.get("action",""))
	return game.target.get("controller") == head
