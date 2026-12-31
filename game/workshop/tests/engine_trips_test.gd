extends "res://tests/kit/crane_ride_check.gd"
## Both finished engines stand on their own carts. No later trip
## that still comes has them where its platform or its load comes down. The arms' trips and the pauldrons'
## are judged in their own stages (crane_ride_arm_store_test, crane_ride_pauldrons_test).
const LATER := ["backpack_store","backpack","cassette"]

func run() -> void:
	if await start("backpack"):
		bind()
		expect(game.model.milestone("booster_engine_1","ready") and game.model.assemblies.booster_engine_1.location == "support:engine_cart","the first engine is finished and on its cart")
		var cart: Node = game.equipment.get_equipment("engine_cart")
		expect(game.model.milestone("booster_engine_2","ready") and game.model.assemblies.booster_engine_2.location == "support:engine_cart_2","the second engine is finished and on its cart")
		expect(cart.parked.visible and cart.trolley.visible and cart.travel == cart.PARK and cart.pins == 1.0,"both carts are up and locked")
		var apart: Vector3 = game.assembly_node("booster_engine_1").global_position-game.assembly_node("booster_engine_2").global_position
		expect(apart.distance_to(Vector3.FORWARD*cart.PARK) < .001,"engines stand apart on the lane "+str(apart))
		for unit in ["1","2"]:
			var id: String = "booster_engine_"+unit
			expect(game.equipment.get_equipment("engine_frame").manual_proves({"owner":id,"turned":"studs"}),"both windows shut on "+id)
			expect(game.model.assemblies[id].slots.chamber == "booster_chamber_"+unit and game.model.assemblies[id].slots.pump == "booster_pump_"+unit,"matching pump and chamber on "+id)
		var trips: Array = LATER+crane.tasks.keys().filter(func(key):return key.begins_with("head_"))
		expect(trips.size() > 10,"%d trips still to come"%trips.size())
		ends_clear(trips,"finished engine")
	finish_as("ENGINE_TRIPS")
