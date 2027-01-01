extends "res://tests/kit/crane_ride_check.gd"
## Both finished engines stand on their own carts. No later trip
## that still comes has them where its platform or its load comes down. The arms' trips and the pauldrons'
## are judged in their own stages (crane_ride_arm_store_test, crane_ride_pauldrons_test).
const Roundtrip = preload("res://tests/kit/save_roundtrip.gd")
const BELL := "booster_bell_1"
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
		var completed: Dictionary = game.model.assemblies[BELL]
		var bed: Node = game.equipment.get_equipment("bell_bed")
		expect(completed.location=="support:bell_bed_1" and game.model.milestone(BELL,"ready") and bed.locked and bed.proved,"The first bell stays locked on the right cradle")
		expect(game.assembly_node(BELL).global_transform.is_equal_approx(bed.seat) and game.model.integrity_errors().is_empty(),"No fitted piece or mount moves at Backpack delivery")
		ends_clear(LATER,"finished engine")
		await delivery()
	finish_as("ENGINE_TRIPS")

## Supply the compact delivery, then reload the continuing manual. The
## standalone arm demonstrations have their own starting workshops.
func delivery() -> void:
	var fitted := {}
	for id in [BELL,"booster_engine_1","booster_engine_2"]:
		fitted[id] = game.model.assemblies[id].duplicate(true)
	var error: String = stages.complete("backpack")
	await frames(4)
	expect(error.is_empty(),"Supply compact delivery "+error)
	if not error.is_empty():return
	var path := "user://delivery_%d.json"%OS.get_process_id()
	game.save.path = path
	error = game.save.save_now()
	expect(error.is_empty(),"Save after delivery "+error)
	if not error.is_empty():return
	var loaded := await Roundtrip.boot_isolated(self,path)
	var step: Dictionary = loaded.manual_progress.tracked()
	expect(loaded.restored_save and step.get("chapter",{}).get("id")=="left_arm" and step.index==1,"Continue at Left-arm delivery "+step.get("title",""))
	for id in fitted:
		var assembly: Dictionary = loaded.model.assemblies[id]
		expect(assembly.location==fitted[id].location and assembly.slots==fitted[id].slots,"Delivery retains every fitted identity on "+id)
	var bed: Node = loaded.equipment.get_equipment("bell_bed")
	expect(bed.locked and bed.proved and loaded.assembly_node(BELL).global_transform.is_equal_approx(bed.seat) and loaded.model.integrity_errors().is_empty(),"The loaded cradle remains locked after delivery")
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(path)
