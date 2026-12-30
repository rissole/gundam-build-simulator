extends "res://tests/kit/crane_ride_check.gd"
## The joint flange by crane with the rider's own keys: from the top of the plate rack onto the engine
## cart, which stands beside the axle block by then. The head that comes with the hook goes down through
## the flange's round opening and grips it there; on the cart two pins hold it. On the way the rider puts it
## back on the rack, straight and from aside, and saves with it half way up.
const Roundtrip = preload("res://tests/kit/save_roundtrip.gd")
const Refusal = preload("res://scripts/refusal.gd")
const ENGINE := "booster_engine_1"
const HIGH := 10.0
var head: Node
var cart: Node
var rack: Node

func run() -> void:
	if await begin("booster_frame"):
		bind()
		head = game.equipment.get_equipment("engine_head")
		cart = game.equipment.get_equipment("engine_cart")
		rack = game.equipment.get_equipment("engine_rack")
		waits()
		var seat: Vector3 = AssemblyRuntime.vec(crane.tasks.flange_1.receiver_pose.position)
		var home: Vector3 = AssemblyRuntime.vec(crane.tasks.flange_1.source_pose.position)
		if await ride_route("flange_1",NAN,Vector3.ZERO,HIGH,[Vector2(home.x,seat.z)] as Array[Vector2],[] as Array[String],back_again.bind(home)):await laid(seat)
	finish_as("FLANGE_RIDE")

func tracked() -> Array:
	var now: Dictionary = game.manual_progress.tracked()
	return [now.get("owner",""),int(now.get("page",-1))]

func waits() -> void:
	expect(tracked() == [ENGINE,0] and cart.way == 1.0 and cart.pins == 0.0,"the manual asks for the flange and the cart is up, its pins down: %s %.2f"%[tracked(),cart.way])
	expect(game.model.assemblies[ENGINE].location == "support:plate_rack_1" and rack.turned[0] == 0.0,"it lies on the rack's top rests")
	var lies: Transform3D = game.assembly_node(ENGINE).global_transform
	expect(lies.is_equal_approx(preload("res://scripts/hangar_layout.gd").authored_pose(crane.tasks.flange_1.source_pose)),"upside down, as the crane takes it: "+str(lies))
	expect(crane.markers.values().any(func(mark):return mark.visible),"it is lit there")

## Straight over the rack, and a little aside, held C lays it back on its rests; from further off the rack's own
## posts and rests stop it. Nothing it carries goes through them.
func back_again(home: Vector3, tier := 0) -> bool:
	var over: Vector3 = ride.load_frame.origin
	leads_to(ride,"with it on the magnets ")
	# Up first: the base plate hangs down between the posts yet when it is off its rests.
	for aside in [Vector3.ZERO,Vector3(.25,.4,.3)]:
		if not await fly_to(over+Vector3.UP*aside.y,"straight up") or not await fly_to(over+aside,"over the rack, %s aside"%aside):return false
		await board()
		await hold_key(KEY_C,func():return on_rests(home),900)
		expect(on_rests(home) and crane.attached_count() == 4 and rack.turned[tier] == 0.0,"%s aside, held C lays it back on the rests: %s '%s' '%s'"%[aside,crane.load_pose().origin,ride.blocked_reason,crane.blocked_reason])
		if not on_rests(home):return false
		await half_way_up()
		await hold_key(KEY_SPACE,func():return ride.phase == "fly",1500)
		expect(ride.carrying(),"and it lifts off them again: "+ride.blocked_reason+crane.blocked_reason)
		if not ride.carrying():return false
	var off := over+Vector3(0,1,-.8)
	if not await fly_to(over+Vector3.UP,"up over the rack") or not await fly_to(off,"over the rack's end"):return false
	await board()
	var before: Transform3D = ride.load_frame
	var said: Array = await heard([KEY_C],600)
	var low: float = ride.load_frame.origin.y
	expect(ride.phase == "fly" and low > home.y and low < off.y-.2 and "plate rack" in str(said.back()),"too far aside, the rack stops it, above %.3f: %.3f %s"%[home.y,low,said])
	expect(crane._sweep(before,ride.load_frame).is_empty(),"and it has gone through nothing")
	return await fly_to(off,"up off the rack") and await fly_to(over+Vector3.UP,"back over it") and await fly_to(over,"down over it")

func on_rests(home: Vector3) -> bool:
	return crane.station == "source" and not crane.raised and crane.motion.is_empty() and crane.load_pose().origin.distance_to(home) < .001

## Space still held, a save has the rider on the deck where the load hangs, and the arrow goes where the load does.
func half_way_up() -> void:
	game.scripted_controls[KEY_SPACE] = true
	await travel(60,func():return crane.motion == "up" and crane.progress > .5)
	var path := "user://flange-ride-%d.json"%OS.get_process_id()
	game.save.path = path
	var stood: Vector3 = game.player.global_position-ride._deck_world()
	var error: String = game.save.save_now()
	game.scripted_controls[KEY_SPACE] = false
	var loaded: Node = await Roundtrip.boot_isolated(self,path)
	var there: Node3D = loaded.equipment.get_equipment("service_crane").ride
	var stands: Vector3 = loaded.player.global_position-there._deck_world()
	expect(error.is_empty() and loaded.restored_save and stands.distance_to(stood) < .1 and there.crane.attached_count() == 4,"loaded half way up, the rider is on the deck again: %s for %s %s"%[stands,stood,error])
	there.controls_ui.open()
	await frames(6)
	leads_to(there,"after a load ")
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(path)
	await frames(2)

## The arrow goes to the load's own ghost, and the platform's hangs together beside it.
func leads_to(on: Node3D, when: String) -> void:
	var target: Variant = on.manual_target()
	var goal: Vector3 = on.target_load().origin
	expect(target is AABB and (target as AABB).grow(.05).has_point(goal) and target.size.length() < 3.0,when+"the arrow goes to where the load goes: %s for %s"%[target,goal])
	var box: Variant = preload("res://scripts/manual_cue_marker.gd").bounds_of(on.ghost)
	expect(box is AABB and box.size.length() < 8.0,when+"the platform's ghost hangs together: "+str(box))

## No grip while the head still comes down; then the chucks spread.
func engage(label: String) -> bool:
	expect(head.frame.visible and head.reel > 0.0 and ride.action_error("magnets") == head._wait(),label+"no grip while the head comes down: "+ride.action_error("magnets"))
	await hold_key(KEY_W,func():return head.reel == 0.0,240)
	expect(head.reel == 0.0,label+"it is down in the flange")
	if not await super(label):return false
	await travel(240,func():return head.grip == 1.0)
	return head.grip == 1.0

## Whether one of a machine's own controls is lit for the page.
func cued_machine_control(id: String) -> bool:
	var machine: Node = game.equipment.get_equipment(id)
	return game.manual_control_guidance.asked_entries().any(func(entry):return machine.is_ancestor_of(entry.node) or machine.controls().any(func(own):return own.node == entry.node))

func on_magnets() -> void:
	expect(game.model.assemblies[ENGINE].location == "support:engine_cart" and not page_done(0),"it lies on the cart, the crane still over it")
	lands_clear(game.runtime.node(ENGINE),pieces_of(cart),"the joint flange: ")

func page_done(page: int) -> bool:return game.manual_progress.status(ENGINE,page) == "done"

func laid(seat: Vector3) -> void:
	await travel(240,func():return cart.pins == 1.0 and rack.turned[0] == rack.TURN)
	expect(cart.pins == 1.0,"two pins hold it: %.2f"%cart.pins)
	var pad: float = cart.plate.global_position.y+cart.data.pads[0][3]
	var tips: Array = cart.draws.map(func(draw):return (draw.node.global_transform*draw.node.get_aabb()).end.y-pad)
	expect(tips.all(func(tip):return absf(tip-.020) < .0005),"20 mm into its 25: "+str(tips))
	expect(rack.turned[0] == rack.TURN,"the rack's empty rests swing away: %.0f"%rack.turned[0])
	expect(game.runtime.node(ENGINE).global_position.distance_to(seat) < .0005,"it lies where the drawing has it")
	expect(page_done(0) and tracked() == [ENGINE,1],"the page is done and the plugs are next: "+str(tracked()))
	expect(game.model.integrity_errors().is_empty(),"every piece is in one place: "+str(game.model.integrity_errors()))
