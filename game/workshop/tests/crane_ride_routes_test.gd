extends "res://tests/kit/stage_section.gd"
## Every crane trip is ridden (user, 2026-12-19). Checks the ride data of every
## route, then rides one bolted joint, the left shin, as the player would end
## it: the seat holds the landed shin, the magnets let go before any bolt, the
## empty hook lifts away and the bolts and braces secure it afterwards. Travel
## between pickup and landing is placed, not flown: crane_ride_test flies the hip,
## and clearance along every route is the spatial study's
## (design/game/crane-hook-ride/rollout-study.md). Feel is the user's playtest.
const Sweep = preload("res://scripts/motion_sweep.gd")
var crane: Node
var ride: Node3D

func run() -> void:
	if not await start("left_leg_build"):finish();return
	crane=game.equipment.get_equipment("service_crane");ride=crane.ride
	route_data()
	# The left foot was built on the foot rig and waits on the sole support.
	var error: String=stages.dock_foot(carrier)
	expect(error.is_empty(),"the foot is on the leg rig: "+error)
	await frames(3)
	if error.is_empty() and await ride_shin():await bolt_shin()
	finish()

## Every route has ride data whose boarding spot is beside the console, clear of
## everything there with the upper gantry closed.
func route_data() -> void:
	var console: Vector3=crane.teleporter.global_position
	for key in crane.tasks.keys():
		var data: Dictionary=ride.spec.routes.get(key,{})
		if data.is_empty():
			expect(false,key+" is ridden");continue
		var side: Vector3=AssemblyRuntime.vec(data.side)
		var deck: Vector3=AssemblyRuntime.vec(data.boarding)
		expect(absf(side.length()-1)<.01 and absf(side.y)<.001,key+" hangs its platform to a level side")
		expect(Vector2(deck.x-console.x,deck.z-console.z).length()<=3.7,key+" boards beside the crane teleporter: "+str(deck))
		expect(data.lamps.size() in [0,2] and data.has("pickup_capture") and data.has("landing_capture"),key+" has both capture zones, and two landing lamps or none")
		expect(ride._footprint_error(key).is_empty() and str(ride._standing(key,ride._teleport_frame(key,false),false).get("error","")).is_empty(),key+"'s boarding spot is clear for its platform, spreader and rider: "+ride._footprint_error(key))
	var ready: String=ride.trip()
	for key in crane.tasks.keys():
		ride._bring(key)
		# The platform rests on the floor, unless the trip's own rig, hung under the beam, would then be in it.
		var deck_y: float=AssemblyRuntime.vec(ride.spec.routes[key].boarding).y
		var hung: Array=[] if crane._adapter()==null else crane._adapter().hanging()
		var low:=INF
		for entry in hung:low=minf(low,(crane._beam_pose()*entry.transform*(Sweep.local_bounds(entry.shape) as AABB)).position.y)
		expect(absf(deck_y-ride.DECK_REST)<.01 or low>.02 and low<deck_y-ride.DECK_REST,key+" boards on the floor, or higher only for a rig that hangs lower: deck %.2f, rig %.2f"%[deck_y,low])
		var access=game.equipment.get_equipment("workshop_access")
		expect(access.front_closed("upper") and ride._upper_error(crane._beam_pose(),false).is_empty(),key+"'s boarding spot is clear of the closed upper gantry")
		expect(ride._platform_sweep(crane._beam_pose().translated(Vector3.UP*.4),crane._beam_pose()).is_empty(),key+"'s hook can rise from its boarding spot: "+ride._platform_sweep(crane._beam_pose().translated(Vector3.UP*.4),crane._beam_pose()))
		var built: Array=ride._footprint(key).map(func(entry):return (ride.root.global_transform*entry.transform).origin)
		var drawn: Array=ride.body.get_children().filter(func(shape):return shape is CollisionShape3D).map(func(shape):return shape.global_position)
		drawn.append(crane.beam.global_position+crane.rig_bar.position)
		expect(range(built.size()).all(func(i):return built[i].distance_to(drawn[i])<.01),key+"'s checked footprint is the platform and spreader that appear")
	ride.end_flight();await frames(2)
	expect(crane.task==ready,"back at the parking bay, the crane carries the next trip's rig: "+crane.task)

func hold(code: int, until: Callable, limit: int = 600) -> bool:
	game.scripted_controls[code]=true
	for tick in limit:
		if until.call():break
		await frames(1)
	game.scripted_controls[code]=false;await frames(2)
	return until.call()

## Placing the hook drops the rider off the deck: put them back and retake
## the controls (the drive lets go of a rider who is not aboard).
func board() -> void:
	game.player.global_position=ride._deck_world()+Vector3(0,.05,0);game.player.velocity=Vector3.ZERO
	await frames(3)
	if not ride.controls_ui.is_open:ride.controls_ui.open()

func ride_shin() -> bool:
	expect(crane.next_route()=="shin" and ride.visible and crane.task=="shin","the parked crane carries the shin's rig with its platform")
	var error: String=await teleport_to_crane()
	expect(error.is_empty() and ride.phase=="fly","the console teleports the rider to the platform: "+error)
	error=ride.request("operate")
	if not error.is_empty():ride.controls_ui.open()
	expect(ride.rider()!=null and ride.controls_ui.is_open,"the rider boards and takes the controls: "+error)
	# Placed above the pickup: lowering in the zone snaps onto the lifting points.
	ride.hook=ride._pickup_beam().origin+Vector3.UP*.5;ride._pose();await board()
	expect(ride.in_pickup_zone(),"the hook hangs in the shin's pickup zone: "+str(ride.hook)+" phase "+ride.phase+" task "+crane.task)
	await hold(KEY_C,func():return ride.docked())
	expect(ride.docked(),"lowering in the zone seats the spreader on the lifting points: "+ride.blocked_reason+" phase "+ride.phase+" open "+str(ride.controls_ui.is_open)+" rider "+str(ride.rider()))
	# Nothing lifts until the magnets engage (user, 2026-12-22).
	game.scripted_controls[KEY_SPACE]=true;await frames(20)
	expect(ride.docked() and ride.blocked_reason=="Engage the magnets","Space before the engage lifts nothing and says why: "+ride.blocked_reason)
	game.scripted_controls[KEY_SPACE]=false;await frames(2)
	var driver=PlayerDriver.new(game)
	driver.look(ride.magnets_cap.global_position)
	expect(game.target.get("action")=="ride:magnets" and game.target.get("label")=="Magnets · Engage","the rider aims at the magnet switch's Engage: "+str(game.target.get("label")))
	driver.tap(KEY_E);await frames(2)
	expect(crane.attached_count()==crane.required_ends and ride.controls_ui.is_open,"E at the magnet switch clamps the magnets on: "+str(crane.attached_count()))
	await hold(KEY_SPACE,func():return ride.phase=="fly")
	expect(ride.carrying(),"held Space lifts the shin off its rack: "+ride.blocked_reason)
	await hold(KEY_C,func():return crane._waiting("shin") and crane.motion.is_empty())
	expect(crane._waiting("shin") and crane.load_body.global_transform.is_equal_approx(crane.source_pose),"shin rests on the rack again")
	expect(ride.request("magnets").is_empty() and ride.docked(),"release on the rack")
	expect(ride.request("magnets").is_empty(),"engage again")
	await hold(KEY_SPACE,func():return ride.phase=="fly")
	expect(ride.carrying(),"lift the returned shin")
	# Placed at the landing capture point: holding C lands it on the foot adapter.
	ride.load_frame=crane.route[crane.route.size()-3];crane._refresh();await board()
	expect(ride.in_landing_zone(),"the shin hangs in its landing zone")
	await hold(KEY_C,func():return crane._installed() and crane.motion.is_empty(),900)
	expect(crane._installed() and game.model.assemblies.left_leg.slots.shin==crane.uid,"held C seats the shin on the foot adapter: "+ride.blocked_reason)
	expect(not crane.secured() and ride.release_error().is_empty(),"the seat holds the unbolted shin, so the magnets may go: "+ride.release_error())
	error=ride.request("magnets")
	expect(error.is_empty() and crane.attached_count()==0,"the platform's magnet switch lets the shin go: "+error)
	expect(crane.validate(crane.capture()).is_empty(),"a save with the released, unbolted shin validates: "+str(crane.validate(crane.capture())))
	await hold(KEY_SPACE,func():return ride.phase=="fly" and ride._deck_world().y>crane.route.back().origin.y+1.0,300)
	expect(ride.phase=="fly" and not crane._crane_owned(),"held Space lifts the empty hook away from the seated shin: "+ride.blocked_reason)
	ride.controls_ui.shut()
	game.player.global_position=PlayerDriver.on_pad(crane);await frames(3)
	return crane._installed()

## The rider bolts and braces the shin after the crane has gone.
func bolt_shin() -> void:
	var owner="left_leg"
	stages._fill(owner,stages.hand_slots(owner))
	stages._shut_latches(owner)
	expect(crane.secured(),"bolts fitted after the release secure the shin")
	var braces=game.equipment.get_equipment("joint_restraints")
	for fixture in braces.fixtures:
		if fixture.owner==owner and fixture.spec.milestone=="shin_secured":
			expect(command(braces,"engage:"+fixture.id),"ankle brace engages with the crane away")
	var error: String=await teleport_to_crane()
	expect(error.is_empty() and crane.task=="fork" and ride.rider()!=null,"the console brings the knee fork's rig next: "+error+" "+crane.task)

func finish() -> void:
	var passed=checks.all(func(check):return check.passed)
	write_evidence("res://verification/crane-ride-routes.json",{"scope":"ride data for every route; one ridden shin trip with placed travel; no flight, walking or player review","checks":checks})
	print("CRANE_RIDE_ROUTES ","PASS " if passed else "FAIL ",checks.size()," checks")
	if game!=null:game.free()
	quit(0 if passed else 1)
