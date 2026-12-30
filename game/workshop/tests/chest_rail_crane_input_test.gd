extends "res://tests/chest_bands_crane_input_test.gd"
## The finished front rail by crane and real input, from the floor stands onto both bands, its risers down into them.
## Supplied: everything before it.
func run() -> void:
	if not await start("chest_frame"):finish_as("CHEST_RAIL_CRANE_INPUT");return
	bind();stands=game.equipment.get_equipment("chest_stands")
	await given(BASE,["CH-244__001","CH-244__002"])
	for side in [["chest_band_r","D-20260__CH001"],["chest_band_l","D-20260__CH002"]]:
		expect(stages._flown_over(side[0]).is_empty(),side[0]+" is on the ribs");await given(BASE,[side[1]])
	for page in game.runtime.definition(BASE).manual:
		if page.title in ["Front brackets","Rear brackets"]:await given(BASE,page.slots)
	stands.apply({"version":1,"height":float(stands.data.rise)})
	await given("chest_rail",["CH-251__001"])
	expect(crane._ready_error("front_rail")=="Finish the front rail","the crane doesn't take it off half built: "+crane._ready_error("front_rail"))
	await given("chest_rail",game.runtime.definition("chest_rail").slots.keys())
	var page: Dictionary=game.manual_progress.tracked()
	expect(page.owner==BASE and page.title=="Rail on","the manual turns to its flight: "+str(page.owner)+" "+str(page.title))
	if await load_over("front_rail"):
		expect(game.model.assemblies[BASE].slots.chest_rail=="chest_rail","the rail lies on both bands")
		await given(BASE,["D-20260__CH003","D-20260__CH004"])
		expect(game.model.milestone(BASE,"framed"),"with its pins in, the top frame is closed")
		expect(stands.action_error("down").is_empty(),"the stands may go down again")
	finish_as("CHEST_RAIL_CRANE_INPUT")
