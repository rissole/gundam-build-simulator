extends "res://tests/eye_bench_test.gd"

## The boundary fixture is the predecessor's end. Only a stage-picker
## launch does this extra preparation after reaching that boundary.
func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("head_eye"))
	var guide = game.manual_placement_guidance
	var error := Stages.new(game).prepare_start("head_eye")
	await frames(5)
	var free: String = guide._free_station("head_eye")
	expect(error.is_empty() and not free.is_empty(),"A free stand at the supplied start "+error)
	var parked := ["booster_ring_1","booster_ring_2"].filter(func(id):return at(id)=="loose" and game.components.stands_still(id))
	expect(parked.size()==1,"One set of rings parked on the floor")
	var places: Array = guide.placements()
	expect(places.size()==1 and places[0].get("pickup")=="head_eye","Start with the camera foot "+str(places))
	if not free.is_empty():
		station = free
		expect(await hung("head_eye"),"Hang the foot first")
	finish("EYE_START")
