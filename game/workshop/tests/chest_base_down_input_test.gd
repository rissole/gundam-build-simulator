extends "res://tests/chest_base_trolley_input_test.gd"
## The finished floor goes down, by real input: Down held on the pendant until the lift lies in its
## pit with the base on it, the walk onto the new floor, and what goes in from above: the spine's
## dowels, the treads from the parts trolley and their screws, the gap strips. Then up again with the
## player on it. What comes before is supplied.
var chest_lift: Node3D

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("chest_base"))
	trolley = game.equipment.get_equipment("parts_trolley");chest_lift = game.equipment.get_equipment("chest_lift")
	at_lift = Vector3(-7.4,0,8.45)
	expect(game.model.transfer_supported_assembly(BASE,at(BASE).trim_prefix("support:"),BED).is_empty(),"the first beam lies on the lift")
	var manual: Array = game.runtime.definition(BASE).manual
	var down: int = manual.find_custom(func(row):return row.title == "Send it down")
	var supplied: Array = []
	for page in down-1:supplied.append_array(manual[page].slots)
	Staging.fill(game,BASE,supplied);await frames(6)
	var ground: Array = preload("res://tests/kit/lift_ground.gd").standing(game)
	expect(ground.is_empty(),"the raised base belongs on its lift: "+", ".join(ground))
	expect(chest_lift.action_error("down") == "Finish the chest base","without its last screws it stays up: "+chest_lift.action_error("down"))
	Staging.fill(game,BASE,manual[down-1].slots);await frames(6)
	expect(game.equipment.slot_state_error(BASE,manual[down+1].slots[0])=="Lower the chest lift","the dowels need the lowered floor")
	if test_part("descent"):
		await sent_down(down)
	else:
		chest_lift.height=float(chest_lift.data.head[0]);chest_lift._pose();await frames(6)
	if not chest_lift._at_stop(-1):finish("CHEST_BASE_DOWN_INPUT");return
	if test_part("descent"):await walked_on()
	if not test_part("hardware"):finish("CHEST_BASE_DOWN_INPUT");return
	for page in range(down+1,manual.find_custom(func(row):return "mount_1" in row.slots)):
		var heavy: Array = manual[page].slots.filter(func(sid):return game.components.mover(BASE,sid) == trolley)
		if not heavy.is_empty():await bring(heavy,heavy.size())
		for sid in manual[page].slots:
			if not filled(BASE,sid):await put(BASE,sid)
			if not filled(BASE,sid):finish("CHEST_BASE_DOWN_INPUT");return
		expect(page_done(BASE,page),manual[page].title+" is done")
	await saves("the finished base in its pit",func(twin):return twin.equipment.get_equipment("chest_lift").height == chest_lift.height)
	await up_again(down)
	expect(game.equipment.state_gate_errors().is_empty(),"the installed top hardware may rise with the floor")
	finish("CHEST_BASE_DOWN_INPUT")

## Beside the trolley on the hall's floor: out of the tread's way, and off the lift that goes up in between.
func deck_floors() -> Array:
	return [1.3,-1.3,1.6,-1.6].map(func(x):return trolley.to_global(Vector3(x,.05,.3)))+super()

## Between the trolley and its place the tread would go through the player: it stays, and says why.
func in_its_way(sid: String, uid: String) -> void:
	var part := func():return trolley.holders[uid].global_position
	var fits := func():return str(target().get("action","")).begins_with("fit:")
	stand = Vector3.ZERO
	var between: Vector3=(part.call()+game.components.slot_point(BASE,sid))/2
	expect(await aim_from_floor("the tread from in between",part,fits,[Vector3(between.x,.05,between.z)]) and shown().contains("Step back") and not key_line().contains("Slide in"),"in the tread's way it says to step back: "+shown()+" "+key_line())
	driver.tap(KEY_E);await frames(6)
	expect(not filled(BASE,sid) and game.model.items[uid].location=="trolley","and E leaves it on the deck")
	stand = Vector3.ZERO
	expect(await aim_from_floor("the tread from beside the trolley",part,fits,deck_floors()) and key_line().contains("Slide in"),"beside the trolley it offers Slide in: "+shown()+" "+key_line())

## Keep the trolley and aim still, change only the height of the tread's place.
func slide(sid: String, uid: String) -> void:
	await in_its_way(sid,uid)
	var action: String=target().action
	var lowered: Dictionary=chest_lift.capture()
	chest_lift.apply(lowered.merged({"height":chest_lift.data.head[1]},true));await frames(6)
	var refusal := "Lower the chest lift"
	expect(target().get("action","")==action and shown().contains(refusal) and not key_line().contains("Slide in"),"lift up, the tread refuses E: "+shown()+" "+key_line())
	driver.tap(KEY_E);await frames(6)
	expect(not filled(BASE,sid) and game.model.items[uid].location=="trolley","E leaves the tread on the deck")
	expect(trolley.request(action)==refusal and not filled(BASE,sid),"the old Slide in request also checks the lift")
	chest_lift.apply(lowered);await frames(6)
	expect(target().get("action","")==action and key_line().contains("Slide in"),"lift down, the deck offers Slide in again: "+shown()+" "+key_line())
	await super(sid,uid)

func button(run: String) -> Vector3:return chest_lift.pendant.global_transform*preload("res://scripts/rig_kit.gd").at("lift_pendant",run).origin

func hold(run: String, done: Callable) -> void:
	var post: Vector3 = chest_lift.boom.global_position
	await aim("the pendant's "+run,button(run),Vector3(post.x+.1,.05,post.z-1.6))
	expect(shown().contains("Chest lift") and key_line().contains("Raise" if run == "Up" else "Lower"),run+" is offered at the pendant: "+shown()+" "+key_line())
	driver.key(KEY_E)
	var riding := run == "Up"
	var start := Vector2.ZERO
	if riding:
		# The walk was checked above. Supply the standing place after taking the
		# pendant so that aiming at the button doesn't move us off the floor.
		await frames(3)
		game.automation.place_player(Vector3(-7.4,.3,10.4),0.0);await frames(20)
		expect(EquipmentRegistry.rider_floor(game) == game.runtime.node(BASE),"the chest floor supports the rider")
		start = Vector2(game.player.global_position.y,chest_lift.height)
	for i in 2400:
		await frames(1)
		if done.call():break
	driver.key(KEY_E,false);await frames(10)
	if riding:
		var rise: float = chest_lift.height-start.y
		expect(rise > 2.0 and absf(game.player.global_position.y-start.x-rise)<.03,"the rider rises with the chest floor")

func sent_down(down: int) -> void:
	var step: Dictionary = game.manual_progress.tracked()
	expect(step.get("owner","") == BASE and int(step.get("page",-1)) == down,"the manual comes to the trip down: "+str(step).left(120))
	expect((await cue()).work == "down","and lights Down")
	await aim("under the floor",Vector3(-7.4,1.5,9.0),Vector3(-7.4,.05,10.4))
	expect(chest_lift.action_error("down") == "Step back","nobody is under it: "+chest_lift.action_error("down"))
	var body: Node3D = game.runtime.node(BASE);var from := body.global_position.y
	await hold("Down",func():return chest_lift._at_stop(-1))
	expect(chest_lift._at_stop(-1) and chest_lift.blocked_reason.is_empty(),"held Down takes it all the way: %.2f %s"%[chest_lift.height,chest_lift.blocked_reason])
	expect(absf(from-body.global_position.y-2.1) < .01,"the base goes down with it: %.3f"%(from-body.global_position.y))
	expect(page_done(BASE,down),"the page is done")
	expect(game.equipment.state_gate_errors().is_empty(),"the fitted kerb and rear plank may go down")

func walked_on() -> void:
	await aim("in the hall",Vector3(-7.4,.5,10.4),Vector3(-7.4,.05,8.2))
	expect(await driver.walk(Vector3(-7.4,0,10.4),900,.15),"the player walks from the hall onto the new floor: "+str(game.player.global_position))
	expect(game.player.is_on_floor() and game.player.global_position.y > .05,"and stands on it: %.3f"%game.player.global_position.y)
	expect(await driver.walk(Vector3(-7.4,0,8.2),900,.15),"and back")

func up_again(down: int) -> void:
	game.automation.place_player(Vector3(-7.4,.3,10.4),0.0);await frames(20)
	expect(chest_lift.action_error("up").is_empty(),"with the player on the floor Up runs: "+chest_lift.action_error("up"))
	await hold("Up",func():return chest_lift._at_stop(1))
	expect(chest_lift._at_stop(1),"held Up brings it up again: "+chest_lift.blocked_reason)
	expect(page_done(BASE,down),"the trip down stays done")

## On the new floor and round the pit.
func floors(point: Vector3) -> Array:
	var found: Array = []
	for x in [-9.7,-8.7,-8.0,-7.4,-6.8,-6.1,-5.1]:
		for z in [8.5,9.6,10.1,10.6,11.1,12.5]:
			found.append(Vector3(x,.25 if absf(x+7.4) < 1.5 and z > 9 and z < 12 else .05,z))
	found.sort_custom(func(a,b):return a.distance_squared_to(point) < b.distance_squared_to(point))
	return found
