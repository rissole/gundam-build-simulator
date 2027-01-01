extends "res://tests/kit/rig_input_section.gd"
## Real grip on the exposed rim, with the engine work and first crane trip supplied.
const Roundtrip = preload("res://tests/kit/save_roundtrip.gd")
const BELL := "booster_bell_1"
const UPPER := "BP-256__001"
var table: Node

func run() -> void:
	if not await begin("booster_bell"):finish("BELL_TABLE");return
	table = game.equipment.get_equipment("bell_table")
	expect(table.raised and table.home() and table.controls().is_empty(),"The empty table cannot turn")
	expect(table.carries(table.deck) and not table.cargo_decks().is_empty() and table.cargo_decks().front().body==table.deck,"The deck carries a rider and loose stock")
	expect(not table.placement_error(BELL,"BP-252__001").is_empty(),"No roller work on the rack")
	var error: String = stages._transfer("bell_neck_1")
	expect(error.is_empty(),"Supply the neck trip "+error)
	if not error.is_empty():finish("BELL_TABLE");return
	expect(table.action_error("turn:0") == "Release the magnets","Magnets lock the rim")
	supply_rig(game.equipment.get_equipment("service_crane"),false)
	expect(table.action_error("turn:0") == "Raise the crane","The loose slings must clear the rim")
	error = stages._park()
	expect(error.is_empty() and table.reacquire_error(BELL).is_empty(),"Bare ring and clear crane "+error)
	var bell: Node3D = game.assembly_node(BELL)
	var seated := bell.global_transform
	var sealed: Array = game.runtime.definition(BELL).milestones.sealed
	stages._fill(BELL,sealed)
	await frames(4)
	expect(game.model.milestone(BELL,"sealed") and not table.reacquire_error(BELL).is_empty(),"The fitted roller gear stays on the table")
	var point: Vector3 = table.global_position+Vector3.BACK*.58
	var feet: Vector3 = Vector3(point.x,.025,point.z+.68)
	await driver.stage_aim("beside the front grip",point,feet)
	driver.look(point)
	var aimed: bool = game.target.get("controller")==table
	expect(aimed and game.target.get("input")=="drag","A front grip offers a turn from the floor "+prompt_text(game))
	if not aimed:finish("BELL_TABLE");return
	await driver.drag(Vector2(150,0))
	await frames(2)
	expect(not table.action_error("turn:0").is_empty(),"Let the grip reach the next stop before taking another")
	expect(table.moving and not table.placement_error(BELL,UPPER).is_empty(),"No insertion during the stroke")
	expect(game.equipment.save_capture().bell_table.index==0,"A save in motion uses the last detent")
	await frames(50)
	expect(not table.moving and table.index==1,"The rim catches at a quarter turn "+table.blocked_reason)
	expect(bell.global_position.is_equal_approx(seated.origin) and bell.global_basis.is_equal_approx(Basis(Vector3.UP,PI/2)*seated.basis),"The whole bell turns on its axis")
	expect(not table.receiving_error(UPPER).is_empty() and not table.manual_control_entries({"command":"home"}).is_empty(),"The table, not a new crane load, is offered off its mark")
	if table.index==1:
		await _reload_at_stop()
		driver.look(point)
		await driver.drag(Vector2(-150,0))
		await frames(50)
		expect(table.home() and table.receiving_error(UPPER).is_empty(),"The other way brings the key home for the upper ring")
		expect(bell.global_transform.is_equal_approx(seated),"The exported seat is exact again")
	finish("BELL_TABLE")

func _reload_at_stop() -> void:
	var path := "user://bell-table-%d.json"%OS.get_process_id()
	game.save.path = path
	var error: String = game.save.save_now()
	var before: Dictionary = Roundtrip.state(game)
	var loaded: Node = await Roundtrip.boot_isolated(self,path)
	var changed: Array = Roundtrip.differences(before,Roundtrip.state(loaded))
	expect(error.is_empty() and loaded.restored_save and changed.is_empty(),"The indexed load and its stock reload "+error+str(changed.slice(0,4)))
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(path)
	await frames(2)
