extends "res://tests/eye_bench_test.gd"

func run() -> void:
	await begin()
	var error: String = Stages.new(game)._supply_eye()
	expect(error.is_empty() and latch.stored(),"Supplied eye goes to the head aisle "+error)
	await frames(8)
	expect(latch.stored() and work.work_on(station)=="","The shelf supports the eye and stand C is empty")
	game.save.path = path
	expect(game.save.save_now().is_empty(),"Save the supplied eye")
	var loaded: Node = await Roundtrip.boot_isolated(self,path)
	var drive: Node = loaded.equipment.get_equipment("eye_drive")
	expect(loaded.restored_save and drive.stored(),"Reload the eye on its bay "+str(loaded.bodies[build].global_position))
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(path)
	finish("EYE_STORAGE")
