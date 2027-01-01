extends "res://tests/kit/bell_platform.gd"
## Supplied turn through the normal crane route. Only the seal and
## free-running proof below are exercised as the player's inputs.
var suffix := ""
var saddle_x := 3.77
var SEAL := "BP-276__001"
var cradle: Node

func run() -> void:
	started = Time.get_ticks_msec()
	if test_part("second") and not test_part("first"):
		suffix = "_2"
		saddle_x = 1.08
		SEAL = "BP-276__002"
		BELL = "booster_bell_2"
	adopt(await boot_workshop("booster_bell_turn" if suffix=="" else "booster_bell_turn_second"))
	build = BELL
	cradle = game.equipment.get_equipment("bell_bed"+suffix)
	table = game.equipment.get_equipment("bell_table"+suffix)
	var stages := Stages.new(game)
	cradle.supply()
	var error: String = stages._transfer(cradle.TRIP)
	if error.is_empty():
		cradle.supply()
		error = stages._park()
	await frames(6)
	expect(error.is_empty() and cradle.locked and not cradle.proved,"Supplied transfer to locked cradle "+error)
	if error.is_empty() and await seal() and await proof():await saved_bell()
	finish("BELL_SEAL")

func seal() -> bool:
	expect(game.manual_placement_guidance.pickup_sources().any(func(s):return s.get("bin")=="bp-276"),"Fetch the neck seal from aisle nine")
	expect(not cradle.action_error("lap").is_empty(),"No lap without the seal")
	if not await taken(SEAL):return false
	centre = Vector3(saddle_x,.025,2.085)
	platform = game.equipment.get_equipment("mobile_platform")
	platform.apply(platform.capture().merged({"position":[centre.x,0,.30],"yaw":PI/2,"height":1.65},true))
	await frames(4)
	if not await reach(SEAL):return false
	click()
	await frames(3)
	expect(filled(BELL,SEAL) and table.fit.active==SEAL,"Fit the neck seal "+told()+" "+toast())
	if not filled(BELL,SEAL):return false
	var seat: Transform3D = game.runtime.local_slot_pose(BELL,SEAL,false)
	var shift: Vector3 = game.runtime.local_slot_pose(BELL,SEAL).origin-seat.origin
	expect(shift.y>.10 and shift.slide(Vector3.UP).length()<.001,"The seal enters along the tilted bell axis")
	await frames(34)
	shift = game.runtime.local_slot_pose(BELL,SEAL).origin-seat.origin
	expect(absf(shift.y-.003)<.0001 and not cradle.action_error("lap").is_empty(),"Keep the spring extended and step down before the lap")
	return true

func proof() -> bool:
	driver.stage_pose("south face of the saddle",Vector3(saddle_x,.025,3.65))
	platform.apply(platform.capture().merged({"height":platform.spec.heights[0]},true))
	await frames(6)
	for i in 12:
		if cradle.proved:break
		var entries: Array = cradle.manual_control_entries({"command":"lap"})
		if entries.is_empty():
			expect(false,"Handhold "+str(i)+" "+cradle.action_error("lap"))
			return false
		driver.look(entries[0].point)
		await frames(3)
		expect(game.player.is_on_floor() and game.target.get("action")=="lap","Grip the south handhold "+told())
		if game.target.get("action")!="lap":return false
		driver.key(KEY_E)
		await frames(2)
		var event := InputEventMouseMotion.new()
		event.relative = Vector2(200,0)
		game.automation.send(event)
		var before: float = cradle.angle
		Engine.time_scale = 4
		await frames(17)
		Engine.time_scale = 1
		var why: String = cradle.blocked_reason
		driver.key(KEY_E,false)
		await frames(3)
		expect(cradle.angle>before and cradle.angle<=before+cradle.HAUL+.0001,"One bounded haul "+str(cradle.angle)+" "+why)
		if cradle.angle<=before:return false
		if i==2:
			var state: Dictionary = cradle.capture()
			cradle.apply(state)
			expect(cradle.locked and not cradle.proved and game.assembly_node(BELL).global_transform.is_equal_approx(cradle.seat.rotated_local(Vector3.UP,cradle.angle)),"Stopped lap holds the angle on its own axis")
	expect(cradle.proved and cradle.locked and game.assembly_node(BELL).global_transform.is_equal_approx(cradle.seat),"One full revolution brakes on the index")
	return cradle.proved

func saved_bell() -> void:
	var assembly: Dictionary = game.model.assemblies[BELL]
	game.save.path = path
	var error: String = game.save.save_now()
	var loaded: Node = await Roundtrip.boot_isolated(self,path)
	var bed: Node = loaded.equipment.get_equipment("bell_bed"+suffix)
	expect(error.is_empty() and loaded.restored_save and bed.locked and bed.proved and loaded.model.assemblies[BELL].location==bed.BERTH and
		loaded.model.assemblies[BELL].slots==assembly.slots and loaded.model.integrity_errors().is_empty(),"Reload the occupied locked cradle with all identities "+error)
	expect(loaded.model.assemblies.booster_engine_1.location=="support:engine_cart" and loaded.model.assemblies.booster_engine_2.location=="support:engine_cart_2" and
		loaded.equipment.get_equipment("service_crane").next_trip()==("backpack_store" if suffix!="" else "bell_neck_2"),"The next load follows both carts")
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(path)
