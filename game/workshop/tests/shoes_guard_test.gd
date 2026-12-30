extends "res://tests/joined_ride_test.gd"
## Over the service bed the first chamber never hangs on nothing: its shoes wait until the crane's head has closed on it,
## and the magnets keep it until it stands on all four again, in a loaded game too.

func run() -> void:
	if await begin("booster_hung"):
		bind()
		head = game.equipment.get_equipment("engine_head")
		bed = game.equipment.get_equipment("engine_bed")
		frame = game.equipment.get_equipment("engine_frame")
		fill("sealed_ports")
		await travel(20)
		expect(not await ride_route("joined_1",NAN,Vector3.ZERO,HIGH) and hangs_free,"the crane came to the chamber and tried it all")
	finish_as("SHOES_GUARD")

var hangs_free := false

func engage(label: String) -> bool:
	var home: Vector3 = game.runtime.node(CHAMBER).global_position
	await hold_key(KEY_W,func():return head.reel == 0.0,240)
	await press_magnets()
	expect(crane.attached_count() == crane.required_ends and head.grip < .2,label+"every magnet is on and the head's fingers are closing: %.2f"%head.grip)
	expect(bed.kit_error("shoes",-1) == "Wait for the head","the shoes wait for them: "+bed.kit_error("shoes",-1))
	var hand = PlayerDriver.new(game)
	hand.look(bed.kit.parts.shoes.grip.global_position);await frames(2)
	expect(game.target.get("action") == "kit:shoes" and prompt().detail == "Wait for the head","the bar says so: "+str(prompt()))
	expect(not cued_bar() and not bed.arrows.ghost.visible and not bed.ghost.visible,"and is dark, no arrowheads on it")
	hand.key(KEY_E);await frames(2)
	await look_to(handle_frame(bed,"shoes")*(Vector3.LEFT*bed.PUSH*.4),10)
	expect(head.grip < 1.0 and bed.pushed == 1.0 and bed.pressed == 1.0,"pulled at too early nothing moves: %.2f %.2f %.2f"%[head.grip,bed.pushed,bed.pressed])
	hand.key(KEY_E,false);await frames(1)
	await travel(240,func():return head.grip == 1.0)
	await frames(4)
	expect(cued_bar() and bed.arrows.ghost.visible,"closed, the bar is lit and shows its way")
	await pull_bar(.4)
	expect(bed.pushed > .1 and bed.pushed < .9,"the shoes half out: %.2f"%bed.pushed)
	await stays_on("half out")
	await kept("half out")
	await pull_bar(-.4)
	expect(bed.pushed == 0.0,"the shoes all out: %.2f"%bed.pushed)
	await stays_on("all out")
	await kept("all out")
	var loose: Dictionary = crane.capture().duplicate(true)
	for end in loose.endpoints.values():end.state = "stowed"
	expect(bed.validate(bed.capture(),game.model,{"equipment":{"service_crane":crane.capture()}}).is_empty() and not bed.validate(bed.capture(),game.model,{"equipment":{"service_crane":loose}}).is_empty(),"no save has it on neither")
	if not await take(bed,"shoes","the shoes' bar","Push"):return false
	await look_to(handle_frame(bed,"shoes")*(Vector3.LEFT*bed.PUSH*1.4),20)
	await frames(30)
	await let_go()
	await travel(120,func():return bed.pressed == 1.0)
	expect(bed.pushed == 1.0 and bed.pressed == 1.0,"pushed back in they take it: %.2f %.2f"%[bed.pushed,bed.pressed])
	await press_magnets()
	expect(crane.attached_count() == 0 and ride.docked(),"now the magnets let go: "+ride.action_error("magnets"))
	await travel(120,func():return head.grip == 0.0)
	expect(game.runtime.node(CHAMBER).global_position.distance_to(home) < .0005 and game.model.assemblies[CHAMBER].location == bed.SEAT,"and it stands where it stood")
	expect(bed.kit_error("shoes",-1) == "Engage the magnets" and not cued_bar(),"its shoes stay under it")
	hangs_free = true
	return false

func press_magnets() -> void:
	var rider = PlayerDriver.new(game)
	rider.look(ride.magnets_cap.global_position)
	rider.tap(KEY_E);await frames(2)

func stays_on(when: String) -> void:
	await press_magnets()
	expect(game.target.get("action") == "ride:magnets" and prompt().detail == "Push the shoes in" and crane.attached_count() == crane.required_ends,when+" the magnets keep it: "+str(prompt()))
