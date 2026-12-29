extends "res://tests/kit/swap_bench.gd"
## The finished clamp band and booster pump, with something in the hands.

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_bands"))
	for made in [["band_handle","booster_band_1","booster_band_2",.65],["pump_drive","booster_pump_1","booster_pump_2",.7]]:
		hung_up(made[1])
		built(made[1])
		hung_up(made[2])
		await swaps(made[0],made[2],func(point: Vector3):return Vector3(point.x,.025,float(bench_of(game.runtime.definition(made[2]).only_station).z1)+made[3]))
	finish("SWAP_HANDS")
