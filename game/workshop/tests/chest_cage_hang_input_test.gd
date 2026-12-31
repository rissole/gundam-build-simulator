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
	expect(not ride.release_error().is_empty(),"ring waits on the magnets")
	supply_slots(holds())
	await frames(4)
	expect(ride.release_error().is_empty(),"the tightened ring can leave the magnets")
	await aboard()
