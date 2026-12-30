extends "res://tests/service_ride_test.gd"
## The first chamber by crane from the service bed onto the pump: its shoes are pulled out under it once
## the magnets have it, and on the pump the magnets keep it until the last of the barrel's twelve big
## screws is in. The hand work is supplied (flange_screws_test, barrel_test); a save on the way loads with
## the chamber where it hung.
const JOIN := 14
var frame: Node

func run() -> void:
	if await begin("booster_hung"):
		bind();ends_clear(["joined_1"],"served chamber")
		head = game.equipment.get_equipment("engine_head")
		bed = game.equipment.get_equipment("engine_bed")
		frame = game.equipment.get_equipment("engine_frame")
		expect(tracked() == [ENGINE,JOIN],"the pump's two seals are next: "+str(tracked()))
		fill("sealed_ports")
		await travel(20)
		expect(crane.markers.values().any(func(mark):return mark.visible),"then the chamber is lit on its shoes")
		var seat: Vector3 = AssemblyRuntime.vec(crane.tasks.joined_1.receiver_pose.position)
		if await ride_route("joined_1",NAN,Vector3.ZERO,HIGH):
			await held_on(seat)
	finish_as("JOINED_RIDE")

func lets_go() -> bool:return false
func fill(milestone: String, but: Array = []) -> void:
	var pieces: Array = game.runtime.definition(ENGINE).milestones[milestone].filter(func(sid):return sid not in but)
	var error: String = Stages.new(game).fill_whole(ENGINE,pieces)
	expect(error.is_empty(),"setup: "+milestone+" "+error)

func engage(label: String) -> bool:
	expect(ride.action_error("magnets") == head._wait(),label+"no grip while the head comes down: "+ride.action_error("magnets"))
	await hold_key(KEY_W,func():return head.reel == 0.0,240)
	expect(bed.kit_error("shoes",-1) == "Engage the magnets",label+"the shoes stay in before that: "+bed.kit_error("shoes",-1))
	var rider = PlayerDriver.new(game)
	rider.look(ride.magnets_cap.global_position)
	rider.tap(KEY_E);await frames(2)
	expect(crane.attached_count() == crane.required_ends,label+"E clamps every magnet on")
	await travel(240,func():return head.grip == 1.0)
	await hold_key(KEY_SPACE,func():return ride.phase == "fly",60)
	expect(not ride.carrying() and crane.action_error("up") == "Pull the shoes out",label+"it doesn't lift off its shoes: "+crane.action_error("up"))
	await frames(4)
	expect(cued_bar() and bed.arrows.ghost.visible,label+"the bar is lit and arrowheads show its way back")
	await pull_bar(.4)
	expect(bed.pushed > .1 and bed.pushed < .9 and bed.pressed == 0.0,label+"let go half way they stay: %.2f"%bed.pushed)
	await kept("the shoes half out")
	await pull_bar(-.4)
	expect(bed.pushed == 0.0,label+"pulled on, they are out: %.2f"%bed.pushed)
	return bed.pushed == 0.0

## The bar pulled back to `share` of its way in.
func pull_bar(share: float) -> void:
	if not await take(bed,"shoes","the shoes' bar","Pull"):return
	await look_to(handle_frame(bed,"shoes")*(Vector3.LEFT*bed.PUSH*share),20)
	await frames(30)
	await let_go()

func on_magnets() -> void:
	expect(game.model.assemblies[CHAMBER].parent == ENGINE and frame.engines[CHAMBER].home.values().all(func(home):return home == 0.0),"it stands on the pump, its flange screws pushed up: "+str(frame.engines[CHAMBER].home.values()))
	stays("just landed","Wind the flange screws")

func stays(when: String, job: String) -> void:
	var error: String = ride.request("magnets")
	expect(error == job and crane.attached_count() == crane.required_ends,when+" the magnets keep it: '"+error+"'")

func held_on(seat: Vector3) -> void:
	var hangs := func():return game.runtime.node(CHAMBER).global_position.distance_to(seat) < .0005
	expect(hangs.call(),"it stands where the drawing has it")
	await board()
	var hand = PlayerDriver.new(game)
	hand.look(ride.magnets_cap.global_position);await frames(2)
	hand.tap(KEY_E);await frames(2)
	expect(game.target.get("action") == "ride:magnets" and crane.attached_count() == crane.required_ends and prompt().detail == "Wind the flange screws","E at the magnet switch says why they stay on: %s %d"%[_said(prompt()),crane.attached_count()])
	await kept("the chamber just landed")
	# The rider jumps off to the floor beside the cart, and the load stands still.
	ride.controls_ui.shut()
	game.player.global_position = cart_side();game.player.velocity = Vector3.ZERO
	await travel(30)
	expect(ride.rider() == null and cued_machine_control("engine_frame"),"off the platform the flange screws are lit")
	frame.work(CHAMBER,"screws")
	stays("on its six flange screws","Drive the corner screw")
	fill("met")
	await travel(4)
	expect(crane.action_error("up") == "Load is bolted","screwed to the pump it can't be lifted: "+crane.action_error("up"))
	stays("on its seven screws","Finish the barrel")
	fill("barrelled")
	stays("in the closed barrel","Drive the big screws")
	var last: String = game.runtime.definition(ENGINE).milestones.bolted.back()
	fill("bolted",[last])
	await travel(4)
	stays("one screw short","Drive the big screws")
	await kept("the chamber one screw short")
	fill("bolted")
	await travel(20)
	expect(hangs.call(),"through all of it the load never moved")
	expect(cued_machine_control("service_crane"),"the way back up to the hook is lit")
	expect((await teleport_to_crane()).is_empty() and ride.rider() != null,"the teleporter brings the rider back aboard, the hook where it was")
	await board()
	var rider = PlayerDriver.new(game)
	rider.look(ride.magnets_cap.global_position);rider.tap(KEY_E);await frames(2)
	expect(crane.attached_count() == 0,"with the last screw in, the magnets let go: "+ride.action_error("magnets"))
	expect(not page_done(16),"the page waits for the hook to go up")
	await hold_key(KEY_SPACE,func():return ride.phase == "fly" and crane.raised,600)
	await travel(120,func():return page_done(16))
	expect(page_done(16) and hangs.call(),"it lifts away and the page is done: "+ride.blocked_reason)
	expect(game.model.integrity_errors().is_empty(),"every piece is in one place: "+str(game.model.integrity_errors()))

func cart_side() -> Vector3:return game.equipment.get_equipment("engine_cart").global_position+Vector3(-1.3,.05,0)

## Saved like this and loaded, the chamber hangs where it hung, on every magnet.
func kept(what: String) -> void:
	var path := "user://joined-ride-%d.json"%OS.get_process_id()
	game.save.path = path
	var error: String = game.save.save_now()
	var before: Dictionary = Roundtrip.state(game)
	var loaded: Node = await Roundtrip.boot_isolated(self,path)
	var differences: Array = Roundtrip.differences(before,Roundtrip.state(loaded))
	expect(error.is_empty() and loaded.restored_save and differences.is_empty(),what+" is the same after a load: "+error+" "+"; ".join(differences))
	var other: Node = loaded.equipment.get_equipment("service_crane")
	expect(other.attached_count() == other.required_ends and loaded.runtime.node(CHAMBER).global_transform.is_equal_approx(game.runtime.node(CHAMBER).global_transform),what+": it still hangs in its place on every magnet")
	expect(other.ride.release_error() == ride.release_error(),what+": and the magnets keep it for the same reason: '"+other.ride.release_error()+"'")
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(path)
	await frames(2)
