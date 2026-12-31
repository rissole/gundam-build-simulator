extends "res://tests/chest_rails_chairs_input_test.gd"
func named() -> String:return "CHEST_RAILS_ARM_SCREWS_INPUT"
func pages() -> Array:return ["Nose arms"]
func span() -> Vector2i:return Vector2i(8,12)

# The upper pair is sheltered by the frame. Follow the crouch cue
# from the side, then try the neighbouring floor positions.
func aim_from_floor(label: String,point: Callable,seen: Callable,places: Array=[]) -> bool:
	if not game.crouched:
		driver.tap(KEY_C)
		await frames(20)
	if await super(label,point,seen,places):return true
	if game.crouched:
		driver.tap(KEY_C)
		await frames(20)
	return await super(label,point,seen,places)
