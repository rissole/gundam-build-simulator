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
	game.manual_progress.pin(LEG,harness_page());await frames(3)
	expect(lights().shelves==["lg-511"],"empty hands light only the harness")
	if not await take_from_bin("lg-511"):return
	var body: WorkshopPart=game.components.held_body
	var bounds := SolidHandling.bounds(body)
	expect(body.uid==CABLE and bounds.size.length()<.32 and body.get_child(0).mesh.get_aabb().size.length()<.32,"one compact coil in hand, including its carried solid")
	scene=await looked(UPPER_LEG)
	var lever: Vector3=rail.kit.stand("walkway_l")
	# Preview the other open plug before choosing to start at the shin.
	driver.stage_pose("thigh end on the high inner walkway",Vector3(12.0,3.23,15.9));await frames(8)
	driver.look(game.components.cable.point("thigh_collar"));await frames(10)
	expect(on_deck("l",3.2) and green_socket("thigh_collar") and not filled(CROSSOVER),"thigh plug and arrow are green without fitting it")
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
	var shin: Vector3=game.player.global_position
	driver.tap(KEY_Q);await frames(6)
	if not await wrong_part_at_socket():return
	driver.stage_pose("back at the parked shin coil",shin);await frames(6)
	if not await take_coil("shin_collar"):return
	# A player who leaves the work gets the same physical recovery.
	var here: Vector3=game.player.global_position
	var far := Vector3(lever.x,here.y,17.4 if here.z<15.0 else 12.4)
	await walk_with_cue(far)
	await walked(far,200)
	expect(on_deck("l",3.2) and game.model.held_item().is_empty() and cable.first=="shin_collar","the cable stays on the leg when walking away: %s"%game.player.global_position)
	await walked(here,200)
	if not await take_coil("shin_collar"):return
	# The held and parked cable must write the same model. Load that
	# representation once, with the lower walkway and its default cue.
	var in_hand: Dictionary=game.save.normalised_model()
	expect(in_hand.get("cable")=={"uid":CABLE,"socket":"shin_collar"},"saving in hand keeps the first plug")
	if not await lower_parked("shin_collar"):return
	print("TEST_PHASE roundtrip")
	expect(in_hand==game.save.normalised_model(),"parking the free end preserves the whole saved model")
	game.save.path=PATH
	error=game.save.save_now()
	expect(error.is_empty() and not game.save.unsaved(),"first plug saves at rest: "+error)
	var before_load: Dictionary=Roundtrip.state(game)
	# Only the isolated workshop will receive input from here.
	game.process_mode=Node.PROCESS_MODE_DISABLED
	var loaded: Node=await Roundtrip.boot_isolated(self,PATH)
	# The isolated viewport defaults to a few pixels. Give the arrow the
	# same room around the HUD as in the original workshop.
	loaded.get_viewport().size=Vector2i(game.get_viewport().get_visible_rect().size)
	before_load.poses.erase("sole_pallet")
	var differences: Array=Roundtrip.differences(before_load,Roundtrip.state(loaded))
	expect(loaded.restored_save and differences.is_empty(),"same plug and machines on reload: "+str(differences))
	var original := game
	game=loaded;rail=game.equipment.get_equipment("leg_rail");driver=PlayerDriver.new(game)
	print("TEST_PHASE play")
	await frames(4)
	expect(rail.gallery_l==1 and game.manual_progress.pinned.is_empty() and lever_first(game,"shin_collar"),"reload on LOW lights the walkway lever without pinning the page")
	if await recover_parked("shin_collar") and await click_socket("thigh_collar"):
		expect(asks(CROSSOVER)=="crossover_collars" and game.model.integrity_errors().is_empty() and not game.save.normalised_model().has("cable"),"only the fitted identity remains and both collars await a turn")
	game=original
	loaded.get_parent().free()

## A different real hand part must neither occupy the open socket nor
## become the loose cable's body while the player is carrying it.
func wrong_part_at_socket() -> bool:
	if not await take_from_bin("lg-230",false):return false
	var wrong: String=game.model.held_item()
	var cable=game.components.cable
	# Expire the earlier duplicate-click error before testing this refusal.
	game.hud.toast_time=0.0
	await driver.stage_aim("guard at the open thigh socket",cable.point("thigh_collar"),Vector3(12.0,3.23,15.9),10)
	var aimed: bool=on_deck("l",3.2) and game.target.get("socket")=="thigh_collar"
	expect(aimed and not game.ghost.visible and not game.hud.refusal_tag.visible,"wrong guard at the open socket stays dark and quiet: "+prompt_text(game))
	if not aimed:return false
	driver.click();await frames(3)
	expect(game.hud.refusal_tag.visible and game.hud.toast_label.text=="Hands full","only the wrong click explains the refusal: "+game.hud.toast_label.text)
	expect(game.model.held_item()==wrong and game.model.items[wrong].kind=="lg-230" and game.loose.has(CABLE) and cable.first=="shin_collar" and not filled(CROSSOVER),"guard stays in hand and the coil stays plugged into the shin")
	game.components.drop(true)
	return true

## Keep normal target and cue updates running for the first metre of the
## walk away. The open plug stays lit even where the arrow leads around
## the walkway cutout to a place the player can see the plug from.
func walk_with_cue(far: Vector3) -> void:
	var start: Vector3=game.player.global_position
	var cable=game.components.cable
	var marker=game.manual_cue_marker
	var guide=game.manual_placement_guidance
	var at: Vector3=cable.point("thigh_collar")
	driver.look(far+Vector3.UP*1.63);await frames(3)
	driver.key(KEY_W)
	var lit:=0
	for sample in 6:
		await frames(6)
		var ghost: bool=guide.component_ghosts.any(func(g):return g.visible and g.mesh==cable.plug("thigh_collar").mesh)
		var preview: bool=game.ghost.visible and game.target.get("socket")=="thigh_collar" and game.ghost.mesh==cable.plug("thigh_collar").mesh
		var way: bool=marker.pointed in guide.floor_way.way and guide.floor_way._key=="socket:thigh_collar"
		var points: bool=marker.pointed is Vector3 and (marker.pointed.is_equal_approx(at) or way)
		if (ghost or preview) and points and (marker.marker.visible or marker.edge_arrow.visible) and game.model.held_item()==CABLE:lit+=1
		else:print("CABLE_GUIDANCE tick ",(sample+1)*6," ghost ",ghost," preview ",preview," arrow ",marker.pointed," aimed ",game.target.get("socket","")," held ",game.model.held_item())
	driver.key(KEY_W,false)
	var distance: float=start.distance_to(game.player.global_position)
	expect(on_deck("l",3.2) and distance>=1.0 and lit==6,"open plug and arrow persist over %.2f m on foot, %d/6 samples"%[distance,lit])
