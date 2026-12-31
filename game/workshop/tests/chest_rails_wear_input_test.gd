extends "res://tests/chest_rails_chairs_input_test.gd"
func named() -> String:return "CHEST_RAILS_WEAR_INPUT"
func pages() -> Array:return ["Wear strips"]
func span() -> Vector2i:return Vector2i(0,9999)

func stroke(threads: Node,key: String,command: String) -> void:
	await move_mouse(Vector2.UP*220)
	expect(threads.pressing(key) and target().verb=="Press down","strip stops above the groove")
	var before: Vector3=threads._pose(key).origin
	await move_mouse(Vector2.DOWN*50)
	expect(is_equal_approx(threads.home[key],.9),"half press")
	await move_mouse(Vector2.DOWN*51)
	expect(is_equal_approx(before.distance_to(threads._pose(key).origin),.005*sqrt(2)),"strip seats against the rail")
