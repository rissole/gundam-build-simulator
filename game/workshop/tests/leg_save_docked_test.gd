extends "res://tests/leg_save_test.gd"
## leg_save_test's finished leg: saved and loaded, it goes on through the hip
## cylinders and its dock, and loads docked too.

func run() -> void:
	Save.delete(PATH)
	game=await boot_workshop("hip_cylinders_a")
	await reload("a finished leg on the rig")
	var stages=Stages.new(game)
	for stage in ["hip_cylinders_a","left_leg_dock"]:
		var error: String=stages.complete(stage)
		expect(error.is_empty(),"the loaded leg goes on through "+stage+": "+error)
	await reload("a docked leg")
	expect(game.model.assemblies[LEG].parent=="pelvis" and Stages.new(game).stage_errors("right_leg_build").is_empty(),"the docked leg loads ready for the right leg")
	end("LEG_SAVE_DOCKED")
