extends "res://tests/service_block_input_test.gd"
## The second pair of rides up to HIGH on the live game, by real input, the leg rear up and the outer
## knee cylinder in: the feed manifold on the outer side's walkway, onto the cradle's knee end; the
## inner lower knee bracket on the inner side's, then the feed manifold's other two bolts. Every bolt
## in plain sight past the manifold's own body. A save up there, half bolted, and what is said front up.
## (The first pair, with the knee manifold: rear_up_ride_test.)

func run() -> void:
	await manifolds()
	preload("res://scripts/workshop_save.gd").delete(PATH)
	finish_as("MANIFOLD_INPUT")

func manifolds() -> void:
	if not await start("left_leg_build"):return
	bind();driver=PlayerDriver.new(game);pace=4
	if not dock(carrier) or not await supplied(["shin","fork","spar"]):return
	expect(asks("feed_manifold")=="headstock:grip" and not game.equipment.slot_state_error(LEG,"feed_manifold").is_empty(),"front up, its page starts at the leg rig and the manifold doesn't go on: "+game.equipment.slot_state_error(LEG,"feed_manifold"))
	stages._fill(LEG,stages._slots(LEG,SERVICES))
	var error: String=stages._transfer(CRADLE)
	stages._fill(LEG,game.model.definitions.assemblies[LEG].slots.keys().filter(func(sid):return sid.begins_with(CRADLE+"/") or sid.contains("upper_bracket") or sid.begins_with("outer_lower_bracket") or sid.begins_with("knee_manifold")))
	if error.is_empty():error=stages._bench_build("knee_1","the knee cylinder")
	if error.is_empty():error=stages._mount_cylinder("knee_1",LEG,"outer_cylinder")
	stages._fill(LEG,stages._slots(LEG,["outer_cylinder"]).slice(1))
	if error.is_empty():error=stages._park()
	for side in ["gallery_l","gallery_r"]:
		if error.is_empty():error=stages.gallery_to(rail,side,1)
	expect(error.is_empty() and rail.roll_deg==180 and filled("service_loop") and filled("outer_cylinder/upper_bolt"),"supplied: the leg rear up with its cradle, knee manifold and outer knee cylinder, the service loop on: "+error)
	if not error.is_empty():return

	if not await ridden("feed_manifold","lg-505","r"):return
	if not await bolted("feed_manifold",[1,2],"w-12","h-12040") or not await down("feed_manifold","r"):return
	expect(asks("feed_manifold")=="done" and asks("outer_lower_bracket")=="done","its page is done, and the first ride's stays so: "+asks("outer_lower_bracket"))

	if not await ridden("inner_lower_bracket","lg-346-b","l") or not await bracket_bolts("inner_lower_bracket"):return
	if not await bolted("feed_manifold",[3],"w-12","h-12040"):return
	await saved([2,1],func(loaded):return not str(loaded.model.assemblies[LEG].slots["feed_manifold/bolt_3"]).is_empty() and str(loaded.model.assemblies[LEG].slots["feed_manifold/washer_4"]).is_empty() and absf(loaded.player.global_position.y-3.2)<.1,"half bolted, the player up on the walkway")
	if not await bolted("feed_manifold",[4],"w-12","h-12040"):return
	expect(rail.kit_error("roll",-1)=="Lower the walkways from HIGH first.","up there the walkway holds the roll: "+rail.kit_error("roll",-1))
	if not await down("inner_lower_bracket","l"):return
	expect(asks("inner_lower_bracket")=="done" and asks("knee_manifold")=="done" and rail.kit_error("roll",-1).is_empty(),"all four pages stay done and the leg may turn: %s %s"%[asks("inner_lower_bracket"),asks("knee_manifold")])
	error=stages.turn_front_up(rail)
	var turned: Dictionary=game.equipment.undo(LEG)
	expect(error.is_empty() and asks("feed_manifold")=="done" and filled("feed_manifold/bolt_4") and turned.error=="Raise the leg and roll it rear up first.","front up again it stays on, and undo names the rig: %s %s"%[error,str(turned)])

## A part from its place in the hall, up the stair and ridden up to HIGH in the hands, then onto its seat.
func ridden(sid: String, kind: String, side: String) -> bool:
	expect(asks(sid)=="gallery_%s:high"%side,"%s: the page asks for the walkway up: %s"%[sid,asks(sid)])
	var lever: Vector3=rail.kit.stand("walkway_"+side)
	if not await lit_once_up(sid,kind,side) or not await take_from_bin(kind,false) or not await up_stair(side,Vector3(lever.x,0,lever.z)) or not await throw_walkway(side,2,"up over the leg"):return false
	expect(on_deck(side,3.2) and asks(sid)=="fit","%s: ridden up with it in the hands: %s"%[sid,asks(sid)])
	await look_again()
	return await seated(sid)

## The page lights the walkway's lever until the walkway is up, then the part's shelf. Tried with the
## walkway supplied up and back, so the ride itself is still the player's.
## Not checked on the ride up, so no proof these two pages guide it well: "Feed manifold" and "Inner lower knee bracket" light the walkway before the shelf (packet F10's to settle).
func lit_once_up(sid: String, kind: String, side: String) -> bool:
	game.manual_progress.pin(LEG,game.runtime.definition(LEG).manual.find_custom(func(page):return sid in page.get("slots",[])))
	var error: String=stages.gallery_to(rail,"gallery_"+side,2)
	await frames(2)
	expect(error.is_empty() and asks(sid)=="fit" and glows(kind),"%s: with the walkway up, its page lights the shelf with %s: %s %s"%[sid,kind,asks(sid),error])
	if error.is_empty():error=stages.gallery_to(rail,"gallery_"+side,1)
	await frames(2)
	expect(error.is_empty() and asks(sid)=="gallery_%s:high"%side,"%s: and with it down again, the lever: %s %s"%[sid,asks(sid),error])
	return error.is_empty()

func down(sid: String, side: String) -> bool:
	expect(asks(sid)=="gallery_%s:low"%side,"%s: bolted, the page asks for the walkway down: %s"%[sid,asks(sid)])
	var lever: Vector3=rail.kit.stand("walkway_"+side)
	return await walked(Vector3(lever.x,0,lever.z),400) and await throw_walkway(side,1,"down again")
