extends "res://tests/chest_turn_input_test.gd"
func run() -> void:await build_range(15,16)

func put(owner: String, sid: String) -> void:
	await super(owner,sid)
	if not game.model.milestone(ID,"ready"):return
	await frames(3)
	var root: Node = game.storage.racks.get_node("ChestTrestles")
	for i in 2:
		var sign_x := 2*i-1
		var at := Vector3(-4.30,0,19.75+sign_x*.44)
		var beam: Node3D = root.get_node("Trestle%d"%i)
		var timber: Node3D = root.get_node("Timber%d"%i)
		expect(beam.global_position.is_equal_approx(at),"trestle under rim")
		expect(timber.global_position.is_equal_approx(Vector3(-7+sign_x*.27,0,19.8)),"timber on floor")
		for j in 2:
			var shoe: Node3D = root.get_node("Shoe%d"%(2*i+j))
			expect(shoe.global_position.is_equal_approx(at+Vector3((2*j-1)*.17,.45,0)),"shoe on lower beam")
