extends "res://tests/kit/crane_ride_check.gd"
## The chest base's cross beams by real input: from the chest rack, behind the side
## beams' place, down into the side beams on the lift. What comes before is supplied.
const BASE := "chest_base"
const TRIPS := {"cross_beam_1":"CH-102__001","cross_beam_2":"CH-102__002"}
## West of the left lift, in front of the closed gantry.
const ROUND_Z := 20.0

func run() -> void:
	if not await start(BASE):finish_as("CHEST_BASE_CROSS_INPUT");return
	bind()
	expect(game.model.transfer_supported_assembly(BASE,"chest_beam_rack_1","chest_lift_bed").is_empty(),"the first side beam lies on the lift")
	Staging.fill(game,BASE,["CH-101__002"]+game.runtime.definition(BASE).manual[2].slots);await frames(6)
	for trip in TRIPS:
		var uid: String=TRIPS[trip]
		expect(crane.next_trip()==trip and crane._ready_error(trip).is_empty(),"the crane goes for it next: "+crane.next_trip()+" "+crane._ready_error(trip))
		ends_clear([trip],BASE);ways_clear([trip],BASE)
		if not await ride_route(trip,ROUND_Z):break
		var body: Node3D=game.runtime.node(BASE)
		expect(game.model.items[uid].location=="installed" and game.model.assemblies[BASE].slots[uid]==uid,uid+" is in the base")
		expect(crane.busy_reason("rail").is_empty() and body.global_position.is_equal_approx(Vector3(-6.57,1.05,10.4)),"and the base stands as it stood: %s %s"%[body.global_position,crane.busy_reason("rail")])
	finish_as("CHEST_BASE_CROSS_INPUT")
