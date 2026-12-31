extends "res://tests/kit/crane_ride_check.gd"
const CUP := "chest_cup"
const TASK := "socket_rim"

func run() -> void:
	if not await start("chest_cup"):finish_as("CUP_RIM");return
	bind()
	for mounted in ["left_leg","right_leg"]:
		expect(game.model.assemblies[mounted].parent=="pelvis",mounted+" is mounted before the cup flight")
	expect(game.model.assemblies.chest_base.location=="support:chest_lift_bed","the chest is still being built on its lift: "+str(game.model.assemblies.chest_base.location))
	var builds: Dictionary = game.model.assemblies
	expect(builds.chest_turn.location=="support:turn_stand" and game.model.milestone("chest_turn","ready"),"locked on S")
	expect(builds.chest_neck.parent=="chest_base" and builds.chest_foot.parent=="chest_base" and builds.chest_nest.parent=="chest_neck","both pairs empty")
	expect(game.model.milestone("chest_gear","ready"),"trestles still standing")
	await frames(6)
	expect(game.manual_progress.tracked().title=="Rim","the rim is first")
	expect(crane.next_trip()==TASK and crane._ready_error(TASK).is_empty(),"ready for rim")
	ends_clear([TASK],CUP)
	ways_clear([TASK],CUP)
	if await ride_route(TASK,17.0,Vector3.ZERO,3.5):
		expect(game.model.assemblies.chest_cup.location=="support:cup_trestles","rim lands on trestles")
		expect(game.manual_progress.tracked().title=="Four petals","next page")
	finish_as("CUP_RIM")
