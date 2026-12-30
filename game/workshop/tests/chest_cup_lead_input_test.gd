extends "res://tests/chest_cup_box_input_test.gd"
func run() -> void:await root_page(8)

func put(owner: String, sid: String) -> void:
	var button: MeshInstance3D
	for mesh in game.runtime.node(MOTOR).get_children():
		if mesh is MeshInstance3D and str(mesh.get_meta("slot_id","")).begins_with("CH-497__"):button=mesh
	expect(button!=null,"release button on the motor")
	if button==null:return
	var rest = button.position
	await super(owner,sid)
	expect(button.position.distance_to(rest)>.005,"lead opens the brake")
	await frames(30)
	expect(button.position.is_equal_approx(rest),"brake closes with lock pin still in")
