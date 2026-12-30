extends "res://tests/shelf_aim_test.gd"
## The other half of shelf_aim_test's looks at the middle of every stocked shelf: the hips', the
## limbs', the core shell's, the legs' and the booster engines' sections.

func run() -> void:
	setup()
	stock_core_test_bays()
	var totals := shelf_aim(DEEP)
	expect(totals.hip_2[0]>=445 and totals.hip_2[1]==0,"Both pairs of hip panels have a clear opening")
	expect(totals.hip_1[0]>=711 and totals.hip_1[1]<=3,"Keep the aisle 3 pickups on the merge")
	# Halfway between the regular grid's sample rays at the shared wall.
	for kind in ["pv-101","pv-102-l","pv-102-r","pv-314"]:
		var bin: Node3D = game.bins[kind]
		var prop: MeshInstance3D = bin.get_node("ShelfPart")
		for dz in [-.7,.7]:
			var feet := Vector3(2.3,.01,bin.global_position.z+dz)
			game.automation.place_player(feet)
			game.camera.position.y = 1.63
			game.automation.look_at_point((prop.global_transform*prop.mesh.get_aabb()).get_center())
			game._update_target()
			expect(game.targeting.offered_key=="E" and game.target.get("kind","")==kind,
				"Take %s at %s, clear of the next aisle"%[kind,feet])
	finish_as("SHELF_AIM_DEEP_TEST")
