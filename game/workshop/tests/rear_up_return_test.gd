extends "res://tests/rear_up_ride_test.gd"
## The way back from the engine cradle's trip on the live game (the way out:
## rear_up_ride_test), from the cradle supplied bolted down on the leg, rear up: both front
## stays carried in under the leg and bolted on there, undone and fitted again, then the
## leg rolled front up with the ring and lowered with the chain. On the way: the leg asked
## for rear up again when it was turned back too soon, and what waits for it to come down.
const STAYS=["outer_front_stay","inner_front_stay"]

func run() -> void:
	await back()
	finish_as("REAR_UP_RETURN")

func back() -> void:
	if not await start("left_leg_build"):return
	bind();driver=PlayerDriver.new(game);pace=4
	if not dock(carrier) or not await supplied(["shin","fork","spar"]):return
	var error: String=stages._transfer(CRADLE)
	stages._fill(LEG,game.model.definitions.assemblies[LEG].slots.keys().filter(func(sid):return sid.begins_with(CRADLE+"/") or sid.contains("_lower_bracket") or sid.contains("_manifold")))
	if error.is_empty():error=stages._park()
	if error.is_empty():error=stages._knee_cylinders()
	if error.is_empty():error=stages._thigh_runs()
	if error.is_empty():error=stages._bench_engine()
	if error.is_empty():error=stages._fit_engines()
	# The player rode both walkways back down to LOW.
	for side in ["gallery_l","gallery_r"]:
		if error.is_empty():error=stages.gallery_to(rail,side,1)
	expect(error.is_empty() and rail.roll_deg==180 and crane.secured(),"supplied: the cradle bolted down on the leg, rear up: "+error)
	if not error.is_empty():return
	if not await front_stays():return
	var slots: Dictionary=game.model.assemblies[LEG].slots
	slots.inner_shell="LG-415-L__001"
	expect(asks(STAYS[0])=="roll:0","fitted late, with a calf shell on, the stays still ask for the leg back down: "+asks(STAYS[0]))
	slots.inner_shell=""
	var latches=game.equipment.get_equipment("shin_latches")
	expect(latches.action_error("clamp_2")=="Roll the leg front up first.","a harness latch waits for the leg to come down: "+latches.action_error("clamp_2"))

	# The filled holes let the leg turn back, and stay filled.
	expect(asks(STAYS[0])=="roll:0","the page asks for the leg front up: "+asks(STAYS[0]))
	if not await whole_roll(-1,"rolled front up"):return
	expect(asks(STAYS[0])=="lift:down","then lowered: "+asks(STAYS[0]))
	if not await whole_chain(-1,"leg lowered"):return
	expect(asks(STAYS[0])=="done" and asks(HOLES[0])=="done","and both pages are done: "+asks(STAYS[0])+", "+asks(HOLES[0]))
	stages.gallery_to(rail,"gallery_r",0)
	expect(asks(HOLES[0])=="done","a walkway stowed later isn't asked for again: "+asks(HOLES[0]))
	var against: Array=game.equipment.state_gate_errors()
	expect(against.is_empty() and game.model.milestone(LEG,"engine_cradle_secured"),"and the bolts are no contradiction there: "+str(against))
	var turned: Dictionary=game.equipment.undo(LEG)
	expect(turned.handled and turned.error=="Raise the leg and roll it rear up first." and filled(STAYS[0]+"/bolt_1"),"undo leaves a front stay on until the leg is rear up again: "+str(turned))
	expect(crane.next_route()=="inner_cheek" and asks("outer_stay")=="fit","the thigh is next: "+crane.next_route())
	expect(latches.action_error("clamp_2").is_empty(),"and works again with the leg on its hip and foot clamps: "+latches.action_error("clamp_2"))
	drawn_cradle()

## Both front stays from their bay, carried off, in under the leg from its foot end, held up
## and bolted by real aim from the floor there; undone and fitted again. Turned back too soon,
## the leg is asked for rear up again.
func front_stays() -> bool:
	scene=await looked(NEAR)
	expect(rail.kit_error("roll",-1).is_empty(),"the bolted cradle lets the leg start back down: "+rail.kit_error("roll",-1))
	await supply(rail,{"roll_deg":0.0})
	expect(asks(STAYS[0])=="roll:180","front up again without its stays, the leg is asked for rear up: "+asks(STAYS[0]))
	var error: String=stages.jog(rail,"roll+")
	expect(error.is_empty(),"and rolls rear up with only the cradle on: "+error)
	# The knee cylinders before this page were supplied, not built: open the page itself.
	game.manual_progress.pin(LEG,game.runtime.definition(LEG).manual.find_custom(func(page):return page.title=="Front calf stays"))
	for sid in STAYS:
		expect(asks(sid)=="fit","the page asks for the stays: "+asks(sid))
		if not await take_from_bin("lg-480") or not await walked_off(sid):return false
		driver.stage_pose("at the leg's foot end",Vector3(rail.index_x+(-1.3 if sid.begins_with("outer") else 1.3),.1,10.4));await frames(6)
		if not await walked_fit(sid,0,20):return false
		if not in_sight(sid,scene) or not await bolt(sid,scene):return false
	for id in ["/bolt_2","/washer_2","/bolt_1","/washer_1",""]:
		if not await undo(STAYS[1]+id):return false
	expect(not game.model.held_item().is_empty(),"undone, the stay comes off into the hands")
	return await fit(STAYS[1],30) and await bolt(STAYS[1],scene)
