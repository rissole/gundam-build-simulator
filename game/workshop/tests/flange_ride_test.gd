extends "res://tests/kit/crane_ride_check.gd"
## The joint flange by crane with the rider's own keys: from the top of the plate rack onto the engine
## cart, which stands beside the axle block by then. The head that comes with the hook goes down through
## the flange's round opening and grips it there; on the cart two pins hold it.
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
		if await ride_route("flange_1",NAN,Vector3.ZERO,HIGH,[Vector2(home.x,seat.z)] as Array[Vector2]):await laid(seat)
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

func page_done(page: int) -> bool:return game.manual_progress.status(ENGINE,page) == "done"

func laid(seat: Vector3) -> void:
	await travel(240,func():return cart.pins == 1.0 and rack.turned[0] == rack.TURN)
	expect(cart.pins == 1.0,"two pins hold it: %.2f"%cart.pins)
	expect(rack.turned[0] == rack.TURN,"the rack's empty rests swing away: %.0f"%rack.turned[0])
	expect(game.runtime.node(ENGINE).global_position.distance_to(seat) < .0005,"it lies where the drawing has it")
	expect(page_done(0) and tracked() == [ENGINE,1],"the page is done and the plugs are next: "+str(tracked()))
	expect(game.model.integrity_errors().is_empty(),"every piece is in one place: "+str(game.model.integrity_errors()))
