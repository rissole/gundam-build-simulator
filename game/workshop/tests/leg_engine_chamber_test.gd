extends "res://tests/kit/leg_engine_bench.gd"
## The calf engine's chamber, by hand: sealed on the next bench, carried over, pinned all round with
## the engine rolled by TILT; the throat opened by the knob and shut by its spring; the retaining ring.
func run() -> void:
	await begin()
	saved_after = "Open and shut"
	await build_pages("Chamber seal","Retaining ring")
	finish("LEG_ENGINE_CHAMBER")
