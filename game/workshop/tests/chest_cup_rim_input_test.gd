extends "res://tests/kit/crane_ride_check.gd"
const CUP := "chest_cup"
const TASK := "socket_rim"

func run() -> void:
	if not await start(CUP):finish_as("CUP_RIM");return
	bind()
	await frames(6)
	expect(game.manual_progress.tracked().title=="Rim","the rim is first")
	expect(crane.next_trip()==TASK and crane._ready_error(TASK).is_empty(),"ready for rim")
	ends_clear([TASK],CUP)
	ways_clear([TASK],CUP)
	if await ride_route(TASK,17.0,Vector3.ZERO,3.5):
		expect(game.model.assemblies.chest_cup.location=="support:cup_trestles","rim lands on trestles")
		expect(game.manual_progress.tracked().title=="Four petals","next page")
	finish_as("CUP_RIM")
