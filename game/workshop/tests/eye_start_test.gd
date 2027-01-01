extends "res://tests/eye_bench_test.gd"

## The boundary fixture is the predecessor's end: Workbench 4 is free there, so a
## stage-picker launch has nothing to clear.
func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("head_eye"))
	var stand = game.equipment.get_equipment("head_stand")
	expect(stand.base != null and stand.base.collision_layer == PhysicsLayers.WORLD,"Head stand solid after both pauldrons close")
	if stand.base != null:
		var parts: Array = stand.base.find_children("*","MeshInstance3D",false,false)
		expect(parts.size()==40 and parts.all(func(part):return part.mesh != null),"All forty stand pieces fitted")
		var key = stand.base.get_node("HD-907__HD_stand_1_001")
		expect(key.global_position.z<stand.global_position.z and stand.global_position.is_equal_approx(Vector3(-5.728,.75,3.508)),"The key faces the front aisle")
	var guide = game.manual_placement_guidance
	var error := Stages.new(game).prepare_start("head_eye")
	await frames(5)
	var free: String = guide._free_station("head_eye")
	expect(error.is_empty() and not free.is_empty(),"A free stand at the supplied start "+error)
	expect(["booster_ring_1","booster_ring_2"].all(func(id):return at(id)=="parent"),"Both sets of rings are on their chambers, none on the floor")
	var places: Array = guide.placements()
	expect(places.size()==1 and places[0].get("pickup")=="head_eye","Start with the camera foot "+str(places))
	if not free.is_empty():
		station = free
		expect(await hung("head_eye"),"Hang the foot first")
	finish("EYE_START")
