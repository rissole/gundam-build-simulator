extends "res://tests/manifold_input_test.gd"
## The second turnover. The powered hook takes the shroud off its stand, seats
## it and releases. Each side's recessed screws need its own walkway at HIGH.
const SHROUD="shroud"
const SHROUD_HIGH=4.35

func run() -> void:
	if await closures_ready():await close_shroud()
	preload("res://scripts/workshop_save.gd").delete(PATH)
	finish_as("SHROUD_INPUT")

## Through the side shells as in the stage, keeping the leg on its heads
## after the outer shell. HIGH changes only with both walkways at LOW.
func closures_ready() -> bool:
	if not await start("left_calf"):return false
	bind();driver=PlayerDriver.new(game);pace=4;check_fit_cues=true
	var error: String=stages._fit_engines()
	stages._fill(LEG,stages._slots(LEG,["outer_front_stay","inner_front_stay"]))
	if error.is_empty():error=stages.turn_front_up(rail)
	stages._fill(LEG,stages.hand_slots(LEG))
	if error.is_empty():error=stages._shut_latches(LEG)
	if error.is_empty():error=stages.back_to_clamps(rail)
	for side in ["gallery_l","gallery_r"]:
		if error.is_empty():error=stages.gallery_to(rail,side,1)
	expect(error.is_empty(),"turn back and join the hose ends: "+error)
	if not error.is_empty():return false
	for task in ["inner_cheek","inner_shell","outer_shell"]:
		expect(rail.gallery_high()==3.2,"the first turnover keeps the original HIGH until both side shells are fitted")
		if not await supply_member(LEG,task,task!="outer_shell"):return false
	expect(rail.gallery_high()==SHROUD_HIGH and rail.gallery_l==1 and rail.gallery_r==1,"second shell fitted, both walkways still LOW")
	expect(filled("kneecap_bracket") and filled("outer_hatch_pin/bolt_1") and filled("inner_hatch_pin/bolt_1") and filled("rear_lug/bolt_2"),"supplied the leg through the kneecap bracket")
	expect(asks(SHROUD)=="lift:up" and not crane._ready_error(SHROUD).is_empty(),"the shroud waits for the lift: "+asks(SHROUD))
	return true

func fly_legs(legs: Array, label: String) -> bool:
	if not await super(legs,label):return false
	if str(legs.back()[1]) in ["the descent to the pickup zone","the loaded descent to the landing"]:
		expect(ride.ghost.visible and ride.ghost_ready,"the shroud target turns green "+str(legs.back()[1]))
	return true

func on_hook() -> bool:
	expect(ride.ghost.visible and not ride.ghost_ready,"the landing is shown before the hook gets there")
	await saved([1,1],func(loaded):return loaded.model.assemblies[LEG].slots[SHROUD].is_empty(),"with the shroud on the hook")
	return true

func close_shroud() -> void:
	pin_slot(SHROUD)
	if not await whole_chain(1,"lift for the rear closures"):return
	expect(asks(SHROUD)=="roll:180","the shroud waits for the roll")
	if not await whole_roll(1,"second turnover"):return
	expect(asks(SHROUD)=="ride_call" and crane._ready_error(SHROUD).is_empty(),"the shroud is ready: "+crane._ready_error(SHROUD))
	flown_saves=1 # This ride's in-flight save uses the current walkway stops.
	if not await ride_route(SHROUD,NAN,Vector3.ZERO,0.0,[],[],on_hook):return
	expect(asks(SHROUD)=="done" and filled(SHROUD) and not crane.secured() and crane.attached_count()==0,"the hook can leave the loose shroud on its hanger rails")
	expect(rail.gallery_l==1 and rail.gallery_r==1 and rail.gallery_high()==SHROUD_HIGH,"no movement of the decks at the landing or on release")
	for c in [["roll",-1],["lift",-1],["hip",-1],["table",3]]:
		expect(rail.kit_error(c[0],c[1])=="Secure the Calf shroud before moving the rig.","loose shroud holds %s: %s"%[c[0],rail.kit_error(c[0],c[1])])
	if not await drawers(["lg-w36","s-36140"]):return
	for side in ["l","r"]:
		if not await pair(SHROUD,side,"lg-w36","s-36140"):return
	expect(crane.secured() and game.model.milestone(LEG,"shroud_secured"),"four washers and screws release the rig")
	expect(game.model.integrity_errors().is_empty(),"ownership intact after release")

func pin_slot(sid: String) -> void:
	game.manual_progress.pin(LEG,game.runtime.definition(LEG).manual.find_custom(func(page):return sid in page.get("slots",[])))

func drawers(kinds: Array) -> bool:
	for kind in kinds:
		if not await pocketed(kind,mini(AssemblyModel.STACK_LIMIT,game.model.count_at(kind,"bin"))):return false
	return true

func look_again() -> void:
	var here: Vector3=game.player.global_position
	scene=await looked(REAR)
	driver.stage_pose("back on this deck",here);await frames(4)

func pair(panel: String, side: String, washer: String, bolt: String, kind: String="") -> bool:
	var sid: String=panel+"/washer_"+str(SIDES[side][0]) if kind.is_empty() else panel
	pin_slot(sid);await frames(3)
	expect(asks(sid)=="gallery_"+side+":high","take the walkway up for "+sid+": "+asks(sid))
	if not kind.is_empty() and not await take_from_bin(kind,false):return false
	var lever: Vector3=rail.kit.stand("walkway_"+side)
	if not await up_stair(side,Vector3(lever.x,0,lever.z)) or not await throw_walkway(side,2,"ride up to the "+panel):return false
	expect(on_deck(side,SHROUD_HIGH) and asks(sid)=="fit","the deck reaches the upper stop beside the "+panel+": "+asks(sid))
	await look_again()
	if not kind.is_empty() and not await seated(panel):return false
	if panel==SHROUD and side=="l":
		await saved([2,1],func(loaded):return absf(loaded.player.global_position.y-SHROUD_HIGH)<.05 and loaded.model.assemblies[LEG].slots["shroud/washer_3"].is_empty(),"the rider up beside the shroud")
	for n in SIDES[side]:
		driver.select_kind(washer);await frames(2)
		if not await walked_fit(panel+"/washer_"+str(n)):return false
		driver.select_kind(bolt);await frames(2)
		if not await walked_fit(panel+"/bolt_"+str(n)):return false
	return await down(sid,side)
