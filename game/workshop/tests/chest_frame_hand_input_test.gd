extends "res://tests/chest_beam_hand_input_test.gd"
## The top frame by hand, by real input: both bands' lugs and screws on the raised stands, side by side; the pins behind
## the bands; the brackets' screws from under the band floors. The front rail: chest_rail_hand_input_test.
## What the crane and the hoist bring is supplied; their own tests bring it.
const BANDS := ["chest_band_r","chest_band_l"]
const RAIL := "chest_rail"

func named() -> String:return "CHEST_FRAME_HAND_INPUT"
## Whether this case builds the bands and their brackets, or the front rail (chest_rail_hand_input_test).
func bands() -> bool:return true

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("chest_frame"))
	trolley = game.equipment.get_equipment("parts_trolley");chest_lift = game.equipment.get_equipment("chest_lift");stands = game.equipment.get_equipment("chest_stands")
	var manual: Array = game.runtime.definition(BASE).manual
	for sid in ["CH-244__001","CH-244__002"]:Staging.fill(game,BASE,[sid])
	stands.apply({"version":1,"height":float(stands.data.rise)})
	for id in BANDS:expect(game.model.transfer_supported_assembly(id,at(id).trim_prefix("support:"),stands.data.builds[id].bed).is_empty(),id+" lies on the stands")
	await frames(6)
	for id in BANDS:
		on = id
		for page in game.runtime.definition(id).manual.size():
			if not await by_hand(page):finish(named());return
	if bands():await saves("both bands on the stands")
	on = BASE;stand = Vector3.ZERO
	for n in 2:
		expect(stages()._flown_over(BANDS[n]).is_empty(),BANDS[n]+" is on the ribs");await frames(6)
		if not await by_hand(manual.find_custom(func(row):return BANDS[n] in row.slots)):finish(named());return
	for title in ["Front brackets","Rear brackets"]:
		if not await by_hand(manual.find_custom(func(row):return row.title == title)):finish(named());return
	if bands():
		await saves("the bands on the ribs");finish(named());return
	on = RAIL;stand = Vector3.ZERO
	stands.apply({"version":1,"height":float(stands.data.rise)});await frames(6)
	for page in game.runtime.definition(RAIL).manual.size():
		if not await by_hand(page):finish(named());return
	await saves("the rail on its stands")
	on = BASE;stand = Vector3.ZERO
	expect(stages()._flown_over(RAIL).is_empty(),"the rail is on the bands")
	stands.apply({"version":1,"height":0.0});await frames(6)
	if not await by_hand(manual.find_custom(func(row):return RAIL in row.slots)):finish(named());return
	expect(game.model.milestone(BASE,"framed"),"the top frame is closed")
	await saves("the chest with its top frame")
	finish(named())

func stages() -> RefCounted:return preload("res://scripts/build_stages.gd").new(game)
