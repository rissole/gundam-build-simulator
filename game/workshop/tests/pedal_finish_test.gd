extends "res://tests/kit/pedal_input.gd"

func run() -> void:
	await begin()
	await supplied_to(12)
	expect(await pages(13,15),"sensors, lead and treads by hand")
	expect(at(Tray.BASE) == "station:prep3" and game.model.milestone(Tray.BASE,"ready"),"finished tray stays on C")
	finish("PEDAL_FINISH")
