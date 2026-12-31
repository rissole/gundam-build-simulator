extends "res://tests/kit/stage_section.gd"

func run() -> void:
	if await start("cockpit_pedals"):
		var progress = game.manual_progress
		progress.refresh()
		var step: Dictionary = progress.tracked()
		expect(step.get("owner") == "pedal_dampers" and step.title == "Pistons","stage opens on Pistons")
		for owner in ["pedal_plate","pedal_pair","pedal_dampers"]:
			expect(progress.status(owner,0) == "ready",owner+" can start")
		var error: String = stages.complete("cockpit_pedals")
		expect(error.is_empty() and game.model.assemblies.pedal_plate.location=="station:pedal_rack","the next stage frees the bench: "+error)
		await frames(4)
		expect(progress.tracked().get("owner") == "stick_1" and progress.tracked().title == "First bearing","the first stick follows the pedals: "+str(progress.tracked().get("title","")))
		game.free()
	var passed := checks.all(func(c):return c.passed)
	print("PEDAL_STAGE ","PASS " if passed else "FAIL ",checks.size()," checks")
	quit(0 if passed else 1)
