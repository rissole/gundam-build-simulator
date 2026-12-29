extends "res://tests/kit/mount_bench.gd"
## The first mount from its bare base to both jaws, by hand.

func run() -> void:
	await begin()
	if await hung():await fit_pages(0,3)
	print("places seen from: ",views)
	finish("MOUNT_BENCH")
