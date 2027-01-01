extends "res://tests/knee_harness_input_test.gd"
## V12 from the shin end. Supply the same deck position reached by
## knee_harness_input_test, then exercise the loose end and the save slot.
func run() -> void:
	await trial()
	preload("res://scripts/workshop_save.gd").delete(PATH)
	finish_as("CABLE_RUN_INPUT")

func trial() -> void:
	if not await clamps_done():return
	stages._fill(LEG,["crossover_feed"])
	var error: String=stages._join_couplings(LEG)
	if error.is_empty():error=stages.gallery_to(rail,"gallery_l",2)
	expect(error.is_empty() and asks(CROSSOVER)=="fit","feed fastened, inner walkway HIGH: "+error)
	if not error.is_empty():return
	var page: int=game.runtime.definition(LEG).manual.find_custom(func(p):return p.get("step_id")=="V12")
	game.manual_progress.pin(LEG,page);await frames(3)
	expect(lights().shelves==["lg-511"],"empty hands light only the harness")
	if not await take_from_bin("lg-511"):return
	var body: WorkshopPart=game.components.held_body
	var bounds := SolidHandling.bounds(body)
	expect(body.uid==CABLE and bounds.size.length()<.32 and body.get_child(0).mesh.get_aabb().size.length()<.32,"one compact coil in hand, including its carried solid")
	scene=await looked(UPPER_LEG)
	var lever: Vector3=rail.kit.stand("walkway_l")
	driver.stage_pose("on the high inner walkway",Vector3(lever.x,3.23,lever.z));await frames(8)
	if not await click_socket("shin_collar"):return
	var cable = game.components.cable
	for machine in ["parts_trolley","left_shelf","right_shelf"]:
		var target_machine=game.equipment.get_equipment(machine)
		var refusal: String=target_machine.request("store:top:0:0" if machine=="parts_trolley" else "store")
		await frames(1)
		expect(refusal=="Plug in both ends" and is_instance_valid(body) and game.components.held_body==body and game.model.held_item()==CABLE and cable.uid==CABLE,machine+" refuses the attached coil intact: "+refusal)
	expect(game.targeting.refusal=="Already fitted" and not game.hud.refusal_tag.visible,"looking again shows no error")
	driver.click();await frames(3)
	expect(not filled(CROSSOVER) and game.hud.refusal_tag.visible and game.hud.toast_label.text=="Already fitted","a repeat click refuses, keeping the first plug")
	var anchor: Vector3=cable.drape.points[0]
	var before: Vector3=cable.drape.points[-1]
	driver.look(game.camera.global_position+Vector3.RIGHT*2+Vector3.BACK*.4);await frames(26)
	var line: PackedVector3Array=cable.drape.points
	expect(line[0].is_equal_approx(anchor) and line[-1].distance_to(before)>.1 and cable.rope.mesh.get_surface_count()==1,"aim moves the free end with the first still connected")
	var middle := line[line.size()/2]
	expect(middle.y < line[0].lerp(line[-1],.5).y-.015,"slack hangs below the straight chord: %s"%middle)
	driver.tap(KEY_Q);await frames(6)
	if not await take_coil("shin_collar"):return
	# A player who leaves the work gets the same physical recovery.
	var here: Vector3=game.player.global_position
	var far := Vector3(lever.x,here.y,17.4 if here.z<15.0 else 12.4)
	await walked(far,200)
	expect(on_deck("l",3.2) and game.model.held_item().is_empty() and cable.first=="shin_collar","the cable stays on the leg when walking away: %s"%game.player.global_position)
	await walked(here,200)
	if not await take_coil("shin_collar"):return
	await saved([2,1],func(loaded):return loaded.loose.has(CABLE) and loaded.components.cable.first=="shin_collar","shin plug with the free end in hand")
	if not await lower_parked("shin_collar"):return
	game.save.path=PATH
	error=game.save.save_now()
	expect(error.is_empty() and not game.save.unsaved(),"first plug saves at rest: "+error)
	var before_load: Dictionary=Roundtrip.state(game)
	var loaded: Node=await Roundtrip.boot_isolated(self,PATH)
	before_load.poses.erase("sole_pallet")
	var differences: Array=Roundtrip.differences(before_load,Roundtrip.state(loaded))
	expect(loaded.restored_save and differences.is_empty(),"same plug and machines on reload: "+str(differences))
	var original := game
	game=loaded;rail=game.equipment.get_equipment("leg_rail");driver=PlayerDriver.new(game)
	expect(rail.gallery_l==1 and lever_first(game,"shin_collar"),"reload on LOW lights the walkway lever")
	await frames(4)
	if await recover_parked("shin_collar") and await click_socket("thigh_collar"):
		expect(asks(CROSSOVER)=="crossover_collars" and game.model.integrity_errors().is_empty() and not game.save.normalised_model().has("cable"),"only the fitted identity remains and both collars await a turn")
	game=original
	loaded.get_parent().free()
