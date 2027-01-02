extends "res://tests/axle_build_test.gd"
## Supplied covers, then the first cart's departure, a real Swap at the block and a reload.
const START := "booster_axle_3"
const LEAD := "booster_engine_1"
const NEXT := "booster_engine_2"

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_covers"))
	machine = game.equipment.get_equipment("axle_nut")
	var cart: Node = game.equipment.get_equipment("engine_cart")
	var setup := Stages.new(game)
	expect(cart.start_error(NEXT) == "Finish the first engine","the second engine waits for the first one's covers: "+cart.start_error(NEXT))
	var error: String = setup.fill_whole(LEAD)
	expect(error.is_empty() and game.model.milestone(LEAD,"ready"),"supply the covers "+error)
	var before: Vector3 = game.assembly_node(LEAD).global_position
	var lane: Vector3 = cart.global_position+Vector3(0,.025,-2)
	await aim("in the cart lane",before,lane)
	error = setup._on_stand(START)
	await frames(6)
	expect(error.is_empty() and cart.travel == 0.0 and cart.blocked_reason == "Step back","the loaded cart waits for the player "+error+cart.blocked_reason)
	expect(not machine.action_error("engine_swap").is_empty(),"no exchange into a moving cart")
	var axle: Vector3 = game.assembly_node(START).global_position
	var feet := Vector3(axle.x,.025,FRONT+.6)
	await aim("by the block",axle,feet)
	await frames(45)
	expect(cart.travel > 0.0 and cart.travel < cart.PARK and game.assembly_node(LEAD).global_position.distance_to(before+Vector3.FORWARD*cart.travel)<.001,"the engine moves on the pins "+cart.blocked_reason)
	for tick in 820:
		if cart.travel == cart.PARK and cart.way == 1.0:break
		cart.physics(1.0/60.0)
		if tick%24 == 0:await physics_frame
	await frames(5)
	expect(cart.travel == cart.PARK and cart.way == 1.0 and cart.parked.visible and cart.trolley.visible,"both carts on the floor "+cart.blocked_reason)
	expect(tracked() == [START,0],"the manual offers the second engine "+str(tracked()))
	var offers: Array = machine.controls().filter(func(entry):return entry.action == "engine_swap")
	expect(offers.size() == 1 and game.manual_control_guidance.visible_controls == [game.assembly_node(START)],"only the bare axle offers Swap "+machine.action_error("engine_swap"))
	if not offers.is_empty():
		await aim("at the bare axle",offers[0].point,feet)
		expect(aimed("equipment","action","engine_swap") and key_line() == "E Swap","E swaps the engine "+told())
		driver.tap(KEY_E)
		await frames(10)
		expect(game.model.milestone(NEXT,"ready") and cart.pins == 1.0,"the finished engine is on the second cart "+toast())
		expect(game.model.assemblies.booster_chamber_2.parent == NEXT and game.model.assemblies.booster_chamber_1.parent == LEAD,"each engine has its own chamber")
		expect(game.model.integrity_errors().is_empty(),"one place per piece "+str(game.model.integrity_errors()))
		expect(game.equipment.get_equipment("service_crane").next_route() == "bell_neck_1","the crane goes on to the first bell's neck ring")
		if game.model.milestone(NEXT,"ready"):await reloaded()
	finish("ENGINE_SWAP")

func reloaded() -> void:
	path = "user://engine-swap-%d.json"%OS.get_process_id()
	game.save.path = path
	var error: String = game.save.save_now()
	var before: Dictionary = Roundtrip.state(game)
	var loaded: Node = await Roundtrip.boot_isolated(self,path)
	var differences: Array = Roundtrip.differences(before,Roundtrip.state(loaded))
	expect(error.is_empty() and loaded.restored_save and differences.is_empty(),"both engines and stock reload "+error+" "+"; ".join(differences.slice(0,5)))
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(path)
	await frames(2)
