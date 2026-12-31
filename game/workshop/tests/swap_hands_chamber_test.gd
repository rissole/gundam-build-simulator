extends "res://tests/kit/swap_bench.gd"
## The finished ring catch and booster chamber, with something in the hands.
const SOUTH := 2.61

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_rings"))
	var rings: Node = game.equipment.get_equipment("ring_catch")
	var stages := Stages.new(game)
	hung_up("booster_ring_1")
	var definition: Dictionary = game.runtime.definition("booster_ring_1")
	for sid in definition.manual[0].slots:stages._fill("booster_ring_1",[sid])
	rings.pull("booster_ring_1",1.0)
	rings.physics(.2)
	var error: String = stages._transfer(definition.ring_catch.task)
	if error.is_empty():error = stages._park()
	expect(error.is_empty(),"setup: the first ring's wedge is on: "+error)
	built("booster_ring_1")
	hung_up("booster_ring_2")
	await swaps("ring_catch","booster_ring_2",func(_point: Vector3):return front(str(game.runtime.definition("booster_ring_2").only_station)),game.runtime.definition("booster_ring_2").manual[0].slots)
	# The second ring's wedge, then the crane turns the first chamber over and brings its rings.
	error = stages._transfer(game.runtime.definition("booster_ring_2").ring_catch.task)
	if error.is_empty():error = stages._park()
	built("booster_ring_2")
	if error.is_empty():error = stages._booster_whole(0)
	game.refresh_assembly_collision("booster_chamber_1")
	expect(error.is_empty() and game.model.milestone("booster_chamber_1","ready"),"setup: the first chamber is built: "+error)
	await swaps("chamber_build","booster_chamber_2",func(point: Vector3):return Vector3(point.x,.025,SOUTH+.45),game.runtime.definition("booster_chamber_2").milestones.ready)
	finish("SWAP_HANDS_CHAMBER")
