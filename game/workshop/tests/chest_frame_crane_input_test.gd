extends "res://tests/kit/crane_ride_check.gd"
## The top frame's crane trips by real input: both band floors from the front end of rack A, the upper one first, each
## onto its ledges between front and rear rib. What lies behind them on the rack comes away with the pair there or gone.
const BASE := "chest_base"
## West of the left lift, the platform south of the hook clear of the closed gantry.
const ROUND_Z := 17.0

func run() -> void:
	if not await start("chest_frame"):finish_as("CHEST_FRAME_CRANE_INPUT");return
	bind()
	for trip in ["band_floor_1","band_floor_2"]:await fly(trip)
	finish_as("CHEST_FRAME_CRANE_INPUT")

func fly(trip: String) -> void:
	expect(crane.next_trip()==trip and crane._ready_error(trip).is_empty(),"the crane goes for it next: "+crane.next_trip()+" "+crane._ready_error(trip))
	ends_clear([trip],BASE);ways_clear([trip],BASE)
	if not await ride_route(trip,ROUND_Z):return
	expect(game.model.assemblies[BASE].slots[crane.tasks[trip].load_uid]==crane.tasks[trip].load_uid,trip+" is in its place")
