extends "res://tests/chest_turn_input_test.gd"
func run() -> void:await build_range(15,16)

func put(owner: String, sid: String) -> void:
	await super(owner,sid)
	if not game.model.milestone(ID,"ready"):return
	await frames(3)
	# The neck is on the chest. Its two pairs of trestles stay behind.
	var gear: Node3D = game.runtime.node("chest_gear")
	var builds: Dictionary = preload("res://scripts/hangar_layout.gd").layout().workshop.chest_trestles.builds
	var east := AssemblyRuntime.vec(builds.chest_gear.at);var west := AssemblyRuntime.vec(builds.chest_nest.at)
	expect(gear.global_position.is_equal_approx(east),"neck trestles stay in place")
	expect(game.model.milestone("chest_neck","ready") and game.model.assemblies.chest_neck.parent=="chest_base" and game.model.assemblies.chest_base.slots.chest_neck=="chest_neck" and game.model.milestone("chest_base","necked"),"the finished neck stays mounted on the chest")
	expect(game.model.assemblies[ID].location=="support:turn_stand","locked joint stays on its stand")
	for i in 4:
		var dz := -.36 if i%2==0 else .53
		for kind in ["WG-11","WG-10"]:
			var slot := "%s__00%d"%[kind,i+1]
			var at := Vector3(west.x if i<2 else east.x,0,east.z+dz)
			if kind=="WG-10":at = west+Vector3(-.25 if i%2==0 else .25,0,-.36 if i<2 else .53)
			expect(filled("chest_gear",slot),slot+" still fitted")
			expect(game.runtime.slot_pose("chest_gear",slot).origin.is_equal_approx(at),slot+" stays at the neck")
