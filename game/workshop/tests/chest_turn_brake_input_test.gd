extends "res://tests/chest_turn_input_test.gd"
func run() -> void:await build_range(15,16)

func put(owner: String, sid: String) -> void:
	await super(owner,sid)
	if not game.model.milestone(ID,"ready"):return
	await frames(3)
	# Both pairs belong to the neck. Finishing the joint must leave them there.
	var gear: Node3D = game.runtime.node("chest_gear")
	expect(gear.global_position.is_equal_approx(Vector3(-4.3,0,19.6)),"neck trestles stay in place")
	expect(game.model.milestone("chest_neck","ready") and game.model.assemblies.chest_neck.location=="support:chest_neck_bed","neck box stays on the second pair")
	expect(game.model.assemblies[ID].location=="support:turn_stand","locked joint stays on its stand")
	for i in 4:
		var dz := -.36 if i%2==0 else .53
		for kind in ["WG-11","WG-10"]:
			var slot := "%s__00%d"%[kind,i+1]
			var at := Vector3(-7 if i<2 else -4.3,0,19.6+dz)
			if kind=="WG-10":at = Vector3(-7.25 if i%2==0 else -6.75,1,19.6+(-.36 if i<2 else .53))
			expect(filled("chest_gear",slot),slot+" still fitted")
			expect(game.runtime.slot_pose("chest_gear",slot).origin.is_equal_approx(at),slot+" stays at the neck")
