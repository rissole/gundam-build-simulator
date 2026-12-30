extends "res://tests/kit/crane_ride_check.gd"
const TASK := "socket_ball"
const JOINT := "chest_turn"

func run() -> void:
	if not await start("chest_bearing"):finish_as("BALL");return
	bind()
	expect(not crane._ready_error(TASK).is_empty(),"the dry cup refuses the ball")
	var stand := game.equipment.get_equipment("socket_fork") as Node
	for page in game.runtime.definition(JOINT).manual.slice(25,30):
		for row in page.objectives:
			if row.op=="operate":stand.work(JOINT,row.command)
			else:Staging.fill(game,JOINT,row.slots)
	game.manual_progress.pin(JOINT,30)
	await frames(6)
	expect(crane.next_trip()==TASK and crane._ready_error(TASK).is_empty(),"ready for the ball "+crane.next_trip()+" "+crane._ready_error(TASK))
	ends_clear([TASK],JOINT)
	ways_clear([TASK],JOINT)
	if await ride_route(TASK,17.0,Vector3.ZERO,3.5):
		expect(game.model.assemblies.socket_ball.location=="support:ball_bowl","the cup supports the ball")
		var globe: Node3D = game.runtime.node(TASK)
		var pilot := PlayerDriver.new(game)
		pilot.stage_pose("beside the cup",Vector3(.75,.04,6.21))
		await frames(3)
		pilot.look(globe.global_transform*Vector3(0,.48,0))
		await frames(4)
		expect(game.target.get("action")=="glide","grip the handle "+str(game.target.get("action")))
		expect(game.manual_control_guidance.objective.get("command")=="glide","handle lit")
		pilot.click()
		await frames(1)
		for n in 6:
			var push := InputEventMouseMotion.new()
			push.relative = Vector2(22,0)
			game.automation.send(push)
			await frames(1)
		pilot.click(MOUSE_BUTTON_LEFT,false,false)
		await frames(3)
		expect(stand._done("glide") and globe.global_basis.y.x>.15,"ball glides and stays")
	finish_as("BALL")
