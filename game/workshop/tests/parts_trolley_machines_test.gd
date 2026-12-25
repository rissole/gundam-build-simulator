extends "res://tests/kit/rig_input_section.gd"
## A parked parts trolley in a machine's way, each machine worked by the player's own
## keys: the foot rig driving to the leg rig, the mobile platform, the work lift coming
## down, and the crane's platform and its console; the hip rig's drawer by its own sweep
## only. Each stops short of it, names it, and goes on once it is pushed clear. The trolley is stood in the way; the leg cart's case
## is parts_trolley_cart_test.
const Trolley:=preload("res://scripts/parts_trolley.gd")
const CLEAR:="Move the parts trolley clear."
var trolley: Node

func run() -> void:
	if not await begin("left_leg_build"):finish("PARTS_TROLLEY_MACHINES");return
	trolley=game.equipment.get_equipment("parts_trolley")
	await platform()
	await foot_rig_drive()
	await hip_rig()
	await crane()
	await work_lift()
	finish("PARTS_TROLLEY_MACHINES")

## Stands the trolley where a player could have left it.
func park(at: Vector3, yaw: float=0.0) -> void:
	trolley._stand(Transform3D(Basis(Vector3.UP,yaw),at));await frames(3)
	expect(trolley._depth(trolley.global_transform,trolley._ignored())==0.0 and [-.6,.6].all(func(x):return trolley._floored(trolley.to_global(Vector3(x,0,0)),0.0)),"the trolley can stand at %s"%str(at))

## Where it was left, with nothing further in it than a machine's own safety margin.
func untouched(at: Vector3) -> bool:return trolley.global_position.is_equal_approx(at) and trolley._depth(trolley.global_transform,trolley._ignored())<.005

func hold_until(code: Key, until: Callable, limit: int=600) -> int:
	driver.key(code)
	var ticks:=0
	while ticks<limit and not until.call():await frames(1);ticks+=1
	return ticks

func platform() -> void:
	var cart: Node=game.equipment.get_equipment("mobile_platform")
	var ahead: Vector3=cart.global_position+cart.global_basis.z*-3.6
	await park(ahead)
	driver.stage_pose("on the platform's deck",cart.deck.global_position+Vector3(0,.05,.3));await frames(4)
	driver.look(cart.operate_button.global_position);await frames(2)
	driver.tap(KEY_E);await frames(2)
	expect(cart.drive_controls.is_open,"E at Operate takes the mobile platform: "+game.hud.target_label.text)
	var from: Vector3=cart.global_position
	await hold_until(KEY_W,func():return not cart.blocked_reason.is_empty())
	expect(cart.blocked_reason==CLEAR and cart.drive_controls.reason.text==CLEAR and cart.drive_controls.reason_row.visible and cart.global_position.distance_to(from)>.5 and untouched(ahead),"the mobile platform stops short of it after %.2f m: %s"%[cart.global_position.distance_to(from),cart.blocked_reason])
	await frames(20)
	expect(untouched(ahead),"and held on, it still doesn't touch it")
	await park(ahead+Vector3(-3.5,0,0))
	from=cart.global_position;await frames(30)
	expect(cart.global_position.distance_to(from)>.2,"clear, it drives on")
	driver.key(KEY_W,false);driver.tap(KEY_E);await frames(10)

func foot_rig_drive() -> void:
	var at:=Vector3(14.1,0,8.6)
	await supply(carrier,{"path":1.0})
	await park(at)
	if not await take(carrier,"drive","drive at the trolley","Drive"):return
	await look_to(grip(carrier,"drive")+handle_frame(carrier,"drive").basis.x*.5,4)
	for tick in 500:
		await frames(1)
		if not carrier.blocked_reason.is_empty():break
	expect(carrier.blocked_reason=="The parts trolley blocks the foot rig. Move the parts trolley clear." and carrier.path>1.0 and carrier.path<2.0 and untouched(at),"the foot rig stops short of it at %.2f: %s"%[carrier.path,carrier.blocked_reason])
	await let_go()

## The keel's drawer runs out over the floor before the hip rig: its own sweep, as its
## T-bar works it at every step.
func hip_rig() -> void:
	var hip: Node=game.equipment.get_equipment("hip_rig")
	var handle: Vector3=hip._v(hip.spec.slide.handle)
	var out:=Vector3(handle.x,0,handle.z-float(hip.spec.slide.travel)+.3)
	expect(hip._slide_hit(0.0,1.0).get("error","")!=CLEAR,"nothing of the trolley's in the drawer's way yet")
	await park(out)
	var hit: Dictionary=hip._slide_hit(0.0,1.0)
	expect(hit.get("error","")==CLEAR,"the hip rig's drawer stops at it: "+str(hit.get("error","")))

func crane() -> void:
	var hook: Node=game.equipment.get_equipment("service_crane");var ride: Node3D=hook.ride
	# In the place where the platform comes down for the player.
	var there:=Vector3(9.4,0,20.7)
	await park(there)
	driver.stage_pose("at the crane console",hook.console_node.global_position*Vector3(1,0,1)+Vector3(0,.02,.9));await frames(4)
	driver.look(hook.console_node.global_position);await frames(2)
	var reason: String=hook.action_error("ride:teleport")
	expect(reason=="Move the parts trolley away from the crane console." and game.hud.target_label.text.contains(reason) and game.targeting.offered_key.is_empty(),"the console asks for it to be moved: "+game.hud.target_label.text.replace("\n"," | "))
	await park(Vector3(9.4,0,16.5))
	await driver.teleport_to_crane()
	expect(ride.rider()!=null,"moved, the console takes the player up")
	driver.look(ride.operate_cap.global_position);driver.tap(KEY_E);await frames(2)
	expect(ride.controls_ui.is_open,"E at Operate takes the hook")
	await hold_until(KEY_SPACE,func():return ride._deck_world().y>2.6);driver.key(KEY_SPACE,false);await frames(30)
	var under:=Vector3(ride._deck_world().x,0,ride._deck_world().z)
	await park(under)
	await hold_until(KEY_C,func():return not ride.blocked_reason.is_empty());await frames(30)
	expect(ride.blocked_reason==CLEAR and ride._deck_world().y>.8 and untouched(under),"lowered onto it, the crane stops above it at %.2f m: %s"%[ride._deck_world().y,ride.blocked_reason])
	driver.key(KEY_C,false);await frames(4)
	await park(under+Vector3(0,0,-4.2))
	await hold_until(KEY_C,func():return ride._deck_world().y<.1)
	expect(ride._deck_world().y<.1,"clear, it comes down: %.2f %s"%[ride._deck_world().y,ride.blocked_reason])
	driver.key(KEY_C,false);driver.tap(KEY_Q);await frames(4)

## The one place a player can push it that a machine comes down on: the lift's shaft.
func work_lift() -> void:
	var lift: Node=game.equipment.get_equipment("left_lift")
	lift.height=float(lift.stops[1]);lift._pose();await frames(3)
	var shaft: Vector3=lift.global_position*Vector3(1,0,1)
	await park(shaft,PI/2)
	var call: Dictionary=lift.controls().filter(func(e):return e.action=="stop0")[0]
	await driver.stage_aim("at the lift's call",call.point,Vector3(call.point.x,.02,call.point.z)+call.node.global_basis.z.normalized()*.9)
	expect(game.target.get("action","")=="stop0" and game.targeting.offered_key=="E","the lift is called down: "+game.hud.target_label.text.replace("\n"," | "))
	driver.tap(KEY_E)
	for tick in 1500:
		await frames(1)
		if not lift.blocked_reason.is_empty():break
	expect(lift.blocked_reason==CLEAR and lift.height>1.0 and lift.height<8.0 and untouched(shaft),"it stops above the trolley at %.2f m: %s"%[lift.height,lift.blocked_reason])
	expect(game.hud.toast_label.text.contains(CLEAR),"and says so to whoever called it: "+game.hud.toast_label.text)
	await park(shaft+Vector3(0,0,-4.5))
	for tick in 600:
		await frames(1)
		if is_equal_approx(lift.height,float(lift.stops[0])):break
	expect(is_equal_approx(lift.height,float(lift.stops[0])),"clear, it comes down: %.2f %s"%[lift.height,lift.blocked_reason])
