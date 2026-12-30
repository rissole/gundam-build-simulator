extends "res://tests/kit/crane_ride_check.gd"
## The first engine stands finished on its cart, the second chamber on its bed, and both stay there: no trip
## that still comes has them where its platform or its load comes down. The arms' trips and the pauldrons'
## are judged in their own stages (crane_ride_arm_store_test, crane_ride_pauldrons_test).
const LATER := ["backpack_store","backpack","cassette"]

func run() -> void:
	if await start("backpack"):
		bind()
		expect(game.model.milestone("booster_engine_1","ready") and game.model.assemblies.booster_engine_1.location == "support:engine_cart","the first engine is finished and on its cart")
		var trips: Array = LATER+crane.tasks.keys().filter(func(key):return key.begins_with("head_"))
		expect(trips.size() > 10,"%d trips still to come"%trips.size())
		ends_clear(trips,"finished engine")
	finish_as("ENGINE_TRIPS")
