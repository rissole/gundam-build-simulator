extends "res://tests/bell_fittings_test.gd"
## From the second seated neck, the whole exchange or the first fitting.
## The first bell and each unrelated piece stay exactly where they were.
const Refusal = preload("res://scripts/refusal.gd")
const FIRST := "booster_bell_1"
var table: Node
var crane: Node
var prior: Dictionary
var first_pose: Transform3D

func run() -> void:
	started = Time.get_ticks_msec()
	BELL = "booster_bell_2"
	build = BELL
	adopt(await boot_workshop("booster_bell_second"))
	table = game.equipment.get_equipment("bell_table_2")
	crane = game.equipment.get_equipment("service_crane")
	frame = game.equipment.get_equipment("engine_frame")
	prior = game.model.assemblies[FIRST].duplicate(true)
	first_pose = game.assembly_node(FIRST).global_transform
	expect(crane.next_trip()=="bell_neck_2" and not table._offer(),"No exchange at the rack")
	var stage := Stages.new(game)
	if await land(stage,"bell_neck_2"):
		expect(table._offer() and table.action_error("swap").is_empty(),"Seated neck offers Swap "+table.action_error("swap"))
		if test_part("hand"):
			var eye: String = game.runtime.definition(BELL).engine.moves.eyes.pieces.front()
			if await fit_one(eye):
				expect(not table._offer() and not table.request("swap").is_empty(),"A single hand fitting closes Swap")
				expect(game.model.assemblies[BELL].history.size()==1,"Keep the hand-fitted eye")
		else:await exchange_neck()
		expect(game.model.assemblies[FIRST]==prior and game.assembly_node(FIRST).global_transform.is_equal_approx(first_pose),"The first bell stays indexed with the same pieces")
	finish("BELL_SWAP")

## The bare neck clears a player 90 cm from the axis. The lower ring of
## the finished bell would pass through the same standing position.
func too_close() -> void:
	var feet := centre+Vector3.BACK*.90
	await aim("beside the bare neck",centre,feet)
	await aim("inside the future bell rim",table._swap_entry().point,feet)
	var before: Dictionary = game.model.capture()
	expect(game.player.is_on_floor() and game.target.get("action")=="swap" and not game.hud.refusal_tag.visible,"Aiming from 90 cm stays quiet "+told())
	driver.tap(KEY_E)
	await frames(3)
	expect(game.hud.refusal_tag.visible and toast()==Refusal.STEP_BACK and game.model.capture()==before and not table.flask.filled,"Step back on E without taking stock "+toast())
	game.hud.toast_time = 0

## Supply a dropped part held still across the future lower ring. The
## loose seal must stay available for the cradle. The plate ring is used.
func loose_stock() -> String:
	var neck: Vector3 = game.slot_pose(BELL,table.lower_id).origin
	game.components.collect("bp-276")
	var seal: WorkshopPart = game.components.held_body
	expect(seal!=null and table.action_error("swap")==Refusal.HANDS_FULL,"Put the seal down before exchanging")
	if seal==null:return ""
	game.components.drop()
	seal.freeze = true
	seal.global_transform = Transform3D(Basis.IDENTITY,neck+Vector3.RIGHT*.39)
	await frames(4)
	var before: Dictionary = game.model.capture()
	expect(game.target.get("action")=="swap" and not game.hud.refusal_tag.visible,"The loose seal does not complain on aim")
	driver.tap(KEY_E)
	await frames(3)
	expect(game.hud.refusal_tag.visible and toast()==Refusal.IN_THE_WAY and game.model.capture()==before and not table.flask.filled,"A loose seal in the bell wall stops Swap without a debit "+toast())
	seal.global_position = neck
	await frames(3)
	expect(table.action_error("swap").is_empty(),"The same seal fits inside the open bore")
	game.components.collect("bp-276",false,seal.uid)
	game.components.drop(true)
	game.components.collect("bp-258")
	var ring: WorkshopPart = game.components.held_body
	if ring==null:return ""
	game.components.drop()
	ring.freeze = true
	ring.global_transform = Transform3D(Basis.IDENTITY,neck+Vector3.RIGHT*.30)
	await frames(4)
	expect(table.action_error("swap").is_empty(),"A loose plate ring paid into the exchange clears the space")
	return ring.uid

func exchange_neck() -> void:
	await too_close()
	var feet := centre+Vector3.BACK*1.2
	await aim("south of the second neck",centre,feet)
	var entry: Dictionary = table._swap_entry()
	await aim("at the seated neck",entry.point,feet)
	expect(game.player.is_on_floor() and aimed("equipment","action","swap") and key_line()=="E Swap","Aim at the seated neck "+told()+" "+key_line())
	expect(game.manual_control_guidance.visible_controls.has(game.assembly_node(BELL)),"The bare neck offers the exchange in the manual")
	if not aimed("equipment","action","swap"):return
	var model: AssemblyModel = game.model
	var before: Dictionary = model.capture()
	var count: int = model.count_at("h-08025","bin")
	crane.moving = true
	expect(not table.request("swap").is_empty() and model.capture()==before,"A trip in progress refuses the exchange without taking stock")
	crane.moving = false
	var ring: String = table.upper_id
	var rack: String = model.items[ring].location.trim_prefix("support:")
	expect(model.transfer_supported_item(ring,rack,"crane_rigging").is_empty(),"Lift the upper ring off its stock pad")
	var short: Dictionary = model.capture()
	await frames(2)
	expect(not game.hud.refusal_tag.visible,"Looking at an unavailable exchange stays quiet")
	driver.tap(KEY_E)
	await frames(3)
	expect(game.hud.refusal_tag.visible and model.capture()==short,"A shortage explains itself on E and consumes nothing "+toast())
	expect(model.transfer_supported_item(ring,"crane_rigging",rack).is_empty(),"Restore the same ring to its pad")
	game.hud.toast_time = 0
	await frames(4)
	var loose := await loose_stock()
	driver.tap(KEY_E)
	await frames(8)
	var assembly: Dictionary = model.assemblies[BELL]
	expect(model.milestone(BELL,"lipped") and not model.milestone(BELL,"ready") and table.flask.filled,"Swap fills through the lip only "+toast())
	if not model.milestone(BELL,"lipped"):return
	var used := {}
	for uid in model.items:
		if model.items[uid]!=before.items[uid]:used[uid] = true
	var debits: Array = assembly.history.map(func(row):return row.uid)
	expect(loose in debits and not game.loose.has(loose),"Consume the exact loose plate ring and remove its body")
	expect(used.size()==198 and debits.size()==used.size() and debits.all(func(id):return used.has(id)),"One debit per remaining seat and no unrelated changes "+str(used.size()))
	expect(count-model.count_at("h-08025","bin")==30,"The cooling banks and lip take 30 shared screws")
	for uid in [ring,table.lower_id]:
		var body: PhysicsBody3D = crane.stock_bodies[uid]
		expect(assembly.slots[uid]==uid and not body.visible and body.collision_layer==0,"Clear the stock pad once "+uid)
	for task in ["bell_upper_2","bell_lower_2"]:
		expect(crane.manual_proves({"task":task,"phase":"released"}),"The fitted ring proves its skipped trip "+task)
	expect(crane.next_trip()=="bell_over_2" and not table._offer() and model.integrity_errors().is_empty(),"Only the second turnover follows Swap")
	game.save.path = path
	var error: String = game.save.save_now()
	var loaded: Node = await Roundtrip.boot_isolated(self,path)
	var step: Dictionary = loaded.manual_progress.tracked()
	expect(error.is_empty() and loaded.restored_save and loaded.model.assemblies[BELL].slots==assembly.slots and loaded.model.assemblies[FIRST].slots==prior.slots,"Reload all physical identities "+error)
	expect(loaded.equipment.get_equipment("bell_table_2").flask.filled and step.get("chapter",{}).get("id")=="booster_bell_turn_second" and loaded.model.integrity_errors().is_empty(),"Resume at the lifting jaws "+str(step.get("title","")))
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(path)
