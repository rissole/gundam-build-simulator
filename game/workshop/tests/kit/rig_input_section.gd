extends "res://tests/kit/stage_section.gd"
## Leg rig and foot rig controls through the player's input (leg_rig_input_*
## tests): the player is stood where a person works the control, aims at it
## with the mouse, and presses E, holds E or holds E and moves the aim, exactly
## as desktop input does. Each check asserts the control is aimed with its
## prompt shown, and that the motion starts within a few ticks or the prompt
## names the refusal. A started motion then jumps to its supplied end state
## (the machine's own at-rest save shape), or runs out on supplied ticks
## (stages.settle, stages.jog) where its arrival changes the model; work that
## is not a rig control (crane trips, bolts, braces) is supplied too. None of
## that is player evidence, and completion is the stage sequence's to prove.
## Stands are staging poses, not walked routes.
var driver
## How many ticks' travel a machine makes in one while a case only waits for it
## (`travel`): 1 runs it out as played. The machine's own guard still sweeps every
## step, in samples of its own length. Hands and walks stay at 1, and
## leg_turnover_input_test works the same strokes at 1.
var pace := 1

func begin(stage: String) -> bool:
	if not await start(stage):return false
	driver=PlayerDriver.new(game)
	return true

func control(machine: Node, action: String) -> Dictionary:
	for entry in machine.controls():
		if entry.action==action:return entry
	return {}

## Where a person stands to work a control: in front of a box key, beside the
## tailstock portal leg, behind the headstock track, at the sole end of the
## stick, on the deck behind a gallery lever, at the foot end of the clamps
## switch.
func stand_for(machine: Node, action: String) -> Vector3:
	# A kit handle declares where a person stands to work it.
	if action.begins_with("kit:") and machine.get("kit")!=null:return machine.kit.stand(action.trim_prefix("kit:"))
	var entry: Dictionary=control(machine,action)
	var at: Vector3=entry.point
	match action:
		"tailstock":return Vector3(at.x-.75,.05,at.z)
		"headstock":return Vector3(at.x+.4,.05,at.z+.8)
		"lever":return Vector3(at.x,.05,at.z-.85)
		"gallery_l","gallery_r":return Vector3(at.x,at.y-.85,at.z-.8)
		"clamps":return Vector3(at.x,.05,at.z-1.2)
	var facing: Vector3=entry.node.global_transform.basis.z;facing.y=0
	var feet: Vector3=at+facing.normalized()*.8
	return Vector3(feet.x,.05,feet.z)

## Stands the player at the control's stand and aims at it. True when it is
## the aimed target with its prompt on screen, or keeps back why it won't go: the
## step the manual is on doesn't use this rig (quiet_rigs_input_test).
func approach(machine: Node, action: String, label: String) -> bool:
	var entry: Dictionary=control(machine,action)
	if entry.is_empty():
		expect(false,label+": "+machine.equipment_id+" has a "+action+" control")
		return false
	driver.stage_pose(label,stand_for(machine,action))
	await frames(1)
	# look() refreshes the aimed target and its prompt at once.
	driver.look(control(machine,action).point)
	var aimed: bool=game.target.get("controller")==machine and game.target.get("action","")==action and (game.hud.target_panel.visible and not game.hud.target_label.text.is_empty() or not game.targeting.hushed.is_empty())
	expect(aimed,label+": aiming from its stand picks "+action+" with a prompt; got "+str(game.target.get("action",""))+" ["+game.hud.target_label.text.replace("\n"," | ")+"]")
	return aimed

## The prompt as the player reads it, or gets it by pressing a rig the step doesn't use.
func prompt() -> Dictionary:
	if not game.targeting.hushed.is_empty():return {"name":"","detail":game.targeting.hushed,"key":"","verb":""}
	var lines: PackedStringArray=game.hud.target_label.text.split("\n")
	return {"name":lines[0],"detail":lines[1] if lines.size()>1 else "","key":game.hud.target_key.get_child(0).text if game.hud.target_key.visible else "","verb":game.hud.target_action_label.text if game.hud.target_action.visible else ""}

func _said(p: Dictionary) -> String:return "["+p.name+" | "+p.detail+" | "+p.key+" "+p.verb+"]"

## The control refuses: its prompt names `reason` and offers no key (and,
## `press`, pressing E there moves nothing).
func refused(machine: Node, action: String, reason: String, label: String, press: bool = false) -> void:
	if not await approach(machine,action,label):return
	var p: Dictionary=prompt()
	expect(p.detail==reason and p.key.is_empty(),label+": the prompt refuses with \""+reason+"\", got "+_said(p))
	if not press:return
	var before: Dictionary=machine.capture()
	driver.key(KEY_E);await frames(1);driver.key(KEY_E,false)
	expect(not machine.moving and machine.capture()==before,label+": E there moves nothing")

## Aims at a control whose prompt offers E (with `verb`, when given) and taps E.
func press(machine: Node, action: String, label: String, verb: String = "") -> bool:
	if not await approach(machine,action,label):return false
	var p: Dictionary=prompt()
	var offered: bool=p.key=="E" and p.detail.is_empty() and (verb.is_empty() or p.verb==verb)
	expect(offered,label+": the prompt offers E"+(" "+verb if not verb.is_empty() else "")+", got "+_said(p))
	if not offered:return false
	driver.tap(KEY_E)
	await frames(1)
	return true

## Waits out `ticks` of a machine's travel, or less once `until` holds, at `pace`.
## `each` runs after every frame. Returns the ticks waited. Above 1 the aim, prompts and
## cues rest too: nothing reads them until the machine is there.
func travel(ticks: int, until: Callable = Callable(), each: Callable = Callable()) -> int:
	var waited := 0
	if pace>1:Engine.time_scale=pace;game.set_process(false)
	while waited<ticks and not (until.is_valid() and until.call()):
		await frames(1);waited+=pace
		if each.is_valid():each.call(waited)
	if pace>1:Engine.time_scale=1;game.set_process(true)
	return waited

func at_rest() -> bool:return not rail.moving

## Supplied finishes tick the machine without frames, so nobody rides it:
## the player steps off the rig first.
func step_off() -> void:
	driver.stage_pose("clear of the rigs",Vector3(8,.05,4))
	await frames(1)

## Taps E on a control whose prompt offers E (with `verb`, when given); the
## motion must start, then runs to its end (or, `supplied`, jumps to that end
## state of the machine). `moves` false: a switch with no motion; the caller
## checks its effect. `plan`: machine fields the started motion must be aiming
## for (one foot rig tap runs to the seat or home: `goal`).
func tap(machine: Node, action: String, label: String, verb: String = "", moves: bool = true, supplied: Dictionary = {}, plan: Dictionary = {}) -> bool:
	var before: Dictionary=machine.capture()
	if not await press(machine,action,label,verb):return false
	if not moves:
		expect(machine.capture()!=before and not machine.moving,label+": the tap switches")
		return machine.capture()!=before
	expect(machine.moving and str(machine.blocked_reason).is_empty(),label+": the tap starts the motion ("+str(machine.blocked_reason)+")")
	for key in plan:expect(machine.get(key)==plan[key],label+": the one tap aims for "+key+" "+str(plan[key])+", got "+str(machine.get(key)))
	await step_off()
	if not supplied.is_empty():
		await supply(machine,supplied)
		return not machine.moving
	var error: String=stages.settle(machine)
	expect(error.is_empty() and not machine.moving,label+": the motion runs to its end: "+error)
	return error.is_empty() and not machine.moving

## Holds E on an arrow key until `field` moves, then lets go; the jog then runs
## to its stop with supplied ticks (`finish`: the jog's action), or jumps to
## its end state (`finish`: a Dictionary), or it stays (empty).
func hold(machine: Node, action: String, field: String, label: String, finish: Variant = "") -> bool:
	if not await approach(machine,action,label):return false
	var p: Dictionary=prompt()
	expect(p.key=="Hold E" and p.detail.is_empty(),label+": the prompt offers Hold E, got "+_said(p))
	if p.key!="Hold E":return false
	var before: float=float(machine.get(field))
	driver.key(KEY_E)
	var moved: bool=false
	for tick in range(30):
		await frames(1)
		if not is_equal_approx(float(machine.get(field)),before):moved=true;break
	driver.key(KEY_E,false);await frames(1)
	expect(moved,label+": holding E moves "+field+" ("+str(machine.blocked_reason)+")")
	if not moved or finish.is_empty():return moved
	await step_off()
	if finish is Dictionary:
		await supply(machine,finish)
		return true
	var error: String=stages.jog(machine,finish)
	expect(error.is_empty(),label+": the jog reaches its stop: "+error)
	return error.is_empty()

## Holds E on a stick or gallery lever, moves the aim `shift` metres along its
## gate (as a player looks where the knob should go), releases E: the
## mechanism must start toward `goal` (a table X, or a gallery stop index),
## then jumps there. `ride`: the first 0.2 m runs on real frames with the
## player riding the deck they stand on.
func drag(action: String, shift: Vector3, goal: float, label: String, ride: bool = false) -> bool:
	if not await approach(rail,action,label):return false
	var p: Dictionary=prompt()
	expect(p.key=="Hold E" and p.detail.is_empty(),label+": the prompt offers Hold E, got "+_said(p))
	if p.key!="Hold E":return false
	var knob: Vector3=control(rail,action).point
	driver.key(KEY_E)
	await frames(1)
	for step in range(1,4):
		driver.look(knob+shift*step/3.0)
		await frames(1)
	driver.key(KEY_E,false)
	var started: bool=(rail.table_goal==goal) if action=="lever" else (rail.gallery_goal.get("side","")==action and float(rail.gallery_goal.get("goal",-1))==goal)
	expect(started and rail.moving and rail.blocked_reason.is_empty(),label+": the release starts the "+action+" toward "+str(goal)+" (table goal "+str(rail.table_goal)+", gallery "+str(rail.gallery_goal)+", "+rail.blocked_reason+")")
	if not started:return false
	if ride:
		var deck: float=game.player.global_position.y
		for tick in range(60):
			await frames(1)
			if game.player.global_position.y-deck>.2 or not rail.blocked_reason.is_empty():break
		var risen: float=game.player.global_position.y-deck
		expect(rail.blocked_reason.is_empty() and game.player.is_on_floor() and risen>.2,label+": the player rides the deck up %.2f m (%s)"%[risen,rail.blocked_reason])
	await step_off()
	await supply(rail,{"index_x":goal} if action=="lever" else {action:rail.GALLERY_STOPS[int(goal)]})
	return is_equal_approx(rail.index_x,goal) if action=="lever" else is_equal_approx(float(rail.get(action)),goal)

# ------------------------------------------------------------------ kit handles
## A rig kit handle (rig_controls.gd) worked by hand: stand, aim, hold E, then a
## gesture, all through desktop input. Nothing here calls the machine's kit_*
## interface: what the handle did is read back from the machine.

## Aims at handle `id` from its stand: the prompt names it and offers Hold E
## with `verb`; then E takes it.
func take(machine: Node, id: String, label: String, verb: String = "") -> bool:
	if not await approach(machine,"kit:"+id,label):return false
	var p: Dictionary=prompt()
	var offered: bool=p.key=="Hold E" and p.detail.is_empty() and (verb.is_empty() or p.verb==verb)
	expect(offered,label+": the prompt offers Hold E"+(" "+verb if not verb.is_empty() else "")+", got "+_said(p))
	if not offered:return false
	driver.key(KEY_E);await frames(1)
	var held: bool=game.desktop_input.held_control().get("kit_id","")==id
	expect(held,label+": E takes the handle")
	return held

func let_go() -> void:
	driver.key(KEY_E,false);await frames(1)

## Moves the aim to `point` over `steps` frames, as a player looks there.
func look_to(point: Vector3, steps: int = 6) -> void:
	var eye: Vector3=game.camera.global_position
	var start: Vector3=eye-game.camera.global_basis.z*eye.distance_to(point)
	for step in range(1,steps+1):
		driver.look(start.lerp(point,float(step)/steps))
		await frames(1)

## The handle's pivot frame and grip, as the player sees them.
func handle_frame(machine: Node, id: String) -> Transform3D:return machine.kit.parts[id].root.global_transform
func grip(machine: Node, id: String) -> Vector3:return machine.kit.grip_point(id)

## A lever thrown `f` of the way along its +x (negative: the other way) and held
## for `ticks` frames, still in hand.
func throw(machine: Node, id: String, f: float, ticks: int = 20) -> void:
	await look_to(grip(machine,id)+handle_frame(machine,id).basis.x*f*.5,6)
	await frames(ticks)

## A toggle pulled through its arc: closed (toward you and down) or open (up).
func snap(machine: Node, id: String, close: bool, ticks: int = 40) -> void:
	var frame: Transform3D=handle_frame(machine,id)
	await look_to(frame.origin+(frame.basis.x*.35-frame.basis.y*.2 if close else frame.basis.y*.35+frame.basis.x*.05),10)
	await frames(ticks)

## A held wheel turned `turns` times (negative: anticlockwise) by circling the
## mouse from where the hand is on its rim, `steps` frames a turn.
func turn(machine: Node, id: String, turns: float, steps: int = 32) -> void:
	var hub: Vector2=game.camera.unproject_position(handle_frame(machine,id).origin)
	var at: Vector2=machine.kit.grab.get("cursor",hub+Vector2(0,-1))-hub
	var rim: float=game.camera.unproject_position(handle_frame(machine,id)*Vector3(0,.17,0)).distance_to(hub)
	await driver.circle(turns,maxf(at.length(),rim*.6),steps,at.angle())

## A clamp handle in hand pulled down by the mouse (`px` negative: pushed up),
## over `steps` frames. `each` runs after every frame.
func heave(px: float, steps: int = 24, settle: int = 0, each: Callable = Callable()) -> void:
	for step in steps+settle:
		if step<steps:
			var event:=InputEventMouseMotion.new()
			event.relative=Vector2(0,px/steps)
			game.automation.send(event)
		await frames(1)
		if each.is_valid():each.call()

## A strongback's clamps by their handle: E on it (`verb`), a pull `way` (1 down,
## -1 up) past its centre, and E let go. The clamps must be running by themselves
## then; `finish`: the clamps' end state, supplied, else they run out on frames.
func clamps(id: String, label: String, verb: String, way: int = 1, finish: Dictionary = {}) -> bool:
	if not await take(rail,id,label,verb):return false
	await heave(way*420.0,24,20)
	var over: bool=rail.kit.grab.get("spent",false)
	await let_go();await frames(6)
	var running: bool=rail.moving and rail.service_goal==(5.0 if verb=="Open" else 0.0)
	expect(over and running,label+": over centre, the clamps run by themselves (over %s, release %.2f) %s"%[over,rail.release,rail.blocked_reason])
	if not over or not running:return false
	if not finish.is_empty():
		await step_off();await supply(rail,finish)
		return true
	await travel(240,at_rest)
	expect(not rail.moving and rail.release==(5.0 if verb=="Open" else 0.0),label+": they finish (release %.2f) %s"%[rail.release,rail.blocked_reason])
	return not rail.moving

## The roll ring in hand pulled `degrees` of its arc (negative: pushed up) by the
## mouse, over `steps` frames, then `settle` more. `each` runs after every frame.
func pull(degrees: float, steps: int = 24, settle: int = 60, each: Callable = Callable()) -> void:
	for step in steps+settle:
		if step<steps:
			var event:=InputEventMouseMotion.new()
			event.relative=Vector2(0,degrees/preload("res://scripts/rig_ring.gd").PER_PIXEL/steps)
			game.automation.send(event)
		await frames(1)
		if each.is_valid():each.call()

## A hand that is not quite still: one mouse event of `px` down the screen.
func nudge(px: float) -> void:
	var event:=InputEventMouseMotion.new()
	event.relative=Vector2(0,px)
	game.automation.send(event);await frames(20)

## A hand chain in hand hauled (S) or run back (W) for `ticks` frames, then the
## key let go: E still holds the chain.
func haul(code: Key, ticks: int = 30) -> void:
	driver.key(code);await frames(ticks)
	driver.key(code,false);await frames(1)

## A chain hauled with S or run back with W: `field` moves the `f` way while the
## key is down, the player stands still and may look round, and the load stays
## where it is let go. True when it moved.
func chain(machine: Node, id: String, label: String, code: Key, f: float, field: String, ticks: int = 30) -> bool:
	if not await take(machine,id,label,"Haul"):return false
	var before: float=float(machine.get(field));var feet: Vector3=game.player.global_position
	driver.key(code);await frames(ticks)
	var after: float=float(machine.get(field))
	var moved: bool=signf(after-before)==signf(f) and machine.moving
	expect(moved,label+": hauled, it moves "+field+" (%.3f -> %.3f) %s"%[before,after,str(machine.blocked_reason)])
	var yaw: float=game.camera.global_rotation.y
	driver.look_angles(yaw+.4,0.0);await frames(2)
	expect(absf(wrapf(game.camera.global_rotation.y-yaw,-PI,PI))>.35 and machine.moving and game.player.global_position.distance_to(feet)<.01,label+": the mouse looks round while you haul, and you stand still (%.3f m)"%game.player.global_position.distance_to(feet))
	await let_go()
	var held: float=float(machine.get(field))
	await frames(24)
	expect(not machine.moving and float(machine.get(field))==held,label+": let go, the load stays where it is")
	expect(game.player.global_position.distance_to(feet)>.05,label+": off the chain, the key walks again")
	driver.key(code,false);await frames(1)
	return moved

## A selector taken, moved to notch `notch` (its knob where that notch holds
## it) and let go: its machine must start driving. True when it started.
func select(machine: Node, id: String, notch: int, label: String) -> bool:
	if not await take(machine,id,label,"Move"):return false
	var spec: Dictionary=machine.kit.specs[id]
	var angle: float=float(spec.notches[notch].angle)
	await look_to(handle_frame(machine,id)*(Basis(Vector3.BACK,-deg_to_rad(angle))*Vector3(0,float(spec.length),0)),8)
	await frames(6)
	await let_go()
	var started: bool=machine.moving and str(machine.blocked_reason).is_empty()
	expect(started,label+": let go at notch %d, the machine drives there (%s)"%[notch,str(machine.blocked_reason)])
	return started

## A grab handle taken and moved along its path to `to` (0..1): the part
## follows the hand. True when the handle's machine moved it.
func slide(machine: Node, id: String, to: float, label: String, verb: String = "", ticks: int = 40) -> bool:
	var before: float=float(machine.kit_value(id))
	if not await take(machine,id,label,verb):return false
	await look_to(handle_frame(machine,id)*machine.kit._path_point(id,to),8)
	await frames(ticks)
	var after: float=float(machine.kit_value(id))
	var moved: bool=not is_equal_approx(after,before) and signf(after-before)==signf(to-before)
	expect(moved,label+": the handle carries the part toward %.2f (%.3f -> %.3f) %s"%[to,before,after,str(machine.blocked_reason)])
	await let_go();await frames(4)
	return moved

## A jog lever thrown `f` (+1 or -1) and let go: its mechanism (`field`)
## moves while held, and stops when let go. True when it moved.
func lever(machine: Node, id: String, label: String, f: float, field: String, ticks: int = 14) -> bool:
	var before: float=float(machine.get(field))
	if not await take(machine,id,label):return false
	await throw(machine,id,f,ticks)
	var after: float=float(machine.get(field))
	var moved: bool=not is_equal_approx(after,before) and machine.moving
	expect(moved,label+": thrown, it moves "+field+" (%.3f -> %.3f) %s"%[before,after,str(machine.blocked_reason)])
	await let_go();await frames(24)
	expect(not machine.moving,label+": let go, it stops")
	return moved

## One press of the foot rig's Up or Down (`way` +1 or -1): the lift (`field`)
## runs on by itself, both buttons then offer Stop, and a press of the other
## one stops it. True when it ran.
func lift(way: int, label: String, field: String, ticks: int = 40) -> bool:
	var before: float=float(carrier.get(field))
	if not await press(carrier,"kit:up" if way>0 else "kit:down",label,"Raise" if way>0 else "Lower"):return false
	await frames(ticks)
	var moved: bool=not is_equal_approx(float(carrier.get(field)),before) and carrier.moving
	expect(moved,label+": one press, it runs on by itself: "+field+" (%.3f -> %.3f) %s"%[before,float(carrier.get(field)),str(carrier.blocked_reason)])
	if moved and await press(carrier,"kit:down" if way>0 else "kit:up",label+", the other button","Stop"):
		await frames(30)
		expect(not carrier.moving,label+": pressed, it stops")
	return moved

## The ring on the foot rig's cradle hauled part of the way (`way` +1: pins
## pulled down, the foot tips onto the leg) and let go: it holds there.
func tip(way: int, label: String) -> bool:
	var before: float=carrier.kit_value("turn")
	if not await take(carrier,"turn",label,"Tip"):return false
	await pull(way*20.0,12,70)
	var turned: float=(carrier.kit_value("turn")-before)*way
	expect(absf(turned-20.0)<1.0,label+": the cradle turns with the hand (%.1f degrees) %s"%[turned,str(carrier.blocked_reason)])
	await let_go()
	var held: float=carrier.path
	await frames(20)
	expect(not carrier.moving and carrier.path==held,label+": let go, it holds")
	return turned>1.0

## One foot rig mechanism worked by its own control: "lift", "drive" or "turn".
func foot_rig(mechanism: String, way: int, label: String, field: String) -> bool:
	match mechanism:
		"lift":return await lift(way,label,field)
		"drive":return await lever(carrier,"drive",label,way,field)
	return await tip(way,label)

## The leg cart from its step: E on the bar, then W or S (`way` +1 or -1); it
## moves while held, and stops when let go, the player still aboard.
func drive_cart(way: int, label: String, ticks: int = 40) -> bool:
	var before: float=rail.travel_z
	if not await take(rail,"cart",label,"Drive"):return false
	var code: Key=KEY_W if way>0 else KEY_S
	driver.key(code);await frames(ticks)
	var moved: bool=(rail.travel_z-before)*way>0 and rail.moving
	expect(moved,label+": the cart drives (%.3f -> %.3f) %s"%[before,rail.travel_z,rail.blocked_reason])
	await let_go();driver.key(code,false);await frames(24)
	expect(not rail.moving and rail.kit_aboard("cart"),label+": let go, it stops with the rider aboard")
	return moved

## A dock button held for `ticks` (its one way: `verb`), then let go: `field`
## moves while held, and stops when let go.
func press_and_hold(id: String, label: String, verb: String, field: String, ticks: int = 20) -> bool:
	var before: float=float(rail.get(field))
	if not await take(rail,id,label,verb):return false
	await frames(ticks)
	var moved: bool=not is_equal_approx(float(rail.get(field)),before) and rail.moving
	expect(moved,label+": held, it moves "+field+" (%.3f -> %.3f) %s"%[before,float(rail.get(field)),rail.blocked_reason])
	await let_go();await frames(24)
	expect(not rail.moving,label+": let go, it stops")
	return moved

## A lever thrown into an interlock: it clacks, one reason shows, nothing moves.
func lever_refused(machine: Node, id: String, label: String, f: float, reason: String) -> void:
	var before: Dictionary=machine.capture()
	if not await take(machine,id,label):return
	await throw(machine,id,f,10)
	expect(game.hud.toast_label.text==reason and machine.capture()==before and int(machine.kit.cues(id).get("clack",0))>0,label+": thrown, it clacks with \""+reason+"\" and nothing moves (got \""+game.hud.toast_label.text+"\")")
	await let_go();await frames(2)

## Supplied end of a motion already shown to start: the machine's at-rest
## save state with `fields` changed, which must validate. `run_out`: the last
## stretch then runs on supplied ticks (an arrival that changes the model, as
## the foot rig seating the foot).
func supply(machine: Node, fields: Dictionary, run_out: bool = false) -> void:
	var state: Dictionary=machine.capture()
	# At rest unless told otherwise (the foot rig saves its motion flags).
	for key in [["moving",false],["handoff",""]]:
		if state.has(key[0]) and not fields.has(key[0]):state[key[0]]=key[1]
	state.merge(fields,true)
	machine.apply(state)
	var problems: Array=machine.validate(machine.capture())
	expect(problems.is_empty(),machine.equipment_id+": the supplied state is valid: "+str(fields)+" "+str(problems))
	if run_out:
		var error: String=stages.settle(machine)
		expect(error.is_empty(),machine.equipment_id+": the supplied run-out arrives: "+error)
	await frames(1)

## The dock button after its hold has started the tilt: the leg is supplied
## upright just below the hip, and the second hold seats it (the model install).
func seat_by_rise(label: String) -> bool:
	await supply(rail,{"tilt_deg":90.0,"rise_m":float(rail.spec.dock_rise)-.02})
	var error: String=stages.jog(rail,"rise+")
	expect(error.is_empty() and rail.supports_seated(rail.active_assembly),label+": RISE seats the leg: "+error)
	return error.is_empty()

## A lever released at a refused stop springs back and says why once.
func drag_refused(action: String, shift: Vector3, reason: String, label: String) -> void:
	if not await approach(rail,action,label):return
	var before: Dictionary=rail.capture()
	var knob: Vector3=control(rail,action).point
	driver.key(KEY_E);await frames(1)
	for step in range(1,4):
		driver.look(knob+shift*step/3.0)
		await frames(1)
	driver.key(KEY_E,false);await frames(1)
	expect(not rail.moving and rail.capture()==before and rail.blocked_reason==reason,label+": the lever springs back with \""+reason+"\", got \""+rail.blocked_reason+"\"")

# ------------------------------------------------- the leg turned over, whole strokes
## Points down the leg's surface that nothing but the leg may hide, and how many
## of them the player sees, in the frame, from where they stand.
func leg_in_sight() -> float:
	var own: Array[RID]=[game.player.get_rid()]
	for id in ["left_leg"]+game.runtime.descendants("left_leg"):preload("res://scripts/motion_sweep.gd").collect_rids(game.runtime.node(id),own)
	var frame: Transform3D=game.runtime.node("left_leg").global_transform
	var eye: Vector3=game.camera.global_position;var clear:=0;var count:=0
	for y in [1.0,2.5,4.0,5.5,7.0,8.2]:
		for side in [Vector3(.35,0,0),Vector3(-.35,0,0),Vector3(0,0,.35),Vector3(0,0,-.35)]:
			var mark: Vector3=frame*(side+Vector3(0,y,0));count+=1
			if game.camera.is_position_in_frustum(mark) and game.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(eye,mark,PhysicsLayers.ALL,own)).is_empty():clear+=1
	return float(clear)/count

## The hip clamp's wheel turned until the clamp stops: +1 closed, -1 open.
func whole_wheel(way: int, label: String) -> bool:
	if not await take(rail,"hip",label,"Turn"):return false
	var before: float=rail.headstock;var least:=1.0
	for k in 12:
		await turn(rail,"hip",way*.5,24);await travel(20)
		var cup: Node3D=rail.layout.cradle.pieces.HeadstockCup.body
		var own: Array[RID]=[game.player.get_rid(),cup.get_rid()]
		for id in ["left_leg"]+game.runtime.descendants("left_leg"):preload("res://scripts/motion_sweep.gd").collect_rids(game.runtime.node(id),own)
		var ray:=PhysicsRayQueryParameters3D.create(game.camera.global_position,cup.global_position,PhysicsLayers.ALL,own)
		var hit: Dictionary=game.get_world_3d().direct_space_state.intersect_ray(ray)
		var shows: bool=game.camera.is_position_in_frustum(cup.global_position) and hit.is_empty()
		if way>0 and rail.headstock>.6:least=minf(least,float(shows))
		if k==1:expect(signf(rail.headstock-before)==way,label+": the clamp follows the wheel (%.2f) %s"%[rail.headstock,rail.blocked_reason])
		if is_equal_approx(rail.headstock,maxf(0,way)):break
	await let_go();await frames(6)
	var there: bool=rail.headstock==maxf(0,way) and not rail.moving and rail.kit.parts.hip.lamp_state==1
	if way>0:expect(least>0,label+": the clamp's cup is in view on its way to the leg")
	expect(there,label+": it arrives, lamp green (%.3f) %s"%[rail.headstock,rail.blocked_reason])
	return there

## The chain hauled to its stop with one key: W up, S down.
func whole_chain(way: int, label: String) -> bool:
	if not await take(rail,"lift",label,"Haul"):return false
	var goal: float=rail._lift_max() if way>0 else 0.0
	driver.key(KEY_W if way>0 else KEY_S)
	# The mouse is free: the player looks at the leg while the hands haul.
	driver.look(game.runtime.node("left_leg").global_transform*Vector3(0,3.5,0))
	var seen: Array[float]=[1.0]
	var ticks: int=await travel(900,func():return rail.roll_height_m==goal,func(at: int):
		if at%30<pace:seen.append(leg_in_sight()))
	var least: float=seen.min()
	driver.key(KEY_W if way>0 else KEY_S,false);await let_go();await frames(6)
	expect(rail.roll_height_m==goal and not rail.moving and rail.kit.parts.lift.lamp_state==1,label+": the leg reaches its stop, lamp green (%.3f) %s"%[rail.roll_height_m,rail.blocked_reason])
	expect(least>=.6,label+": %d%% of the leg or more stays in sight"%roundi(least*100))
	print("TURNOVER ",label," ",snappedf(ticks/60.0,.1)," s, least in sight ",snappedf(least,.01))
	return rail.roll_height_m==goal

## E on the ring's pin a person would take from its stand: high on the near side
## to pull down, or the one nearest its shoulder to push up.
func catch_pin(way: int, label: String) -> bool:
	driver.stage_pose(label,rail.kit.stand("roll"));await frames(1)
	var ring=rail.kit.own.roll
	var best: Vector3=rail.kit.parts.roll.root.global_position+(Vector3(-.60,.62,0) if way>0 else Vector3(-.80,.30,0))
	var pins: Array=range(ring.hands.size()).map(func(k):return ring._pin(k))
	pins.sort_custom(func(a,b):return a.distance_to(best)<b.distance_to(best))
	driver.look(pins[0])
	expect(game.target.get("action","")=="kit:roll" and prompt().verb=="Haul",label+": the pin offers Haul, got "+_said(prompt()))
	driver.key(KEY_E);await frames(1)
	var held: bool=game.desktop_input.held_control().get("kit_id","")=="roll" and ring._pin(ring.pin).distance_to(pins[0])<.02
	expect(held,label+": E takes that pin")
	return held

## The ring hauled hand over hand to its stop.
func whole_roll(way: int, label: String) -> bool:
	var goal: float=180.0 if way>0 else 0.0;var hauls:=0;var least:=1.0
	while rail.roll_deg!=goal and hauls<8:
		hauls+=1
		var from: float=rail.roll_deg
		if not await catch_pin(way,"%s, haul %d"%[label,hauls]):return false
		await pull(way*34.0,maxi(5,20/pace),0);await travel(100)
		var share:=leg_in_sight();least=minf(least,share)
		print("TURNOVER ",label," haul ",hauls," at ",snappedf(rail.roll_deg,.1)," in sight ",snappedf(share,.01)," pitch ",snappedf(rad_to_deg(game.camera.rotation.x),1))
		await let_go();await frames(6)
		expect(not rail.moving and (rail.roll_deg==goal or absf(absf(rail.roll_deg-from)-34.0)<1.0),"%s, haul %d: as far as the arm reaches, and it holds (%.1f to %.1f) %s"%[label,hauls,from,rail.roll_deg,rail.blocked_reason])
	expect(rail.roll_deg==goal and hauls==6 and rail.kit.parts.roll.lamp_state==1,label+": six hauls bring it to its stop, lamp green (%d, %.1f)"%[hauls,rail.roll_deg])
	expect(least>=.45,label+": %d%% of the leg or more stays in sight with a hand on the ring"%roundi(least*100))
	return rail.roll_deg==goal

func walkways(notch: int, label: String) -> bool:
	for side in ["l","r"]:
		var field: String="gallery_"+side
		if rail.get(field)==float(notch):continue
		if not await select(rail,"walkway_"+side,notch,label+" "+side):return false
		await travel(600,at_rest)
		expect(rail.get(field)==float(notch),label+" "+side+": the walkway gets there (%.2f) %s"%[rail.get(field),rail.blocked_reason])
	return rail.gallery_l==float(notch) and rail.gallery_r==float(notch)

# ------------------------------------------------------------------ supplied work
## Supplied construction of one structural member as stage setup does it:
## crane trip, its fasteners, its braces, the crane parked. `regrip`: a leg held by
## its ends for the trip goes back to its leg clamps.
func supply_member(owner: String, task: String, regrip: bool = true) -> bool:
	var cradle: bool=task=="engine_cradle"
	if cradle:
		if not await cradle_trip(owner):return false
		# Its crane trip leaves the walkways down.
		await supply(rail,{"gallery_l":"stow","gallery_r":"stow"})
	var error: String="" if cradle else stages._transfer(task)
	if error.is_empty():
		stages._fill(owner,stages.hand_slots(owner))
		stages._shut_latches(owner)
		var braces=game.equipment.get_equipment("joint_restraints")
		var member: String=task.trim_prefix("right_")
		for fixture in braces.fixtures:
			if fixture.owner!=owner or fixture.spec.milestone!=member+"_secured":continue
			if error.is_empty():error=stages.command(braces,"engage:"+fixture.id)
	if error.is_empty() and not cradle:error=stages._park()
	if error.is_empty():error=stages.turn_front_up(rail)
	if error.is_empty() and cradle:stages._fill(owner,stages.hand_slots(owner))
	if error.is_empty() and regrip:error=stages.back_to_clamps(rail)
	expect(error.is_empty(),"supplied "+task+" for "+owner+": "+error)
	return error.is_empty()

## Supplied: the engine cradle, the knee brackets, the thigh's pipes and hoses and the front stays, and the leg as the manual
## leaves it: front up again, held by its ends, its own clamps open, both walkways LOW. The trip
## itself is worked by hand in rear_up_ride_test and rear_up_return_test, so the leg is set in
## each pose rather than moved there.
func cradle_trip(owner: String = "left_leg") -> bool:
	var rail=game.equipment.get_equipment("leg_rail")
	var error: String=stages.hold_by_ends(rail)
	await supply(rail,{"roll_height_m":rail._lift_max(),"roll_deg":180.0})
	var on: Array=game.model.definitions.assemblies[owner].slots.keys().filter(func(sid):return sid.begins_with("engine_cradle") or sid.begins_with("rear_lug") or sid.contains("_front_stay") or sid.contains("er_bracket") or sid.contains("_manifold"))
	stages._fill(owner,on)
	if error.is_empty():error=stages._knee_cylinders()
	on+=stages.THIGH_RUNS+stages._slots(owner,stages.PIPE_CLAMPS+["crossover_harness","cable_guard"])
	if error.is_empty():error=stages._thigh_runs(false)
	if error.is_empty():error=stages._bench_engine()
	if error.is_empty():error=stages._fit_engines()
	await supply(rail,{"roll_height_m":0.0,"roll_deg":0.0,"gallery_l":"low","gallery_r":"low"})
	if error.is_empty():error=stages._join_couplings(owner)
	driver.stage_pose("floor",Vector3(8,.1,6));await frames(4)
	var off: Array=on.filter(func(sid):return str(game.model.assemblies[owner].slots[sid]).is_empty())
	expect(error.is_empty() and off.is_empty() and rail.roll_deg==0,"supplied: the engine cradle's trip: "+error+str(off))
	return error.is_empty() and off.is_empty()

func finish(tag: String) -> void:
	var passed: bool=checks.all(func(c):return c.passed)
	print(tag," ","PASS " if passed else "FAIL ",checks.size()," checks")
	if is_instance_valid(game):game.free()
	quit(0 if passed else 1)
