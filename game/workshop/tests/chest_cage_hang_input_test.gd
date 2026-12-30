extends "res://tests/chest_cage_front_input_test.gd"

func _init() -> void:load_id="chest_dock_ring"
func named() -> String:return "CHEST_CAGE_HANG_INPUT"
func trip() -> String:return "hang_ring"
func holds() -> Array:return ["W-24__CH017","W-24__CH018","W-24__CH019","W-24__CH020","N-24__CH005","N-24__CH006","N-24__CH007","N-24__CH008"]

func run() -> void:
	if not await begin("chest_dock_cage"):finish_as(named());return
	bind()
	var error: String=stages.supply_cage(8)
	expect(error.is_empty(),"assemble the ring: "+error)
	await frames(8)
	if error.is_empty():await fly(trip())
	expect(game.model.integrity_errors().is_empty(),"the model holds")
	finish_as(named())

func shown_at(body: Node3D) -> Vector3:return body.to_global(Vector3(.5,0,.04))

func on_magnets() -> void:
	var wind: Node=game.equipment.get_equipment("thread_wind")
	var ring: Node3D=game.runtime.node(load_id)
	var start:=ring.position
	for sid in holds():
		expect(not ride.release_error().is_empty(),"retain the ring before "+sid)
		await fasten(sid)
		if game.model.assemblies[BASE].slots[sid].is_empty():return
		if not sid.begins_with("N-"):continue
		expect(not ride.release_error().is_empty(),"tighten "+sid+" first")
		var key: String=BASE+"."+sid
		driver.look(wind._spot(key));await frames(4)
		driver.key(KEY_E);await frames(4);await driver.circle(1.6)
		driver.key(KEY_E,false);await frames(4)
		expect(wind.home[key]==1.0,"tighten "+key)
	expect(is_equal_approx(start.z-ring.position.z,.008),"nuts pull the ring onto the spacers")
	expect(ride.release_error().is_empty(),"four nuts hold the ring")
	await aboard()
