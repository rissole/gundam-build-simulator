extends "res://tests/chest_hub_input_test.gd"

func run() -> void:
	await run_pages(4,6)

# Let the pocket prompt settle before clicking. With the button still
# missing, the selected screw should keep its own target.
func aim(label: String, point: Vector3, feet: Vector3) -> void:
	await super(label,point,feet)
	if ", at " in label:
		driver.look(point)
		await frames(30)
