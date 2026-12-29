extends "res://tests/kit/pump_bench.gd"
## Both long holds occupied. Take the two discs from the same low shelf in
## order, then walk the largest hand load through the staging gap to bench 3.

func run() -> void:
	await begin()
	var stages := Stages.new(game)
	var error := stages._booster_bands()
	expect(error.is_empty(),"Set up the two pinned bands: "+error)
	await frames(10)
	if await hung(PUMP):
		error = stages.fill_whole(PUMP)
		expect(error.is_empty(),"Finish the first pump: "+error)
		await frames(5)
		if await hung(SECOND):
			await walk_frame()
	finish("PUMP_CARRY")

func walk_frame() -> void:
	var shelf: Node3D = game.bins["bp-108"]
	var point: Vector3 = game.storage.aim_point(shelf)
	await aim("middle frame on its tall shelf",point,Vector3(18.275,.025,point.z))
	expect(aimed("bin","kind","bp-108"),"middle frame: "+told())
	driver.tap(KEY_E)
	await frames(6)
	var body: WorkshopPart = game.components.held_body
	expect(is_instance_valid(body) and game.model.count_at("bp-108","bin")==0,"take one middle frame: "+toast())
	if not is_instance_valid(body):return
	# Keep facing out while sidestepping into the gap between the cassette
	# and the foot pallet. Turn towards the bench after clearing the bands.
	driver.look_angles(PI)
	await caught_up(body)
	if not await step_to(body,KEY_D,Vector3.AXIS_X,17.40):return
	if not await step_to(body,KEY_W,Vector3.AXIS_Z,-7.6):return
	if not await step_to(body,KEY_D,Vector3.AXIS_X,16.1):return
	if not await step_to(body,KEY_W,Vector3.AXIS_Z,.50):return
	if not await step_to(body,KEY_D,Vector3.AXIS_X,15.9):return
	if not await step_to(body,KEY_W,Vector3.AXIS_Z,2.93):return
	driver.look_angles(-PI/2)
	await caught_up(body)
	if not await step_to(body,KEY_D,Vector3.AXIS_Z,3.20):return
	var dest: Vector3 = game.stations[station].global_position
	if not await step_to(body,KEY_W,Vector3.AXIS_X,dest.x-.12):return
	driver.look(dest)
	await caught_up(body)
	expect(body.global_position.distance_to(body.carry_target)<.04 and game.player.is_on_floor(),"reach the second stand carrying the frame")

## Release before the target to allow for braking. No staging mid-walk.
func step_to(body: WorkshopPart, code: Key, axis: int, goal: float) -> bool:
	var direction := signf(goal-game.player.global_position[axis])
	var worst := 0.0
	driver.key(code)
	for tick in 480:
		await frames(1)
		worst = maxf(worst,body.global_position.distance_to(body.carry_target))
		var v: float = game.player.velocity[axis]
		if (goal-game.player.global_position[axis])*direction<=v*v/32.0:break
	driver.key(code,false)
	await frames(14)
	var reached := absf(game.player.global_position[axis]-goal)<.06
	expect(reached and game.player.is_on_floor(),"walk to %.2f, reached %s"%[goal,game.player.global_position])
	expect(game.components.held_body==body and worst<.04,"keep the frame in hand, deviation %.3f at %s"%[worst,game.player.global_position])
	return reached and game.components.held_body==body
