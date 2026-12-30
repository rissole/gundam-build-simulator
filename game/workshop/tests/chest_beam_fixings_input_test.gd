extends "res://tests/chest_beam_hand_input_test.gd"
## What goes in by hand round the shoulder beam on the chest: the wedges, the rib caps, the front ribs' pins and heads and
## every screw of the back plates and backpack rails. The rest as in chest_beam_hand_input_test.

func named() -> String:return "CHEST_BEAM_FIXINGS_INPUT"

func hand_pages() -> void:
	on = BASE;stand = Vector3.ZERO;await flown()
	var manual: Array = game.runtime.definition(BASE).manual
	for page in range(manual.find_custom(func(row):return row.title == "Beam wedges"),manual.find_custom(func(row):return row.title == "Second backpack rail")+1):
		if not await by_hand(page):return
	await saves("the chest with its shoulder beam")
