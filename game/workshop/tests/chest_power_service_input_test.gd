extends "res://tests/chest_rails_chairs_input_test.gd"
func named() -> String:return "CHEST_POWER_SERVICE_INPUT"
func pages() -> Array:return ["Switch, lamp and earth"]

func stage() -> String:return "chest_dock_power"
func prepare() -> void:
	var steps: Array=game.manual_progress.chapters().filter(func(c):return c.id==stage())[0].steps
	var n:=steps.find_custom(func(s):return s.definition.title==first_page())
	var stages:=preload("res://scripts/build_stages.gd").new(game)
	expect(n>=0 and stages.supply_rails(n,stage()).is_empty(),"supply the earlier pages")
