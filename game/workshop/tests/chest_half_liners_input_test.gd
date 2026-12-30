extends "res://tests/chest_turn_input_test.gd"
const Halves := ["socket_half_1","socket_half_2"]

func run() -> void:await fit_pair(0)

func floors(point: Vector3) -> Array:
	var choices := []
	var sign_z := signf(point.z-19.685)
	for offset in [0.0,.38,-.38,.7,-.7]:
		choices.append(Vector3(-5.5+offset,.04,19.685+sign_z*1.31))
	for side in [-1,1]:
		for offset in [0.0,.48,-.48]:
			choices.append(Vector3(-5.5+side*1.1,.04,19.685+offset))
	return choices

func fit_pair(page: int) -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("chest_halves"))
	for n in range(page+1):
		for id in Halves:
			if n==0:
				expect(game.model.transfer_supported_assembly(id,id+"_rack",id+"_bed").is_empty(),"land on timbers")
			var slots: Array = game.runtime.definition(id).manual[n].slots
			if n<page:
				Staging.fill(game,id,slots)
				game.refresh_assembly_collision(id)
				continue
			game.manual_progress.pin(id,n)
			await frames(6)
			for sid in slots:
				await put(id,sid)
				if not filled(id,sid):finish("HALVES");return
			expect(page_done(id,n),id+" complete "+str(n))
	finish("HALVES")
