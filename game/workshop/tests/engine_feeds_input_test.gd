extends "res://tests/lower_feeds_input_test.gd"
## E03 after the upper ring, E06 after the lower ring. Rear up, from the
## standing walkway, with the engines supplied by their actual crane routes.
func run() -> void:
	await connect_engines()
	preload("res://scripts/workshop_save.gd").delete(PATH)
	finish_as("ENGINE_FEEDS_INPUT")

func bolted_engine(sid: String) -> bool:
	var error: String=stages._transfer(sid)
	expect(error.is_empty(),sid+" seated by crane: "+error)
	if not error.is_empty():return false
	stages.supply_rig(crane,false)
	if sid=="lower_engine":expect(not couplings().request("lower_block").is_empty(),"no push until the ring is bolted")
	else:expect(not game.model.placement_error(LEG,"upper_feeds","LG-506-A__001").is_empty(),"no upper hoses until the ring is bolted")
	stages._fill(LEG,stages._slots(LEG,[sid]))
	error=stages._park()
	expect(error.is_empty() and game.model.milestone(LEG,sid+"_secured"),"all six ring bolts in, hook away: "+error)
	return error.is_empty()

func connect_engines() -> void:
	if not await start("left_calf"):return
	bind();driver=PlayerDriver.new(game);pace=4
	var lines:=couplings()
	expect(filled("lower_feeds") and not lines.made.lower_block and not lines.made.upper_igniter,"left calf starts with only the lower pair parked")
	if not bolted_engine("upper_engine"):return
	game.manual_progress.pin(LEG,game.runtime.definition(LEG).manual.find_custom(func(page):return page.get("step_id")=="E03"))
	await frames(3)
	expect(lights().shelves==["lg-506-a"],"only the upper hose drawer lights: %s"%lights())
	if not await pocketed("lg-506-a"):return
	var lever: Vector3=rail.kit.stand("walkway_l")
	if not await up_stair("l",Vector3(lever.x,0,lever.z)) or not await throw_walkway("l",2,"up to the upper hoses"):return
	await look_again()
	if not await walked_fit("upper_feeds"):return
	var hoses: MeshInstance3D=lines.engine.upper
	var home: Transform3D=game.runtime.local_slot_pose(LEG,"upper_feeds")
	expect(lines.engine.guiding() and hoses.is_visible_in_tree() and hoses.layers!=0 and hoses.position.x>home.origin.x+.2,"the upper hoses enter under the manifold from the player’s side")
	expect(not lines.request("upper_igniter").is_empty(),"the igniter waits during the guided fit")
	await frames(45);await look_again()
	expect(not lines.engine.guiding() and hoses.transform.is_equal_approx(home) and not lines.branches.ign_u_wait.visible and asks("upper_feeds")=="upper_igniter","the hoses seat and uncover the igniter plug")
	expect(not game.equipment.slot_state_error(LEG,"lower_engine").is_empty(),"lower engine waits for the upper plug")
	expect(lights().levers==["line_couplings upper_igniter"],"only the loose upper plug lights: %s"%lights())
	if not await worked("upper_igniter"):return
	expect(asks("upper_feeds")=="done","upper feed and plug done")
	await saved([2,1],func(loaded):
		var ends=loaded.equipment.get_equipment("line_couplings")
		return ends.made.upper_igniter and not ends.branches.ign_u_wait.visible and not ends.made.lower_block,"upper plug home with the lower block still parked")
	if not bolted_engine("lower_engine"):return
	game.manual_progress.pin(LEG,game.runtime.definition(LEG).manual.find_custom(func(page):return page.get("step_id")=="E06"))
	await frames(3);await look_again()
	expect(not lines.request("upper_igniter").is_empty() and lines.made.upper_igniter,"upper plug stays in under the second engine")
	expect(not lines.engine.fitted_mesh(game,"lower_feeds").visible and lines.nodes.lower_block.root.visible,"one parked grip")
	expect(not lines.request("lower_igniter").is_empty(),"no lower igniter before the grip slides home")
	expect(lights().levers==["line_couplings lower_block"],"only the grip lights: %s"%lights())
	if not await worked("lower_block"):return
	expect(lights().levers==["line_couplings lower_igniter"] and not game.equipment.slot_state_error(LEG,"hanger_rail_1").is_empty(),"plug next, no hanger over an open joint: %s"%lights())
	await saved([2,1],func(loaded):
		var ends=loaded.equipment.get_equipment("line_couplings")
		return ends.made.lower_block and not ends.made.lower_igniter and ends.nodes.lower_block.root.visible and not ends.engine.fitted_mesh(loaded,"lower_feeds").visible,"block seated but lower plug open")
	await look_again()
	if not await worked("lower_igniter"):return
	expect(not lines.request("lower_block").is_empty() and game.equipment.slot_state_error(LEG,"hanger_rail_1").is_empty(),"plug holds the block, hangers now available")
	var invalid: Dictionary=lines.capture();invalid.made.lower_block=false
	expect(not lines.validate(invalid).is_empty(),"a plug without its block cannot reload")
	expect(game.model.integrity_errors().is_empty(),"both engines connected cleanly")
