extends "res://tests/kit/crane_ride_check.gd"
## What the chest base's crane trips say when something is in the way (review 2026-12-26), by real
## input: the lift raised first, the way to the rack that works, and what was rolled to where the
## platform comes down, at the rack and at the lift, refused before it goes down and named. The
## core, too, goes to its rig with the beams still on the rack.
const ROUND := "Go around the lift"
const RAISE := "Raise the chest lift"
var chest_lift: Node3D
var guide: Node3D
var pickup: Vector3

func run() -> void:
	if not await start("chest_base"):finish_as("CHEST_BASE_REFUSALS_INPUT");return
	bind();chest_lift=game.equipment.get_equipment("chest_lift");guide=game.manual_control_guidance;driver=PlayerDriver.new(game)
	if test_part("route"):
		core_without_beams()
		await lift_first()
	var error: String=await teleport_to_crane()
	expect(error.is_empty() and ride.rider()!=null,"the teleporter puts the rider aboard: "+error)
	if test_part("route"):await turned_while_aboard()
	await board();pickup=ride._pickup_beam().origin
	if test_part("route"):await round_the_lift()
	if test_part("route") and not test_part("rack"):finish_as("CHEST_BASE_REFUSALS_INPUT");return
	await place_hook(pickup+Vector3.UP*.8)
	expect(ride.in_pickup_zone() and ride.ghost_ready,"over the rack the platform's place is green")
	if test_part("rack"):await nothing_under("chest rack",func():return ride._deck_transform(ride._pickup_beam())*ride.platform.position)
	if not test_part("landing"):finish_as("CHEST_BASE_REFUSALS_INPUT");return
	await hold_key(KEY_C,func():return ride.docked())
	expect(ride.docked(),"with the floor clear, held C sets the magnets down: "+ride.blocked_reason)
	if ride.docked() and await engage(""):await at_the_lift()
	finish_as("CHEST_BASE_REFUSALS_INPUT")

func lit() -> Array:
	return guide.asked_entries().map(func(entry):return str(entry.controller.equipment_id)+" "+str(entry.action))

## The hook, or the load on it, put where it flew to.
func place_hook(at: Vector3) -> void:
	ride.halt()
	if crane._crane_owned():ride.load_frame.origin=at
	else:ride.hook=at
	crane._refresh();ride._pose();keep_aboard();await frames(4);await board();await frames(14)

func at_the_lift() -> void:
	await hold_key(KEY_SPACE,func():return ride.phase=="fly",1500)
	await place_hook(ride.landing().origin)
	expect(ride.carrying() and ride.in_landing_zone() and ride.ghost_ready,"over the lift the beam's place is green")
	var under:=func():return ride._deck_transform(crane._load_beam(crane.route.back()))*ride.platform.position
	await nothing_under("chest lift",under)
	# Part-way down the rider leaves it hanging, and comes back to find the trolley under it.
	await hold_key(KEY_C,func():return crane.motion=="down" and crane.progress>.3,400)
	var hung: float=crane.load_body.global_position.y
	expect(crane.motion=="down" and hung>1.6,"let go part-way, the beam hangs: %.2f"%hung)
	var trolley: Node3D=game.equipment.get_equipment("parts_trolley")
	var home: Transform3D=trolley.global_transform
	stand(trolley,under.call());await frames(4)
	var said: Array=await heard([KEY_C],90)
	expect(said.back()=="Move the parts trolley" and absf(crane.load_body.global_position.y-hung)<.02,"held C on goes no lower and says why: %s, %.2f"%[said,crane.load_body.global_position.y])
	stand(trolley,home.origin);trolley.global_transform=home;await frames(4)
	await hold_key(KEY_C,func():return crane._installed() and crane.motion.is_empty(),1500)
	expect(crane._installed(),"rolled away, held C lands the beam: "+ride.blocked_reason+" "+crane.blocked_reason)

func stand(machine: Node3D, at: Vector3) -> void:
	var there:=Transform3D(machine.global_transform.basis,Vector3(at.x,machine.global_position.y,at.z))
	if machine.has_method("_stand"):machine._stand(there)
	else:machine.global_transform=there
	machine.force_update_transform()
	for body in machine.find_children("*","CollisionObject3D",true,false):PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,body.global_transform)

## Each thing on wheels, left where the platform comes down: its place stays blue, held C leaves
## the hook where it is and names it, and what takes it away glows.
func nothing_under(place: String, under: Callable) -> void:
	for row in [["parts_trolley","Move the parts trolley"],["floor_hoist","Move the floor hoist"],["mobile_platform","Move the mobile platform"]]:
		var machine: Node3D=game.equipment.get_equipment(row[0]);var home: Transform3D=machine.global_transform
		stand(machine,under.call());await frames(20)
		var at: Vector3=crane._beam_pose().origin;var told: String=row[1]
		expect(not ride.ghost_ready,"the %s in its way at the %s, the platform's place is not green"%[row[0],place])
		var said: Array=await heard([KEY_C],120)
		expect(said.filter(func(text):return text!="")==[told] and crane._beam_pose().origin.distance_to(at)<.02,"held C says \"%s\" and stays up: %s, %.2f m"%[told,said,crane._beam_pose().origin.distance_to(at)])
		expect(game.equipment.refusal_controls(told).any(func(entry):return entry.controller==machine),"and what moves the %s glows"%row[0])
		stand(machine,home.origin);machine.global_transform=home;await frames(20)
	expect(ride.ghost_ready,"all rolled away, it is green at the "+place)

## With the lift lowered the step leads to its Up first, then to the crane.
func lift_first() -> void:
	chest_lift.height=float(chest_lift.data.head[0]);chest_lift._pose();await frames(12)
	expect(guide.objective.get("machine","")=="chest_lift" and lit()==["chest_lift up"],"the lift lowered, only its Up glows: "+str(lit()))
	var error: String=game.equipment.get_equipment("service_crane")._ready_error("side_beam_1")
	expect(error==RAISE and game.equipment.answer_controls(RAISE).size()==1,"and the crane's trip asks for the same: "+error)
	var post: Vector3=chest_lift.to_global(chest_lift.boom.position)*Vector3(1,0,1)
	var button: Vector3=chest_lift.pendant.global_transform*chest_lift.RigKit.at("lift_pendant","Up").origin
	await driver.stage_aim("in front of the lift's pendant",button,post+(chest_lift._rest.origin-chest_lift.boom.position)*Vector3(1,0,1)*2.0)
	driver.look(button);await frames(3);driver.key(KEY_E)
	for i in 3000:
		await frames(1)
		if chest_lift.start_error().is_empty():break
	driver.key(KEY_E,false);await frames(12)
	expect(chest_lift.start_error().is_empty() and lit()==["service_crane ride:teleport"],"held up to its stop, the teleporter glows: "+str(lit()))

## Straight at the rack, and by the lane behind the gantry: neither goes, its front shut or open,
## and each says the way that does.
func round_the_lift() -> void:
	var from: Vector3=ride.hook;var access: Node=game.equipment.get_equipment("workshop_access")
	for opened in [false,true]:
		if opened:
			await place_hook(from);ride.request("upper")
			for i in 1200:
				await frames(1);keep_aboard()
				if access.front_open("upper"):break
			expect(access.front_open("upper"),"the upper gantry opens")
		for y in [7.4,12.0]:
			for goal in [pickup,Vector3(from.x,y,pickup.z)]:
				await place_hook(Vector3(from.x,y,from.z))
				var said: Array=await stopped(Vector3(goal.x,y,goal.z))
				if said==["there"]:said=await stopped(Vector3(pickup.x,y,pickup.z))
				expect(said==[ROUND],"the gantry %s, %.0f m up, %s, it says the way round: %s"%["open" if opened else "shut",y,"straight" if goal==pickup else "in behind it",said])
	expect(ride.has_method("_way_round") and ride._way_round(Vector3(13,18,26)) == null,"a place behind the gantry is reached through it")
	await place_hook(from);ride.request("upper")
	for i in 1200:
		await frames(1);keep_aboard()
		if not access.front_opened("upper"):break

## What stops held keys on the way to `goal`, each reason once; "there" when nothing does.
func stopped(goal: Vector3) -> Array:
	var said: Array=[]
	for i in 1500:
		var left: Vector3=goal-ride.hook
		if left.length()<.2:return said+["there"]
		ride.drive((left-ride.velocity*.4).limit_length(1.0),1.0/60)
		if not ride.blocked_reason.is_empty() and (said.is_empty() or said.back()!=ride.blocked_reason):said.append(ride.blocked_reason)
		if not said.is_empty() and i%60==59:break
		if i%4==3:keep_aboard();await frames(1)
	return said

## The manual turned to the core with the beams still on the rack: the crane goes for the core.
func core_without_beams() -> void:
	var manual: RefCounted=game.manual_progress
	expect(crane.next_trip()=="side_beam_1","first the crane goes for the first beam: "+crane.next_trip())
	var built: String=stages._core_shell()
	if built.is_empty():built=stages._core_coils()
	if built.is_empty():built=stages.finish_door()
	if built.is_empty():built=stages.finish_heart()
	if built.is_empty():built=stages.finish_lid()
	expect(built.is_empty(),"the core is ready for its trip: "+built)
	manual.pin("chest",1);manual.refresh()
	expect(page()==["chest",1] and crane._waiting("core"),"its shell built, the manual turns to the core's trip: %s, %s"%[page(),manual.status("chest",1)])
	expect(crane.next_trip()=="core","and the crane with it, the beams still on the rack: "+crane.next_trip())
	manual.unpin();manual.refresh()
	expect(crane.next_trip()=="side_beam_1","turned back, it goes for the beam: "+crane.next_trip())

## Aboard for the beam already, the manual turned to the core: the empty hook follows it, there and back.
func turned_while_aboard() -> void:
	var manual: RefCounted=game.manual_progress
	expect(crane.task=="side_beam_1" and ride.flying(),"aboard for the first beam: "+crane.task)
	for turn in [["chest",1,"core"],["chest_base",0,"side_beam_1"]]:
		manual.pin(turn[0],turn[1]);manual.refresh();await frames(4)
		expect(page()==[turn[0],turn[1]] and ride.trip()==turn[2],"the manual turned to %s, the teleporter goes for its load: %s, %s"%[turn[2],page(),ride.trip()])
		var error: String=await teleport_to_crane()
		expect(error.is_empty() and crane.task==turn[2] and ride.flying() and ride.rider()!=null,"and brings the rider there: %s, %s"%[crane.task,error])
	manual.unpin();manual.refresh();await frames(4)
	expect(crane.task=="side_beam_1" and ride.trip()=="side_beam_1","unpinned, it stays with the beam: "+ride.trip())

func page() -> Array:
	var step: Dictionary=game.manual_progress.tracked()
	return [str(step.get("owner","")),int(step.get("page",-1))]
