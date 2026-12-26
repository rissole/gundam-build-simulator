extends "res://tests/kit/rig_input_section.gd"
## The floor hoist by real input: the bar taken and the hoist rolled over the part,
## pumped and let down by hand, the part hooked, lifted, carried, saved in the air,
## set down elsewhere and let go. Supplied: the walks between its bar and its hook, and
## the block and the hoist behind it on the open floor by the chest lift, not where the
## layout's `ready` puts the block: there the hoist could not be drawn back.
const Roundtrip=preload("res://tests/kit/save_roundtrip.gd")
const UID:="CH-222__001"
var hoist: Node3D

func shown() -> String:return game.hud.target_label.text+" / "+game.hud.target_action_label.text if game.hud.target_panel.visible else ""
func behind() -> Vector3:return hoist.to_global(Vector3(0,0,1.15))

func run() -> void:
	if not await begin("foot"):finish("FLOOR_HOIST");return
	hoist=game.equipment.get_equipment("floor_hoist")
	await frames(5)
	expect(game.model.items[UID].location=="floor" and hoist.laid.has(UID),"the shoulder block stands ready on the floor")
	expect(hoist._depth(hoist.global_transform)==0.0,"its home is clear: "+str(hoist._met))
	var home: Vector3=hoist.global_position
	await push(KEY_S,func():return hoist.global_position.distance_to(home)>.3)
	expect(hoist.global_position.distance_to(home)>.25,"it rolls out of its home")
	hoist.laid[UID].origin=Vector3(-4.2,hoist.laid[UID].origin.y,11.2);hoist._reconcile()
	hoist._stand(Transform3D(Basis.IDENTITY,hoist.laid[UID].origin*Vector3(1,0,1)+Vector3(0,0,2.4)));await frames(4)
	expect(hoist._depth(hoist.global_transform)==0.0,"the floor behind the block is clear: "+str(hoist._met))
	await roll();await hook_on();await carry();await set_down()
	finish("FLOOR_HOIST")

func aim(action: String, where: Callable, feet: Vector3) -> bool:
	await driver.stage_aim(action,where.call(),feet);await frames(4)
	driver.look(where.call());await frames(4)
	var offered: bool=str(game.target.get("action","")).begins_with(action)
	expect(offered,"%s is offered: %s"%[action,shown()])
	return offered

func bar() -> Vector3:return hoist.to_global(hoist.BAR+Vector3(.1,0,0))
func handle() -> Vector3:return hoist.parts.Handle.global_transform*Vector3(0,.47,0)
func knob() -> Vector3:return hoist.parts.Knob.global_transform*Vector3(0,.02,0)
func block() -> Vector3:return hoist.bodies[UID].global_transform*Vector3(0,.03,0)

func push(code: Key, done: Callable, most := 600) -> void:
	await aim("push",bar,behind())
	driver.key(KEY_E);await frames(3)
	expect(hoist.gripped,"E takes the bar");driver.key(code)
	for i in most:
		await frames(1)
		if done.call():break
	driver.key(code,false);driver.key(KEY_E,false);await frames(20)
	expect(not hoist.gripped and hoist.speed==0.0,"let go, it stands")

func pump(done: Callable, most := 30) -> int:
	if not await aim("pump",handle,behind()):return 0
	driver.key(KEY_E);await frames(3);var strokes:=0
	while strokes<most and not done.call():
		await mouse_by(Vector2(0,-24),10,40);await mouse_by(Vector2(0,24),10,40);strokes+=1
	driver.key(KEY_E,false);await frames(3)
	return strokes

## The mouse moved with E held, then time for the hand to follow.
func mouse_by(step: Vector2, steps: int, wait: int) -> void:
	for i in steps:
		var event:=InputEventMouseMotion.new();event.relative=step;game.automation.send(event);await frames(1)
	await frames(wait)

func let_down(done: Callable, most := 900) -> void:
	if not await aim("lower",knob,behind()):return
	driver.key(KEY_E);await frames(3);await mouse_by(Vector2(-20,0),10,1)
	for i in most:
		await frames(1)
		if done.call():break
	driver.key(KEY_E,false);await frames(3)
	expect(hoist.opening==0.0,"the knob springs shut")

func roll() -> void:
	var from: float=hoist.height
	expect(await pump(func():return hoist.height>from+.35)==3 and absf(hoist.height-from-.36)<.01,"three strokes lift the hook 0.36 m: %.3f"%(hoist.height-from))
	var stood: Vector3=hoist.global_position
	await push(KEY_S,func():return hoist.global_position.distance_to(stood)>.4)
	expect(hoist.global_position.distance_to(stood)>.35,"S draws it back")
	var goal: Vector3=hoist.laid[UID].origin
	await push(KEY_W,func():return hoist._flat(goal-hoist.hook()).length()<.09)
	expect(hoist._flat(goal-hoist.hook()).length()<hoist.BESIDE,"rolled over the block: %.2f m beside"%hoist._flat(goal-hoist.hook()).length())

func beside_block() -> Vector3:return block()*Vector3(1,0,1)+Vector3(1.15,0,.1)

func hook_on() -> void:
	var error: String=hoist._hook_error(UID)
	if error.begins_with("Lower"):await let_down(func():return hoist._hook_error(UID).is_empty())
	elif error.begins_with("Pump"):await pump(func():return hoist._hook_error(UID).is_empty())
	await aim("hook:",block,beside_block())
	await driver.tap(KEY_E);await frames(5)
	expect(hoist.load_uid==UID and hoist.seated and hoist._sling.visible,"one press brings the sling on: "+hoist.action_error("hook:"+UID))
	expect(hoist.action_error("push").begins_with("Pump the"),"standing, it isn't dragged")

func carry() -> void:
	await pump(func():return hoist.laid[UID].origin.y>.38+.2)
	expect(not hoist.seated and hoist.laid[UID].origin.y>.55,"pumped up, the block hangs at %.2f"%hoist.laid[UID].origin.y)
	await frames(240)
	expect(hoist._flat(hoist._bob-hoist.hook()).length()<.01,"it comes to rest under the hook")
	expect(hoist.action_error("unhook:"+UID).begins_with("Lower the"),"it isn't let go in the air")
	var kept: Dictionary=hoist.capture()
	expect(hoist.validate(kept).is_empty(),"its state is a valid save")
	var parsed: Dictionary=JSON.parse_string(JSON.stringify(kept));hoist.apply(parsed);await frames(5)
	expect(hoist.load_uid==UID and not hoist.seated and absf(hoist._bob.y-kept.laid[0].at[1])<.01,"loaded again, it hangs where it hung")
	var stood: Vector3=hoist.global_position;var most:=[0.0]
	await push(KEY_S,func():
		most[0]=maxf(most[0],hoist._flat(hoist._bob-hoist.hook()).length())
		return hoist.global_position.distance_to(stood)>.8)
	expect(hoist.global_position.distance_to(stood)>.7 and most[0]>.02,"it swings %.2f m behind the hook on the way"%most[0])
	await frames(200)

func set_down() -> void:
	await let_down(func():return hoist.seated)
	expect(hoist.seated and absf(hoist.laid[UID].origin.y-.38)<.01,"let down, it stands on the floor: %.3f"%hoist.laid[UID].origin.y)
	await let_down(func():return hoist._slack()>.05)
	await aim("unhook:",block,beside_block())
	await driver.tap(KEY_E);await frames(5)
	expect(hoist.load_uid.is_empty() and game.model.items[UID].location=="floor" and not hoist._sling.visible,"and is let go")
	expect(game.model.integrity_errors().is_empty(),"the model holds")
