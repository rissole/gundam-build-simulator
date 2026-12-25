extends "res://tests/kit/crane_ride_section.gd"
## What the crane teleporter says when something stands where the crane would
## appear (review, 2026-12-24). The hook comes down up to 8 m from the console,
## so the refusal names the place it needs, and a leg on its way to the gantry
## is told to finish it. Mechanical: the leg cart and the obstacles are placed.

func run() -> void:
	summary_label="CRANE_CONSOLE_REFUSAL"
	evidence="res://verification/crane-console-refusal.json"
	evidence_scope="mechanical: refusals at the crane teleporter with a placed leg cart and obstacle"
	if not await start("left_leg_dock"):finish();return
	bind();driver=PlayerDriver.new(game)
	await leg_on_its_way()
	finish()

## Review, 2026-12-24: with the left leg rolling to the gantry the console said
## to move it, or its brace, away from the console, 5 m from what it blocks.
func leg_on_its_way() -> void:
	ride.end_flight();await frames(3)
	# The next trip is the outer thigh plate, whose hook comes down by the Heavy
	# Module Bay and whose platform is beside the rails; the rear plates' hook
	# comes down on the rails themselves. The rolling leg blocks both.
	var key: String=ride.trip()
	expect(key=="outer_cheek","the outer thigh plate is the next trip: "+key)
	var on_rails:="rear_inner_plate"
	expect(ride._deck_offset(ride.spec.routes[on_rails]).x<-3.0,on_rails+"'s hook comes down on the leg cart's rails")
	var home: Array=[rail.index_x,rail.travel_z,rail.engaged]
	rail.index_x=float(rail.spec.lanes.left)
	for z in [17.0,19.0,21.0,23.0]:
		rail.travel_z=z;rail._pose();rail._refresh();await frames(2)
		var error: String=await teleport_to_crane()
		expect(error=="Roll the left leg to the gantry first." and ride.rider()==null,"the leg rolling past z %.0f is told to go on: %s"%[z,error])
		expect(ride._footprint_error(on_rails)=="Roll the left leg to the gantry first.","so is the leg under the hook at z %.0f: %s"%[z,ride._footprint_error(on_rails)])
	# Its cart on the way back, the leg left at the hip.
	rail.engaged=false
	for trip in [key,on_rails]:
		expect(ride._footprint_error(trip)=="Drive the leg cart back onto the table first.","the empty cart is sent back for "+trip+": "+ride._footprint_error(trip))
	rail.index_x=home[0];rail.travel_z=home[1];rail.engaged=home[2];rail._pose();rail._refresh();await frames(2)
	for trip in [key,on_rails]:
		expect(ride._footprint_error(trip).is_empty(),"with the leg on its table the way is clear for "+trip+": "+ride._footprint_error(trip))
	# A stand-in for a tall machine left under each hook, where its spreader hangs.
	for trip in [on_rails,key,"shin"]:
		var at: String="leg cart's rails" if trip==on_rails else "floor by the Heavy Module Bay"
		var data: Dictionary=ride.spec.routes[trip]
		var bar: Vector3=ride._deck_transform(ride._boarding_beam(data),data)*ride._footprint(trip).back().transform.origin
		var machine:=StaticBody3D.new();var shape:=CollisionShape3D.new();shape.shape=BoxShape3D.new();shape.shape.size=Vector3(1,2.6,1)
		machine.add_child(shape);machine.collision_layer=PhysicsLayers.WORLD;machine.set_meta("player_name","Work lift");machine.position=Vector3(bar.x,1.3,bar.z)
		game.add_child(machine);await frames(4)
		var error: String=ride._footprint_error(trip)
		expect(error=="Move the work lift away from the %s."%at,"under the hook, the refusal names that place: "+error)
		machine.free();await frames(2)
