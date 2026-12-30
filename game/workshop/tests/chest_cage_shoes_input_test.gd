extends "res://tests/chest_dock_plug_input_test.gd"

func pages() -> Array:return ["Shoes"]
func named() -> String:return "CHEST_CAGE_SHOES_INPUT"

func span() -> Vector2i:return Vector2i(0,8)
func first_page() -> String:return "Shoes"

func prepare() -> void:
	var stages := preload("res://scripts/build_stages.gd").new(game)
	stages.supply_cables(8)
	if pages().front()!="Shoes":stages.supply_chest_height(chest_lift,"up")
