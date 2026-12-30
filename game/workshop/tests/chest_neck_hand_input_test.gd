extends "res://tests/chest_covers_hand_input_test.gd"
## The neck box by hand and real input: the trestles from behind the chest racks and the shoes clipped on, then the screws,
## dowels, key and lock screw of the nest and of the end plates. Supplied: what the crane, the hoist and the trolley bring,
## and the ring nut's winding (chest_ring_nut_input_test).
const Stages = preload("res://scripts/build_stages.gd")
var trestles: Node3D

func named() -> String:return "CHEST_NECK_HAND_INPUT"
## The builds this case puts together.
func builds() -> Array:return ["chest_gear","chest_nest","chest_neck"]
func stage() -> String:return "chest_neck"
func end() -> String:return "boxed"
## Its pages by hand, all of them if empty; the others are supplied.
func mine() -> Array:return []

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop(stage()))
	trestles = game.equipment.get_equipment("chest_trestles")
	for id in ["chest_gear","chest_nest","chest_neck"]:
		var manual: Array = game.runtime.definition(id).manual
		for page in manual.size():
			if game.model.milestone("chest_neck",end()):break
			var by_hand: bool=id in builds() and (mine().is_empty() or manual[page].title in mine())
			for sid in manual[page].slots:
				if filled(id,sid):continue
				if by_hand and game.model.slot_definition(id,sid).get("source_supports",[]).is_empty() and sid != "chest_nest":await put(id,sid)
				if not filled(id,sid):
					if sid == "chest_nest":expect(Stages.new(game).nest_over().is_empty(),"the nest lies on the bottom plate")
					elif by_hand and game.model.slot_definition(id,sid).get("source_supports",[]).is_empty():finish(named());return
					else:Staging.fill(game,id,[sid])
				game.equipment.get_equipment("thread_wind").supplied(id,sid);await frames(4)
			expect(page_done(id,page),manual[page].title+" is done")
	expect(game.model.milestone("chest_neck",end()),"the neck is finished as far as this")
	await saves("the neck")
	finish(named())

## Round the place, standing, then crouched.
func floors(point: Vector3) -> Array:
	var found: Array = []
	for out in [.7,.85,1.0,1.2,1.45]:
		for turn in 16:found.append(point*Vector3(1,0,1)+Vector3.LEFT.rotated(Vector3.UP,turn*TAU/16)*out+Vector3.UP*.05)
	return found

func aim_from_floor(label: String, point: Callable, seen: Callable, places: Array = []) -> bool:
	await stand_up()
	if await super(label,point,seen,places):return true
	driver.tap(KEY_C);await frames(20)
	return await super(label,point,seen,places)
