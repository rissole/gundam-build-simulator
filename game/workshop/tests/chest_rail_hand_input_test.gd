extends "res://tests/chest_frame_hand_input_test.gd"
## The front rail by hand, by real input: its screws and risers on the stands, and its pins on the bands. The rest as in
## chest_frame_hand_input_test, the bands and their brackets supplied.

func named() -> String:return "CHEST_RAIL_HAND_INPUT"
func bands() -> bool:return false

func by_hand(page: int) -> bool:
	var row: Dictionary = game.runtime.definition(on).manual[page]
	if on == RAIL or row.title == "Rail on":return await super(page)
	Staging.fill(game,on,row.slots);await frames(6)
	return page_done(on,page)
