extends "res://tests/kit/pedal_input.gd"

func run() -> void:
	await begin()
	await supplied_to(12)
	expect(await pages(13,15),"sensors, lead and treads by hand")
	expect(at(Tray.BASE) == "station:pedal_rack" and game.model.milestone(Tray.BASE,"ready"),"finished tray rests in the cockpit rack")
	finish("PEDAL_FINISH")
