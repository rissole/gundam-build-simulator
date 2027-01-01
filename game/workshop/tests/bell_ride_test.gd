extends "res://tests/kit/crane_ride_check.gd"
## Both loads from the skid to the turntable. The ring may be put back
## while travelling. Fitted hardware keeps each landed load in place.
const BELL := "booster_bell_1"
const UPPER := "BP-256__001"

func run() -> void:
	if await begin("booster_bell"):
		bind()
		pace = 3
		var table = game.equipment.get_equipment("bell_table")
		expect(table.raised and table.home(),"Turntable ready after the second engine")
		expect(not crane._ready_error("bell_upper_1").is_empty(),"No upper ring before the neck")
		if await deliver("bell_neck_1"):
			expect(game.model.assemblies[BELL].location=="support:bell_table_1","The bare neck stands on the turntable")
			stages._fill(BELL,game.runtime.definition(BELL).milestones.sealed)
			await frames(4)
			expect(not table.reacquire_error(BELL).is_empty(),"Roller gear fixes the neck")
			if await deliver("bell_upper_1"):
				expect(game.model.assemblies[BELL].slots[UPPER]==UPPER,"Upper ring on the neck seal")
				expect(not game.model.milestone(BELL,"bolted"),"Seat leaves the bolt circle free")
				stages._fill(BELL,game.runtime.definition(BELL).milestones.bolted)
				expect(game.model.milestone(BELL,"bolted") and not table.reacquire_error(UPPER).is_empty(),"Bolts retain the upper ring")
	finish_as("BELL_RIDE")

func deliver(trip: String) -> bool:
	var home := AssemblyRuntime.vec(crane.tasks[trip].source_pose.position)
	return await ride_route(trip,20.0,Vector3.ZERO,10.0,[] as Array[Vector2],[] as Array[String],return_load.bind(home))

func return_load(home: Vector3) -> bool:
	await board()
	await hold_key(KEY_C,func():return crane.station=="source" and not crane.raised and crane.motion.is_empty(),900)
	var down: bool = crane.station=="source" and crane.attached_count()==4 and crane.load_pose().origin.distance_to(home)<.001
	expect(down,crane.task+" returns to its own skid "+ride.blocked_reason+crane.blocked_reason)
	if not down:return false
	await hold_key(KEY_SPACE,func():return ride.phase=="fly",1500)
	expect(ride.carrying(),crane.task+" lifts again "+ride.blocked_reason+crane.blocked_reason)
	return ride.carrying()
