extends "res://tests/chest_power_service_input_test.gd"
func named() -> String:return "CHEST_POWER_BOX_INPUT"
func pages() -> Array:return ["Junction box"]

func stroke(threads: Node,key: String,command: String) -> void:
	await move_mouse(Vector2.UP*55)
	expect(is_equal_approx(threads.home[key],.5),"box halfway over the post")
	await move_mouse(Vector2.UP*56)
