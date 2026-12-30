extends "res://tests/chest_neck_on_crane_input_test.gd"
## One cradle and its two pins. The earlier work is supplied.
func _init() -> void:load_id="CH-152__001"
func named() -> String:return "CHEST_CAGE_FRONT_INPUT"
func trip() -> String:return "cradle_front"
func holds() -> Array:return ["D-20110__CH001","D-20110__CH002"]

func run() -> void:
	if not await begin("chest_dock_cage"):finish_as(named());return
	bind()
	stages.supply_chest_height(game.equipment.get_equipment("chest_lift"),"up")
	var manual: Array=game.runtime.definition(BASE).manual
	for page in manual:
		if page.title=="Shoes":supply_slots(page.slots)
		if page.title=="Cradles" and trip()=="cradle_rear":supply_slots(page.slots.slice(0,3))
	await frames(8)
	await fly(trip())
	expect(game.model.integrity_errors().is_empty(),"the model holds")
	finish_as(named())

func supply_slots(pieces: Array) -> void:
	Staging.fill(game,BASE,pieces)
	for sid in pieces:game.equipment.get_equipment("thread_wind").supplied(BASE,sid)

func on_magnets() -> void:
	var wind: Node=game.equipment.get_equipment("thread_wind")
	expect(not ride.release_error().is_empty(),"cradle needs its pins")
	for sid in holds():
		await fasten(sid)
		if game.model.assemblies[BASE].slots[sid].is_empty():return
		expect(not ride.release_error().is_empty(),"start alone does not hold "+sid)
		var key: String=BASE+"."+sid
		driver.look(wind._spot(key));await frames(4)
		expect(game.target.get("action","")=="wind:"+key,"aim at "+key+" "+str(game.target.get("action")))
		driver.key(KEY_E);await frames(4)
		for i in 7:
			var event:=InputEventMouseMotion.new()
			event.relative=Vector2.DOWN*17
			game.automation.send(event);await frames(1)
		driver.key(KEY_E,false);await frames(4)
		expect(wind.home[key]==1.0,"drive "+sid)
	expect(ride.release_error().is_empty(),"both pins hold the cradle")
	await aboard()

# Lift clear of the parked hoist before crossing the rack aisle.
func fly(key: String) -> void:
	pace=4  # Only held crane travel. Each swept move and all hand input are retained.
	expect(crane.next_trip()==key and crane._ready_error(key).is_empty(),"ready for "+key+" "+crane._ready_error(key))
	await seen(key)
	ends_clear([key],BASE);ways_clear([key],BASE)
	if await ride_route(key,ROUND_Z,Vector3.ZERO,6.0):
		expect(game.model.assemblies[BASE].slots[load_id]==load_id,"the cradle stays in the shoes")
