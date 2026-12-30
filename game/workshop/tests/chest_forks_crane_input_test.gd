extends "res://tests/chest_ribs_crane_input_test.gd"
## The rear forks and the spine's foot by crane, by real input. The rest as in chest_ribs_crane_input_test.

func named() -> String:return "CHEST_FORKS_CRANE_INPUT"
func mine(trip: String) -> bool:return not super(trip)
