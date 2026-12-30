extends "res://tests/chest_ribs_hoist_input_test.gd"
## A rib foot hooked on the parts trolley's deck and not lifted yet, by real input: the handle glows, full hands leave it
## there, a save brings it back there, unhooked it is the trolley's again. The rest as in chest_ribs_hoist_input_test.

func named() -> String:return "CHEST_HOIST_DECK_INPUT"
## No further than the deck: with nothing on the hook the case ends.
func fetch() -> void:await kept_on_deck()
