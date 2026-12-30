extends "res://tests/chest_cup_saddle_input_test.gd"
## The gear ratio is three turns per half turn. A turn and three quarters
## brings the saddle to the mouth-down bowl without turning the crane load.
func run() -> void:
	if not await start("chest_cup"):finish_as("CUP_ON");return
	bind()
	driver=PlayerDriver.new(game)
	task="socket_crown"
	expect(stages.cup_saddle().is_empty(),"closed bowl and bolted saddle")
	game.manual_progress.refresh()
	await frames(8)
	expect(game.manual_progress.tracked().get("page")==23,"chapter reaches page 11")
	var fork=game.equipment.get_equipment("socket_fork")
	expect(not crane._ready_error(task).is_empty(),"no lift before turning")
	var controls=fork.controls()
	if controls.is_empty():expect(false,"wheel offered");finish_as("CUP_ON");return
	var grip=controls[0]
	await driver.stage_aim("wheel",grip.point,Vector3(-.975,.05,3.68))
	await frames(6)
	expect(game.target.get("action")=="cup_up" and game.manual_control_guidance.objective.get("command")=="cup_up","wheel aimed and lit "+game.hud.target_label.text)
	driver.click()
	await frames(2)
	for i in 16:
		var event=InputEventMouseMotion.new()
		event.relative=Vector2.RIGHT.rotated(i*TAU/8)*24
		game.automation.send(event)
		await frames(1)
		if i==7:
			expect(fork.stroke>0 and fork.stroke<1,"part turn")
			var path:="user://cup-wheel-%d.json"%OS.get_process_id()
			expect(RoundTrip.Save.new(game,path).write(game.save.snapshot()).is_empty(),"wheel save")
			var twin=await RoundTrip.boot_isolated(self,path)
			expect(twin.runtime.node(JOINT).global_transform.is_equal_approx(fork.body.global_transform),"saved angle")
			twin.get_parent().free()
			DirAccess.remove_absolute(path)
	driver.click(MOUSE_BUTTON_LEFT,false,false)
	await frames(4)
	expect(fork._done("cup_up") and fork.body.global_basis.is_equal_approx(game.runtime.node("chest_cup").global_basis),"mouth down at 105 degrees "+str(fork.capture()))
	if fork._done("cup_up"):await flight()
	finish_as("CUP_ON")

func flight() -> void:
	expect(crane.next_trip()==task and crane._ready_error(task).is_empty(),"crown eye next "+crane.next_trip()+" "+crane._ready_error(task))
	await seen(task)
	game.player.global_position=PlayerDriver.on_pad(crane)
	await frames(5)
	ends_clear([task],JOINT)
	ways_clear([task],JOINT)
	if await ride_route(task,17.0):
		expect(game.model.assemblies.chest_cup.parent==JOINT,"bowl on S")
		expect(ride.request("magnets")=="Fasten the cup" and crane.attached_count()==1,"crown held")
		expect(game.runtime.node("chest_cup").global_transform.is_equal_approx(crane.receiver_pose),"no jump at contact")

func on_magnets() -> void:pass
func lets_go() -> bool:return false
