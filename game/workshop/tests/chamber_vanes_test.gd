extends "res://tests/chamber_pipes_test.gd"

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await opened())
	machine = game.equipment.get_equipment("chamber_build")
	build = FIRST
	expect(await placed_all(8) and await knocked(),"seat the ring and tap every vane home")
	expect(game.model.integrity_errors().is_empty(),"every piece is in one place")
	finish("CHAMBER_VANES")
