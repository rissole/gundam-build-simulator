extends "res://tests/kit/swap_bench.gd"
## The finished cockpit mount, with something in the hands.
const FIRST = "chest_mount_1"

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("chest_mounts"))
	var latch: Node = game.equipment.get_equipment("mount_latch")
	hung_up(FIRST)
	built(FIRST)
	latch._finish(FIRST)
	var error: String = Stages.new(game)._mount_cylinder(FIRST,"chest_base","mount_1")
	expect(error.is_empty(),"setup: the first mount is on the chest's floor: "+error)
	hung_up("chest_mount_2")
	await swaps("mount_latch","chest_mount_2",func(_point: Vector3):return front(latch.stand))
	expect(latch.mounts.chest_mount_2.made.has("shut"),"swapped in, it counts as tried")
	finish("SWAP_HANDS_MOUNT")
