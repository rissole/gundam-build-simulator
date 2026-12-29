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

func front() -> void:
	if not await start("left_leg_plated"):return
	bind();driver=PlayerDriver.new(game)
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
		if not await seat_from_deck(washer):return
		driver.select_kind(screw);await frames(3)
		if not await seat_from_deck(bolt):return
		if n==2:await half_saved(PLATE)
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

## Where the player stands to press a front's button: on the hinge apron, facing it.
func feet_at(front_name: String) -> Vector3:
	var station: Dictionary=game.equipment.get_equipment("workshop_access").stations[front_name]
	return Vector3(station.head.x,8.44,station.head.z)+(station.button as Node3D).global_basis.z.slide(Vector3.UP).normalized()*.85

func press_front(front_name: String, way: String) -> bool:
	var access: Node=game.equipment.get_equipment("workshop_access")
	driver.stage_pose("the %s gantry's button"%front_name,feet_at(front_name));await frames(4)
	driver.look(access.stations[front_name].head);await frames(4)
	expect(game.player.is_on_floor() and game.target.get("action","")==front_name+"_"+way,"the button offers %s: %s"%[way,str(game.target.get("action","none"))])
	driver.tap(KEY_E);await frames(3)
	var error: String=stages.settle(access)
	expect(error.is_empty() and (access.front_opened(front_name) if way=="open" else access.front_closed(front_name)),"E at the button works the %s gantry: %s %s"%[front_name,way,error+str(game.hud.toast_label.text) if game.hud.get("toast_label")!=null else error])
	return checks.back().passed
