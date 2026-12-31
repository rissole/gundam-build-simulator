extends "res://tests/flange_ride_test.gd"
## The base plate by crane with the rider's own keys, from under the first flange's empty rests onto the
## frame: its round opening goes down over the air way's end, and the same head grips it as gripped the
## flange. Its seal waits on the air way before the crane is called.
const PLATE := "BP-212__001"

func run() -> void:
	if await begin("booster_sealed"):
		bind()
		head = game.equipment.get_equipment("engine_head")
		cart = game.equipment.get_equipment("engine_cart")
		rack = game.equipment.get_equipment("engine_rack")
		expect(tracked() == [ENGINE,9] and game.model.items[PLATE].location == "support:plate_rack_2" and rack.turned[0] == rack.TURN and rack.turned[1] == 0.0,"the base plate is next, on the rack's second rests: %s %s"%[tracked(),rack.turned])
		expect(crane.markers.values().any(func(mark):return mark.visible),"it is lit there")
		var seat: Vector3 = AssemblyRuntime.vec(crane.tasks.base_1.receiver_pose.position)
		var home: Vector3 = AssemblyRuntime.vec(crane.tasks.base_1.source_pose.position)
		if await ride_route("base_1",NAN,Vector3.ZERO,HIGH,[Vector2(home.x,seat.z)] as Array[Vector2],[] as Array[String],back_again.bind(home,1)):
			await travel(240,func():return rack.turned[1] == rack.TURN)
			expect(rack.turned[1] == rack.TURN and game.model.items[PLATE].location == "installed","it lies on the frame and its rests swing away: %s"%[rack.turned])
			expect(game.model.integrity_errors().is_empty(),"every piece is in one place: "+str(game.model.integrity_errors()))
	finish_as("BASE_RIDE")

func on_magnets() -> void:
	expect(game.model.items[PLATE].location == "installed" and not page_done(9),"it lies on the frame, the crane still over it")
	# Its bore is as wide as the air way's end that it goes over: the two faces lie in one another, to a micron.
	var there: Array = (pieces_of(cart)+pieces_of(game.runtime.node(ENGINE))).filter(func(piece):return piece.get_meta("slot_id","") != "BP-219__001")
	lands_clear(game.equipment.get_equipment("engine_frame")._mesh(ENGINE,PLATE),there,"the base plate: ")
