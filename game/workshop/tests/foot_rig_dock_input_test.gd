extends "res://tests/kit/foot_rig_input_section.gd"
## The finished left foot from the Foot cradle's end to its seat on the leg rig,
## worked whole by the player's input (foot_rig_input_section.gd): Up, the drive
## lever, the cradle's ring. A pressed lift stops for a second press, for
## something in its way and for a player who walks off, each with one reason,
## and never goes on by itself.

func run() -> void:
	if not await begin("left_leg_build"):finish("FOOT_RIG_DOCK_INPUT");return
	# Someone under the foot stops it on its way down.
	await supply(carrier,{"path":1.0})
	if await press(carrier,"kit:down","down onto someone","Lower"):
		driver.stage_pose("under the foot",Vector3(14.1,.05,6.5))
		for tick in 200:
			await frames(1)
			if not carrier.moving:break
		expect(not carrier.moving and carrier.path>.5 and carrier.path<1.0 and carrier.blocked_reason=="Step out from under the foot rig." and game.hud.toast_label.text==carrier.blocked_reason,"under the foot rig, it stops short of the player and says so: \"%s\" (path %.5f)"%[carrier.blocked_reason,carrier.path])
	await step_off()
	await supply(carrier,{"path":0.0})
	# In the way: it stops, says what to do, and stays stopped once clear.
	var block:=StaticBody3D.new();block.set_meta("player_name","tool cart");block.collision_layer=PhysicsLayers.WORLD;var shape:=CollisionShape3D.new();shape.shape=BoxShape3D.new();shape.shape.size=Vector3(1.6,.2,.4)
	block.add_child(shape);game.add_child(block)
	var top: AABB=load_box();block.global_position=Vector3(top.get_center().x,top.end.y+.45,top.get_center().z);await frames(2)
	if await press(carrier,"kit:up","something over the foot","Raise"):
		for tick in 200:
			await frames(1)
			if not carrier.moving:break
		var reason: String=carrier.blocked_reason
		expect(not carrier.moving and carrier.path>0.0 and carrier.path<1.0 and reason=="The tool cart blocks the foot rig. Move the tool cart clear." and game.hud.toast_label.text==reason and carrier.kit.parts.up.lamp_state==-1,"held up, it stops, red, and says \"%s\" (toast \"%s\", path %.3f)"%[reason,game.hud.toast_label.text,carrier.path])
		game.remove_child(block);var held: float=carrier.path
		await frames(20)
		expect(carrier.path==held and not carrier.moving,"clear again, it waits for another press")
	# Walking off stops it.
	if await press(carrier,"kit:up","walked away from","Raise"):
		await frames(30)
		var climbing: float=carrier.path
		driver.stage_pose("off to the hip",carrier.post_stand()+Vector3(0,0,10));await frames(30)
		expect(climbing>0.0 and carrier.path<1.0 and not carrier.moving and carrier.blocked_reason=="Stay by the foot rig while it moves." and game.hud.toast_label.text==carrier.blocked_reason,"walked off, it stops and says so: "+carrier.blocked_reason)
	# While it runs, the drive waits; pressing Down stops it even though it could not run yet.
	if await press(carrier,"kit:up","back at the post","Raise"):
		await frames(20)
		await refused(carrier,"kit:drive","Wait for the foot rig to stop.","the lift under way: drive")
		if await press(carrier,"kit:down","Down while it rises","Stop"):
			await frames(30);expect(not carrier.moving,"Down stops the rise")
	if await press(carrier,"kit:down","back down","Lower"):
		await watch("path",0.0);await frames(6)
		expect(carrier.at_handover(),"it lowers to where it started")

	var times: Array=carrier.spec.durations
	if not await whole_lift(1,"raise the foot","path",1.0,times[0]):finish("FOOT_RIG_DOCK_INPUT");return
	if not await whole_drive(1,"drive to the leg rig","path",2.0,times[1]):finish("FOOT_RIG_DOCK_INPUT");return
	ring_clear("the foot on it, at the leg rig")
	# That sweep can fail: something where the ring comes past.
	game.add_child(block);block.global_position=carrier.kit.parts.turn.root.global_transform*(carrier.kit.own.turn.swept()[5][3][2] as Transform3D).origin;await frames(2)
	expect(ring_hits().size()>0,"a tool cart in the ring's way shows in its sweep")
	block.free();await frames(1)
	# The measure can fail: the old console's stand loses the foot here.
	var old:=seen(Vector3(10.37,game.camera.global_position.y,5.76))
	expect(old<SEE,"at the leg rig the old console's stand sees %d%% of the foot"%roundi(old*100))
	if not await whole_tip(1,"tip onto the leg",float(carrier.last_phase)):finish("FOOT_RIG_DOCK_INPUT");return
	expect(game.model.assemblies.foot.parent=="left_leg" and carrier.bolted_at_seat(),"the foot is seated on the left leg")
	finish("FOOT_RIG_DOCK_INPUT")
