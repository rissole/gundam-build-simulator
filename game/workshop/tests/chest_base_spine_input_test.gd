extends "res://tests/kit/crane_ride_check.gd"
## The chest base's last crane loads by real input: all four spine blocks and both heads
## from row A over the tie rods, then the front floor onto the gauge bars. Only the
## work before the spine and between the last head and the floor is supplied.
const BASE := "chest_base"
const TRIPS := {
	"spine_block_1":"CH-131__001","spine_block_2":"CH-131__002",
	"spine_block_3":"CH-131__003","spine_block_4":"CH-131__004",
	"spine_head_1":"CH-132__001","spine_head_2":"CH-132__002",
	"front_floor":"CH-127__001",
}
## West of the left lift, the platform south of the hook clear of the closed gantry.
const ROUND_Z := 17.0

func trips() -> Array:return TRIPS.keys().slice(0,4)
func summary_name() -> String:return "CHEST_BASE_SPINE_INPUT"

func run() -> void:
	if not await start(BASE):finish_as(summary_name());return
	bind()
	expect(game.model.transfer_supported_assembly(BASE,"chest_beam_rack_1","chest_lift_bed").is_empty(),"the first side beam lies on the lift")
	var manual: Array=game.runtime.definition(BASE).manual
	var next_page := 0
	for trip in trips():
		var uid: String=TRIPS[trip]
		var at := manual.find_custom(func(row):return row.slots.has(uid))
		var supplied: Array = []
		for page in range(next_page,at):
			supplied.append_array(manual[page].slots)
		next_page = at+1
		if not supplied.is_empty():Staging.fill(game,BASE,supplied)
		await frames(6)
		expect(crane.next_trip()==trip and crane._ready_error(trip).is_empty(),"the crane goes for it next: "+crane.next_trip()+" "+crane._ready_error(trip))
		ends_clear([trip],BASE);ways_clear([trip],BASE)
		if not await ride_route(trip,ROUND_Z):break
		expect(game.model.items[uid].location=="installed" and game.model.assemblies[BASE].slots[uid]==uid,uid+" is in its place")
	finish_as(summary_name())
