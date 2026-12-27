extends "res://tests/manifold_input_test.gd"
## T01 and H08, between the service loop and the engine cradle. Turn with the
## real controls, fetch the lug and fasteners, ride HIGH, bolt on and ride LOW.

func run() -> void:
	await rear_lug()
	preload("res://scripts/workshop_save.gd").delete(PATH)
	finish_as("REAR_LUG_INPUT")

func rear_lug() -> void:
	if not await start("left_leg_build"):return
	bind();driver=PlayerDriver.new(game);pace=4;check_fit_cues=true
	if not dock(carrier) or not await supplied(["shin","fork","spar"]):return
	for side in ["gallery_l","gallery_r"]:
		expect(stages.gallery_to(rail,side,1).is_empty(),"the service block left both walkways at LOW")
	stages._fill(LEG,stages._slots(LEG,SERVICES))
	game.manual_progress.pin(LEG,game.runtime.definition(LEG).manual.find_custom(func(page):return page.get("step_id")=="H08"))
	await frames(3)
	expect(asks("rear_lug")=="headstock:grip" and not game.equipment.slot_state_error(LEG,"rear_lug").is_empty(),"front up, start at the hip clamp and refuse the rear lug")
	if not await turned_up():return
	for kind in ["washer","lg-m24-100"]:
		if not await pocketed(kind,mini(AssemblyModel.STACK_LIMIT,game.model.count_at(kind,"bin"))):return
	if not await ridden("rear_lug","lg-244-l","l"):return
	var first: String="rear_lug/bolt_1"
	expect(not game.model.placement_error(LEG,first,game.model.slot_definition(LEG,first).pose_source).is_empty(),"the washer goes on before the bolt")
	for n in [1,2]:
		driver.select_kind("washer");await frames(3)
		if not await walked_fit("rear_lug/washer_%d"%n):return
		driver.select_kind("lg-m24-100");await frames(3)
		if not await walked_fit("rear_lug/bolt_%d"%n):return
		if n==1:
			await saved([2,1],func(loaded):return not loaded.model.assemblies[LEG].slots[first].is_empty() and loaded.model.assemblies[LEG].slots["rear_lug/washer_2"].is_empty(),"the lug half bolted at HIGH")
	if not await down("rear_lug","l"):return
	expect(asks("rear_lug")=="done" and asks(CRADLE)=="ride_call","the lug is done and the crane can bring the cradle")
