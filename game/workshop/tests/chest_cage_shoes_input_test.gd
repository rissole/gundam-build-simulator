extends "res://tests/chest_dock_plug_input_test.gd"

func pages() -> Array:return ["Shoes"]
func named() -> String:return "CHEST_CAGE_SHOES_INPUT"

func span() -> Vector2i:return Vector2i(0,8)
func first_page() -> String:return pages().front()

var first_index: int
func start_index(_manual: Array) -> int:return first_index

func prepare() -> void:
	var stages := preload("res://scripts/build_stages.gd").new(game)
	var steps: Array=game.manual_progress.chapters().filter(func(c):return c.id=="chest_dock_cage")[0].steps
	var index:=steps.find_custom(func(step):return step.title==first_page())
	expect(index>=0,"find "+first_page())
	expect(stages.supply_cage(index).is_empty(),"supply the earlier pages")
	BASE=steps[index].owner
	first_index=steps[index].page

func stage() -> String:return "chest_dock_cage"
