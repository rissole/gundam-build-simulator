extends "res://tests/kit/crane_ride_check.gd"
const Halves := ["socket_half_1","socket_half_2"]

func run() -> void:await carry_half(0)

func carry_half(index: int) -> void:
	if not await start("chest_halves"):finish_as("HALF");return
	bind()
	var id: String = Halves[index]
	if index:
		var other: String = Halves[0]
		expect(game.model.transfer_supported_assembly(other,other+"_rack",other+"_bed").is_empty(),"first casting on its timbers")
		Staging.fill(game,other,game.runtime.definition(other).manual[0].slots)
		game.refresh_assembly_collision(other)
	else:
		expect(not crane._ready_error(Halves[1]).is_empty(),"second casting waits for the liner")
	game.manual_progress.pin(id,0)
	await frames(6)
	expect(crane.next_trip()==id and crane._ready_error(id).is_empty(),"ready for ring "+crane.next_trip()+" "+crane._ready_error(id))
	ends_clear([id],id)
	ways_clear([id],id)
	if await ride_route(id,17.0,Vector3.ZERO,3.5):
		expect(game.model.assemblies[id].location=="support:"+id+"_bed","the timbers hold the casting")
		expect(game.runtime.node(id).global_transform.is_equal_approx(crane.receiver_pose),"no jump at release")
		expect(not game.model.milestone(id,"lined"),"wait for the liner")
	finish_as("HALF")
