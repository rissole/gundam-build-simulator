extends "res://tests/kit/rig_input_section.gd"
## The floor hoist worked as the player works it, for the floor_hoist_* tests: its bar
## held and walked with, its handle pumped and its knob turned with the mouse, a part
## hooked on and off with E. The walks between bar, hook and load are supplied.
var hoist: Node3D
var uid := ""

func shown() -> String:return game.hud.target_label.text+" / "+game.hud.target_action_label.text if game.hud.target_panel.visible else ""
func behind() -> Vector3:return hoist.to_global(Vector3(0,0,1.15))

## Every frame while a key or the mouse moves the machine.
func watch() -> void:pass
func ticks(count: int) -> void:
	for i in count:
		await frames(1);watch()

## Whether the player was told `text`: on the prompt or as a toast.
func told(text: String) -> bool:
	return (game.hud.toast_time>0 and game.hud.toast_label.text==text) or (game.hud.target_panel.visible and game.hud.target_label.text.contains(text))

func aim(action: String, where: Callable, feet: Vector3) -> bool:
	await driver.stage_aim(action,where.call(),feet);await frames(4)
	driver.look(where.call());await frames(4)
	var offered: bool=str(game.target.get("action","")).begins_with(action)
	expect(offered,"%s is offered: %s"%[action,shown() if offered else "%s, aimed at %s %s"%[shown(),game.target.get("type",""),game.target.get("action",game.target.get("uid",""))]])
	return offered

func bar() -> Vector3:return hoist.to_global(hoist.BAR+Vector3(.1,0,0))
func handle() -> Vector3:return hoist.parts.Handle.global_transform*Vector3(0,.47,0)
func knob() -> Vector3:return hoist.parts.Knob.global_transform*Vector3(0,.02,0)
func eyes() -> Vector3:
	var bin: Node3D=game.bins[game.model.items[uid].kind]
	if not hoist.bodies.has(uid) and bin.has_node("Standing"):return game.targeting._bin_point(bin)
	return (hoist.bodies[uid].global_transform if hoist.bodies.has(uid) else hoist._stands(uid))*Vector3(0,.03,0)

func push(code: Key, done: Callable, most := 600) -> void:
	await aim("push",bar,behind())
	driver.key(KEY_E);await frames(3)
	expect(hoist.gripped,"E takes the bar");driver.key(code)
	for i in most:
		await ticks(1)
		if done.call():break
	driver.key(code,false);driver.key(KEY_E,false);await frames(20)
	expect(not hoist.gripped and hoist.speed==0.0,"let go, it stands")

func pump(done: Callable, most := 30) -> int:
	if not await aim("pump",handle,behind()):return 0
	driver.key(KEY_E);await frames(3);var strokes:=0
	while strokes<most and not done.call():
		var wait:=22 if hoist._heavy()==0 else 36
		await mouse_by(Vector2(0,-24),10,wait);await mouse_by(Vector2(0,24),10,wait);strokes+=1
	driver.key(KEY_E,false);await frames(3)
	return strokes

## The mouse moved with E held, then time for the hand to follow.
func mouse_by(step: Vector2, steps: int, wait: int) -> void:
	for i in steps:
		var event:=InputEventMouseMotion.new();event.relative=step;game.automation.send(event);await ticks(1)
	await ticks(wait)

func let_down(done: Callable, most := 900) -> void:
	if not await aim("lower",knob,behind()):return
	await frames(2)
	var heads: Node3D=hoist._ways.ghost
	expect(heads.visible and heads.get_child_count()==3,"arrowheads at the knob show which way it opens")
	var arrow: Transform3D=heads.get_child(1).global_transform.orthonormalized() if heads.get_child_count()==3 else Transform3D.IDENTITY
	var rim: Vector3=hoist.parts.Knob.global_transform.affine_inverse()*arrow.origin
	driver.key(KEY_E);await frames(3)
	expect(heads.visible,"and still do with the hand on it")
	await mouse_by(Vector2(-20,0),10,1)
	var turned: Vector3=hoist.parts.Knob.global_transform*rim-arrow.origin
	expect(turned.dot(arrow.basis.x)>0.0 and arrow.basis.x.dot(game.camera.global_basis.x)<0.0 and not heads.visible,"the way they point it turned, to the left as the mouse went, and they are gone")
	for i in most:
		await ticks(1)
		if done.call():break
	driver.key(KEY_E,false);await frames(3)
	expect(hoist.opening==0.0,"the knob springs shut")

func hook_on(feet: Vector3) -> void:
	await aim("hook:",eyes,feet)
	await driver.tap(KEY_E);await frames(5)
	expect(hoist.load_uid==uid and hoist.seated and (hoist._sling.visible or hoist._straps.visible),"one press brings the sling on: %s %s %s %s"%[hoist.action_error("hook:"+uid),hoist.load_uid,game.hud.toast_label.text,shown()])

func unhook(feet: Vector3) -> void:
	await let_down(func():return hoist._slack()>.05)
	await aim("unhook:",eyes,feet)
	await driver.tap(KEY_E);await frames(5)
	expect(hoist.load_uid.is_empty() and game.model.items[uid].location=="floor" and not hoist._sling.visible,"and is let go")

## The part taken off its shelf and stood on the ground, as if the hoist had set it down.
func stand_part(at: Vector3) -> void:
	hoist.laid[uid]=Transform3D(Basis.IDENTITY,at+Vector3.DOWN*hoist._box(uid).position.y)
	game.model.set_item_location(uid,"floor");hoist._reconcile();game.model.changed.emit()
