extends "res://tests/deep_aisles_input_test.gd"
## deep_aisles_input_test for the longest hand part, all the way from and to the hall's front.

func walked() -> Array:return TRIPS.keys().filter(func(aisle):return TRIPS[aisle]==LONGEST)
func hall_checks(_hall: Dictionary) -> void:pass
