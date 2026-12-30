extends "res://tests/chest_cup_saddle_input_test.gd"
## Bring the bowl from the trestles. The crown keeps the load through screw three.
const View = preload("res://scripts/player_controller.gd")

func fasten(sid: String) -> bool:
	var near:=Vector3(-2.57,.04,6.03)
	if sid==fasteners.front():
		game.manual_progress.pin("power_core",0)
		expect(View.crouch_eye(game,near)==View.CROUCHED_EYE,"other work leaves the eye alone")
		game.manual_progress.pin(JOINT,24)
		var mid:=View.crouch_eye(game,near+Vector3.LEFT*.25)
		expect(mid>.45 and mid<View.CROUCHED_EYE,"ease into the opening")
	expect(is_equal_approx(View.crouch_eye(game,near),.45),"low view for "+sid)
	if not await super(sid):return false
	if sid==fasteners.back():
		expect(View.crouch_eye(game,near)==View.CROUCHED_EYE,"normal target before release")
		expect(game.camera.position.y>.45 and game.camera.position.y<View.CROUCHED_EYE,"rise without jumping")
		await frames(12)
		expect(is_equal_approx(game.camera.position.y,View.CROUCHED_EYE),"settled at ordinary crouch")
	return true

func run() -> void:
	if not await start("chest_cup"):finish_as("CUP_INSIDE");return
	bind()
	driver=PlayerDriver.new(game)
	task="socket_crown"
	expect(stages.cup_saddle().is_empty(),"bolted saddle")
	game.equipment.get_equipment("socket_fork").work(JOINT,"cup_up")
	game.manual_progress.pin(JOINT,23)
	fasteners=game.runtime.definition(JOINT).manual[24].slots
	await frames(8)
	await flight()
	expect(game.model.milestone(JOINT,"cup_set"),"four M20s inside")
	finish_as("CUP_INSIDE")
