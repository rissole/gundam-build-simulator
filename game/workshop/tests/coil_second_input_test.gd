extends "res://tests/kit/core_bench_input.gd"
## Once a coil is finished the others wind three times as fast, by the real hold:
## the last coil's inner and outer layers, and its "Outer layer" page ticks. The
## first coil and the other parts fitted between the holds are setup.
const COIL = "core_coil_1"
const LAST = "core_coil_4"

func _initialize() -> void:call_deferred("run")

func run() -> void:
	await begin()
	await supply(COIL,"prep",8)
	await frames(4)
	expect(winder.finished(COIL),"setup: the first coil is finished")
	await supply(LAST,"prep7",2)
	await pose_to("prep7",FRONT_UP)
	await fit(LAST,page_slots(LAST,2)[0])
	await frames(3)
	expect(winder.reel_stand(LAST) == "prep8" and winder._reels.has(LAST),"the reel hangs on the other stand")
	await at_crank("prep7")
	driver.key(KEY_E)
	var ticks := 0
	while winder.turns_of(LAST,"inner") < 6.0 and ticks < 600:
		await frames(1)
		ticks += 1
	expect(is_equal_approx(winder.speed,3.0),"with a coil finished it winds at three turns a second: %.2f"%winder.speed)
	while winder.turns_of(LAST,"inner") < 12.0 and ticks < 900:
		await frames(1)
		ticks += 1
	driver.key(KEY_E,false)
	await frames(3)
	expect(winder.turns_of(LAST,"inner") == 12.0 and ticks < 330,"twelve turns in %.1f s"%(ticks/60.0))
	expect(page_done(LAST,2) and not page_done(LAST,4),"its inner page ticks; the outer one waits")
	Staging.fill(game,LAST,page_slots(LAST,3))
	await frames(4)
	await at_crank("prep7")
	await wind(LAST,"outer",12.0)
	await frames(8)
	expect(winder.turns_of(LAST,"outer") == 12.0 and page_done(LAST,4),"wound by the hold, the last coil's outer layer page ticks")
	finish("COIL_SECOND_INPUT")
