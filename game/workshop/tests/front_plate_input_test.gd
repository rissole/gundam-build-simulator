extends "res://tests/gantry_bracket_input_test.gd"
## The front thigh plate, last on the hanging left leg. The player opens the lower gantry at its button on the
## deck, rides the plate from its stand down in front of the hip onto both brackets, shuts the gantry again, walks
## out onto its leaf and fits eight washers and screws there. The rest of the leg, the way between the floor and
## the deck and the upper gantry are supplied.
const PLATE:="front_plate"

func run() -> void:
	await front()
	preload("res://scripts/workshop_save.gd").delete(PATH)
	finish_as("FRONT_PLATE_INPUT")

## A standing approach may need another step, but never a toggle of C.
func walk_up(label: String, point: Vector3, back: Vector3, matches_target: Callable, key: String) -> void:
	back.y=0
	await driver.stage_aim(label,point,Vector3(point.x,.02,point.z)+back.normalized()*2.9)
	var seen: Array[String]=[]
	driver.key(KEY_W)
	for tick in 60:
		driver.look(point)
		var prompt: String="other"
		if matches_target.call() and game.hud.target_panel.visible:
			prompt=game.targeting.offered_key
			if prompt.is_empty():prompt=game.targeting.refusal
		if seen.is_empty() or seen.back()!=prompt:seen.append(prompt)
		if prompt==key:break
		await frames(1)
	driver.key(KEY_W,false)
	# A machine the step doesn't use says nothing until it is in reach.
	var far: String="Get closer" if game.target.get("type","")!="equipment" or game.manual_control_guidance.uses(game.target) else "other"
	expect(seen==[far,key] and not game.crouched,label+" standing approach: "+str(seen))

func approach_stock() -> void:
	for kind in ["pv-203","p-06070","d-30220"]:
		var bin: Node3D=game.bins[kind]
		await walk_up(kind,game.targeting._bin_point(bin),bin.global_basis.z,func():return game.target.get("kind","")==kind,"E")
	var point: Vector3=rail.kit.grip_point("clamps_right")
	await walk_up("right leg clamps",point,rail.kit.stand("clamps_right")-point,func():return game.target.get("controller")==rail and game.target.get("action","")=="kit:clamps_right","Hold E")

## Approach the low holes straight on, braking on the last strip of the closed leaf.
func low_hole(sid: String) -> void:
	var point: Vector3=game.components.slot_point(LEG,sid)
	await driver.stage_aim("front leaf",point,Vector3(point.x,8.44,23.62))
	driver.key(KEY_W)
	for tick in 40:
		driver.look(point)
		if game.player.global_position.z>=24.16:break
		await frames(1)
	driver.key(KEY_W,false);await frames(14)
	driver.look(point);await frames(2)
	var feet: Vector3=game.player.global_position
	var here:=func():return game.target.get("owner","")==LEG and game.target.get("sid","")==sid
	expect(game.player.is_on_floor() and absf(feet.y-8.4)<.03 and absf(feet.z-24.4)<.06 and not game.crouched and here.call() and game.hud.target_panel.visible and game.targeting.refusal=="Crouch",sid+" standing at "+str(feet)+": "+str(game.hud.target_label.text))
	driver.tap(KEY_C);await frames(16);driver.look(point);await frames(3)
	expect(game.crouched and here.call() and game.ghost.visible and game.ghost_material.albedo_color.is_equal_approx(game.SNAP_READY_COLOR),sid+" green crouched at the edge")
	driver.tap(KEY_C);await frames(16)

func front() -> void:
	if not await start("left_leg_plated"):return
	bind();driver=PlayerDriver.new(game)
	if test_part("delivery"):
		await approach_stock()
		var access: Node=game.equipment.get_equipment("workshop_access")
		expect(page_piece()==PLATE,"the manual is at the plate's delivery: "+page_piece())
		expect(asks(PLATE)=="lower_open","the page opens the lower gantry before the ride: "+asks(PLATE))
		if not await press_front("lower","open"):return
		expect(page_piece()==PLATE and asks(PLATE)=="ride_call","open, it stays there and calls the crane: %s %s"%[page_piece(),asks(PLATE)])
		expect(stages.gantry_front("upper",true).is_empty(),"the upper gantry is open for the hook")
		if not await ride_route(PLATE,NAN,Vector3.ZERO,crane.route[1].origin.y):return
		expect(filled(PLATE) and not crane.secured(),"both brackets hold the plate before its screws")
		expect(page_piece()==PLATE+"/washer_1" and asks(PLATE+"/washer_1")=="lower_close","with the plate on, the page shuts the lower gantry: "+asks(PLATE+"/washer_1"))
		if not await press_front("lower","close"):return
		expect(access.front_closed("lower"),"the leaf shuts in front of the plate")
	else:
		var error: String=stages._transfer(PLATE)
		expect(error.is_empty(),"supply the front plate: "+error)
		if not error.is_empty():return
		stages.supply_rig(crane,false)
		if not command(crane,"up"):return
		if not await press_front("lower","close"):return
		await frames(6)
	if not test_part("screws"):return
	var kinds:={}
	for n in range(1,9):
		for piece in ["/washer_","/bolt_"]:kinds[str(game.model.slot_definition(LEG,PLATE+piece+str(n)).accepts)]=true
	for kind in kinds:
		var want: int=mini(AssemblyModel.STACK_LIMIT,game.model.count_at(kind,"bin"))
		if not await pocketed(kind,want):return
	scene=await looked(FRONT)
	# From the button by the lift, out along the leaf to the leg.
	driver.stage_pose("the button",feet_at("lower"));await frames(4)
	expect(await driver.walk(Vector3(11.9,8.4,24.0),900),"the player walks from the button out in front of the plate: "+str(game.player.global_position))
	for n in range(1,9):
		var washer: String=PLATE+"/washer_"+str(n);var bolt: String=PLATE+"/bolt_"+str(n)
		var ring: String=game.model.slot_definition(LEG,washer).accepts
		var screw: String=game.model.slot_definition(LEG,bolt).accepts
		if n==1:
			var wrong: String=game.model.placement_error(LEG,bolt,game.model.slot_definition(LEG,bolt).pose_source)
			expect(wrong=="Washer first" and not filled(bolt),"a screw waits for its washer: "+wrong)
		driver.select_kind(ring);await frames(3)
		if n in [2,3,5,6,7,8]:await low_hole(washer)
		if not await seat_from_deck(washer):return
		driver.select_kind(screw);await frames(3)
		if not await seat_from_deck(bolt):return
		if n==2:await half_saved(PLATE)
	expect(crouch_cues>0,"standing, the lower holes ask to crouch: %d"%crouch_cues)
	expect(crane.secured() and asks(PLATE+"/washer_1")=="done","eight washers and screws finish the plate")
	expect(game.model.milestone(LEG,"gantry_armour") and game.model.integrity_errors().is_empty(),"and with it the leg's armour at the gantry")

## The first piece of the page the manual is at.
func page_piece() -> String:
	var step: Dictionary=game.manual_progress.tracked()
	return "" if step.is_empty() or step.definition.get("slots",[]).is_empty() else str(step.definition.slots[0])

## Mid-ride, called by the shared ride once the plate is aloft.
func saved(_walkways: Array, _holds: Callable, at: String) -> void:
	await frames(8)
	game.save.path=PATH
	var error: String=game.save.save_now()
	expect(error.is_empty(),"the plate %s saves: %s"%[at,error])
	var before: Dictionary=Roundtrip.state(game)
	var loaded: Node=await Roundtrip.boot_isolated(self,PATH)
	var differences: Array=Roundtrip.differences(before,Roundtrip.state(loaded))
	expect(loaded.restored_save and differences.is_empty() and loaded.model.integrity_errors().is_empty(),"and loads as it was: "+"; ".join(differences))
	expect(str(loaded.model.assemblies[LEG].slots[PLATE]).is_empty() and loaded.equipment.get_equipment("workshop_access").front_open("lower"),"the plate still to seat, the lower gantry open")
	loaded.get_parent().free();await frames(2)

func on_magnets() -> void:
	var said: String=game.equipment.get_equipment("workshop_access").action_error("lower_close")
	expect(said=="Release the magnets","the gantry can't shut on the plate before the crane lets go: "+said)
