extends "res://tests/kit/crane_ride_check.gd"
## The two earlier loads from the skid to the turntable. The ring may be put back
## while travelling. Fitted hardware keeps each landed load in place.
const Refusal = preload("res://scripts/refusal.gd")
var unit := 1
var BELL := "booster_bell_1"
var UPPER := "BP-256__001"

func configure(second: bool) -> void:
	if second:
		unit = 2
		BELL = "booster_bell_2"
		UPPER = "BP-256__002"

func run() -> void:
	configure(test_part("second") and not test_part("first"))
	if await begin("booster_bell_second" if unit==2 else "booster_bell"):
		bind()
		pace = 3
		var table = game.equipment.get_equipment("bell_table_2" if unit==2 else "bell_table")
		expect(table.raised and table.home(),"Turntable ready after the second engine")
		expect(not crane._ready_error("bell_upper_%d"%unit).is_empty(),"No upper ring before the neck")
		if await deliver("bell_neck_%d"%unit):
			expect(game.model.assemblies[BELL].location=="support:bell_table_1","The bare neck stands on the turntable")
			if unit==2:
				await travel(180,func():return ride.velocity.is_zero_approx())
				expect(table._offer() and table.action_error("swap").is_empty(),"Release and lift clear to offer Swap "+table.action_error("swap"))
			stages._fill(BELL,game.runtime.definition(BELL).milestones.sealed)
			await frames(4)
			expect(not table.reacquire_error(BELL).is_empty(),"Roller gear fixes the neck")
			if await deliver("bell_upper_%d"%unit):
				expect(game.model.assemblies[BELL].slots[UPPER]==UPPER,"Upper ring on the neck seal")
				expect(not game.model.milestone(BELL,"bolted"),"Seat leaves the bolt circle free")
				stages._fill(BELL,game.runtime.definition(BELL).milestones.bolted)
				expect(game.model.milestone(BELL,"bolted") and not table.reacquire_error(UPPER).is_empty(),"Bolts retain the upper ring")
	finish_as("BELL_RIDE")

func deliver(trip: String) -> bool:
	var home := AssemblyRuntime.vec(crane.tasks[trip].source_pose.position)
	# Use the clear lane west of the left lift for the loaded flight and
	# reverse it for the empty approach to the skid.
	var lane: Array[Vector2] = []
	for point in crane.tasks[trip].route_positions.slice(3,6):lane.append(Vector2(point[0],point[2]))
	return await ride_route(trip,NAN,Vector3.ZERO,10.0,lane,[] as Array[String],return_load.bind(home))

## Space on the platform always leaves a landed load in place. Separately,
## the service crane can still return an unfastened load on the same four
## magnets. Exercise the machine commands with the rider off the platform.
func on_magnets() -> void:
	var trip: String = crane.task
	var identity: String = crane.uid
	var before: Dictionary = game.model.assemblies[BELL].slots.duplicate()
	var said := await heard([KEY_SPACE],6)
	expect(Refusal.MAGNETS_OFF in said and crane._installed() and crane.attached_count()==4 and crane.hardware_count()==0,
		trip+" stays seated and asks the rider to release the magnets "+str(said))
	ride.controls_ui.shut()
	game.player.global_position = PlayerDriver.on_pad(crane)
	game.player.velocity = Vector3.ZERO
	await frames(3)
	var error: String = stages.gantry_front("upper",true)
	if error.is_empty():error = stages.command(crane,"up")
	expect(error.is_empty() and crane._crane_owned() and not crane._installed() and crane.attached_count()==4,
		trip+" lifts back off the table before any fasteners "+error)
	if error.is_empty():error = stages.command(crane,"go:source")
	if error.is_empty():error = stages.command(crane,"down")
	expect(error.is_empty() and game.model.support_occupant(crane.source_support)==identity and crane.attached_count()==4
		and crane.load_pose().is_equal_approx(crane.source_pose),trip+" returns to its own skid from the turntable "+error)
	for action in ["up","go:receiver","down"]:
		if not error.is_empty():break
		error = stages.command(crane,action)
	expect(error.is_empty() and crane.uid==identity and crane._installed() and crane.attached_count()==4
		and crane.load_pose().is_equal_approx(crane.receiver_pose) and game.model.assemblies[BELL].slots==before,
		trip+" seats the same load again with every fitted piece retained "+error)
	expect(game.model.integrity_errors().is_empty(),trip+" keeps each physical identity in one place")
	if error.is_empty():
		error = stages.gantry_front("upper",false)
		expect(error.is_empty(),trip+" closes the gantry after the return "+error)
		await board()

func return_load(home: Vector3) -> bool:
	await board()
	await hold_key(KEY_C,func():return crane.station=="source" and not crane.raised and crane.motion.is_empty(),900)
	var down: bool = crane.station=="source" and crane.attached_count()==4 and crane.load_pose().origin.distance_to(home)<.001
	expect(down,crane.task+" returns to its own skid "+ride.blocked_reason+crane.blocked_reason)
	if not down:return false
	await hold_key(KEY_SPACE,func():return ride.phase=="fly",1500)
	expect(ride.carrying(),crane.task+" lifts again "+ride.blocked_reason+crane.blocked_reason)
	return ride.carrying()
